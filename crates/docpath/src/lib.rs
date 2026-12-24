// SPDX-License-Identifier: MIT OR Apache-2.0
//! Turns a link stored inside a document (a linked image, a data source, a font file) into a
//! local path, and refuses links that would make the computer talk to another machine or to a
//! device. The link comes from a stranger's file.
//!
//! Everything is lexical: nothing touches the file system or the environment. The result can be
//! any local path, so this is not a sandbox, and mapped drives, symbolic links and junctions are
//! invisible to it. Hand the result to ordinary file APIs and do not decode it again.
//!
//! ```
//! use std::path::Path;
//! use nodalia_docpath::{Refused, resolve};
//!
//! let document = Some(Path::new("/home/u/book/book.odt"));
//! assert!(resolve("img/a.png", document).is_ok());
//! assert_eq!(resolve(r"\\server\share\a.png", document), Err(Refused::Network));
//! ```
//!
//! The steps are: refuse text no path may hold, decode a `file:` URL, refuse other URLs, read the
//! path form ([`form`]), check its components, join it to the document's folder and fold `.` and
//! `..` ([`join`]), and check what the folded result names.

mod file_url;
mod form;
mod join;
mod scheme;

use std::fmt;
use std::path::{Path, PathBuf};

/// What a stored link names.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum PathKind {
    /// A file on this computer.
    Local,
    /// A file on another computer.
    Network,
    /// A device or another special namespace.
    Device,
    /// A URL that is not a file path.
    Url,
    /// Nothing that can be a path.
    Invalid,
}

/// Why a link was refused.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Refused {
    /// It names another computer.
    Network,
    /// It names a device.
    Device,
    /// It is a URL that is not a file path.
    Url,
    /// It is not a usable path.
    Invalid,
}

impl fmt::Display for Refused {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Refused::Network => "the path is on another computer",
            Refused::Device => "the path names a device, not a file",
            Refused::Url => "the link is not a file path",
            Refused::Invalid => "the path is not valid",
        })
    }
}

impl std::error::Error for Refused {}

impl From<Refused> for PathKind {
    fn from(refused: Refused) -> Self {
        match refused {
            Refused::Network => PathKind::Network,
            Refused::Device => PathKind::Device,
            Refused::Url => PathKind::Url,
            Refused::Invalid => PathKind::Invalid,
        }
    }
}

/// The local path that `raw`, a link stored in the document at `document`, names.
///
/// A relative link starts at the document's folder. Without a document it is only checked and
/// folded, and stays relative.
pub fn resolve(raw: &str, document: Option<&Path>) -> Result<PathBuf, Refused> {
    if raw.is_empty() || has_forbidden_character(raw) {
        return Err(Refused::Invalid);
    }
    let path = file_url::decode(raw)?;
    scheme::check(&path)?;
    let link = form::parse_link(&path)?;
    join::join(&link, document)
}

/// [`resolve`], refusing a result that is not absolute on the running system.
pub fn resolve_absolute(raw: &str, document: Option<&Path>) -> Result<PathBuf, Refused> {
    let path = resolve(raw, document)?;
    if path.is_absolute() { Ok(path) } else { Err(Refused::Invalid) }
}

/// What `raw` names, as [`resolve`] without a document would answer.
pub fn classify(raw: &str) -> PathKind {
    match resolve(raw, None) {
        Ok(_) => PathKind::Local,
        Err(refused) => refused.into(),
    }
}

/// Whether [`classify`] says [`PathKind::Local`].
pub fn is_local(raw: &str) -> bool {
    classify(raw) == PathKind::Local
}

/// Control characters, and the characters that look like a path separator.
pub(crate) fn has_forbidden_character(text: &str) -> bool {
    // Almost every link is printable ASCII, which this checks without decoding characters.
    let needs_a_look = text.bytes().fold(false, |found, b| found | !(0x20..0x7f).contains(&b));
    needs_a_look && text.chars().any(|c| c.is_control() || matches!(c, '\u{ff3c}' | '\u{ff0f}' | '\u{2215}' | '\u{29f5}'))
}
