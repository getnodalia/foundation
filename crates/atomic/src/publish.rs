use std::fs::{self, File, Metadata, OpenOptions};
use std::io::{self, ErrorKind, Seek, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};

use super::{AtomicFs, NewFilePermissions, RenameRetry, WriteOptions, retry_rename};

fn parent(path: &Path) -> &Path {
    path.parent().filter(|p| !p.as_os_str().is_empty()).unwrap_or(Path::new("."))
}

fn entry(path: &Path) -> io::Result<Option<Metadata>> {
    match fs::symlink_metadata(path) {
        Ok(meta) => Ok(Some(meta)),
        Err(error) if error.kind() == ErrorKind::NotFound => Ok(None),
        Err(error) => Err(error),
    }
}

// Resolve the parent separately so a dangling final link can still be saved through.
fn resolve(path: &Path, replace: bool, private_entry: bool) -> io::Result<(PathBuf, Option<Metadata>)> {
    let mut current = path.to_owned();
    for _ in 0..32 {
        let name = current.file_name().ok_or_else(|| io::Error::from(ErrorKind::InvalidInput))?;
        if !current.as_os_str().as_encoded_bytes().ends_with(name.as_encoded_bytes()) {
            return Err(ErrorKind::InvalidInput.into());
        }
        let dir = parent(&current).canonicalize()?;
        let target = dir.join(name);
        let Some(info) = entry(&target)? else {
            return Ok((target, None));
        };
        if !replace {
            return Err(ErrorKind::AlreadyExists.into());
        }
        if info.is_symlink() && !private_entry {
            current = dir.join(fs::read_link(target)?);
        } else if info.is_file() {
            return Ok((target, Some(info)));
        } else {
            return Err(io::Error::new(ErrorKind::InvalidInput, "expected a regular file"));
        }
    }
    Err(io::Error::new(ErrorKind::InvalidInput, "too many symbolic links"))
}

#[cfg(unix)]
fn same_file(left: &Metadata, right: &Metadata) -> bool {
    use std::os::unix::fs::MetadataExt;
    left.dev() == right.dev() && left.ino() == right.ino()
}

#[cfg(not(unix))]
fn same_file(left: &Metadata, right: &Metadata) -> bool {
    left.created().ok() == right.created().ok() && right.is_file()
}

fn unchanged(before: &Metadata, now: &Metadata) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        if (before.ctime(), before.ctime_nsec()) != (now.ctime(), now.ctime_nsec()) {
            return false;
        }
    }
    same_file(before, now) && before.len() == now.len() && before.modified().ok() == now.modified().ok() && before.permissions() == now.permissions()
}

fn verify(path: &Path, target: &Path, before: Option<&Metadata>, private_entry: bool) -> io::Result<()> {
    let (resolved, now) = resolve(path, true, private_entry)?;
    let matches = match (before, now) {
        (None, None) => true,
        (Some(old), Some(new)) => unchanged(old, &new),
        _ => false,
    };
    if target != resolved || !matches {
        return Err(io::Error::new(ErrorKind::WouldBlock, "destination changed while saving"));
    }
    Ok(())
}

#[cfg(unix)]
fn restore_mode(file: &File, original: &Metadata, mask: u32) -> io::Result<()> {
    use std::os::unix::fs::PermissionsExt;
    let mode = original.permissions().mode() & mask;
    if file.metadata()?.permissions().mode() & 0o777 != mode {
        file.set_permissions(fs::Permissions::from_mode(mode))?;
    }
    Ok(())
}

// The guard owns only a name we created exclusively. On unwind, leave unrelated
// entries alone if another writer has since replaced the file.
struct Pending {
    name: PathBuf,
    identity: Option<Metadata>,
}

impl Pending {
    fn create(fs: &dyn AtomicFs, name: PathBuf, mode: NewFilePermissions) -> io::Result<(Self, File)> {
        let file = fs.create_new(&name, mode)?;
        let identity = file.metadata().ok();
        Ok((Self { name, identity }, file))
    }

    fn check(&self) -> io::Result<()> {
        let actual = fs::symlink_metadata(&self.name)?;
        if !actual.is_file() || self.identity.as_ref().is_some_and(|id| !same_file(id, &actual)) {
            return Err(io::Error::new(ErrorKind::WouldBlock, "staging file changed"));
        }
        Ok(())
    }

    fn published(mut self) {
        self.name.clear();
    }
}

impl Drop for Pending {
    fn drop(&mut self) {
        if !self.name.as_os_str().is_empty() && self.check().is_ok() {
            let _ = fs::remove_file(&self.name);
        }
    }
}

fn stage(fs: &dyn AtomicFs, target: &Path, mode: NewFilePermissions) -> io::Result<(Pending, File)> {
    static NEXT: AtomicUsize = AtomicUsize::new(0);
    let pid = std::process::id();
    for _ in 0..128 {
        let number = NEXT.fetch_add(1, Ordering::Relaxed);
        let name = target.with_file_name(format!(".nodalia.{pid}-{number}.craft_tmp"));
        if name != target {
            match Pending::create(fs, name, mode) {
                Err(error) if error.kind() == ErrorKind::AlreadyExists => continue,
                result => return result,
            }
        }
    }
    Err(io::Error::new(ErrorKind::AlreadyExists, "no unused staging name"))
}

fn exclusive_copy(fs: &dyn AtomicFs, source: &mut File, target: &Path, mode: NewFilePermissions) -> io::Result<()> {
    source.rewind()?;
    let (guard, mut output) = Pending::create(fs, target.to_owned(), mode)?;
    #[cfg(unix)]
    let info = source.metadata()?;
    #[cfg(unix)]
    if mode == NewFilePermissions::PlatformDefault {
        restore_mode(&output, &info, 0o777)?;
    }
    io::copy(source, &mut output)?;
    output.flush()?;
    #[cfg(unix)]
    if mode == NewFilePermissions::Private {
        restore_mode(&output, &info, 0o777)?;
    }
    fs.sync_file(&output)?;
    guard.check()?;
    guard.published();
    Ok(())
}

fn exclusive(fs: &dyn AtomicFs, pending: &Pending, file: &mut File, target: &Path, mode: NewFilePermissions) -> io::Result<()> {
    pending.check()?;
    match fs.hard_link(&pending.name, target) {
        Err(error) if matches!(error.kind(), ErrorKind::Unsupported | ErrorKind::PermissionDenied | ErrorKind::CrossesDevices) => {
            exclusive_copy(fs, file, target, mode)
        }
        result => result,
    }
}

pub(super) fn save(
    fs: &dyn AtomicFs,
    options: &WriteOptions,
    path: &Path,
    retry: Option<RenameRetry>,
    fill: impl FnOnce(&mut File) -> io::Result<()>,
) -> io::Result<()> {
    let mode = options.permissions;
    let (target, before) = resolve(path, retry.is_some(), options.private_entry)?;
    if let Some(info) = &before {
        if info.permissions().readonly() {
            return Err(ErrorKind::PermissionDenied.into());
        }
        // Check write access without truncation, even if the directory allows rename.
        OpenOptions::new().write(true).open(&target)?;
    }
    let creation = if before.is_some() { NewFilePermissions::Private } else { mode };
    // Keep the staging name guarded, but close its handle before rename or
    // unlink. Exclusive creation may still need the handle for the copy.
    let pending = {
        let (pending, mut file) = stage(fs, &target, creation)?;
        fill(&mut file)?;
        file.flush()?;
        #[cfg(unix)]
        if let Some(info) = &before {
            restore_mode(&file, info, if options.private_entry { 0o600 } else { 0o777 })?;
        }
        fs.sync_file(&file)?;
        if retry.is_none() {
            exclusive(fs, &pending, &mut file, &target, mode)?;
        }
        pending
    };
    if let Some(policy) = retry {
        retry_rename(policy, || {
            pending.check()?;
            verify(path, &target, before.as_ref(), options.private_entry)?;
            fs.rename(&pending.name, &target)
        })?;
        pending.published();
    } else {
        drop(pending);
    }
    let _ = fs.sync_dir(parent(&target));
    Ok(())
}
