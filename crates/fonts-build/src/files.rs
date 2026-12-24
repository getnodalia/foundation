// SPDX-License-Identifier: MIT OR Apache-2.0
//! Bounded file reading and writing, and the lines a build script tells Cargo.

use std::borrow::Cow;
use std::fs::{self, File, Metadata};
use std::io::{self, Read, Seek, SeekFrom, Write};
use std::path::{Component, Path, PathBuf};
use std::time::SystemTime;

use crate::{Error, coverage};

pub(crate) const MAX_MANIFEST: u64 = 1 << 20;
pub(crate) const MAX_FILE: u64 = 64 << 20;

fn invalid(reason: &str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, reason)
}

/// Open a regular file of at most `limit` bytes.
pub(crate) fn open(path: &Path, limit: u64) -> io::Result<(File, Metadata)> {
    // Checked before opening: opening a pipe would wait for a writer.
    if !fs::metadata(path)?.is_file() {
        return Err(invalid("not a regular file"));
    }
    let file = File::open(path)?;
    let metadata = file.metadata()?;
    if metadata.len() > limit {
        return Err(invalid("the file is too large"));
    }
    Ok((file, metadata))
}

pub(crate) fn read(path: &Path, limit: u64) -> io::Result<Vec<u8>> {
    let (file, metadata) = open(path, limit)?;
    let mut bytes = Vec::with_capacity(usize::try_from(metadata.len()).unwrap_or(0));
    file.take(limit + 1).read_to_end(&mut bytes)?;
    if bytes.len() as u64 > limit {
        return Err(invalid("the file is too large"));
    }
    Ok(bytes)
}

/// The coverage of a face of the font at `path`, reading only its directory and `cmap`.
pub(crate) fn coverage_of(path: &Path, index: u32) -> io::Result<Option<Vec<u8>>> {
    let (mut file, _) = open(path, MAX_FILE)?;
    let mut failed = None;
    let coverage = coverage::read_face(
        &mut |offset, len| {
            let mut bytes = Vec::new();
            let read = file.seek(SeekFrom::Start(offset)).and_then(|_| (&mut file).take(len as u64).read_to_end(&mut bytes));
            match read {
                Ok(_) => Some(Cow::Owned(bytes)),
                Err(error) => {
                    failed = Some(error);
                    None
                }
            }
        },
        index,
    );
    failed.map_or(Ok(coverage), Err)
}

/// `relative` as a file inside `root`, which must be a path as the manifest may name one.
pub(crate) struct Checkout {
    /// The checkout as named, made absolute.
    pub(crate) dir: PathBuf,
    /// The checkout with symlinks resolved.
    pub(crate) root: PathBuf,
    pub(crate) manifest: PathBuf,
}

/// A file of the checkout.
pub(crate) struct Found {
    /// The path through the checkout as named.
    pub(crate) path: PathBuf,
    pub(crate) metadata: Metadata,
}

impl Checkout {
    pub(crate) fn find(&self, relative: &str) -> Result<Found, Error> {
        let path = self.dir.join(relative);
        if path.as_os_str().as_encoded_bytes().iter().any(|&b| matches!(b, b'\n' | b'\r')) {
            return Err(Error::LineBreakInPath { path });
        }
        let outside = || Error::OutsideCheckout { manifest: self.manifest.clone(), file: relative.to_owned() };
        if !Path::new(relative).components().all(|part| matches!(part, Component::Normal(_) | Component::CurDir)) {
            return Err(outside());
        }
        let read = |source| Error::Read { path: path.clone(), source };
        let real = fs::canonicalize(&path).map_err(read)?;
        if !real.starts_with(&self.root) {
            return Err(outside());
        }
        let (_, metadata) = open(&real, MAX_FILE).map_err(read)?;
        Ok(Found { path, metadata })
    }
}

fn has_line_break(path: &Path) -> bool {
    path.as_os_str().as_encoded_bytes().iter().any(|&b| matches!(b, b'\n' | b'\r'))
}

/// Ask Cargo to run the build script again when `path` changes.
pub(crate) fn watch(path: &Path) -> Result<(), Error> {
    if has_line_break(path) {
        return Err(Error::LineBreakInPath { path: path.to_owned() });
    }
    line(&format!("cargo::rerun-if-changed={}", path.display()));
    Ok(())
}

pub(crate) fn warn(message: &str) {
    line(&format!("cargo::warning={}", message.replace(['\n', '\r'], " ")));
}

/// Print a line for Cargo. A closed pipe is not a reason to fail a build, let alone to panic.
pub(crate) fn line(text: &str) {
    let _ = writeln!(io::stdout(), "{text}");
}

/// Write `bytes` to `path` through a new file beside it, so nothing is followed or left half made.
pub(crate) fn replace(path: &Path, bytes: &[u8], modified: Option<SystemTime>) -> io::Result<()> {
    let name = path.file_name().ok_or_else(|| invalid("the path names no file"))?;
    let mut temporary = std::ffi::OsString::from(".");
    temporary.push(name);
    temporary.push(format!(".{}.tmp", std::process::id()));
    let temporary = path.with_file_name(temporary);
    // Left by an interrupted build with the same process id.
    let _ = fs::remove_file(&temporary);
    let written = File::options().write(true).create_new(true).open(&temporary).and_then(|mut file| {
        file.write_all(bytes)?;
        if let Some(time) = modified {
            // Not every platform can set a time; the copy is then simply newer.
            let _ = file.set_times(fs::FileTimes::new().set_modified(time));
        }
        Ok(())
    });
    let done = written.and_then(|()| fs::rename(&temporary, path));
    if done.is_err() {
        let _ = fs::remove_file(&temporary);
    }
    done
}

/// Write `bytes` unless `path` already holds them.
pub(crate) fn update(path: &Path, bytes: &[u8]) -> Result<(), Error> {
    if fs::symlink_metadata(path).is_ok_and(|found| found.is_file() && found.len() == bytes.len() as u64)
        && read(path, MAX_FILE).is_ok_and(|found| found == bytes)
    {
        return Ok(());
    }
    let write = |source| Error::Write { path: path.to_owned(), source };
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(write)?;
    }
    replace(path, bytes, None).map_err(write)
}
