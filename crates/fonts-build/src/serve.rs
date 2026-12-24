// SPDX-License-Identifier: MIT OR Apache-2.0
//! Copies of fonts and licences under the directory a web build serves.

use std::fs::{self, Metadata};
use std::io;
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime};

use crate::Error;
use crate::files::{self, MAX_FILE};

/// Where a manifest path goes under the served directory: without its leading `fonts/`.
pub(crate) fn served_path(file: &str) -> PathBuf {
    let path: PathBuf = Path::new(file).components().filter(|part| matches!(part, std::path::Component::Normal(_))).collect();
    path.strip_prefix("fonts").map_or_else(|_| path.clone(), Path::to_path_buf)
}

/// The path as the end of a URL.
pub(crate) fn url_path(path: &Path) -> String {
    path.components().map(|part| part.as_os_str().to_string_lossy()).collect::<Vec<_>>().join("/")
}

/// `web/relative`, refusing to go through or onto a symlink below `web`.
fn destination(web: &Path, relative: &Path) -> Result<PathBuf, Error> {
    let mut path = web.to_path_buf();
    for part in relative.components() {
        path.push(part);
        if fs::symlink_metadata(&path).is_ok_and(|found| found.is_symlink()) {
            let source = io::Error::new(io::ErrorKind::AlreadyExists, "a symlink is in the way");
            return Err(Error::Write { path, source });
        }
    }
    let write = |source| Error::Write { path: path.clone(), source };
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(write)?;
    }
    Ok(path)
}

/// Whether size and times alone show that `copy` still holds what `source` holds: a copy keeps its
/// source's modification time, and a source changed since shows it in its status time.
fn unchanged(source: &Metadata, copy: &Metadata) -> bool {
    let (Ok(source_time), Ok(copy_time)) = (source.modified(), copy.modified()) else { return false };
    // Some stores give every file the same time near 1970, which says nothing.
    let normalised = SystemTime::UNIX_EPOCH + Duration::from_secs(365 * 24 * 60 * 60);
    source_time == copy_time && source_time > normalised && not_changed_after(source, copy)
}

#[cfg(unix)]
fn not_changed_after(source: &Metadata, copy: &Metadata) -> bool {
    use std::os::unix::fs::MetadataExt;
    (source.ctime(), source.ctime_nsec()) <= (copy.ctime(), copy.ctime_nsec())
}

#[cfg(not(unix))]
fn not_changed_after(_: &Metadata, _: &Metadata) -> bool {
    true
}

/// Make `web/relative` a copy of the file at `source`, leaving a copy that is already right.
pub(crate) fn copy(web: &Path, relative: &Path, source: &Path, metadata: &Metadata) -> Result<PathBuf, Error> {
    let to = destination(web, relative)?;
    let found = fs::symlink_metadata(&to).ok().filter(|found| found.is_file() && found.len() == metadata.len());
    if found.as_ref().is_some_and(|found| unchanged(metadata, found)) {
        return Ok(to);
    }
    let bytes = files::read(source, MAX_FILE).map_err(|error| Error::Read { path: source.to_owned(), source: error })?;
    if found.is_none() || files::read(&to, MAX_FILE).map_or(true, |old| old != bytes) {
        files::replace(&to, &bytes, metadata.modified().ok()).map_err(|source| Error::Write { path: to.clone(), source })?;
    }
    Ok(to)
}

/// Make `web/relative` hold `bytes`, dated `modified`, leaving a file that is already right.
#[cfg(feature = "subset")]
pub(crate) fn put(web: &Path, relative: &Path, bytes: &[u8], modified: Option<SystemTime>) -> Result<PathBuf, Error> {
    let to = destination(web, relative)?;
    if files::read(&to, MAX_FILE).map_or(true, |old| old != bytes) {
        files::replace(&to, bytes, modified).map_err(|source| Error::Write { path: to.clone(), source })?;
    }
    Ok(to)
}

/// Standard base64 with padding (RFC 4648).
fn base64(bytes: &[u8]) -> String {
    const ALPHABET: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::with_capacity(bytes.len().div_ceil(3) * 4);
    for chunk in bytes.chunks(3) {
        let mut group = [0; 4];
        for (slot, &byte) in group.iter_mut().skip(1).zip(chunk) {
            *slot = byte;
        }
        let group = u32::from_be_bytes(group);
        for place in 0..4 {
            let sextet = (group >> (18 - 6 * place)) & 63;
            let letter = if place <= chunk.len() { ALPHABET.get(sextet as usize).copied().unwrap_or(b'A') } else { b'=' };
            out.push(char::from(letter));
        }
    }
    out
}

/// A Subresource Integrity value from a SHA-256.
pub(crate) fn integrity(hash: &[u8]) -> String {
    format!("sha256-{}", base64(hash))
}

/// The integrity value of a manifest's hexadecimal SHA-256, or nothing if it is not one.
pub(crate) fn integrity_of_hex(hex: &str) -> String {
    let digit = |b: u8| char::from(b).to_digit(16).and_then(|d| u8::try_from(d).ok());
    if hex.len() != 64 {
        return String::new();
    }
    let hash: Option<Vec<u8>> = hex.as_bytes().chunks_exact(2).map(|pair| Some(digit(*pair.first()?)? << 4 | digit(*pair.get(1)?)?)).collect();
    hash.map_or_else(String::new, |hash| integrity(&hash))
}
