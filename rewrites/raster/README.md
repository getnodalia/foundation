# BMP decode comparisons

From this directory run `cargo test --locked` and `cargo bench --locked --bench bitmap`.
The oracle is a development dependency of this separate workspace. It does not enter the
Foundation library graph. The test compares every RGBA byte on 390 deterministic fixtures.
It covers both row orders, reserved bytes, odd widths and all four alignment cases.

The benchmark includes header parsing, allocation and conversion to straight RGBA. Each
fixture has 3073 × 2048 pixels. The two decoders receive the same input and must produce the
same bytes before timing. The [shared harness](../support/bench.rs) reports the median of
11 batches after warm-up. To repeat against an older Foundation, use the same test workspace
and point the path dependency to that checkout.

## Local reference run, 2026-12-31

Apple silicon, macOS arm64, rustc 1.98.1, release profile, milliseconds per image.

| BMP bits per pixel | image 0.25.10 | Foundation 8a1ec113 | Updated Foundation |
|---:|---:|---:|---:|
| 1 | 3.33 | 6.30 | 1.15 |
| 4 | 4.14 | 6.31 | 1.32 |
| 8 | 4.46 | 6.28 | 1.78 |
| 24 | 13.52 | 3.71 | 1.42 |
| 32 | 13.62 | 1.45 | 1.63 |

The 32-bit control uses the previous channel conversion. It was slower than the previous
Foundation build in this run. Recheck that case on the target machine. These figures measure
decoding alone. Check document latency and peak memory separately in each application.
