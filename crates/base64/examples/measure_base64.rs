// SPDX-License-Identifier: MIT OR Apache-2.0
//! Run with `cargo run --release -p nodalia-base64 --example measure_base64`.
//! Compare the same build profile and hardware. No host-dependent time limits.

use std::{hint::black_box, time::Instant};

use nodalia_base64::{decode, decode_workbook, decode_wrapped, encode};

fn measure<T: PartialEq>(label: &str, size: usize, expected: &T, mut run: impl FnMut() -> T) {
    let mut samples = Vec::with_capacity(21);
    for pass in 0..24 {
        let start = Instant::now();
        let result = black_box(run());
        let elapsed = start.elapsed();
        assert!(&result == expected);
        if pass >= 3 {
            samples.push(elapsed);
        }
    }
    samples.sort_unstable();
    let seconds = samples[samples.len() / 2].as_secs_f64();
    let mib_s = size as f64 / (1024.0 * 1024.0 * seconds);
    println!("{label:>12} {:>5} KiB  {:>8.3} ms  {mib_s:>8.1} MiB/s", size / 1024, seconds * 1000.0);
}

fn main() {
    for size in [65536usize, 1048576] {
        let bytes: Vec<u8> = (0..size).map(|i| (i.wrapping_mul(151) ^ (i >> 8)) as u8).collect();
        let text = encode(&bytes);
        let mut lines = String::new();
        for (i, ch) in text.chars().enumerate() {
            if i != 0 && i % 76 == 0 {
                lines.push_str("\r\n");
            }
            lines.push(ch);
        }
        measure("encode", size, &text, || encode(black_box(&bytes)));
        let expected = Some(bytes);
        measure("standard", size, &expected, || decode(black_box(&text)));
        measure("workbook", size, &expected, || decode_workbook(black_box(&text)));
        measure("wrapped", size, &expected, || decode_wrapped(black_box(&lines), 256 * 1024 * 1024));
    }
}
