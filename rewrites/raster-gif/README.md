# GIF playback contract

Use the GIF87a and GIF89a block formats and Appendix F of the
[GIF89a specification](https://www.w3.org/Graphics/GIF/spec-gif89a.txt).
The logical screen starts as transparent black. Decode each image rectangle in
display order, with its local palette in preference to the global palette.
Transparent indices leave the canvas untouched. Before the next image, keep
the canvas, clear the preceding rectangle to transparent black (2), or restore
the rectangle as it was before drawing (3). Return straight RGBA and the raw
delay in hundredths of a second. Timing policy and looping belong to the caller.
For a still, preserve even the RGB under transparent pixels for picture editing.

The caller supplies limits on screen pixels, frame count and cumulative screen
pixels. A small update still costs one full screen. Reject empty screens,
out-of-bounds rectangles, missing palettes, invalid indices, truncated blocks
and malformed codes. Never expose a partial frame. An error stops iteration.
Ignore metadata and comments. Plain text is skipped and consumes its control
extension. Only the image blocks yield frames.

The test workspace generates GIF streams from synthetic pixels. Its reference
decoder and fixture encoder are dev dependencies, outside the library graph.
Run `cargo test --locked` here for pixel and delay comparisons.

## Local measurement on 2027-01-02

Run `cargo bench --locked --bench playback`. Both readers must agree on every
screen before timing. Each run decodes 30 frames and copies each screen to a
reusable destination. The first frame covers the screen. Updates are 32 × 24.
The harness reports the median of 11 batches after warm-up.

| Screen | image 0.25.10 | Foundation Raster |
|---|---:|---:|
| 32 × 24 | 143.08 µs | 159.70 µs |
| 1280 × 720 | 65.91 ms | 12.52 ms |

These are decoder timings on macOS arm64 with Rust 1.98.1 during a local build.
Small full-frame updates took longer. Large screens with partial updates benefited
from reusing the canvas. These numbers exclude scaling, adjustments and rendering.
