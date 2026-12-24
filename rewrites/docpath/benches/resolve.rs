// SPDX-License-Identifier: MIT OR Apache-2.0
//! Resolving the links of one document, and one very long path.

#[path = "../../support/bench.rs"]
mod bench;

use std::hint::black_box;
use std::path::Path;

use nodalia_docpath::{classify, resolve, resolve_absolute};

fn main() {
    let links = [
        "img/figure-01.png",
        r"..\shared\logo.svg",
        "/home/user/Pictures/2024/holiday photo.jpg",
        "file:///home/user/a%20b/c%C3%A9.png",
        r"C:\Users\someone\Documents\data.csv",
        r"\\server\share\media\clip.mov",
        "https://example.test/x.png",
        "chapter/section/page/asset.tif",
    ];
    let document = Path::new("/home/user/projects/book/book.pliego");
    bench::run("resolve/8 typical links", || links.iter().filter(|raw| resolve(black_box(raw), Some(document)).is_ok()).count());
    bench::run("resolve_absolute/relative", || resolve_absolute(black_box("img/figure-01.png"), Some(document)));
    bench::run("classify/drive path", || classify(black_box(r"C:\Users\someone\Documents\data.csv")));
    let long = "dir/".repeat(1 << 16);
    bench::throughput("resolve/256 KiB path", long.len(), || resolve(black_box(&long), Some(document)));
}
