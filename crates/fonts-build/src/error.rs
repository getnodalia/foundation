// SPDX-License-Identifier: MIT OR Apache-2.0

use std::io;
use std::path::PathBuf;

use crate::ParseError;

/// Why [`Embed::write`](crate::Embed::write) failed.
#[derive(Debug)]
#[non_exhaustive]
pub enum Error {
    /// A checkout is required and none is named.
    NotSet,
    /// A file could not be read.
    Read {
        /// The file.
        path: PathBuf,
        /// Why.
        source: io::Error,
    },
    /// The manifest is malformed.
    Parse {
        /// The manifest.
        manifest: PathBuf,
        /// What is wrong.
        error: ParseError,
    },
    /// The selection holds no face.
    NoFaces {
        /// The manifest.
        manifest: PathBuf,
    },
    /// Requested scripts have no face.
    MissingScripts {
        /// The manifest.
        manifest: PathBuf,
        /// The scripts without a face.
        scripts: Vec<String>,
    },
    /// A file could not be written.
    Write {
        /// The file.
        path: PathBuf,
        /// Why.
        source: io::Error,
    },
    /// The output path is relative and `OUT_DIR` is not set.
    NoOutDir,
    /// A face to cut does not have TrueType outlines.
    NotTrueType {
        /// The font.
        path: PathBuf,
    },
    /// A face could not be cut.
    Subset {
        /// The font.
        path: PathBuf,
        /// Why.
        reason: String,
    },
    /// Requested families are not in the manifest.
    UnknownFamilies {
        /// The manifest.
        manifest: PathBuf,
        /// The families asked for and not found.
        families: Vec<String>,
        /// The families the manifest has.
        known: Vec<String>,
    },
    /// A font's path is not UTF-8, so it cannot be written into Rust source.
    NonUtf8Path {
        /// The path.
        path: PathBuf,
    },
    /// The manifest names a file outside the checkout.
    OutsideCheckout {
        /// The manifest.
        manifest: PathBuf,
        /// The file as the manifest names it.
        file: String,
    },
    /// A path holds a line break, so it cannot be passed to Cargo.
    LineBreakInPath {
        /// The path.
        path: PathBuf,
    },
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::NotSet => f.write_str(
                "no font checkout: set NODALIA_FONTS_DIR to a checkout of the nodalia/fonts branch, or unset NODALIA_FONTS_REQUIRED \
                 to build without its fonts",
            ),
            Self::Read { path, source } => write!(f, "cannot read {}: {source}; check the checkout is complete", path.display()),
            Self::Parse { manifest, error } => write!(f, "{}: {error}; fix the line or update the checkout", manifest.display()),
            Self::NoFaces { manifest } => write!(f, "{}: no face is selected; widen the families, scripts or filter", manifest.display()),
            Self::MissingScripts { manifest, scripts } => {
                write!(f, "{}: no selected face for {}; update the checkout or the selection", manifest.display(), scripts.join(", "))
            }
            Self::Write { path, source } => write!(f, "cannot write {}: {source}; check what is at that path", path.display()),
            Self::NoOutDir => f.write_str("OUT_DIR is not set: call this from a build script, or pass an absolute output path"),
            Self::NotTrueType { path } => {
                write!(f, "{} has no TrueType outlines and cannot be cut; use a TrueType interface face", path.display())
            }
            Self::Subset { path, reason } => write!(f, "cannot cut {}: {reason}; check the font file", path.display()),
            Self::UnknownFamilies { manifest, families, known } => {
                write!(f, "{}: no family named {}; the manifest has {}", manifest.display(), families.join(", "), known.join(", "))
            }
            Self::NonUtf8Path { path } => write!(f, "the path {} is not UTF-8; move the checkout", path.display()),
            Self::OutsideCheckout { manifest, file } => {
                write!(f, "{}: {file:?} is outside the checkout; font paths must stay inside it", manifest.display())
            }
            Self::LineBreakInPath { path } => write!(f, "the path {path:?} holds a line break; rename it"),
        }
    }
}

impl std::error::Error for Error {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::Read { source, .. } | Self::Write { source, .. } => Some(source),
            Self::Parse { error, .. } => Some(error),
            _ => None,
        }
    }
}
