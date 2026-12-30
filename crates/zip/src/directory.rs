use std::borrow::Cow;
use std::collections::HashMap;

use super::{DuplicatePolicy, Error};

fn bad() -> Error {
    Error::NotZip("invalid ZIP directory".into())
}

fn take<'a>(input: &mut &'a [u8], n: usize) -> Result<&'a [u8], Error> {
    let (a, b) = input.split_at_checked(n).ok_or_else(bad)?;
    *input = b;
    Ok(a)
}

// Fixed offsets below refer to complete headers only.
fn word(header: &[u8], offset: usize) -> u16 {
    u16::from_le_bytes([header[offset], header[offset + 1]])
}

fn long(header: &[u8], offset: usize) -> u32 {
    u32::from(word(header, offset)) | (u32::from(word(header, offset + 2)) << 16)
}

fn wide(header: &[u8], offset: usize) -> u64 {
    u64::from(long(header, offset)) | (u64::from(long(header, offset + 4)) << 32)
}

fn address(x: u64) -> Result<usize, Error> {
    usize::try_from(x).map_err(|_| bad())
}

fn agrees(short: u64, full: u64, sentinel: u64) -> bool {
    short == sentinel || short == full
}

pub(super) struct Directory {
    count: u64,
    start: usize,
    end: usize,
    prefix: usize,
}

// Bytes some downloads and mail gateways leave after the archive. Other ZIP
// readers skip them.
const MAX_TRAILING: usize = 4096;

// EOCD can occur inside the comment. Require exactly one candidate whose
// declared comment fills the remainder; only when there is none, exactly one
// that leaves a short tail. No allocation depends on a count here.
fn footer(data: &[u8]) -> Result<(usize, &[u8]), Error> {
    let start = data.len().saturating_sub(22 + usize::from(u16::MAX) + MAX_TRAILING);
    let find = |tail: usize| {
        let mut candidates = data[start..].windows(22).enumerate().filter(move |(index, h)| {
            h.starts_with(b"PK\x05\x06") && (data.len() - start - *index - 22).checked_sub(usize::from(word(h, 20))).is_some_and(|n| n <= tail)
        });
        let first = candidates.next();
        (first, candidates.count())
    };
    let (mut first, mut extra) = find(0);
    if first.is_none() {
        (first, extra) = find(MAX_TRAILING);
    }
    let (index, h) = first.ok_or_else(bad)?;
    if extra != 0 {
        return Err(Error::TooManyEndRecords(extra + 1));
    }
    Ok((start + index, h))
}

struct Layout {
    count: u64,
    start: u64,
    end: u64,
    prefix: u64,
}

// Both sources pass the same fixed-size records and absolute positions.
fn layout(h: &[u8], footer: u64, extension: Option<(u64, &[u8])>, limit: u64) -> Result<Layout, Error> {
    if long(h, 4) != 0 || word(h, 8) != word(h, 10) {
        return Err(bad());
    }
    let mut count = u64::from(word(h, 10));
    let mut size = u64::from(long(h, 12));
    let mut offset = u64::from(long(h, 16));
    let mut end = footer;
    if let Some((record, block)) = extension {
        let span = footer.checked_sub(record).and_then(|n| n.checked_sub(32)).ok_or_else(bad)?;
        if block.len() < 56 || !block.starts_with(b"PK\x06\x06") || wide(block, 4) != span || span < 44 {
            return Err(bad());
        }
        if wide(block, 16) != 0 || wide(block, 24) != wide(block, 32) {
            return Err(bad());
        }
        if !agrees(count, wide(block, 32), u16::MAX.into())
            || !agrees(size, wide(block, 40), u32::MAX.into())
            || !agrees(offset, wide(block, 48), u32::MAX.into())
        {
            return Err(bad());
        }
        count = wide(block, 32);
        size = wide(block, 40);
        offset = wide(block, 48);
        end = record;
    }
    if count > limit {
        return Err(Error::TooManyEntries { declared: count, limit });
    }
    let start = end.checked_sub(size).ok_or_else(bad)?;
    let prefix = start.checked_sub(offset).ok_or_else(bad)?;
    if count > size / 46 {
        return Err(bad());
    }
    Ok(Layout { count, start, end, prefix })
}

fn locator(before: &[u8]) -> Result<Option<u64>, Error> {
    let Some(loc) = before.last_chunk::<20>().filter(|v| v.starts_with(b"PK\x06\x07")) else { return Ok(None) };
    if long(loc, 4) != 0 || long(loc, 16) != 1 {
        return Err(bad());
    }
    Ok(Some(wide(loc, 8)))
}

pub(super) fn locate(data: &[u8], limit: u64) -> Result<Directory, Error> {
    let (at, h) = footer(data)?;
    let extension = match locator(&data[..at])? {
        Some(pos) => Some((pos, data.get(address(pos)?..at - 20).ok_or_else(bad)?)),
        None => None,
    };
    let dir = layout(h, at as u64, extension, limit)?;
    Ok(Directory { count: dir.count, start: address(dir.start)?, end: address(dir.end)?, prefix: address(dir.prefix)? })
}

#[derive(Debug)]
pub(super) struct Entry<'a> {
    name: Cow<'a, str>,
    raw: Cow<'a, [u8]>,
    pub(super) size: u64,
    pub(super) packed: u64,
    pub(super) crc: u32,
    pub(super) method: u16,
    flags: u16,
    local: u64,
}

fn extended(short: u32, more: &mut &[u8]) -> Result<u64, Error> {
    if short == u32::MAX { Ok(wide(take(more, 8)?, 0)) } else { Ok(short.into()) }
}

fn member<'a>(rest: &mut &'a [u8]) -> Result<Entry<'a>, Error> {
    let h = take(rest, 46)?;
    if !h.starts_with(b"PK\x01\x02") {
        return Err(bad());
    }
    let flags = word(h, 8);
    let raw = take(rest, word(h, 28).into())?;
    let mut fields = take(rest, word(h, 30).into())?;
    take(rest, word(h, 32).into())?;
    let mut more = None;
    let mut unicode = None;
    while !fields.is_empty() {
        let tag = take(&mut fields, 4)?;
        let value = take(&mut fields, word(tag, 2).into())?;
        match word(tag, 0) {
            1 if more.is_some() => return Err(bad()),
            1 => more = Some(value),
            0x7075 if flags & 0x800 == 0 && value.len() > 5 && value[0] == 1 => {
                if unicode.is_some() {
                    return Err(bad());
                }
                unicode = Some(value);
            }
            _ => {}
        }
    }
    let mut more = more.unwrap_or_default();
    let size = extended(long(h, 24), &mut more)?;
    let packed = extended(long(h, 20), &mut more)?;
    let local = extended(long(h, 42), &mut more)?;
    let disk = word(h, 34);
    let disk = if disk == u16::MAX { long(take(&mut more, 4)?, 0) } else { disk.into() };
    if disk != 0 {
        return Err(bad());
    }
    let name = if let Some(s) = unicode.filter(|s| long(s, 1) == nodalia_inflate::crc32(raw)) {
        Cow::Borrowed(str::from_utf8(&s[5..]).map_err(|_| bad())?)
    } else if flags & 0x800 != 0 || raw.is_ascii() {
        Cow::Borrowed(str::from_utf8(raw).map_err(|_| bad())?)
    } else {
        Cow::Owned(nodalia_codepage::decode(437, raw))
    };
    Ok(Entry { name, raw: Cow::Borrowed(raw), size, packed, crc: long(h, 16), method: word(h, 10), flags, local })
}

impl Entry<'_> {
    fn validate(&self, local: &[u8]) -> Result<(), Error> {
        if !local.starts_with(b"PK\x03\x04") || word(local, 8) != self.method || word(local, 6) != self.flags {
            return Err(Error::Member("ZIP header disagreement"));
        }
        if self.flags & !0x80e != 0 {
            return Err(Error::Member("unsupported ZIP flags"));
        }
        if self.flags & 8 == 0
            && (long(local, 14) != self.crc
                || !agrees(long(local, 18).into(), self.packed, u32::MAX.into())
                || !agrees(long(local, 22).into(), self.size, u32::MAX.into()))
        {
            return Err(Error::Member("ZIP length or CRC disagreement"));
        }
        if self.method == 0 && self.size != self.packed {
            return Err(Error::Member("stored member length mismatch"));
        }
        Ok(())
    }
}

mod seek;
pub use seek::SeekArchive;

#[derive(Debug)]
pub(super) struct Index<'a> {
    body: &'a [u8],
    entries: Vec<Entry<'a>>,
    by_name: HashMap<Cow<'a, str>, usize>,
    pub(super) duplicates: bool,
}

impl<'a> Index<'a> {
    pub(super) fn load(data: &'a [u8], limit: u64, policy: DuplicatePolicy) -> Result<Self, Error> {
        use std::collections::hash_map::Entry as Slot;

        let dir = locate(data, limit)?;
        let mut rest = &data[dir.start..dir.end];
        let mut by_name = HashMap::new();
        let mut entries = Vec::new();
        let mut duplicates = false;
        for _ in 0..dir.count {
            let item = member(&mut rest)?;
            match by_name.entry(item.name.clone()) {
                Slot::Vacant(slot) => {
                    slot.insert(entries.len());
                    entries.push(item);
                }
                Slot::Occupied(slot) => {
                    duplicates = true;
                    match policy {
                        DuplicatePolicy::Reject => return Err(Error::NotZip("duplicate ZIP member".into())),
                        DuplicatePolicy::Last => entries[*slot.get()] = item,
                        DuplicatePolicy::First => {}
                    }
                }
            }
        }
        if !rest.is_empty() {
            return Err(bad());
        }
        Ok(Self { body: &data[dir.prefix..dir.start], entries, by_name, duplicates })
    }

    pub(super) fn names(&self) -> impl Iterator<Item = Cow<'_, str>> {
        self.entries.iter().map(|item| Cow::Borrowed(item.name.as_ref()))
    }

    pub(super) fn find(&self, name: &str) -> Option<&Entry<'a>> {
        self.entries.get(*self.by_name.get(name)?)
    }

    pub(super) fn len(&self) -> usize {
        self.entries.len()
    }

    pub(super) fn at(&self, index: usize) -> Option<&str> {
        self.entries.get(index).map(|entry| entry.name.as_ref())
    }

    pub(super) fn overlaps(&self) -> Result<bool, Error> {
        let mut spans = Vec::with_capacity(self.len());
        for item in &self.entries {
            spans.push((address(item.local)?, self.span(item)?.end));
        }
        spans.sort_unstable();
        Ok(spans.windows(2).any(|pair| pair[0].1 > pair[1].0))
    }

    pub(super) fn payload(&self, item: &Entry<'_>) -> Result<&'a [u8], Error> {
        Ok(&self.body[self.span(item)?])
    }

    // Central sizes are authoritative when bit 3 selects a data descriptor.
    // The local name and coding still have to identify the same member.
    fn span(&self, item: &Entry<'_>) -> Result<std::ops::Range<usize>, Error> {
        let mut rest = self.body.get(address(item.local)?..).ok_or_else(bad)?;
        let local = take(&mut rest, 30)?;
        item.validate(local)?;
        if take(&mut rest, word(local, 26).into())? != item.raw.as_ref() {
            return Err(Error::Member("ZIP name disagreement"));
        }
        take(&mut rest, word(local, 28).into())?;
        let start = self.body.len() - rest.len();
        take(&mut rest, address(item.packed)?)?;
        Ok(start..self.body.len() - rest.len())
    }
}

// File probes may be handed an unrelated format, a partial download or a
// package with a prefix. Inspect candidate counts with constant storage.
// Directory validation, including all offset checks, stays in locate().
pub(super) fn probe(data: &[u8], limit: u64) -> Result<(), Error> {
    const CANDIDATES: usize = 16;
    let tails = data.windows(22).enumerate().rev().filter(|(_, h)| h.starts_with(b"PK\x05\x06"));
    for (number, (at, h)) in tails.enumerate() {
        if number >= CANDIDATES {
            return Err(Error::TooManyEndRecords(number + 1));
        }
        if usize::from(word(h, 20)) > data.len() - at - 22 {
            continue;
        }
        let previous = &data[..at];
        let count = u64::from(word(h, 8).max(word(h, 10)));
        if let Some(locator) = previous.last_chunk::<20>().filter(|v| v.starts_with(b"PK\x06\x07")) {
            let record_end = previous.len() - locator.len();
            let from = address(wide(locator, 8))?;
            let area = previous.get(from..record_end).ok_or_else(bad)?;
            // A self-extracting prefix can move the physical start. Use
            // the record's own length and its adjacency to the locator.
            let mut records = area.windows(56).enumerate().rev();
            let record = records.find(|(pos, r)| r.starts_with(b"PK\x06\x06") && wide(r, 4) == (area.len() - *pos - 12) as u64);
            let (_, block) = record.ok_or_else(bad)?;
            let declared = wide(block, 24).max(wide(block, 32));
            if declared > limit {
                return Err(Error::TooManyEntries { declared, limit });
            }
            if count != u64::from(u16::MAX) && count > limit {
                return Err(Error::TooManyEntries { declared: count, limit });
            }
            return Ok(());
        }
        if count == 0 {
            return Ok(());
        }
        let offset = long(h, 16) as usize;
        if previous.get(offset..).is_some_and(|tail| tail.windows(4).any(|s| s == b"PK\x01\x02")) {
            return if count > limit { Err(Error::TooManyEntries { declared: count, limit }) } else { Ok(()) };
        }
    }
    Ok(())
}
