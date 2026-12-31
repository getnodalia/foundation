//! Lámina's Deckcraft presentation container.
//!
//! The application supplies the presentation model. This crate handles the
//! JSON envelope, media names and bounded access to ZIP entries.

use std::fmt;
use std::io::{BufWriter, Write};

use nodalia_zip::{Compression, Writer};
use serde::{Deserialize, Serialize};

mod finite;
mod package;
mod repair;

pub use finite::Finite;
pub use package::Package;
pub use repair::parse_manifest;

/// Media type stored at the beginning of new packages.
pub const MIMETYPE: &str = "application/vnd.storyteller.deckcraft+zip";
/// Historical media type recognized during file identification.
pub const LEGACY_MIMETYPE: &str = "application/vnd.storyteller.slidecraft+zip";
/// Filename extension without the dot.
pub const EXTENSION: &str = "deckcraft";
/// Expected value of the manifest's format field.
pub const FORMAT: &str = "deckcraft";
/// Version emitted by [write()].
pub const VERSION: u32 = 1;
/// Name of the uncompressed signature entry.
pub const MIMETYPE_ENTRY: &str = "mimetype";
/// Name of the JSON envelope in the package.
pub const MANIFEST_ENTRY: &str = "presentation.json";

/// Default per-entry limit in uncompressed bytes.
pub const MAX_ENTRY: u64 = 2 << 30;
/// Default cumulative media allowance in bytes.
pub const MAX_TOTAL_MEDIA: u64 = 4 << 30;
/// Default count of media items a loader should accept.
pub const MAX_MEDIA_ITEMS: usize = 100_000;
/// Default limit for the uncompressed JSON envelope in bytes.
pub const MAX_MANIFEST: u64 = 256 << 20;

/// Loader policy. Pass `manifest` to [Package::open_manifest], check the item
/// count in the model and spend `total` with [Package::read_charged].
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Budget {
    /// Aggregate uncompressed media bytes.
    pub total: u64,
    /// Number of media items.
    pub items: usize,
    /// Uncompressed manifest bytes.
    pub manifest: u64,
}

impl Budget {
    /// Customize media limits while keeping the default manifest allowance.
    pub const fn media(total: u64, items: usize) -> Self {
        Self { total, items, manifest: MAX_MANIFEST }
    }
}

impl Default for Budget {
    fn default() -> Self {
        Self::media(MAX_TOTAL_MEDIA, MAX_MEDIA_ITEMS)
    }
}

/// A failure to identify, read or produce a presentation.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum FormatError {
    /// No usable ZIP directory, missing manifest or another format.
    NotOurs(String),
    /// A required member is missing, malformed or exceeds a read limit.
    Damaged(String),
    /// JSON serialization or ZIP generation failed.
    Write(String),
}

impl fmt::Display for FormatError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::NotOurs(reason) => write!(f, "not a Lámina file: {reason}"),
            Self::Damaged(reason) => write!(f, "damaged file: {reason}"),
            Self::Write(reason) => write!(f, "write failed: {reason}"),
        }
    }
}

impl std::error::Error for FormatError {}

/// Result of a presentation package operation.
pub type Result<T> = std::result::Result<T, FormatError>;

/// JSON envelope around the application's own presentation model.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Manifest<T> {
    /// Format identifier.
    pub format: String,
    /// Schema version, interpreted by the application.
    pub version: u32,
    /// Producer name or build identifier.
    pub generator: String,
    /// Application data.
    pub presentation: T,
}

/// An additional package entry borrowed during [write()].
#[derive(Clone, Copy, Debug)]
pub struct Member<'a> {
    /// Unique ZIP name.
    pub name: &'a str,
    /// Media type used to choose compression.
    pub content_type: &'a str,
    /// Complete uncompressed payload.
    pub bytes: &'a [u8],
}

/// Name for a media asset with this ID.
pub fn media_entry(id: u32) -> String {
    format!("media/{id}")
}

/// Name for a chart part at this position.
pub fn chart_part_entry(index: usize) -> String {
    format!("chart-parts/{index}")
}

/// Recognize exactly the canonical, decimal names produced by [chart_part_entry].
pub fn is_chart_part_entry(name: &str) -> bool {
    let Some(suffix) = name.strip_prefix("chart-parts/") else { return false };
    suffix == "0" || (matches!(suffix.as_bytes().first(), Some(b'1'..=b'9')) && suffix.parse::<usize>().is_ok())
}

/// Case-sensitive compression heuristic for media types, including parameters.
pub fn is_compressed(content_type: &str) -> bool {
    content_type.contains("zip")
        || ["image/jpeg", "image/png", "video/", "audio/mpeg", "audio/mp4"].iter().any(|prefix| content_type.starts_with(prefix))
}

/// Fast identification hint. A signature must start in the first 200 bytes.
/// Use [Package::open_manifest] to check a package before loading it.
pub fn sniff(bytes: &[u8]) -> bool {
    bytes.starts_with(b"PK")
        && [MIMETYPE, LEGACY_MIMETYPE].iter().any(|sig| bytes.windows(sig.len()).take(200).any(|window| window == sig.as_bytes()))
}

/// Write a package in the supplied member order. Serialization is streamed
/// into the compressed manifest, with non-finite floats replaced by zero.
/// Repeated names, including reserved ones, fail with [FormatError::Write].
pub fn write<T: Serialize>(presentation: &T, generator: &str, members: &[Member<'_>]) -> Result<Vec<u8>> {
    let mut zip = Writer::new();
    let failed = |error: nodalia_zip::Error| FormatError::Write(error.to_string());
    zip.add(MIMETYPE_ENTRY, MIMETYPE.as_bytes(), Compression::Stored).map_err(failed)?;
    let envelope = Manifest { format: FORMAT.into(), version: VERSION, generator: generator.into(), presentation: Finite(presentation) };
    zip.add_with(MANIFEST_ENTRY, Compression::Deflated, |out| {
        let mut buffer = BufWriter::new(out);
        serde_json::to_writer(&mut buffer, &envelope)?;
        buffer.flush()
    })
    .map_err(failed)?;
    for member in members {
        let method = if is_compressed(member.content_type) { Compression::Stored } else { Compression::Deflated };
        zip.add(member.name, member.bytes, method).map_err(failed)?;
    }
    zip.finish().map_err(failed)
}
