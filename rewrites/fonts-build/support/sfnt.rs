// SPDX-License-Identifier: MIT OR Apache-2.0
//! Minimal TrueType fonts made in code (OpenType specification: the table directory, `cmap`
//! formats 4 and 12, and the tables a TrueType font must have), so no font file is committed.
#![allow(dead_code)]

fn be16(out: &mut Vec<u8>, v: u16) {
    out.extend_from_slice(&v.to_be_bytes());
}

fn be32(out: &mut Vec<u8>, v: u32) {
    out.extend_from_slice(&v.to_be_bytes());
}

/// A `cmap` table mapping `chars` (sorted, distinct) to glyphs 1, 2, 3…, as format 4 for the
/// basic plane or format 12 when any character is above it.
pub fn cmap(chars: &[char]) -> Vec<u8> {
    let format12 = chars.iter().any(|&c| u32::from(c) > 0xfffe);
    let mut table = Vec::new();
    be16(&mut table, 0);
    be16(&mut table, 1);
    be16(&mut table, 3);
    be16(&mut table, if format12 { 10 } else { 1 });
    be32(&mut table, 12);
    if format12 {
        be16(&mut table, 12);
        be16(&mut table, 0);
        be32(&mut table, 16 + 12 * chars.len() as u32);
        be32(&mut table, 0);
        be32(&mut table, chars.len() as u32);
        for (i, &c) in chars.iter().enumerate() {
            be32(&mut table, c.into());
            be32(&mut table, c.into());
            be32(&mut table, i as u32 + 1);
        }
    } else {
        let segments = chars.len() as u16 + 1;
        be16(&mut table, 4);
        be16(&mut table, 16 + 8 * segments);
        be16(&mut table, 0);
        let power = 1u16 << (15 - segments.leading_zeros() as u16);
        be16(&mut table, segments * 2);
        be16(&mut table, power * 2);
        be16(&mut table, power.trailing_zeros() as u16);
        be16(&mut table, (segments - power) * 2);
        for &c in chars {
            be16(&mut table, c as u16);
        }
        be16(&mut table, 0xffff);
        be16(&mut table, 0);
        for &c in chars {
            be16(&mut table, c as u16);
        }
        be16(&mut table, 0xffff);
        for (i, &c) in chars.iter().enumerate() {
            be16(&mut table, (i as u16 + 1).wrapping_sub(c as u16));
        }
        be16(&mut table, 1);
        for _ in 0..segments {
            be16(&mut table, 0);
        }
    }
    table
}

/// Assemble an sfnt from `(tag, table)` pairs sorted by tag, with offsets counted from `base`
/// (non-zero inside a collection).
fn assemble(version: u32, tables: &[(&[u8; 4], Vec<u8>)], base: u32) -> Vec<u8> {
    let count = tables.len() as u16;
    let power = 1u16 << (15 - count.leading_zeros() as u16);
    let mut out = Vec::new();
    be32(&mut out, version);
    be16(&mut out, count);
    be16(&mut out, power * 16);
    be16(&mut out, power.trailing_zeros() as u16);
    be16(&mut out, count * 16 - power * 16);
    let mut offset = 12 + 16 * u32::from(count);
    for (tag, data) in tables {
        let sum = data.chunks(4).fold(0u32, |s, c| {
            let mut word = [0; 4];
            word[..c.len()].copy_from_slice(c);
            s.wrapping_add(u32::from_be_bytes(word))
        });
        out.extend_from_slice(*tag);
        be32(&mut out, sum);
        be32(&mut out, base + offset);
        be32(&mut out, data.len() as u32);
        offset += (data.len() as u32).next_multiple_of(4);
    }
    for (_, data) in tables {
        out.extend_from_slice(data);
        out.resize(out.len().next_multiple_of(4), 0);
    }
    out
}

/// Only a `cmap`: enough for coverage, not a usable font.
pub fn cmap_only(chars: &[char]) -> Vec<u8> {
    assemble(0x0001_0000, &[(b"cmap", cmap(chars))], 0)
}

/// A two-font collection, each with only a `cmap`.
pub fn collection(first: &[char], second: &[char]) -> Vec<u8> {
    let mut out = b"ttcf".to_vec();
    be32(&mut out, 0x0001_0000);
    be32(&mut out, 2);
    let header = 20;
    let one = assemble(0x0001_0000, &[(b"cmap", cmap(first))], header);
    let two_at = header + one.len() as u32;
    be32(&mut out, header);
    be32(&mut out, two_at);
    out.extend(one);
    out.extend(assemble(0x0001_0000, &[(b"cmap", cmap(second))], two_at));
    out
}

/// A complete TrueType font: every character is a small triangle.
pub fn truetype(chars: &[char]) -> Vec<u8> {
    let glyphs = chars.len() as u16 + 1;
    let mut head = Vec::new();
    for v in [1u16, 0, 1, 0, 0, 0, 0x5f0f, 0x3cf5, 0, 1000] {
        be16(&mut head, v);
    }
    head.resize(36, 0);
    for v in [0i16, 0, 500, 700, 0, 8, 2, 0, 0] {
        be16(&mut head, v as u16);
    }
    let mut hhea = Vec::new();
    for v in [1i16, 0, 800, -200, 0, 500, 0, 0, 500, 1, 0, 0, 0, 0, 0, 0, 0] {
        be16(&mut hhea, v as u16);
    }
    be16(&mut hhea, glyphs);
    let mut maxp = Vec::new();
    be32(&mut maxp, 0x0001_0000);
    be16(&mut maxp, glyphs);
    for v in [3u16, 1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0] {
        be16(&mut maxp, v);
    }
    let mut triangle = Vec::new();
    // One contour of three on-curve points.
    for v in [1u16, 0, 0, 500, 700, 2, 0] {
        be16(&mut triangle, v);
    }
    triangle.extend_from_slice(&[0x01, 0x01, 0x01]);
    for v in [0i16, 500, -250, 0, 0, 700] {
        be16(&mut triangle, v as u16);
    }
    triangle.resize(triangle.len().next_multiple_of(2), 0);
    let (mut glyf, mut loca, mut hmtx) = (Vec::new(), Vec::new(), Vec::new());
    for _ in 0..glyphs {
        be16(&mut loca, (glyf.len() / 2) as u16);
        glyf.extend_from_slice(&triangle);
        be16(&mut hmtx, 500);
        be16(&mut hmtx, 0);
    }
    be16(&mut loca, (glyf.len() / 2) as u16);
    let mut name = Vec::new();
    for v in [0u16, 1, 18, 3, 1, 0x409, 1, 8, 0] {
        be16(&mut name, v);
    }
    for u in "Test".encode_utf16() {
        be16(&mut name, u);
    }
    let mut post = Vec::new();
    be32(&mut post, 0x0003_0000);
    post.resize(32, 0);
    assemble(
        0x0001_0000,
        &[
            (b"cmap", cmap(chars)),
            (b"glyf", glyf),
            (b"head", head),
            (b"hhea", hhea),
            (b"hmtx", hmtx),
            (b"loca", loca),
            (b"maxp", maxp),
            (b"name", name),
            (b"post", post),
        ],
        0,
    )
}

/// A font whose outlines claim to be CFF.
pub fn cff(chars: &[char]) -> Vec<u8> {
    assemble(0x4f54_544f, &[(b"CFF ", vec![1, 0, 4, 1, 0, 0]), (b"cmap", cmap(chars))], 0)
}
