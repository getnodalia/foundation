// SPDX-License-Identifier: MIT OR Apache-2.0
//! The target-independent contract: modes, message types and file names.
#![cfg(not(target_arch = "wasm32"))]

use nodalia_web_host::{Incoming, MAX_NAME_CHARS, Mode, Outgoing, VERSION, file_name, message_type};

#[test]
fn constants() {
    assert_eq!(VERSION, "1");
    assert_eq!(MAX_NAME_CHARS, 255);
}

#[test]
fn hosting_mode() {
    for query in ["?host=parent", "host=parent", "?a=1&host=parent", "host=parent&b"] {
        for canvas in [None, Some("page"), Some("x")] {
            assert_eq!(Mode::detect(query, canvas), Some(Mode::Parent), "{query}");
        }
    }
    for query in ["", "?", "host=page", "?Host=parent", "?host=Parent", "?host=parent%20", "?xhost=parent", "??host=parent"] {
        assert_eq!(Mode::detect(query, Some("page")), Some(Mode::Page), "{query}");
        for canvas in [None, Some(""), Some("Page"), Some("parent")] {
            assert_eq!(Mode::detect(query, canvas), None, "{query} {canvas:?}");
        }
    }
}

#[test]
fn kinds_and_types() {
    let out = [Outgoing::Ready, Outgoing::Save, Outgoing::Dirty, Outgoing::Failed, Outgoing::Handoff].map(Outgoing::kind);
    assert_eq!(out, ["ready", "save", "dirty", "failed", "handoff"]);
    assert_eq!(Incoming::ALL.map(Incoming::kind), ["host", "open", "attach-pdf", "saved", "handoff-done"]);
    assert_eq!(message_type("app", "open"), "app:open");
    for kind in Incoming::ALL {
        assert_eq!(Incoming::parse("app", &message_type("app", kind.kind())), Some(kind));
    }
    for other in ["", "open", "app", "app:", "app:save", "app:dirty", "apps:open", "ap:open", "app:open:x", "app:Open", " app:open"] {
        assert_eq!(Incoming::parse("app", other), None, "{other:?}");
    }
}

#[test]
fn host_file_names() {
    let name = |raw: &str| file_name(Some(raw), "fallback.x");
    assert_eq!(file_name(None, "fallback.x"), "fallback.x");
    for (raw, expected) in [
        ("plan.dxf", "plan.dxf"),
        ("  spaced name.pdf\u{a0}", "spaced name.pdf"),
        ("/etc/passwd", "passwd"),
        (r"C:\a\b.txt", "b.txt"),
        (r"a/b\c", "c"),
        ("a\0b\r\nc\u{7f}\u{85}", "abc"),
        ("...", "..."),
        ("C:", "C:"),
        ("ñandú — 1.pdf", "ñandú — 1.pdf"),
    ] {
        assert_eq!(name(raw), expected, "{raw:?}");
    }
    for empty in ["", "   ", ".", "..", " .. ", "a/", "a\\..", "\0\u{1}", "x/\n"] {
        assert_eq!(name(empty), "fallback.x", "{empty:?}");
    }
    assert_eq!(name(&"é".repeat(400)), "é".repeat(255));
    assert_eq!(name(&"📄".repeat(255)), "📄".repeat(255));
    // The fallback is returned as given.
    assert_eq!(file_name(Some(""), "a/b"), "a/b");
}
