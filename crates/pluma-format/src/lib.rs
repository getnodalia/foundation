//! Pluma v1–v4. Parse the outer envelope separately from the caller's document
//! model. All byte ranges refer to the uncompressed payload. Use [sniff] for
//! identification only and read the gzip member to EOF before trusting its data.

mod assets;
mod envelope;
pub mod stream;
pub use assets::{Entries, Image, Part, Tail, entry};
pub use envelope::{Contents, File, Head};
pub use nodalia_base64::inline as base64;
use nodalia_inflate::GzDecoder;
use serde::de::{Deserializer, IgnoredAny, MapAccess, Visitor};
use std::io::Read;

/// Current container revision.
pub const VERSION: u32 = 4;
/// Oldest writable revision. Readers also accept revision zero.
pub const MIN_VERSION: u32 = 1;
/// First revision with gzip output.
pub const COMPRESSED_SINCE: u32 = 3;
/// First revision with binary attachments.
pub const TAIL_SINCE: u32 = 4;
/// Threshold for moving an attachment out of the JSON.
pub const INLINE_MAX: usize = 8192;
/// Delimiter between JSON and the first raw byte of a version 4 asset.
pub const BLOB_MAGIC: &[u8] = b"\n\0VCBLOBS\0";
/// Maximum preview dimension in pixels.
pub const PREVIEW_MAX: u32 = 256;
/// Internal signature shared by current documents, regardless of filename.
pub const EXTENSION: &str = "vectorcraft";
/// Signature written by early versions.
pub const LEGACY_EXTENSION: &str = "drawcraft";
/// Embedded colour profile media type.
pub const ICC_MIME: &str = "application/vnd.iccprofile";
/// Per-attachment default for independent reads.
pub const MAX_ENTRY: u64 = 1_073_741_824;

/// A recognized JSON value violated the file contract.
#[derive(Clone, Debug, PartialEq, Eq, thiserror::Error)]
#[non_exhaustive]
pub enum Error {
    /// Unknown internal signature.
    #[error("not a Pluma file: format is `{0}`")]
    Format(String),
    /// The caller needs a newer reader.
    #[error("file version {0} is newer than this reader supports ({VERSION})")]
    TooNew(u32),
    /// Overlapping ranges would amplify the amount of copied data.
    #[error("the entries name more bytes than the data after the JSON holds")]
    TooBig,
}

/// Parsing and compatibility failures remain distinguishable.
#[derive(Debug, thiserror::Error)]
#[non_exhaustive]
pub enum ReadError {
    /// Syntax or document schema error.
    #[error(transparent)]
    Json(#[from] serde_json::Error),
    /// Invalid signature, revision or asset budget.
    #[error(transparent)]
    Envelope(#[from] Error),
}

/// Validate the internal signature and version independently of the payload.
pub fn check(format: &str, version: u32) -> Result<(), Error> {
    match (format, version) {
        (EXTENSION | LEGACY_EXTENSION, 0..=VERSION) => Ok(()),
        (EXTENSION | LEGACY_EXTENSION, future) => Err(Error::TooNew(future)),
        _ => Err(Error::Format(format.to_owned())),
    }
}

/// True when the first two bytes indicate gzip.
pub fn is_compressed(bytes: &[u8]) -> bool {
    matches!(bytes, [31, 139, ..])
}

/// Inspect only the first 256 uncompressed bytes. Prefixes need not contain
/// a complete JSON text or a gzip trailer. Only a root member can identify it.
pub fn sniff(input: &[u8]) -> bool {
    let mut buffer = [0; 256];
    let bytes = if is_compressed(input) {
        let mut reader = GzDecoder::new(input);
        let mut n = 0;
        while n < buffer.len() {
            match reader.read(&mut buffer[n..]) {
                Err(_) | Ok(0) => break,
                Ok(m) => n += m,
            }
        }
        &buffer[..n]
    } else {
        &input[..input.len().min(buffer.len())]
    };
    struct Probe<'a>(&'a mut bool);
    impl<'de> Visitor<'de> for Probe<'_> {
        type Value = ();
        fn expecting(&self, out: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
            out.write_str("a document object")
        }
        fn visit_map<A: MapAccess<'de>>(self, mut fields: A) -> Result<(), A::Error> {
            while let Some(name) = fields.next_key::<String>()? {
                if name == "format" {
                    *self.0 = matches!(fields.next_value::<String>()?.as_str(), EXTENSION | LEGACY_EXTENSION);
                    break;
                }
                fields.next_value::<IgnoredAny>()?;
            }
            Ok(())
        }
    }
    // serde_json can report a missing closing brace after the visitor stops.
    // The complete first signature has already been checked at that point.
    let mut identified = false;
    let _ = serde_json::Deserializer::from_slice(bytes).deserialize_map(Probe(&mut identified));
    identified
}

/// Locate the first binary marker immediately following an object, string or array.
pub fn marker_at(bytes: &[u8]) -> Option<usize> {
    let zero = bytes.iter().position(|&b| b == 0)?;
    let prefix = bytes.get(..zero)?;
    match prefix {
        [.., b'}' | b']' | b'"', b'\n'] if bytes[zero..].starts_with(&BLOB_MAGIC[1..]) => Some(zero - 1),
        _ => None,
    }
}

/// Return borrowed JSON and attachment slices. Retain the original bytes if
/// there is no delimiter adjacent to a complete top-level value.
pub fn split_tail(bytes: &[u8]) -> (&[u8], &[u8]) {
    if let Some(at) = marker_at(bytes) {
        return (&bytes[..at], &bytes[at + BLOB_MAGIC.len()..]);
    }
    // Scalars are not emitted by Pluma but can be supplied by an importer.
    if bytes.contains(&0) {
        let mut stream = serde_json::Deserializer::from_slice(bytes).into_iter::<IgnoredAny>();
        if let Some(Ok(_)) = stream.next() {
            let (json, rest) = bytes.split_at(stream.byte_offset());
            if let Some(tail) = rest.strip_prefix(BLOB_MAGIC) {
                return (json, tail);
            }
        }
    }
    (bytes, &[])
}

/// Strip the attachment section without allocating.
pub fn json_part(bytes: &[u8]) -> &[u8] {
    split_tail(bytes).0
}
