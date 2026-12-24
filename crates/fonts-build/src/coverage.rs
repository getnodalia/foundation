// SPDX-License-Identifier: MIT OR Apache-2.0
//! Which characters a font maps, in a compact form.
//!
//! The set is a list of sorted ranges, each two unsigned LEB128 numbers: the gap since the end of
//! the previous range and the length minus one. Sets of more than 32 ranges start with an
//! index (marked by `80 00`, a number [`encode`] never writes otherwise) holding the first code
//! point and position of every 32nd range, so [`contains`] reads only a few of them.

use std::borrow::Cow;

const MARK: [u8; 2] = [0x80, 0x00];
const BLOCK: usize = 32;
const ENTRY: usize = 6;
const LAST: u32 = 0x10_ffff;
/// Distinct `cmap` subtables read from one face.
const SUBTABLES: usize = 16;

/// The characters the face `index` of `font` (`.ttf`, `.otf` or `.ttc`) maps to a glyph, or
/// `None` if the data is not a font or has no Unicode `cmap` subtable in format 4 or 12. The index
/// matters only for collections.
#[must_use]
pub fn of_face(font: &[u8], index: u32) -> Option<Vec<u8>> {
    read_face(
        &mut |offset, len| {
            let rest = font.get(usize::try_from(offset).ok()?..)?;
            Some(Cow::Borrowed(rest.get(..len).unwrap_or(rest)))
        },
        index,
    )
}

/// [`of_face`] over anything that can return up to `len` bytes at `offset`, so that a file is read
/// only where the table directory and the `cmap` are.
pub(crate) fn read_face<'a>(read: &mut dyn FnMut(u64, usize) -> Option<Cow<'a, [u8]>>, index: u32) -> Option<Vec<u8>> {
    let head = read(0, 12)?;
    let start = if head.get(..4)? == b"ttcf" {
        if index >= be32(&head, 8)? {
            return None;
        }
        u64::from(be32(&read(12 + 4 * u64::from(index), 4)?, 0)?)
    } else {
        0
    };
    let head = read(start, 12)?;
    if !matches!(head.get(..4)?, [0, 1, 0, 0] | b"OTTO" | b"true" | b"typ1") {
        return None;
    }
    let tables = usize::from(be16(&head, 4)?);
    let directory = read(start + 12, tables * 16)?;
    let record = directory.chunks_exact(16).find(|record| record.starts_with(b"cmap"))?;
    let (offset, len) = (be32(record, 8)?, be32(record, 12)?);
    let cmap = read(u64::from(offset), usize::try_from(len.min(64 << 20)).ok()?)?;
    of_cmap(&cmap)
}

fn of_cmap(cmap: &[u8]) -> Option<Vec<u8>> {
    let mut ranges = Vec::new();
    let mut seen = Vec::with_capacity(SUBTABLES);
    let mut found = false;
    for record in cmap.get(4..)?.chunks_exact(8).take(usize::from(be16(cmap, 2)?)) {
        let (platform, encoding, offset) = (be16(record, 0)?, be16(record, 2)?, be32(record, 4)?);
        if !(platform == 0 || platform == 3 && matches!(encoding, 1 | 10)) || seen.contains(&offset) {
            continue;
        }
        if seen.len() == SUBTABLES {
            break;
        }
        seen.push(offset);
        let Some(table) = usize::try_from(offset).ok().and_then(|at| cmap.get(at..)) else { continue };
        match be16(table, 0) {
            Some(4) => format4(table, &mut ranges),
            Some(12) => format12(table, &mut ranges),
            _ => continue,
        }
        found = true;
        merge(&mut ranges);
    }
    found.then(|| encode(&ranges))
}

fn push(ranges: &mut Vec<(u32, u32)>, first: u32, last: u32) {
    if first > last {
        return;
    }
    match ranges.last_mut() {
        Some(previous) if previous.1.checked_add(1) == Some(first) => previous.1 = last,
        _ => ranges.push((first, last)),
    }
}

/// Segment mapping to delta values. Segments are sorted by end code, so code points already read
/// are skipped, which bounds the work whatever the segments claim.
fn format4(table: &[u8], ranges: &mut Vec<(u32, u32)>) {
    let Some(declared) = be16(table, 2) else { return };
    let table = table.get(..usize::from(declared)).unwrap_or(table);
    let Some(segments) = be16(table, 6).map(|doubled| usize::from(doubled / 2)) else { return };
    let mut next = 0u32;
    for segment in 0..segments {
        let (end, start) = (be16(table, 14 + 2 * segment), be16(table, 16 + 2 * segments + 2 * segment));
        let (delta, offset) = (be16(table, 16 + 4 * segments + 2 * segment), be16(table, 16 + 6 * segments + 2 * segment));
        let (Some(end), Some(start), Some(delta), Some(offset)) = (end, start, delta, offset) else { return };
        let (end, start) = (u32::from(end), u32::from(start));
        let first = start.max(next);
        if first > end {
            continue;
        }
        next = end + 1;
        if offset == 0 {
            // The glyph is `c + delta` modulo 65536, so exactly one code point maps to glyph 0.
            let unmapped = u32::from(delta.wrapping_neg());
            if (first..=end).contains(&unmapped) {
                if unmapped > first {
                    push(ranges, first, unmapped - 1);
                }
                push(ranges, unmapped + 1, end);
            } else {
                push(ranges, first, end);
            }
        } else {
            let glyphs = 16 + 6 * segments + 2 * segment + usize::from(offset);
            for c in first..=end {
                let glyph = usize::try_from(c - start).ok().and_then(|i| be16(table, glyphs + 2 * i));
                if glyph.is_some_and(|glyph| glyph != 0 && glyph.wrapping_add(delta) != 0) {
                    push(ranges, c, c);
                }
            }
        }
    }
}

/// Segmented coverage: groups of `(first code point, last code point, first glyph)`.
fn format12(table: &[u8], ranges: &mut Vec<(u32, u32)>) {
    let Some(count) = be32(table, 12) else { return };
    let Some(groups) = table.get(16..) else { return };
    let mut next = 0u32;
    for group in groups.chunks_exact(12).take(usize::try_from(count).unwrap_or(usize::MAX)) {
        let (Some(start), Some(end), Some(glyph)) = (be32(group, 0), be32(group, 4), be32(group, 8)) else { return };
        let end = end.min(LAST);
        let mut first = start.max(next);
        if first > end {
            continue;
        }
        next = end + 1;
        if glyph == 0 && first == start {
            first += 1;
        }
        push(ranges, first, end);
    }
}

/// Sort ranges and join those that overlap or touch.
fn merge(ranges: &mut Vec<(u32, u32)>) {
    ranges.sort_unstable();
    ranges.dedup_by(|next, kept| {
        let joins = next.0 <= kept.1.saturating_add(1);
        if joins {
            kept.1 = kept.1.max(next.1);
        }
        joins
    });
}

/// Encode inclusive ranges of code points, sorted by start. Overlapping ranges are joined.
#[must_use]
pub fn encode(ranges: &[(u32, u32)]) -> Vec<u8> {
    let mut joined: Vec<(u32, u32)> =
        ranges.iter().filter(|(first, last)| first <= last && *first <= LAST).map(|&(first, last)| (first, last.min(LAST))).collect();
    merge(&mut joined);
    let mut stream = Vec::with_capacity(joined.len() * 2);
    let mut index = Vec::new();
    let mut base = 0;
    for (n, &(first, last)) in joined.iter().enumerate() {
        if joined.len() > BLOCK && n % BLOCK == 0 {
            put24(&mut index, first);
            // At most 557 056 disjoint ranges of 6 bytes each, far below 24 bits.
            put24(&mut index, u32::try_from(stream.len()).unwrap_or(u32::MAX));
        }
        put_number(&mut stream, first - base);
        put_number(&mut stream, last - first);
        base = last + 1;
    }
    if index.is_empty() {
        return stream;
    }
    let mut out = Vec::with_capacity(MARK.len() + 3 + index.len() + stream.len());
    out.extend_from_slice(&MARK);
    put24(&mut out, u32::try_from(index.len() / ENTRY).unwrap_or(u32::MAX));
    out.extend_from_slice(&index);
    out.extend_from_slice(&stream);
    out
}

/// Whether the encoded set holds `c`. Damaged data holds nothing past the damage.
#[must_use]
pub fn contains(coverage: &[u8], c: char) -> bool {
    lookup(coverage, u32::from(c)).unwrap_or(false)
}

fn lookup(coverage: &[u8], c: u32) -> Option<bool> {
    let (mut stream, mut start_at) = (coverage, None);
    if coverage.starts_with(&MARK) {
        let blocks = usize::try_from(get24(coverage, 2)?).ok()?;
        let (index, rest) = coverage.get(5..)?.split_at_checked(blocks.checked_mul(ENTRY)?)?;
        // The number of blocks that begin at or before `c`.
        let (mut low, mut high) = (0, blocks);
        while low < high {
            let middle = low + (high - low) / 2;
            if get24(index, middle * ENTRY)? <= c {
                low = middle + 1;
            } else {
                high = middle;
            }
        }
        let Some(block) = low.checked_sub(1) else { return Some(false) };
        start_at = Some(get24(index, block * ENTRY)?);
        stream = rest.get(usize::try_from(get24(index, block * ENTRY + 3)?).ok()?..)?;
    }
    let mut base = 0u32;
    loop {
        let (gap, length) = (number(&mut stream)?, number(&mut stream)?);
        // The first range of a block takes its start from the index, not from its gap.
        let first = match start_at.take() {
            Some(first) => first,
            None => base.checked_add(gap)?,
        };
        if c < first {
            return Some(false);
        }
        let last = first.checked_add(length)?;
        if c <= last {
            return Some(true);
        }
        base = last.checked_add(1)?;
    }
}

fn put_number(out: &mut Vec<u8>, mut value: u32) {
    while value >= 0x80 {
        out.push(value.to_le_bytes()[0] | 0x80);
        value >>= 7;
    }
    out.push(value.to_le_bytes()[0]);
}

#[inline]
fn number(data: &mut &[u8]) -> Option<u32> {
    let mut value = 0u64;
    for shift in [0, 7, 14, 21, 28] {
        let (&byte, rest) = data.split_first()?;
        *data = rest;
        value |= u64::from(byte & 0x7f) << shift;
        if byte < 0x80 {
            return u32::try_from(value).ok();
        }
    }
    None
}

fn put24(out: &mut Vec<u8>, value: u32) {
    out.extend_from_slice(value.to_le_bytes().first_chunk::<3>().unwrap_or(&[0; 3]));
}

fn get24(data: &[u8], at: usize) -> Option<u32> {
    let [a, b, c] = *data.get(at..)?.first_chunk::<3>()?;
    Some(u32::from_le_bytes([a, b, c, 0]))
}

fn be16(data: &[u8], at: usize) -> Option<u16> {
    Some(u16::from_be_bytes(*data.get(at..)?.first_chunk()?))
}

fn be32(data: &[u8], at: usize) -> Option<u32> {
    Some(u32::from_be_bytes(*data.get(at..)?.first_chunk()?))
}
