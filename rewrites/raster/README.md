# BMP decode comparisons

From this directory run `cargo test --locked` and `cargo bench --locked --bench bitmap`.
The oracle is a development dependency of this separate workspace. It does not enter the
Foundation library graph. The test compares every RGBA byte on 397 deterministic fixtures.
It covers both row orders, reserved bytes, odd widths and all four alignment cases. Seven
explicit-alpha fixtures also check every possible alpha value against the original RGBA bytes.

The benchmark includes header parsing, allocation and conversion to straight RGBA. Each
fixture has 3073 × 2048 pixels. The two decoders receive the same input and must produce the
same bytes before timing. The [shared harness](../support/bench.rs) reports the median of
11 batches after warm-up. To repeat against an older Foundation, use the same test workspace
and point the path dependency to that checkout.

## Local reference run, 2026-12-31

Apple silicon, macOS arm64, rustc 1.98.1, release profile, milliseconds per image.

| BMP bits per pixel | image 0.25.10 | Foundation 8a1ec113 | Updated Foundation |
|---:|---:|---:|---:|
| 1 | 3.42 | 6.08 | 1.20 |
| 4 | 4.26 | 5.84 | 1.26 |
| 8 | 4.48 | 5.88 | 1.79 |
| 24 | 13.34 | 3.69 | 1.40 |
| 32 | 14.08 | 1.58 | 1.21 |

The table uses the median of three benchmark runs per Foundation revision and all six runs
of the same image reference, alternating which build runs first. The first implementation
regressed in the 32-bit case (1.65 ms versus 1.48 ms over eight alternating pairs). The
final version converts the four bytes together with an explicit byte order and rotation.
Only reserved alpha bytes are forced opaque. These figures measure decoding alone. Recheck
on target hardware and measure document latency and peak memory in the application.
