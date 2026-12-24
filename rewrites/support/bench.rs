// SPDX-License-Identifier: MIT OR Apache-2.0
//! The timing loop every rewrite benchmark uses: no dependencies, so the numbers of the old and
//! the new crate come from the same code.
//!
//! Each case is run once to warm up, then in batches of about 50 ms; the median of 11 batches is
//! printed. Run with `cargo bench`; a name fragment as argument runs only the matching cases.

#![allow(dead_code)]

use std::hint::black_box;
use std::time::{Duration, Instant};

const BATCH: Duration = Duration::from_millis(50);
const SAMPLES: usize = 11;

fn wanted(name: &str) -> bool {
    let mut filters = std::env::args().skip(1).filter(|a| !a.starts_with('-')).peekable();
    filters.peek().is_none() || filters.any(|f| name.contains(&f))
}

fn measure<T>(mut work: impl FnMut() -> T) -> f64 {
    black_box(work());
    let mut per_batch = 1u64;
    loop {
        let start = Instant::now();
        for _ in 0..per_batch {
            black_box(work());
        }
        if start.elapsed() >= BATCH || per_batch >= 1 << 30 {
            break;
        }
        per_batch *= 2;
    }
    let mut samples: Vec<f64> = (0..SAMPLES)
        .map(|_| {
            let start = Instant::now();
            for _ in 0..per_batch {
                black_box(work());
            }
            start.elapsed().as_secs_f64() / per_batch as f64
        })
        .collect();
    samples.sort_by(f64::total_cmp);
    samples[SAMPLES / 2]
}

fn time(seconds: f64) -> String {
    match seconds {
        s if s < 1e-6 => format!("{:.1} ns", s * 1e9),
        s if s < 1e-3 => format!("{:.2} us", s * 1e6),
        s => format!("{:.2} ms", s * 1e3),
    }
}

/// Time one call of `work`.
pub fn run<T>(name: &str, work: impl FnMut() -> T) {
    if wanted(name) {
        println!("{name:<44} {:>12}", time(measure(work)));
    }
}

/// Time one call of `work`, which handles `bytes` bytes of input or output.
pub fn throughput<T>(name: &str, bytes: usize, work: impl FnMut() -> T) {
    if wanted(name) {
        let s = measure(work);
        println!("{name:<44} {:>12}  {:>8.1} MB/s", time(s), bytes as f64 / s / 1e6);
    }
}
