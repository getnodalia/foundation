// SPDX-License-Identifier: MIT OR Apache-2.0
//! Allocation-free COLR v0 and CPAL v0 for the Nodalia Emoji TTF.
//! Shape text first. Paint each returned outline in order at the base glyph's
//! origin and consume the advance just once. RGBA values are not premultiplied.
#![forbid(unsafe_code)]
use core::convert::TryInto;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Layer {
    pub glyph: u16,
    pub rgba: [u8; 4],
}
pub struct Colors<'a> {
    bases: &'a [[u8; 6]],
    records: &'a [[u8; 4]],
    palette: &'a [[u8; 4]],
}
fn word(bytes: &[u8], i: usize) -> Option<u16> {
    Some(u16::from_be_bytes(
        bytes.get(i..)?.get(..2)?.try_into().ok()?,
    ))
}
fn offset(bytes: &[u8], i: usize) -> Option<usize> {
    u32::from_be_bytes(bytes.get(i..)?.get(..4)?.try_into().ok()?)
        .try_into()
        .ok()
}
fn array<const N: usize>(bytes: &[u8], start: usize, n: u16) -> Option<&[[u8; N]]> {
    Some(
        bytes
            .get(start..)?
            .get(..N.checked_mul(n.into())?)?
            .as_chunks::<N>()
            .0,
    )
}
fn first(a: &[u8]) -> u16 {
    u16::from_be_bytes([a[0], a[1]])
}
impl<'a> Colors<'a> {
    /// Single uncompressed TrueType font. Use from_tables for host-decoded data.
    #[must_use]
    pub fn from_ttf(font: &'a [u8], palette: u16) -> Option<Self> {
        if font.get(..4)? != [0, 1, 0, 0] {
            return None;
        }
        let dir = array::<16>(font, 12, word(font, 4)?)?;
        let table = |tag: &[u8; 4]| {
            let rec = dir.iter().find(|r| &r[..4] == tag)?;
            font.get(offset(rec, 8)?..)?.get(..offset(rec, 12)?)
        };
        Self::from_tables(
            table(b"COLR")?,
            table(b"CPAL")?,
            word(table(b"maxp")?, 4)?,
            palette,
        )
    }
    /// Validate record ranges, sort order, outline IDs and palette indices once.
    #[must_use]
    pub fn from_tables(col: &'a [u8], pal: &'a [u8], glyphs: u16, index: u16) -> Option<Self> {
        if word(col, 0)? != 0 || word(pal, 0)? != 0 {
            return None;
        }
        let bases = array::<6>(col, offset(col, 4)?, word(col, 2)?)?;
        let records = array::<4>(col, offset(col, 8)?, word(col, 12)?)?;
        let entries = word(pal, 2)?;
        let indices = array::<2>(pal, 12, word(pal, 4)?)?;
        let start = usize::from(first(indices.get(usize::from(index))?));
        let colors = array::<4>(pal, offset(pal, 8)?, word(pal, 6)?)?;
        let palette = colors.get(start..)?.get(..usize::from(entries))?;
        let mut last = None;
        for base in bases {
            let id = first(base);
            let start = usize::from(first(&base[2..]));
            let count = usize::from(first(&base[4..]));
            if id >= glyphs || last.is_some_and(|prev| prev >= id) || count == 0 {
                return None;
            }
            records.get(start..)?.get(..count)?;
            last = Some(id);
        }
        for r in records {
            let color = first(&r[2..]);
            if first(r) >= glyphs || (color != u16::MAX && color >= entries) {
                return None;
            }
        }
        Some(Self {
            bases,
            records,
            palette,
        })
    }
    pub fn layers(
        &self,
        glyph: u16,
        foreground: [u8; 4],
    ) -> Option<impl ExactSizeIterator<Item = Layer> + '_> {
        let b = &self.bases[self.bases.binary_search_by_key(&glyph, |b| first(b)).ok()?];
        let start = usize::from(first(&b[2..]));
        let count = usize::from(first(&b[4..]));
        let palette = self.palette;
        Some(self.records[start..][..count].iter().map(move |record| {
            let i = first(&record[2..]);
            let rgba = if i == u16::MAX {
                foreground
            } else {
                let [b, g, r, a] = palette[usize::from(i)];
                [r, g, b, a]
            };
            Layer {
                glyph: first(record),
                rgba,
            }
        }))
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    const COL: [u8; 28] = [
        0, 0, 0, 1, 0, 0, 0, 14, 0, 0, 0, 20, 0, 2, 0, 1, 0, 0, 0, 2, 0, 2, 0, 0, 0, 3, 255, 255,
    ];
    const PAL: [u8; 24] = [
        0, 0, 0, 1, 0, 2, 0, 2, 0, 0, 0, 16, 0, 0, 0, 1, 3, 2, 1, 128, 9, 8, 7, 255,
    ];
    #[test]
    fn palette_order_alpha_and_foreground() {
        for (index, rgba) in [(0, [1, 2, 3, 128]), (1, [7, 8, 9, 255])] {
            let c = Colors::from_tables(&COL, &PAL, 4, index).unwrap();
            assert!(c.layers(3, [0; 4]).is_none());
            assert!(c.layers(1, [6; 4]).unwrap().eq([
                Layer { glyph: 2, rgba },
                Layer {
                    glyph: 3,
                    rgba: [6; 4]
                }
            ]));
        }
    }
    #[test]
    fn invalid_references_and_truncation() {
        for i in 0..COL.len() {
            assert!(Colors::from_tables(&COL[..i], &PAL, 4, 0).is_none())
        }
        for i in 0..PAL.len() {
            assert!(Colors::from_tables(&COL, &PAL[..i], 4, 1).is_none())
        }
        assert!(Colors::from_tables(&COL, &PAL, 4, 2).is_none());
        assert!(Colors::from_tables(&COL, &PAL, 3, 0).is_none());
        for i in [1, 4, 8, 17, 19, 23] {
            let mut bad = COL;
            bad[i] = 255;
            assert!(Colors::from_tables(&bad, &PAL, 4, 0).is_none())
        }
    }
}
