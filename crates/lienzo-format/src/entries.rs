//! Bundle-relative names. Nothing here opens a path.
use serde::{Deserialize, Serialize};

/// Original bundle extension, also used internally by the editor.
pub const EXTENSION: &str = "pcraft";
/// JSON envelope.
pub const MANIFEST: &str = "manifest.json";
/// Marker for a save in progress.
pub const SAVE_LOCK: &str = "save.lock";
/// Small preview entry.
pub const THUMB: &str = "thumb.png";
/// Flattened preview entry.
pub const COMPOSITE: &str = "composite/preview.png";
/// Directory of flattened images.
pub const COMPOSITE_DIR: &str = "composite";
/// Directory of surface data.
pub const TILES_DIR: &str = "tiles";
/// Directory of binary resources.
pub const BLOBS_DIR: &str = "blobs";
/// Compression suffix of a stored object.
pub const OBJECT_SUFFIX: &str = ".zst";
/// Object identity as recorded in JSON. Validate before use as an entry name.
pub type Hash = String;

/// A tile position and its stored content identity.
#[derive(Debug, Clone, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[non_exhaustive]
pub struct TileRef {
    /// Horizontal index, which may be negative.
    pub tx: i32,
    /// Vertical index, which may be negative.
    pub ty: i32,
    /// Unchecked file value.
    pub hash: Hash,
}

impl TileRef {
    /// Keep the original identifier until the reader resolves this tile.
    pub fn new(tx: i32, ty: i32, hash: Hash) -> Self {
        Self { tx, ty, hash }
    }

    /// Resolve within the tile directory.
    pub fn path(&self) -> Option<String> {
        tile_path(&self.hash)
    }
}

/// Accept exactly 64 lowercase hexadecimal bytes.
pub fn is_valid_hash(hash: &str) -> bool {
    let Ok(bytes) = <&[u8; 64]>::try_from(hash.as_bytes()) else { return false };
    // Fixed-size reduction lets the compiler check several digits at once.
    bytes.iter().fold(true, |valid, b| valid & matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

fn resolve(directory: &str, hash: &str) -> Option<String> {
    if !is_valid_hash(hash) {
        return None;
    }
    let mut name = String::with_capacity(directory.len() + 1 + hash.len() + OBJECT_SUFFIX.len());
    name.push_str(directory);
    name.push('/');
    name.push_str(hash);
    name.push_str(OBJECT_SUFFIX);
    Some(name)
}

/// Entry name for a surface tile with a canonical identifier.
pub fn tile_path(hash: &str) -> Option<String> {
    resolve(TILES_DIR, hash)
}

/// Entry name for a binary resource with a canonical identifier.
pub fn blob_path(hash: &str) -> Option<String> {
    resolve(BLOBS_DIR, hash)
}
