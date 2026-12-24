// SPDX-License-Identifier: MIT OR Apache-2.0
//! Parsing a manifest, reading coverage, and a whole builder run over a generated checkout.

#[path = "../../support/bench.rs"]
mod bench;
#[path = "../support/checkout.rs"]
mod checkout;
#[path = "../support/sfnt.rs"]
mod sfnt;

use std::fmt::Write as _;
use std::hint::black_box;

use checkout::put;
use nodalia_fonts_build::{Embed, coverage, parse_manifest};

fn main() {
    let mut manifest = String::new();
    for i in 0..500 {
        let _ = writeln!(manifest, "Family {i} | Regular | fonts/f{}.ttf | Latn, Cyrl | OFL-1.1 | fonts/OFL.txt | {:064} | src", i % 100, i);
    }
    bench::run("parse_manifest, 500 faces", || parse_manifest(black_box(&manifest)));

    let chars: Vec<char> = (0x4e00..0x6e00).filter_map(char::from_u32).chain((0x20000..0x21000).filter_map(char::from_u32)).collect();
    let font = sfnt::cmap_only(&chars);
    bench::run("coverage::of_face, 12k groups", || coverage::of_face(black_box(&font), 0));
    let sparse: Vec<(u32, u32)> = (0..3000).map(|i| (0x4e00 + i * 4, 0x4e01 + i * 4)).collect();
    let encoded = coverage::encode(&sparse);
    println!("coverage of 3000 ranges: {} bytes", encoded.len());
    bench::run("coverage::contains, last range", || coverage::contains(black_box(&encoded), '\u{7cdc}'));

    let dir = std::env::temp_dir().join(format!("rewrite-fonts-bench-{}", std::process::id()));
    put(&dir, "fonts/manifest.txt", manifest.as_bytes());
    let file = vec![7u8; 256 << 10];
    for i in 0..100 {
        put(&dir, &format!("fonts/f{i}.ttf"), &file);
    }
    put(&dir, "fonts/OFL.txt", b"licence");
    let out = dir.join("table.rs");
    bench::run("Embed::write, 500 faces (100 files)", || Embed::new().dir(&dir).required(true).write(&out).expect("write").len());
    let web = dir.join("web");
    bench::run("serve, unchanged, 100 files of 256 KiB", || Embed::new().dir(&dir).serve(&web, "f/").write(&out).expect("serve").len());
    let _ = std::fs::remove_dir_all(&dir);
}
