// SPDX-License-Identifier: MIT OR Apache-2.0
//! A stand-in for a nodalia-fonts checkout.
#![allow(dead_code)]

use std::path::{Path, PathBuf};

pub const MANIFEST: &str = "\
# family | style | file | scripts | licence | licence file | sha256 | source [| role]

Noto Sans Arabic | Regular | fonts/arabic/Arabic.ttf | Arab | OFL-1.1 | fonts/arabic/OFL.txt | {arabic} | https://example.invalid/a
Test CJK | Bold | fonts/cjk/pack.ttc#1 | Hans, Hant-HK | OFL-1.1 | fonts/cjk/LICENSE.html | {pack} | https://example.invalid/b
Test UI | Regular | fonts/ui/UI.ttf | Jpan,Hans | OFL-1.1 | fonts/ui/OFL.txt | {ui} | https://example.invalid/c | ui
";

pub const ARABIC_CHARS: [char; 3] = ['A', 'ا', 'ب'];
pub const PACK_FIRST: [char; 2] = ['B', '中'];
pub const PACK_SECOND: [char; 3] = ['C', '國', '𠀀'];
pub const UI_CHARS: [char; 8] = ['D', 'あ', 'ア', '一', '中', '文', '本', '！'];

/// Write `bytes` at `dir/path`, making its directories.
pub fn put(dir: &Path, path: &str, bytes: &[u8]) -> PathBuf {
    let to = dir.join(path);
    if let Some(parent) = to.parent() {
        std::fs::create_dir_all(parent).expect("mkdir");
    }
    std::fs::write(&to, bytes).expect("write");
    to
}
