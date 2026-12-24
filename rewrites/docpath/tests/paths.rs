// SPDX-License-Identifier: MIT OR Apache-2.0
//! Stored paths and file URLs through the public API. Windows path forms are recognised on every
//! platform; only the colon rules depend on the platform the test runs on.

use std::path::{Path, PathBuf};

use nodalia_docpath::{PathKind, Refused, classify, is_local, resolve, resolve_absolute};

#[track_caller]
fn all(kind: PathKind, cases: &[&str]) {
    for raw in cases {
        assert_eq!(classify(raw), kind, "{raw:?}");
        assert_eq!(is_local(raw), kind == PathKind::Local, "{raw:?}");
        assert_eq!(resolve(raw, None).is_ok(), kind == PathKind::Local, "{raw:?}");
    }
}

/// The result of `resolve` with the separators written as `/`.
#[track_caller]
fn joined(raw: &str, document: Option<&str>) -> String {
    let path = resolve(raw, document.map(Path::new)).unwrap_or_else(|e| panic!("{raw:?} in {document:?}: {e:?}"));
    path.to_str().expect("UTF-8").replace('\\', "/")
}

#[track_caller]
fn refused(why: Refused, raw: &str, document: Option<&str>) {
    let document = document.map(Path::new);
    assert_eq!(resolve(raw, document), Err(why), "{raw:?}");
    assert_eq!(resolve_absolute(raw, document), Err(why), "{raw:?}");
}

#[test]
fn local_forms() {
    all(
        PathKind::Local,
        &[
            "a",
            "a/b.png",
            r"a\b.png",
            ".",
            "..",
            "../x",
            "/",
            "/x/y",
            r"\x",
            "C:",
            "C:x",
            "C:/x",
            r"z:\x\y",
            r"\\?\C:\x",
            r"\\?\c:\",
            "console",
            "nul_",
            "_nul",
            "com",
            "com10",
            "lpt99",
            "auxx/a",
            "conin",
            "x$",
            "file:x",
            "file:///x",
            "FiLe:///C:/x",
            "file://localhost/x",
            "a ",
            ".hidden",
            "..a",
            "a..",
            "a?b#c",
            "50%.png",
            "%41",
            "ü/漢字.png",
        ],
    );
}

#[test]
fn other_computers() {
    all(
        PathKind::Network,
        &[
            r"\\host\share",
            r"\\host\share\a",
            "//host/share/a",
            r"\/host\share",
            r"\\host",
            r"\\",
            "//",
            r"\\?\UNC\host\share\a",
            r"\\?\unc\host\share",
            r"\\.\UNC\host\share\a",
            "//?/UNC/host/share",
            r"\\host@SSL\DavWWWRoot\a",
            "file://host/a",
            "file://192.0.2.1/a",
            "file:////host/share/a",
            r"file:\\host\share",
            "file:%2F%2Fhost/share",
        ],
    );
}

#[test]
fn devices() {
    all(
        PathKind::Device,
        &[
            r"\\.\C:",
            r"\\.\pipe\name",
            "//./COM1",
            r"\??\C:\x",
            "/??/x",
            r"\\?\C:",
            r"\\?\GLOBALROOT\x",
            r"\\?\Volume{0}\x",
            "//?/C:/x",
            r"\\?/C:\x",
            "CON",
            "con",
            "Con.txt",
            "PRN",
            "aux",
            "NUL",
            "nul.a.b",
            "nul .txt",
            "NUL:",
            "com0",
            "COM9.log",
            "LPT1",
            "COM¹",
            "lpt²",
            "com³",
            "CONIN$",
            "CONOUT$",
            "dir/nul/file",
            r"C:\a\CON",
            r"\\?\C:\a\nul",
            "file:///C:/con",
        ],
    );
}

#[test]
fn links() {
    all(
        PathKind::Url,
        &[
            "http://h/a",
            "https://h",
            "HTTP://h",
            "ftp://h/a",
            "smb://h/s",
            "ws://h",
            "wss://h",
            "ssh://h",
            "sftp://h",
            "webdav://h",
            "mailto:a@example.test",
            "tel:1",
            "sms:1",
            "data:,x",
            "javascript:x",
            "vbscript:x",
            "about:blank",
            "blob:x",
            "jar:x!/y",
            "view-source:x",
            "shell:x",
            "news:x",
            "nntp:x",
            "ftps:x",
            "search-ms:q",
            "ms-word:x",
            "MS-Anything:x",
            "git+https:a",
            "custom://h",
            r"custom:\\h",
            "custom:",
            "custom:/x",
            "file:http://h",
            "urn:/x",
        ],
    );
}

/// Names that start like a scheme without reading as a URL, and colons inside names.
const COLON_NAMES: &[&str] = &["chapter1:intro.png", "notes:v2.pdf", "Shoot: Day 1/a.jpg", "Photos:2024/a.jpg", "a.png:stream"];
const COLON_INSIDE: &[&str] = &["dir/a:b", "2024:05/a.jpg", "/x/a:b", r"C:\x:y", "1a:b", ":x", "file:///x/a%3Ab"];

#[test]
fn colons_depend_on_the_platform() {
    if cfg!(windows) {
        all(PathKind::Url, COLON_NAMES);
        all(PathKind::Invalid, COLON_INSIDE);
    } else {
        all(PathKind::Local, COLON_NAMES);
        all(PathKind::Local, COLON_INSIDE);
    }
}

#[test]
fn unusable_paths() {
    all(
        PathKind::Invalid,
        &[
            "",
            "\0",
            "a\0",
            "a\rb",
            "a\nb",
            "a\tb",
            "a\u{1b}",
            "a\u{9f}",
            "a\u{ff0f}b",
            "a\u{ff3c}b",
            "a\u{2215}b",
            "a\u{29f5}b",
            "...",
            "a/...",
            "a/.. /b",
            "a/ /b",
            "a/. /b",
            "/..",
            "/a/../..",
            r"C:\..",
            r"\\?\C:\a\..",
            r"\\?\C:\.",
            r"\\?\C:\a/b",
            r"\\?\C:\a\\b",
            "file:",
            "file://",
            "file://localhost",
            "file:?q",
            "file:#f",
            "file:///a%00",
            "file:///a%0a",
            "file:///a%E2%88%95b",
            "file:///x/%2E%2E%2E",
            "file:///%2e%2e",
        ],
    );
}

#[test]
fn relative_links_without_a_document_are_only_folded() {
    for (raw, expected) in [
        ("a/./b/../c", "a/c"),
        (r"a\\b", "a/b"),
        ("a//b/", "a/b"),
        (".", "."),
        ("a/..", "."),
        ("../../a", "../../a"),
        ("a/../../b", "../b"),
        ("/a//b/.", "/a/b"),
        ("C:a/../b", "C:b"),
        ("c:/a/../b", "c:/b"),
        (r"\\?\C:\a\", "//?/C:/a"),
    ] {
        assert_eq!(joined(raw, None), expected, "{raw:?}");
    }
}

#[test]
fn separators_follow_the_root() {
    let native = std::path::MAIN_SEPARATOR.to_string();
    assert_eq!(resolve("a/b", None), Ok(PathBuf::from(["a", "b"].join(&native))));
    assert_eq!(resolve("/a/b", None), Ok(PathBuf::from(format!("{native}{}", ["a", "b"].join(&native)))));
    // Drive, share and verbatim results are written with `\` on every platform.
    assert_eq!(resolve("C:/a/b", None), Ok(PathBuf::from(r"C:\a\b")));
    assert_eq!(resolve("C:", None), Ok(PathBuf::from("C:")));
    assert_eq!(resolve("x", Some(Path::new("//h/s/d/f"))), Ok(PathBuf::from(r"\\h\s\d\x")));
}

#[test]
fn a_document_gives_the_folder_drive_and_share() {
    let unix = Some("/home/u/docs/report.odt");
    assert_eq!(joined("img/a.png", unix), "/home/u/docs/img/a.png");
    assert_eq!(joined("../a.png", unix), "/home/u/a.png");
    assert_eq!(joined("/etc/hosts", unix), "/etc/hosts");
    refused(Refused::Invalid, "../../../../a", unix);

    let drive = Some(r"C:\docs\report.doc");
    assert_eq!(joined("a.png", drive), "C:/docs/a.png");
    assert_eq!(joined(r"\a.png", drive), "C:/a.png");
    assert_eq!(joined("c:a.png", drive), "C:/docs/a.png");
    assert_eq!(joined("D:a.png", drive), "D:a.png");
    assert_eq!(joined(r"D:\a.png", drive), "D:/a.png");
    refused(Refused::Invalid, r"..\..\a", drive);

    let share = Some(r"\\Host\Share\docs\report.doc");
    assert_eq!(joined("a.png", share), "//Host/Share/docs/a.png");
    assert_eq!(joined(r"\a.png", share), "//Host/Share/a.png");
    assert_eq!(joined("//host/share/b.png", share), "//host/share/b.png");
    assert_eq!(joined(r"\\?\UNC\HOST\SHARE\b.png", share), "//?/UNC/HOST/SHARE/b.png");
    assert_eq!(joined("file://localhost//host/share/b.png", share), "//host/share/b.png");
    assert_eq!(joined(r"C:\local.png", share), "C:/local.png");
    refused(Refused::Network, r"\\host\other\a", share);
    refused(Refused::Network, r"\\other\share\a", share);
    refused(Refused::Network, "file://host/share/b.png", share);
    refused(Refused::Invalid, "../..", share);
    refused(Refused::Network, r"\\host\share\a", drive);
    refused(Refused::Network, r"\\host\share\a", unix);

    // A relative document keeps what climbs above it.
    assert_eq!(joined("x", Some("docs/a.txt")), "docs/x");
    assert_eq!(joined("../../x", Some("docs/a.txt")), "../x");
    // The document's own name is not checked.
    assert_eq!(joined("x", Some("/a:b/nul/c:d.doc")), "/a:b/nul/x");
    // A document in a device namespace gives nothing to resolve against.
    refused(Refused::Device, "x", Some(r"\\.\pipe\doc"));
    assert_eq!(joined("/x", Some(r"\\.\pipe\doc")), "/x");
}

#[test]
fn file_urls_are_decoded_once() {
    for (raw, expected) in [
        ("file:///tmp/a%20b.png", "/tmp/a b.png"),
        ("file:/tmp/a", "/tmp/a"),
        ("file:rel/a", "rel/a"),
        ("file://localhost/tmp/a", "/tmp/a"),
        ("file://LocalHost/tmp/a", "/tmp/a"),
        ("file:///tmp/a?query", "/tmp/a"),
        ("file:///tmp/a#frag", "/tmp/a"),
        ("file:///tmp/a%23b%3Fc", "/tmp/a#b?c"),
        ("file:///tmp/a%2Fb", "/tmp/a/b"),
        ("file:///tmp/%2541", "/tmp/%41"),
        ("file:///tmp/%zz%4", "/tmp/%zz%4"),
        ("file:///tmp/caf%C3%A9", "/tmp/café"),
        // Escapes that are not UTF-8 are Windows-1252, a whole run at a time.
        ("file:///tmp/caf%E9-%80", "/tmp/café-€"),
        ("file:///tmp/%C3%A9%E9", "/tmp/Ã©é"),
        ("file:///C:/a", "C:/a"),
        ("file:///c|/a", "c:/a"),
        ("file://C:/a", "C:/a"),
        ("file://c|/a", "c:/a"),
        ("file:///D:", "D:"),
        (r"file:\\C:\a", "C:/a"),
    ] {
        assert_eq!(joined(raw, None), expected, "{raw:?}");
    }
    // 0x81 has no character in Windows-1252.
    refused(Refused::Invalid, "file:///tmp/%81", None);
    refused(Refused::Invalid, "file:///tmp/a%2F..%2F..%2F..", None);
    refused(Refused::Network, "file:%5C%5Chost%5Cshare", None);
    refused(Refused::Device, "file:////./pipe/x", None);
}

#[test]
fn resolve_absolute_needs_an_absolute_result() {
    for raw in ["x", "../x", "."] {
        assert!(resolve(raw, None).is_ok(), "{raw:?}");
        assert_eq!(resolve_absolute(raw, None), Err(Refused::Invalid), "{raw:?}");
    }
    if cfg!(windows) {
        assert_eq!(resolve_absolute("C:/x", None), Ok(PathBuf::from(r"C:\x")));
        assert_eq!(resolve_absolute("/x", None), Err(Refused::Invalid));
        assert_eq!(resolve_absolute("C:x", None), Err(Refused::Invalid));
    } else {
        assert_eq!(resolve_absolute("/x", None), Ok(PathBuf::from("/x")));
        assert_eq!(resolve_absolute("x", Some(Path::new("/d/f"))), Ok(PathBuf::from("/d/x")));
        // Windows forms are not absolute paths elsewhere.
        assert_eq!(resolve_absolute("C:/x", None), Err(Refused::Invalid));
        assert_eq!(resolve_absolute("x", Some(Path::new(r"\\h\s\f"))), Err(Refused::Invalid));
    }
}

#[cfg(unix)]
#[test]
fn a_document_path_that_is_not_utf_8_keeps_its_bytes() {
    use std::ffi::OsStr;
    use std::os::unix::ffi::OsStrExt;

    let path = |bytes: &'static [u8]| Path::new(OsStr::from_bytes(bytes));
    let doc = path(b"/data/\xff/doc.txt");
    assert_eq!(resolve("img/a.png", Some(doc)), Ok(path(b"/data/\xff/img/a.png").to_path_buf()));
    assert_eq!(resolve_absolute("../x", Some(doc)), Ok(path(b"/data/x").to_path_buf()));
    assert_eq!(resolve("../../../x", Some(doc)), Err(Refused::Invalid));
    assert_eq!(resolve("/x", Some(doc)), Ok(PathBuf::from("/x")));
    assert_eq!(resolve("../../y", Some(path(b"\xff/doc"))), Ok(PathBuf::from("../y")));
    // A backslash inside a Unix name reads as a separator in a stored path, so climbing out of
    // such a folder would mean two different things: refused.
    assert_eq!(resolve("../x", Some(path(b"/d/a\\b\xff/doc"))), Err(Refused::Invalid));
}

#[test]
fn refusals_convert_and_describe_themselves() {
    for (refusal, kind, message) in [
        (Refused::Network, PathKind::Network, "the path is on another computer"),
        (Refused::Device, PathKind::Device, "the path names a device, not a file"),
        (Refused::Url, PathKind::Url, "the link is not a file path"),
        (Refused::Invalid, PathKind::Invalid, "the path is not valid"),
    ] {
        assert_eq!(PathKind::from(refusal), kind);
        let error: &dyn std::error::Error = &refusal;
        assert_eq!(error.to_string(), message);
    }
}

/// Random strings made of the characters that matter: whatever is accepted next to a local
/// document never names another computer or a device, and never climbs after folding.
#[test]
fn hostile_strings_stay_local() {
    const PARTS: &[&str] = &[
        "/",
        "\\",
        ".",
        "..",
        "...",
        ":",
        "|",
        "%",
        "%2e",
        "%5c",
        "%2f",
        "%00",
        "C",
        "c:",
        "UNC",
        "file:",
        "http:",
        "host",
        "share",
        "nul",
        "com1",
        " ",
        "a",
        "é",
        "\u{ff3c}",
        "\n",
        "localhost",
        "#",
    ];
    let mut state = 0x2545_F491_4F6C_DD1Du64;
    let mut next = move |n: usize| {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        (state % n as u64) as usize
    };
    for _ in 0..200_000 {
        let raw: String = (0..next(9)).map(|_| PARTS[next(PARTS.len())]).collect();
        for document in [None, Some("/home/u/doc"), Some(r"C:\docs\doc")] {
            let Ok(result) = resolve(&raw, document.map(Path::new)) else { continue };
            let text = result.to_str().expect("UTF-8");
            let verbatim_drive = text.starts_with(r"\\?\") && text.as_bytes().get(5) == Some(&b':');
            assert!(!text.starts_with(r"\\") || verbatim_drive, "{raw:?} -> {text:?}");
            assert!(!text.starts_with("//"), "{raw:?} -> {text:?}");
            assert!(!text.chars().any(char::is_control), "{raw:?} -> {text:?}");
            if document.is_some() {
                assert!(!text.split(['/', '\\']).any(|c| c == ".."), "{raw:?} -> {text:?}");
            }
            // Resolving a result again gives it back, except where folding left a name that
            // reads differently on its own.
            if !text.contains(':') {
                assert_eq!(resolve(text, None).as_deref(), Ok(result.as_path()), "{raw:?} -> {text:?}");
            }
        }
    }
}
