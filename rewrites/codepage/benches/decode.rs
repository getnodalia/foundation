// SPDX-License-Identifier: MIT OR Apache-2.0
//! Decoding 1 MiB of 8-bit text, byte by byte as the readers do.

#[path = "../../support/bench.rs"]
mod bench;

use std::hint::black_box;

use nodalia_codepage::*;

/// A fixed pseudo-random sequence, so every run decodes the same bytes.
fn bytes(n: usize, mut keep: impl FnMut(u8) -> u8) -> Vec<u8> {
    let mut state = 0x9E37_79B9u32;
    (0..n)
        .map(|_| {
            state ^= state << 13;
            state ^= state >> 17;
            state ^= state << 5;
            keep((state >> 24) as u8)
        })
        .collect()
}

fn main() {
    const N: usize = 1 << 20;
    let ascii = bytes(N, |b| b & 0x7F);
    let mixed = bytes(N, |b| b);
    for (label, input) in [("ascii", &ascii), ("mixed", &mixed)] {
        for page in [1252u16, 1251, 1258, 10000, 850, 866] {
            bench::throughput(&format!("code_page_byte/{page}/{label}"), N, || {
                black_box(input.as_slice()).iter().map(|&b| code_page_byte(black_box(page), b)).collect::<String>()
            });
        }
    }
    bench::throughput("cp1252/mixed", N, || black_box(mixed.as_slice()).iter().map(|&b| cp1252(b)).collect::<String>());
    bench::throughput("dos_upper/437/index", N, || {
        let table = dos_upper(black_box(437)).map_or(&['?'; 128], |t| t);
        black_box(mixed.as_slice()).iter().map(|&b| table[usize::from(b & 0x7F)] as u32).sum::<u32>()
    });
}
