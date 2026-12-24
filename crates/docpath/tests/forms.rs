// SPDX-License-Identifier: MIT OR Apache-2.0
//! Rules of the specification that the black-box tests do not reach.

use std::path::{Path, PathBuf};

use nodalia_docpath::{PathKind, Refused, classify, is_local, resolve, resolve_absolute};

fn written(raw: &str, document: Option<&str>) -> Result<String, Refused> {
    resolve(raw, document.map(Path::new)).map(|p| p.to_string_lossy().replace('\\', "/"))
}

#[test]
fn unc_forms_of_special_namespaces() {
    assert_eq!(written(r"\\?\UNC\host", None), Err(Refused::Network));
    assert_eq!(written(r"\\?\UNC", None), Err(Refused::Device));
    assert_eq!(written(r"\\.\UNC\.\pipe\x", Some(r"\\?\UNC\.\pipe\doc")), Err(Refused::Device));
    assert_eq!(written(r"\\?\UNC\ho/st\share\x", None), Err(Refused::Invalid));
    assert_eq!(written(r"\\.\UNC\host\share\a", Some(r"\\host\share\doc")), Ok("//host/share/a".into()));
}

#[test]
fn drive_relative_links() {
    assert_eq!(written("C:a", Some(r"\\?\c:\d\doc")), Ok("//?/c:/d/a".into()));
    assert_eq!(written("C:a", Some("C:d/doc")), Ok("C:d/a".into()));
    assert_eq!(written("C:../../a", Some("C:doc")), Ok("C:../../a".into()));
    assert_eq!(written("C:a", Some("/home/u/doc")), Ok("C:a".into()));
    assert_eq!(written("x", Some(r"C:\")), Ok("C:/x".into()));
    assert_eq!(written("x", Some("")), Ok("x".into()));
}

#[test]
fn other_links_ignore_a_document_that_names_a_device() {
    for raw in ["C:a", r"C:\a", "/a"] {
        assert_eq!(written(raw, Some(r"\\.\pipe\doc")), written(raw, None), "{raw:?}");
    }
    assert_eq!(written("a", Some(r"\\host")), Err(Refused::Network));
}

#[cfg(unix)]
#[test]
fn a_relative_document_that_is_not_utf_8() {
    use std::ffi::OsStr;
    use std::os::unix::ffi::OsStrExt;

    let path = |bytes: &'static [u8]| Path::new(OsStr::from_bytes(bytes));
    assert_eq!(resolve("..", Some(path(b"\xff/doc"))), Ok(PathBuf::from(".")));
    assert_eq!(resolve("a", Some(path(b"./\xff/doc"))), Ok(path(b"\xff/a").to_path_buf()));
    assert_eq!(resolve("nul", Some(path(b"/\xff/doc"))), Err(Refused::Device));
    assert_eq!(resolve("x", Some(path(b"/??/\xff/doc"))), Err(Refused::Device));
}

#[test]
fn a_refused_component_outranks_what_joining_finds() {
    assert_eq!(written("../../nul", Some("/d/doc")), Err(Refused::Device));
    assert_eq!(written(r"\\host\share\nul", None), Err(Refused::Device));
    assert_eq!(written("a/...", Some(r"\\.\pipe\doc")), Err(Refused::Invalid));
    assert_eq!(written(r"\.\??\con", None), Err(Refused::Device));
}

#[test]
fn rooted_results_after_folding() {
    let links = [
        r"\a\..\??\UNC\host\share\x",
        r"\.\??\UNC\host\share\x",
        "/./??/UNC/host/share/x",
        "/a/b/../../??/C:/x",
        r"\.\??",
        "file:///a/../%3F%3F/UNC/host/share/x",
        "file:///%2E/%3F%3F/UNC/host/share/x",
        "file://localhost/./%3F%3F/x",
    ];
    for raw in links {
        for document in [None, Some("/home/u/doc"), Some("/doc"), Some(r"\docs\doc"), Some("docs/doc")] {
            let path = document.map(Path::new);
            assert_eq!(resolve(raw, path), Err(Refused::Device), "{raw:?} in {document:?}");
            assert_eq!(resolve_absolute(raw, path), Err(Refused::Device), "{raw:?} in {document:?}");
        }
        assert_eq!(classify(raw), PathKind::Device, "{raw:?}");
        assert!(!is_local(raw), "{raw:?}");
        // A drive or a share in front of the result makes these ordinary names.
        for (document, start) in [(r"C:\docs\doc", "C:/"), (r"\\host\share\doc", "//host/share/")] {
            let result = written(raw, Some(document)).expect("a prefixed result");
            assert!(result.starts_with(start), "{raw:?} -> {result:?}");
        }
    }
}

#[test]
fn rooted_results_from_a_relative_link() {
    for document in ["/doc", r"\doc"] {
        for raw in [r"??\UNC\host\share\x", r"a\..\??\x", "./??/x"] {
            assert_eq!(written(raw, Some(document)), Err(Refused::Device), "{raw:?} in {document:?}");
        }
    }
    assert_eq!(written(r"..\??\UNC\host\share\x", Some("/d/doc")), Err(Refused::Device));
    // Only the first component of a rooted result is special.
    for raw in ["??/x", "a/??/x", "/a/??/x", r"C:\??\x", "??a", "/??a"] {
        assert!(written(raw, None).is_ok(), "{raw:?}");
    }
    assert!(written("??/x", Some("/d/doc")).is_ok());
}
