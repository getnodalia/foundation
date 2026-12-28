// SPDX-License-Identifier: MIT OR Apache-2.0
//! Run with `cargo run --release -p nodalia-base64 --example measure_base64`.
//! Compare the same build profile and hardware. No host-dependent time limits.

use std::{hint::black_box, time::Instant};

use nodalia_base64::{decode, decode_workbook, decode_wrapped, encode};

fn measure(label: &str, bytes: &[u8], mut read: impl FnMut() -> Option<Vec<u8>>) {
    let mut samples = Vec::with_capacity(21);
    for pass in 0..24 {
        let start = Instant::now();
        let result = black_box(read());
        let elapsed = start.elapsed();
        assert_eq!(result.as_deref(), Some(bytes));
        if pass >= 3 {
            samples.push(elapsed);
        }
    }
    samples.sort_unstable();
    let seconds = samples[samples.len() / 2].as_secs_f64();
    let mib_s = bytes.len() as f64 / (1024.0 * 1024.0 * seconds);
    println!("{label:>12} {:>5} KiB  {:>8.3} ms  {mib_s:>8.1} MiB/s", bytes.len() / 1024, seconds * 1000.0);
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
        measure("standard", &bytes, || decode(black_box(&text)));
        measure("workbook", &bytes, || decode_workbook(black_box(&text)));
        measure("wrapped", &bytes, || decode_wrapped(black_box(&lines), 256 * 1024 * 1024));
    }
}
