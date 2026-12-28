//! Publish complete files from a sibling staging file.
//!
//! Use [atomic_write_with] for documents, [write_new] to reserve a new name,
//! and [NewFilePermissions::Private] for sensitive data. See the crate README
//! for filesystem limitations and the scope of change detection.

mod publish;

use std::fs::{self, File, OpenOptions};
use std::io::{self, ErrorKind, Write};
use std::path::Path;
use std::time::Duration;

/// Access requested when creating a file, subject to the OS creation mask and ACL.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
#[non_exhaustive]
pub enum NewFilePermissions {
    /// Ordinary document creation.
    #[default]
    PlatformDefault,
    /// Request owner-only access on Unix before writing the first byte.
    Private,
}

/// Additional attempts after the first rename. Delays saturate at 200 ms.
#[derive(Clone, Copy, Debug)]
pub struct RenameRetry {
    /// Number of retries for a transient lock.
    pub attempts: u32,
    /// Initial delay in milliseconds.
    pub first_delay_ms: u64,
}

impl Default for RenameRetry {
    fn default() -> Self {
        Self { attempts: if cfg!(windows) { 6 } else { 0 }, first_delay_ms: 5 }
    }
}

/// Retry access failures and Windows sharing or lock violations.
pub fn retry_rename(policy: RenameRetry, mut operation: impl FnMut() -> io::Result<()>) -> io::Result<()> {
    let mut delay = policy.first_delay_ms.min(200);
    for _ in 0..policy.attempts {
        let Err(error) = operation() else {
            return Ok(());
        };
        let locked = cfg!(windows) && matches!(error.raw_os_error(), Some(32 | 33));
        if !locked && error.kind() != ErrorKind::PermissionDenied {
            return Err(error);
        }
        if delay != 0 {
            std::thread::sleep(Duration::from_millis(delay));
        }
        delay = (delay * 2).min(200);
    }
    operation()
}

/// Filesystem operations at commit boundaries. Override individual steps in tests.
pub trait AtomicFs {
    /// Exclusively create a readable and writable file.
    fn create_new(&self, path: &Path, permissions: NewFilePermissions) -> io::Result<File> {
        let mut options = OpenOptions::new();
        #[cfg(unix)]
        if permissions == NewFilePermissions::Private {
            use std::os::unix::fs::OpenOptionsExt;
            options.mode(0o600);
        }
        #[cfg(not(unix))]
        let _ = permissions;
        options.create_new(true).read(true).write(true).open(path)
    }

    /// Request durable content and metadata before publication.
    fn sync_file(&self, file: &File) -> io::Result<()> {
        let result = file.sync_all();
        #[cfg(target_vendor = "apple")]
        if let Err(error) = &result
            && (matches!(error.kind(), ErrorKind::Unsupported | ErrorKind::InvalidInput) || error.raw_os_error() == Some(25))
        {
            // Some remote volumes reject Apple's full flush but implement fsync.
            return rustix::fs::fsync(file).map_err(Into::into);
        }
        result
    }

    /// Replace the target with a completed sibling.
    fn rename(&self, from: &Path, to: &Path) -> io::Result<()> {
        fs::rename(from, to)
    }

    /// Publish under a previously unused name.
    fn hard_link(&self, from: &Path, to: &Path) -> io::Result<()> {
        fs::hard_link(from, to)
    }

    /// Best-effort directory synchronization after a successful commit.
    fn sync_dir(&self, path: &Path) -> io::Result<()> {
        #[cfg(unix)]
        File::open(path)?.sync_all()?;
        #[cfg(not(unix))]
        let _ = path;
        Ok(())
    }
}

struct System;
impl AtomicFs for System {}

/// Options shared by byte and streaming writes.
#[derive(Clone, Copy, Debug, Default)]
#[non_exhaustive]
pub struct WriteOptions {
    permissions: NewFilePermissions,
    private_entry: bool,
}

impl WriteOptions {
    /// Settings and recovery preset. Reject a final symlink and limit replacement
    /// access to the owner's existing read/write bits on Unix.
    pub fn private() -> Self {
        Self { permissions: NewFilePermissions::Private, private_entry: true }
    }

    /// Set how newly created files and their stages are opened.
    pub fn with_new_file_permissions(mut self, permissions: NewFilePermissions) -> Self {
        self.permissions = permissions;
        self
    }

    /// Replace a file with a byte slice.
    pub fn atomic_write(&self, path: &Path, bytes: &[u8]) -> io::Result<()> {
        self.atomic_write_with(path, |file| file.write_all(bytes))
    }

    /// Stream a replacement to a sibling file. The callback runs at most once.
    pub fn atomic_write_with(&self, path: &Path, fill: impl FnOnce(&mut File) -> io::Result<()>) -> io::Result<()> {
        self.atomic_write_with_custom(&System, RenameRetry::default(), path, fill)
    }

    /// Create a file without overwriting any existing directory entry.
    pub fn write_new(&self, path: &Path, bytes: &[u8]) -> io::Result<()> {
        self.write_new_with(path, |file| file.write_all(bytes))
    }

    /// Stream a file under a new name.
    pub fn write_new_with(&self, path: &Path, fill: impl FnOnce(&mut File) -> io::Result<()>) -> io::Result<()> {
        self.write_new_with_custom(&System, path, fill)
    }

    /// Replace bytes using selected filesystem operations and retry policy.
    pub fn atomic_write_custom(&self, fs: &dyn AtomicFs, retry: RenameRetry, path: &Path, bytes: &[u8]) -> io::Result<()> {
        self.atomic_write_with_custom(fs, retry, path, |file| file.write_all(bytes))
    }

    /// Stream a replacement with injectable operations.
    pub fn atomic_write_with_custom(
        &self,
        fs: &dyn AtomicFs,
        retry: RenameRetry,
        path: &Path,
        fill: impl FnOnce(&mut File) -> io::Result<()>,
    ) -> io::Result<()> {
        publish::save(fs, self, path, Some(retry), fill)
            .map_err(|error| io::Error::new(error.kind(), format!("{} was not changed by this save: {error}", path.display())))
    }

    /// Write bytes under a new name with injectable operations.
    pub fn write_new_custom(&self, fs: &dyn AtomicFs, path: &Path, bytes: &[u8]) -> io::Result<()> {
        self.write_new_with_custom(fs, path, |file| file.write_all(bytes))
    }

    /// Stream a new file with injectable operations.
    pub fn write_new_with_custom(&self, fs: &dyn AtomicFs, path: &Path, fill: impl FnOnce(&mut File) -> io::Result<()>) -> io::Result<()> {
        publish::save(fs, self, path, None, fill)
    }
}

/// Replace the target with document bytes.
pub fn atomic_write(path: &Path, bytes: &[u8]) -> io::Result<()> {
    WriteOptions::default().atomic_write(path, bytes)
}

/// Stream a document to a sibling, then replace the target.
pub fn atomic_write_with(path: &Path, fill: impl FnOnce(&mut File) -> io::Result<()>) -> io::Result<()> {
    WriteOptions::default().atomic_write_with(path, fill)
}

/// Create a new document with no overwrite.
pub fn write_new(path: &Path, bytes: &[u8]) -> io::Result<()> {
    WriteOptions::default().write_new(path, bytes)
}

/// Stream a document to a new name with no overwrite.
pub fn write_new_with(path: &Path, fill: impl FnOnce(&mut File) -> io::Result<()>) -> io::Result<()> {
    WriteOptions::default().write_new_with(path, fill)
}

/// Publish document bytes with custom filesystem operations.
pub fn atomic_write_custom(fs: &dyn AtomicFs, retry: RenameRetry, path: &Path, bytes: &[u8]) -> io::Result<()> {
    WriteOptions::default().atomic_write_custom(fs, retry, path, bytes)
}

/// Create a new document with custom filesystem operations.
pub fn write_new_custom(fs: &dyn AtomicFs, path: &Path, bytes: &[u8]) -> io::Result<()> {
    WriteOptions::default().write_new_custom(fs, path, bytes)
}
