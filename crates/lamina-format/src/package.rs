use std::borrow::Cow;

use nodalia_zip::{Archive, DuplicatePolicy, Error, Limits};
use serde::de::DeserializeOwned;

use crate::{FORMAT, FormatError, MANIFEST_ENTRY, MAX_ENTRY, MAX_MEDIA_ITEMS, Manifest, Result, parse_manifest};

/// Indexed view of an in-memory package. Entries are checked on demand.
#[derive(Debug)]
pub struct Package<'a> {
    archive: Archive<'a>,
}

impl<'a> Package<'a> {
    /// Index up to 200,002 ZIP records. The last occurrence of a name wins.
    /// No manifest or signature is required at this stage.
    pub fn open(bytes: &'a [u8]) -> Result<Self> {
        let limits = Limits { max_entries: 2 * MAX_MEDIA_ITEMS as u64 + 2, max_total_bytes: u64::MAX };
        let archive = Archive::open_with_policy(bytes, limits, DuplicatePolicy::Last).map_err(|error| FormatError::NotOurs(error.to_string()))?;
        Ok(Self { archive })
    }

    /// Check the format and decode the manifest within `max_manifest` bytes.
    /// The caller decides which versions of the model to accept.
    pub fn open_manifest<T: DeserializeOwned>(bytes: &'a [u8], max_manifest: u64) -> Result<(Manifest<T>, Self)> {
        let mut package = Self::open(bytes)?;
        if !package.contains(MANIFEST_ENTRY) {
            return Err(FormatError::NotOurs(format!("no {MANIFEST_ENTRY}")));
        }
        let json = package.load(MANIFEST_ENTRY, max_manifest)?;
        let manifest = parse_manifest(&json)?;
        if manifest.format != FORMAT {
            return Err(FormatError::NotOurs(manifest.format));
        }
        Ok((manifest, package))
    }

    /// Check for an exact name without decoding any payload.
    pub fn contains(&self, name: &str) -> bool {
        self.archive.contains(name)
    }

    /// Look up the uncompressed size without reading the entry.
    pub fn declared_size(&mut self, name: &str) -> Option<u64> {
        self.archive.declared_size(name)
    }

    /// Read and validate a member up to [MAX_ENTRY] uncompressed bytes.
    pub fn read(&mut self, name: &str) -> Result<Vec<u8>> {
        self.read_max(name, MAX_ENTRY)
    }

    /// Read and validate a member using an explicit uncompressed size limit.
    pub fn read_max(&mut self, name: &str, max: u64) -> Result<Vec<u8>> {
        self.load(name, max).map(Cow::into_owned)
    }

    /// Debit the declared size before decoding, even if a checksum later fails.
    /// Missing entries and sizes exceeding `left` or [MAX_ENTRY] cost nothing.
    pub fn read_charged(&mut self, name: &str, left: &mut u64) -> Result<Vec<u8>> {
        let max = MAX_ENTRY.min(*left);
        if let Some(size) = self.declared_size(name).filter(|&size| size <= max) {
            *left -= size;
        }
        self.read_max(name, max)
    }

    fn load(&mut self, name: &str, max: u64) -> Result<Cow<'a, [u8]>> {
        match self.archive.read_cow(name, max) {
            Ok(Some(data)) => Ok(data),
            Ok(None) => Err(FormatError::Damaged(format!("{name}: specified file not found in archive"))),
            Err(Error::EntryTooLarge { .. }) => Err(FormatError::Damaged(format!("{name} is too large"))),
            Err(error) => Err(FormatError::Damaged(format!("{name}: {error}"))),
        }
    }
}
