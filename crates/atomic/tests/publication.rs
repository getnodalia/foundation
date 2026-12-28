//! Publication tests against real directory entries, with faults at commit boundaries.

use std::cell::{Cell, RefCell};
use std::fs::{self, File};
use std::io::{self, ErrorKind, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};

use nodalia_atomic::{AtomicFs, NewFilePermissions, RenameRetry, WriteOptions, atomic_write, atomic_write_with, write_new, write_new_with};

struct Folder(PathBuf);

impl Folder {
    fn new() -> io::Result<Self> {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let id = NEXT.fetch_add(1, Ordering::Relaxed);
        let path = std::env::temp_dir().join(format!("publication-{}-{id}", std::process::id()));
        fs::create_dir(&path)?;
        Ok(Self(path))
    }

    fn count(&self) -> io::Result<usize> {
        Ok(fs::read_dir(&self.0)?.collect::<io::Result<Vec<_>>>()?.len())
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn kind(result: io::Result<()>) -> Result<(), ErrorKind> {
    result.map_err(|error| error.kind())
}

#[test]
fn old_bytes_visible_until_publication() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("a".repeat(240));
    atomic_write(&path, b"prior")?;
    atomic_write_with(&path, |stage| {
        stage.write_all(b"first")?;
        assert_eq!(fs::read(&path)?, b"prior");
        stage.write_all(b"second")
    })?;
    assert_eq!(fs::read(&path)?, b"firstsecond");
    assert_eq!(dir.count()?, 1);
    Ok(())
}

#[test]
fn interrupted_writers_do_not_publish() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("document");
    fs::write(&path, b"good")?;
    let failed = atomic_write_with(&path, |stage| {
        stage.write_all(b"partial")?;
        Err(ErrorKind::StorageFull.into())
    });
    assert_eq!(kind(failed), Err(ErrorKind::StorageFull));
    let unwind = std::panic::catch_unwind(|| atomic_write_with(&path, |_| std::panic::resume_unwind(Box::new("cancelled"))));
    assert!(unwind.is_err());
    assert_eq!(fs::read(&path)?, b"good");
    assert_eq!(dir.count()?, 1);
    Ok(())
}

#[test]
fn intervening_saves_survive() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("document");
    for _ in 0..2 {
        let result = atomic_write_with(&path, |stage| {
            atomic_write(&path, b"other editor")?;
            stage.write_all(b"stale")
        });
        assert_eq!(kind(result), Err(ErrorKind::WouldBlock));
        assert_eq!(fs::read(&path)?, b"other editor");
        assert_eq!(dir.count()?, 1);
    }
    Ok(())
}

#[test]
fn exclusive_creation_handles_a_late_writer() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("document");
    let result = write_new_with(&path, |stage| {
        stage.write_all(b"late")?;
        write_new(&path, b"first")
    });
    assert_eq!(kind(result), Err(ErrorKind::AlreadyExists));
    assert_eq!(kind(write_new(&path, b"again")), Err(ErrorKind::AlreadyExists));
    assert_eq!(fs::read(&path)?, b"first");
    assert_eq!(dir.count()?, 1);
    Ok(())
}

#[derive(Default)]
struct Trace {
    events: RefCell<Vec<&'static str>>,
    fail: Option<&'static str>,
}

impl AtomicFs for Trace {
    fn sync_file(&self, file: &File) -> io::Result<()> {
        self.events.borrow_mut().push("file");
        if self.fail == Some("file") {
            return Err(ErrorKind::StorageFull.into());
        }
        file.sync_all()
    }

    fn rename(&self, from: &Path, to: &Path) -> io::Result<()> {
        self.events.borrow_mut().push("rename");
        if self.fail == Some("rename") {
            return Err(ErrorKind::PermissionDenied.into());
        }
        fs::rename(from, to)
    }

    fn sync_dir(&self, _: &Path) -> io::Result<()> {
        self.events.borrow_mut().push("directory");
        Err(ErrorKind::Unsupported.into())
    }
}

#[test]
fn publication_order_and_bounded_retries() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("file");
    let retry = RenameRetry { attempts: 2, first_delay_ms: 0 };
    let options = WriteOptions::default();
    for fail in [Some("file"), Some("rename"), None] {
        let trace = Trace { fail, ..Trace::default() };
        fs::write(&path, b"old")?;
        let result = options.atomic_write_custom(&trace, retry, &path, b"new");
        let events = trace.events.into_inner();
        match fail {
            Some("file") => assert_eq!(events, ["file"]),
            Some(_) => assert_eq!(events, ["file", "rename", "rename", "rename"]),
            None => assert_eq!(events, ["file", "rename", "directory"]),
        }
        assert_eq!(result.is_err(), fail.is_some());
        assert_eq!(fs::read(&path)?, if fail.is_some() { b"old" } else { b"new" });
        assert_eq!(dir.count()?, 1);
    }
    Ok(())
}

#[derive(Default)]
struct CopyOnly {
    syncs: Cell<u32>,
    fail_copy: bool,
}

impl AtomicFs for CopyOnly {
    fn hard_link(&self, _: &Path, _: &Path) -> io::Result<()> {
        Err(ErrorKind::Unsupported.into())
    }

    fn sync_file(&self, file: &File) -> io::Result<()> {
        self.syncs.set(self.syncs.get() + 1);
        if self.fail_copy && self.syncs.get() == 2 {
            return Err(ErrorKind::StorageFull.into());
        }
        file.sync_all()
    }
}

#[test]
fn exclusive_copy_rolls_back_a_failed_flush_and_never_clobbers() -> io::Result<()> {
    let dir = Folder::new()?;
    let path = dir.0.join("new");
    let options = WriteOptions::default().with_new_file_permissions(NewFilePermissions::Private);
    let broken = CopyOnly { fail_copy: true, ..CopyOnly::default() };
    assert_eq!(kind(options.write_new_custom(&broken, &path, b"partial")), Err(ErrorKind::StorageFull));
    assert_eq!(dir.count()?, 0);
    let copy = CopyOnly::default();
    let race = options.write_new_with_custom(&copy, &path, |_| fs::write(&path, b"winner"));
    assert_eq!(kind(race), Err(ErrorKind::AlreadyExists));
    assert_eq!(fs::read(&path)?, b"winner");
    fs::remove_file(&path)?;
    options.write_new_custom(&copy, &path, b"copied")?;
    assert_eq!(fs::read(&path)?, b"copied");
    assert_eq!(dir.count()?, 1);
    Ok(())
}

#[cfg(unix)]
#[test]
fn modes_are_selected_before_writing_and_restored_afterward() -> io::Result<()> {
    use std::os::unix::fs::PermissionsExt;
    let dir = Folder::new()?;
    let path = dir.0.join("private");
    let options = WriteOptions::default().with_new_file_permissions(NewFilePermissions::Private);
    options.write_new_with_custom(&CopyOnly::default(), &path, |stage| {
        assert_eq!(stage.metadata()?.permissions().mode() & 0o077, 0);
        stage.write_all(b"preferences")?;
        stage.set_permissions(fs::Permissions::from_mode(0o640))
    })?;
    assert_eq!(fs::metadata(&path)?.permissions().mode() & 0o777, 0o640);
    atomic_write_with(&path, |stage| {
        assert_eq!(stage.metadata()?.permissions().mode() & 0o077, 0);
        stage.set_permissions(fs::Permissions::from_mode(0o666))
    })?;
    assert_eq!(fs::metadata(&path)?.permissions().mode() & 0o777, 0o640);
    Ok(())
}

#[cfg(unix)]
#[test]
fn dangling_links_cycles_and_retargeting() -> io::Result<()> {
    use std::os::unix::fs::symlink;
    let dir = Folder::new()?;
    let a = dir.0.join("a");
    let b = dir.0.join("b");
    let real = dir.0.join("real");
    symlink("b", &a)?;
    symlink(&real, &b)?;
    assert_eq!(kind(write_new(&a, b"exclusive")), Err(ErrorKind::AlreadyExists));
    atomic_write(&a, b"document")?;
    assert_eq!(fs::read(&real)?, b"document");
    let changed = atomic_write_with(&a, |_| {
        fs::remove_file(&b)?;
        symlink("somewhere", &b)
    });
    assert_eq!(kind(changed), Err(ErrorKind::WouldBlock));
    assert_eq!(fs::read(&real)?, b"document");
    fs::remove_file(&b)?;
    symlink("a", &b)?;
    assert!(atomic_write(&a, b"cycle").is_err());
    assert_eq!(dir.count()?, 3);
    Ok(())
}

#[cfg(unix)]
#[test]
fn private_entries_never_redirect_to_a_document() -> io::Result<()> {
    use std::os::unix::fs::{PermissionsExt, symlink};
    let dir = Folder::new()?;
    let path = dir.0.join("settings");
    let doc = dir.0.join("document");
    fs::write(&doc, b"preserve")?;
    symlink(&doc, &path)?;
    let private = WriteOptions::private();
    assert!(private.atomic_write(&path, b"config").is_err());
    assert_eq!(fs::read(&doc)?, b"preserve");
    fs::remove_file(&path)?;
    fs::write(&path, b"old")?;
    fs::set_permissions(&path, fs::Permissions::from_mode(0o644))?;
    private.atomic_write(&path, b"private")?;
    assert_eq!(fs::metadata(&path)?.permissions().mode() & 0o777, 0o600);
    assert_eq!(dir.count()?, 2);
    Ok(())
}

#[test]
fn retry_preserves_an_edit_made_after_the_first_rename_attempt() -> io::Result<()> {
    struct Busy(Cell<u32>);
    impl AtomicFs for Busy {
        fn rename(&self, _: &Path, to: &Path) -> io::Result<()> {
            self.0.set(self.0.get() + 1);
            fs::write(to, b"saved by another editor")?;
            Err(ErrorKind::PermissionDenied.into())
        }
    }

    let dir = Folder::new()?;
    let path = dir.0.join("file");
    fs::write(&path, b"old")?;
    let busy = Busy(Cell::new(0));
    let retry = RenameRetry { attempts: 2, first_delay_ms: 0 };
    let result = WriteOptions::default().atomic_write_custom(&busy, retry, &path, b"stale");
    assert_eq!(kind(result), Err(ErrorKind::WouldBlock));
    assert_eq!(busy.0.get(), 1);
    assert_eq!(fs::read(&path)?, b"saved by another editor");
    assert_eq!(dir.count()?, 1);
    Ok(())
}

#[test]
fn exclusive_stage_is_gone_before_directory_sync() -> io::Result<()> {
    struct Observe(Cell<bool>);
    impl AtomicFs for Observe {
        fn sync_dir(&self, dir: &Path) -> io::Result<()> {
            let entries = fs::read_dir(dir)?.collect::<io::Result<Vec<_>>>()?;
            assert_eq!(entries.len(), 1);
            assert_eq!(entries[0].file_name(), "published");
            self.0.set(true);
            Ok(())
        }
    }

    let dir = Folder::new()?;
    let observe = Observe(Cell::new(false));
    WriteOptions::default().write_new_custom(&observe, &dir.0.join("published"), b"complete")?;
    assert!(observe.0.get());
    Ok(())
}
