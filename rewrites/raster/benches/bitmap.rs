// SPDX-License-Identifier: MIT OR Apache-2.0
//! Parse the header, allocate and decode to straight RGBA in each case.
#[path = "../../support/bench.rs"]
mod bench;
#[path = "../bitmap.rs"]
mod bitmap;

use std::hint::black_box;

fn main() {
    for bits in [1, 4, 8, 24, 32] {
        let input = bitmap::file(3073, 2048, bits);
        assert!(bitmap::native(&input) == bitmap::reference(&input));
        bench::run(&format!("bmp/{bits}/image-rgba"), || bitmap::reference(black_box(&input)));
        bench::run(&format!("bmp/{bits}/nodalia-rgba"), || bitmap::native(black_box(&input)));
    }
}
