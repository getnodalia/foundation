// SPDX-License-Identifier: MIT OR Apache-2.0
//! `file_name` where it stops reading a long name.

use nodalia_web_host::{MAX_NAME_CHARS, file_name};

#[test]
fn trimming_and_the_length_limit() {
    let full = "a".repeat(MAX_NAME_CHARS - 1);
    // A space at the limit stays when more of the name follows, and goes when nothing does.
    assert_eq!(file_name(Some(&format!("{full} b")), "x"), format!("{full} "));
    assert_eq!(file_name(Some(&format!("{full}   \n  ")), "x"), full);
    assert_eq!(file_name(Some(&format!("{full}b   ")), "x"), format!("{full}b"));
    // Removed characters do not count.
    assert_eq!(file_name(Some(&format!(" \0 {full}\u{1}bc")), "x"), format!("{full}b"));
}
