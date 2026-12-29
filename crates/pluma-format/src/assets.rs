use crate::{BLOB_MAGIC, Error, INLINE_MAX, MAX_ENTRY, TAIL_SINCE, base64};
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, hash_map::Entry};
use std::convert::Infallible;
use std::io::{self, Write};
use std::sync::Arc;

/// One inline or externalised resource in the document.
#[derive(Clone, Debug, Default, PartialEq, Eq, Deserialize, Serialize)]
#[non_exhaustive]
pub struct Image {
    /// Media type of the bytes.
    pub mime: String,
    /// Padded inline representation.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub data: String,
    /// Byte offset from the end of the delimiter, followed by byte length.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub blob: Option<[u64; 2]>,
    /// Indicates a reduced-resolution copy of a linked asset.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub proxy: bool,
}

impl Image {
    /// Embed the entire resource inside the JSON.
    pub fn inline(mime: &str, bytes: &[u8]) -> Self {
        Self { mime: mime.to_owned(), data: base64::encode(bytes), ..Self::default() }
    }
    /// Size in bytes for a valid attachment.
    pub fn len(&self) -> u64 {
        let Ok(n) = self.len_with_check(|| Ok::<_, Infallible>(()));
        n
    }
    /// True for a zero-byte attachment.
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
    /// Like [Self::len], checking for cancellation while scanning large strings.
    pub fn len_with_check<E>(&self, mut check: impl FnMut() -> Result<(), E>) -> Result<u64, E> {
        if let Some([_, n]) = self.blob {
            check()?;
            return Ok(n);
        }
        base64::decoded_len_with_check(&self.data, check)
    }
    /// Read one asset within the default limit. Use [Entries] for batches.
    pub fn bytes(&self, tail: &[u8]) -> Option<Vec<u8>> {
        self.bytes_at_most(tail, MAX_ENTRY)
    }
    /// Decode within a caller-supplied byte budget.
    pub fn bytes_at_most(&self, tail: &[u8], max: u64) -> Option<Vec<u8>> {
        let Ok(result) = self.bytes_at_most_with_check(tail, max, || Ok::<_, Infallible>(()));
        result
    }
    /// Limit both copy and decode work. The callback's error is never replaced.
    pub fn bytes_at_most_with_check<E>(&self, tail: &[u8], max: u64, mut check: impl FnMut() -> Result<(), E>) -> Result<Option<Vec<u8>>, E> {
        let Some(range) = self.blob else { return base64::decode_at_most(&self.data, max, check) };
        check()?;
        let Some(slice) = entry(tail, range).filter(|s| s.len() as u64 <= max) else { return Ok(None) };
        let mut bytes = Vec::new();
        if bytes.try_reserve_exact(slice.len()).is_err() {
            return Ok(None);
        }
        for block in slice.chunks(65536) {
            check()?;
            bytes.extend_from_slice(block);
        }
        Ok(Some(bytes))
    }
}

/// Borrow an attachment range without adding two untrusted offsets.
pub fn entry(bytes: &[u8], [offset, count]: [u64; 2]) -> Option<&[u8]> {
    bytes.get(usize::try_from(offset).ok()?..)?.get(..usize::try_from(count).ok()?)
}

/// Cache identical ranges and account for partial overlaps at their full
/// cost. At most one tail's worth of distinct bytes may be copied.
#[derive(Clone, Debug)]
pub struct Entries<'a> {
    source: &'a [u8],
    remaining: usize,
    cache: HashMap<[u64; 2], Arc<Vec<u8>>>,
}

impl<'a> Entries<'a> {
    /// Start a new budget for one file.
    pub fn new(tail: &'a [u8]) -> Self {
        Self { source: tail, remaining: tail.len(), cache: HashMap::new() }
    }
    /// Total payload bytes materialized from the tail.
    pub fn copied(&self) -> u64 {
        (self.source.len() - self.remaining) as u64
    }
    /// Obtain the image, sharing non-inline storage with all its aliases.
    pub fn bytes(&mut self, image: &Image) -> Result<Option<Arc<Vec<u8>>>, Error> {
        if let Some(location) = image.blob {
            return self.blob(location);
        }
        Ok(base64::decode(&image.data).map(Arc::new))
    }
    /// Invalid ranges consume no budget. A repeated range shares the first allocation.
    pub fn blob(&mut self, location: [u64; 2]) -> Result<Option<Arc<Vec<u8>>>, Error> {
        let Some(slice) = entry(self.source, location) else { return Ok(None) };
        let value = match self.cache.entry(location) {
            Entry::Occupied(hit) => hit.into_mut(),
            Entry::Vacant(slot) => {
                self.remaining = self.remaining.checked_sub(slice.len()).ok_or(Error::TooBig)?;
                slot.insert(Arc::new(slice.to_owned()))
            }
        };
        Ok(Some(Arc::clone(value)))
    }
}

/// Borrowed attachment ready to write.
#[derive(Debug, Clone, PartialEq, Eq)]
#[non_exhaustive]
pub struct Part<'a> {
    /// Used for compression decisions before writing this range.
    pub mime: String,
    /// Original document storage.
    pub bytes: &'a [u8],
}

/// Ordered plan of attachments. Registration never copies a binary payload.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Tail<'a> {
    revision: u32,
    end: u64,
    sequence: Vec<Part<'a>>,
}

impl<'a> Tail<'a> {
    /// Plan output for the selected file revision.
    pub fn new(version: u32) -> Self {
        Self { revision: version, end: 0, sequence: Vec::new() }
    }
    /// Register the resource and return its JSON representation.
    pub fn image(&mut self, mime: &str, bytes: &'a [u8], proxy: bool) -> Image {
        if self.revision < TAIL_SINCE || bytes.len() < INLINE_MAX {
            let mut item = Image::inline(mime, bytes);
            item.proxy = proxy;
            return item;
        }
        let range = [self.end, bytes.len() as u64];
        self.end = self.end.saturating_add(range[1]);
        self.sequence.push(Part { mime: mime.to_owned(), bytes });
        Image { mime: mime.to_owned(), blob: Some(range), proxy, ..Image::default() }
    }
    /// Raw payload size excluding the delimiter.
    pub fn len(&self) -> u64 {
        self.end
    }
    /// Whether a delimiter is unnecessary.
    pub fn is_empty(&self) -> bool {
        self.sequence.is_empty()
    }
    /// Payloads in increasing offset order.
    pub fn parts(&self) -> &[Part<'a>] {
        &self.sequence
    }
    /// Append binary resources without changing compression.
    pub fn write_to(&self, w: impl Write) -> io::Result<()> {
        self.write_to_with(w, |_, _| Ok(()))
    }
    /// Notify the sink of each media type immediately before its bytes.
    pub fn write_to_with<W: Write>(&self, mut w: W, mut prepare: impl FnMut(&mut W, &str) -> io::Result<()>) -> io::Result<()> {
        if !self.is_empty() {
            w.write_all(BLOB_MAGIC)?;
        }
        self.parts().iter().try_for_each(|part| {
            prepare(&mut w, &part.mime)?;
            w.write_all(part.bytes)
        })
    }
}
