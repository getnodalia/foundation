//! Single-disk ZIP for in-memory documents. Opening an archive indexes its
//! directory, without inflating any entries or interpreting names as paths.

use std::borrow::Cow;
use std::sync::Arc;

mod deflate;
mod directory;
mod writer;
pub use directory::SeekArchive;
pub use writer::{Compression, Writer};

/// Caller-supplied limits, checked before indexing and before decompression.
#[derive(Clone, Copy, Debug)]
pub struct Limits {
    /// Maximum number of central records, including repeated names.
    pub max_entries: u64,
    /// Maximum cumulative uncompressed size of successful reads.
    pub max_total_bytes: u64,
}

/// Reasons to reject an archive, member, or write.
#[derive(Debug)]
pub enum Error {
    /// More members than requested.
    TooManyEntries {
        /// Entry count from the directory footer.
        declared: u64,
        /// Caller's entry cap.
        limit: u64,
    },
    /// Ambiguous archive ending.
    TooManyEndRecords(usize),
    /// Inconsistent or unsupported ZIP metadata.
    NotZip(String),
    /// A named entry failed to load.
    Entry {
        /// Entry name.
        name: String,
        /// Reader diagnostic.
        msg: String,
    },
    /// A part exceeded its individual cap.
    EntryTooLarge {
        /// Entry name.
        name: String,
        /// Maximum permitted size.
        limit: u64,
    },
    /// A read would exceed the cumulative allowance.
    BudgetSpent {
        /// Entry name.
        name: String,
        /// Unspent bytes.
        remaining: u64,
    },
    /// Size or allocation limit.
    Limit,
    /// Invalid or unsupported member data.
    Member(&'static str),
    /// Failed to expand a member.
    Inflate(nodalia_inflate::Error),
    /// The entry cannot be represented.
    Write(String),
}

impl Error {
    /// Whether a limit was reached.
    pub fn is_limit(&self) -> bool {
        use nodalia_inflate::Error::{Capacity, Limit};
        matches!(
            self,
            Self::TooManyEntries { .. }
                | Self::TooManyEndRecords(_)
                | Self::EntryTooLarge { .. }
                | Self::BudgetSpent { .. }
                | Self::Limit
                | Self::Inflate(Limit | Capacity)
        )
    }
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::TooManyEntries { declared, limit } => write!(f, "ZIP has {declared} entries, limit {limit}"),
            Self::TooManyEndRecords(n) => write!(f, "{n} possible ZIP end of central directory records"),
            Self::NotZip(m) | Self::Write(m) => f.write_str(m),
            Self::Entry { name, msg } => write!(f, "ZIP member {name}: {msg}"),
            Self::EntryTooLarge { name, limit } => write!(f, "ZIP member {name} exceeds {limit} bytes"),
            Self::BudgetSpent { name, remaining } => write!(f, "ZIP member {name} exceeds remaining {remaining} bytes"),
            Self::Limit => f.write_str("ZIP byte limit exceeded"),
            Self::Member(m) => f.write_str(m),
            Self::Inflate(e) => write!(f, "{e}"),
        }
    }
}

impl std::error::Error for Error {}

/// Cumulative uncompressed data charged to one reader.
#[derive(Clone, Copy, Debug)]
pub struct Budget {
    limit: u64,
    used: u64,
}

impl Budget {
    /// Create an unused allowance.
    pub fn new(limit: u64) -> Self {
        Self { limit, used: 0 }
    }

    /// Bytes successfully charged.
    pub fn used(&self) -> u64 {
        self.used
    }

    /// Space available for the next operation.
    pub fn remaining(&self) -> u64 {
        self.limit - self.used
    }

    /// Account for an operation atomically, retaining the balance on failure.
    pub fn charge(&mut self, amount: u64) -> Result<(), Error> {
        if amount > self.remaining() {
            return Err(Error::Limit);
        }
        self.used += amount;
        Ok(())
    }
}

/// Check the declared count before constructing any member index.
pub fn check_entry_count(bytes: &[u8], max_entries: u64) -> Result<(), Error> {
    directory::locate(bytes, max_entries).map(|_| ())
}

/// Inspect entry counts during file identification, before a format has
/// been selected. A missing or truncated footer is inconclusive, not proof
/// of validity. Always use [`Archive::open`] for actual package access.
pub fn probe_entry_count(bytes: &[u8], max_entries: u64) -> Result<(), Error> {
    directory::probe(bytes, max_entries)
}

/// Match an exact ODF media type. Accept both stored and deflated forms
/// and reject ambiguous names before looking up the signature.
pub fn matches_mimetype(data: &[u8], expected: &[u8], max_entries: u64) -> bool {
    let size = expected.len() as u64;
    let limits = Limits { max_entries, max_total_bytes: size };
    let Ok(mut package) = Archive::open(data, limits) else { return false };
    if package.has_duplicate_names() || package.declared_size("mimetype") != Some(size) {
        return false;
    }
    matches!(package.read_cow("mimetype", size), Ok(Some(bytes)) if bytes.as_ref() == expected)
}

/// Synthetic ZIP64 directory for downstream limit tests. Very large
/// counts are represented by a bounded sample with the full declared count.
#[cfg(feature = "test-support")]
pub fn zip64_entry_count_sample(count: u64) -> Vec<u8> {
    writer::sample(count)
}

/// Selection for formats that historically allow duplicate entry names.
/// Use a strict duplicate check when the format requires unique parts.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum DuplicatePolicy {
    /// Keep the first central record, as in [`Archive::open`].
    First,
    /// Use the final record for each name, retaining the first listing order.
    Last,
    /// Fail when two entries decode to the same name.
    Reject,
}

/// Shared immutable index. Clones have independent read allowances.
#[derive(Clone, Debug)]
pub struct Archive<'a> {
    directory: Arc<directory::Index<'a>>,
    budget: Budget,
}

impl<'a> Archive<'a> {
    /// Locate the central directory and index the names in their original order.
    pub fn open(bytes: &'a [u8], limits: Limits) -> Result<Self, Error> {
        Self::open_with_policy(bytes, limits, DuplicatePolicy::First)
    }

    /// Apply a format's duplicate rule while building the index. Every
    /// physical record counts toward the entry limit. A repeated name
    /// still resolves to one payload and one declared size.
    pub fn open_with_policy(bytes: &'a [u8], limits: Limits, policy: DuplicatePolicy) -> Result<Self, Error> {
        let directory = directory::Index::load(bytes, limits.max_entries, policy)?;
        Ok(Self { directory: Arc::new(directory), budget: Budget::new(limits.max_total_bytes) })
    }

    /// Number of distinct names in directory order.
    pub fn len(&self) -> usize {
        self.directory.len()
    }

    /// Whether there are no entries.
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Decoded entry name at a zero-based index.
    pub fn entry_name(&self, index: usize) -> Result<Option<String>, Error> {
        Ok(self.directory.at(index).map(str::to_owned))
    }

    /// Whether the entry uses a trailing directory separator.
    pub fn entry_is_dir(&self, index: usize) -> Result<Option<bool>, Error> {
        Ok(self.directory.at(index).map(|name| name.ends_with(['/', '\\'])))
    }

    /// Validate local headers and check distinct entries for overlapping
    /// headers or compressed data. Check duplicate names separately.
    pub fn has_overlapping_files(&self) -> Result<bool, Error> {
        self.directory.overlaps()
    }

    /// One name per distinct entry, in directory order.
    pub fn names(&self) -> impl Iterator<Item = Cow<'_, str>> {
        self.directory.names()
    }

    /// True if multiple entries decode to the same name.
    pub fn has_duplicate_names(&self) -> bool {
        self.directory.duplicates
    }

    /// Whether this exact decoded name is present. No data is read or charged.
    pub fn contains(&self, name: &str) -> bool {
        self.directory.find(name).is_some()
    }

    /// Uncompressed size in the directory.
    pub fn declared_size(&self, name: &str) -> Option<u64> {
        Some(self.directory.find(name)?.size)
    }

    /// Compressed size in the directory.
    pub fn compressed_size(&self, name: &str) -> Option<u64> {
        Some(self.directory.find(name)?.packed)
    }

    /// Current allowance.
    pub fn budget(&self) -> &Budget {
        &self.budget
    }

    /// Account for extra work, such as a failed read that a caller elects to charge.
    pub fn budget_mut(&mut self) -> &mut Budget {
        &mut self.budget
    }

    /// Read and check an entry. Stored data borrows the original bytes until the
    /// caller explicitly requests ownership. Missing names cost nothing.
    pub fn read_cow(&mut self, name: &str, max: u64) -> Result<Option<Cow<'a, [u8]>>, Error> {
        let Some(entry) = self.directory.find(name) else { return Ok(None) };
        if entry.size > max {
            return Err(Error::EntryTooLarge { name: name.into(), limit: max });
        }
        let remaining = self.budget.remaining();
        if entry.size > remaining {
            return Err(Error::BudgetSpent { name: name.into(), remaining });
        }
        let limit = max.min(remaining);
        let bytes = self.directory.payload(entry)?;
        let result = match entry.method {
            0 if nodalia_inflate::crc32(bytes) == entry.crc => Cow::Borrowed(bytes),
            0 => return Err(Error::Member("stored member CRC mismatch")),
            8 => Cow::Owned(nodalia_inflate::read_zip_member(bytes, entry.size, limit, entry.crc).map_err(Error::Inflate)?),
            _ => return Err(Error::Member("unsupported ZIP method")),
        };
        self.budget.charge(entry.size)?;
        Ok(Some(result))
    }

    /// Read and verify an entire entry into an owned buffer.
    pub fn read(&mut self, name: &str, max: u64) -> Result<Option<Vec<u8>>, Error> {
        Ok(self.read_cow(name, max)?.map(Cow::into_owned))
    }

    /// Read at most the requested prefix for identification. A partial read
    /// cannot validate the CRC. A full read always does.
    pub fn read_head(&mut self, name: &str, wanted: usize) -> Result<Option<Vec<u8>>, Error> {
        let Some(entry) = self.directory.find(name) else { return Ok(None) };
        if entry.size <= wanted as u64 {
            return self.read(name, wanted as u64);
        }
        let remaining = self.budget.remaining();
        if wanted as u64 > remaining {
            return Err(Error::BudgetSpent { name: name.into(), remaining });
        }
        let bytes = self.directory.payload(entry)?;
        let head = match entry.method {
            0 => bytes[..wanted].to_vec(),
            8 => nodalia_inflate::read_zip_prefix(bytes, wanted).map_err(Error::Inflate)?,
            _ => return Err(Error::Member("unsupported ZIP method")),
        };
        self.budget.charge(wanted as u64)?;
        Ok(Some(head))
    }
}
