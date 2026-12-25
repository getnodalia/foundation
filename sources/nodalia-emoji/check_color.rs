// SPDX-License-Identifier: MIT OR Apache-2.0
mod color;
use std::io::{self, Write};
fn main() -> io::Result<()> {
    let bytes = std::fs::read("out/NodaliaEmojiPreview-Regular.ttf")?;
    let colors = color::Colors::from_ttf(&bytes, 0).expect("COLR/CPAL");
    let mut out = io::BufWriter::new(io::stdout().lock());
    for id in 0..=u16::MAX {
        if let Some(layers) = colors.layers(id, [0; 4]) {
            for l in layers {
                out.write_all(&id.to_be_bytes())?;
                out.write_all(&l.glyph.to_be_bytes())?;
                out.write_all(&l.rgba)?;
            }
        }
    }
    out.flush()
}
