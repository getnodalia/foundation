//! Lienzo's versioned JSON envelope. The host owns compression, document types
//! and file access. Validate entry names before opening objects in the bundle.
//!
//! ```
//! use nodalia_lienzo_format::{read_manifest, Error, Limits, Manifest, FORMAT_VERSION};
//! let bytes = br#"{"generator":"Lienzo","format_version":1,"document":[1,2]}"#;
//! let file: Manifest<Vec<u32>> = read_manifest::<_, Error>(bytes, &Limits::default(), &[], FORMAT_VERSION)?;
//! assert_eq!(file.document, [1, 2]);
//! # Ok::<(), Error>(())
//! ```

mod budget;
mod entries;
mod read;

pub use budget::{Limits, MAX_DEPTH, MAX_GROUP_DEPTH, MAX_MANIFEST_ITEMS, check_manifest, manifest_depth, parse_manifest};
pub use entries::{
    BLOBS_DIR, COMPOSITE, COMPOSITE_DIR, EXTENSION, Hash, MANIFEST, OBJECT_SUFFIX, SAVE_LOCK, THUMB, TILES_DIR, TileRef, blob_path, is_valid_hash,
    tile_path,
};
pub use read::{Step, migrate, read_manifest, read_manifest_with};
use serde::Serialize;

/// Schema emitted by a new manifest.
pub const FORMAT_VERSION: u32 = 1;

/// Native file metadata. Read with [read_manifest] to check budgets, version and preview names.
#[derive(Debug, Clone, PartialEq, Serialize)]
#[non_exhaustive]
pub struct Manifest<D> {
    /// Revision after upgrading the document.
    pub format_version: u32,
    /// Application that saved the file.
    pub generator: String,
    /// Model supplied by the editor.
    pub document: D,
    /// Relative entry name of the thumbnail, when stored.
    pub thumbnail: Option<String>,
    /// Relative entry name of the flattened preview, when stored.
    pub composite: Option<String>,
}

impl<D> Manifest<D> {
    /// Prepare a document for saving, initially without previews.
    pub fn new(generator: impl Into<String>, document: D) -> Self {
        Self { document, generator: generator.into(), format_version: FORMAT_VERSION, thumbnail: None, composite: None }
    }
}

/// Reasons a bundle cannot be opened.
#[derive(Debug, thiserror::Error)]
#[non_exhaustive]
pub enum Error {
    /// An entry or schema invariant was broken.
    #[error("corrupt .pcraft bundle: {0}")]
    Corrupt(String),
    /// A required feature or upgrade is absent.
    #[error("unsupported .pcraft feature: {0}")]
    Unsupported(String),
    /// The input exceeds a resource budget.
    #[error("limit exceeded: {0}")]
    LimitExceeded(String),
    /// Invalid JSON or a value of the wrong type.
    #[error("manifest JSON: {0}")]
    Json(#[from] serde_json::Error),
    /// The reader cannot safely downgrade this file.
    #[non_exhaustive]
    #[error("bundle written by a newer version (format {found}, this build reads up to {supported})")]
    TooNew {
        /// Revision stored in the file.
        found: u32,
        /// Highest revision the caller understands.
        supported: u32,
        /// Writer identity, if the file names one.
        generator: Option<String>,
    },
}
