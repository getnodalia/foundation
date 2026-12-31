//! Native Ánima JSON projects. The host resolves path references and decides
//! which file versions it supports. Check the file size before reading it.

mod read;
mod write;

pub use read::{PayloadDecoder, read};
pub use write::{write, write_version};

/// Historical signature within the document, independent of its extension.
pub const FORMAT_NAME: &str = "anicraft";
/// Schema revision for a project written by [write()].
pub const FORMAT_VERSION: u32 = 3;
/// Input byte budget enforced by the host.
pub const MAX_FILE_BYTES: u64 = 1 << 30;
/// Projects at or above this compact JSON byte length stay compact.
pub const PRETTY_LIMIT: usize = 1 << 20;

/// Parsed metadata and the last decoded document, if present.
#[derive(Debug, PartialEq)]
pub struct Envelope<T> {
    /// Signature found in the file.
    pub format: String,
    /// Schema revision supplied by the file.
    pub version: u32,
    /// A missing document differs from a decoder that accepted JSON null.
    pub document: Option<T>,
}
