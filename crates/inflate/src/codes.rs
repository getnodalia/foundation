use super::{Bits, Error};
use std::io::Read;

const LOOK: u8 = 9;
const ENTRIES: usize = 1 << LOOK;
// Two short codes plus the longest length and distance extensions.
pub(super) const MATCH_BITS: u8 = 2 * LOOK + 5 + 13;

// Canonical prefix codes are contiguous within each bit width. Store
// symbols by length and then by symbol number, without a 32K lookup table.
pub(super) struct Tree {
    // Each entry packs a base, an extra-bit count and a code width. A zero
    // entry needs the canonical decoder (a long or invalid code).
    short: [u32; ENTRIES],
    counts: [u16; 16],
    symbols: [u16; 288],
    depth: usize,
    shortest: u8,
    pub(super) long_literal: Option<u8>,
}

#[derive(Clone, Copy)]
enum Alphabet {
    Lengths,
    Literals,
    Distances,
}

// RFC 1951 §3.2.5. Both paths use the same bases and extension widths.
pub(super) fn length_base(token: u16) -> (u16, u8) {
    let n = token - 257;
    match n {
        0..=7 => (n + 3, 0),
        28 => (258, 0),
        _ => {
            let extra = (n / 4 - 1) as u8;
            (3 + ((4 + n % 4) << extra), extra)
        }
    }
}

pub(super) fn distance_base(code: u16) -> (u16, u8) {
    if code <= 3 {
        return (code + 1, 0);
    }
    let extra = (code / 2 - 1) as u8;
    (1 + ((2 + code % 2) << extra), extra)
}

impl Alphabet {
    // Pack the bases once per alphabet. Keep 0..=256 for literals and
    // end-of-block, so lengths start at 256 + 3. Reserved codes stay zero.
    fn entry(self, symbol: u16, width: usize) -> u32 {
        let (base, extra) = match (self, symbol) {
            (Self::Literals, 0..=256) => (symbol, 0),
            (Self::Literals, 257..=285) => {
                let (base, extra) = length_base(symbol);
                (256 + base, extra)
            }
            (Self::Distances, 0..=29) => distance_base(symbol),
            _ => return 0,
        };
        (u32::from(base) << 8) | (u32::from(extra) << 4) | width as u32
    }
}

impl Tree {
    fn new(widths: &[u8], alphabet: Alphabet) -> Result<Self, Error> {
        let mut tree = Self { short: [0; ENTRIES], counts: [0; 16], symbols: [0; 288], depth: 0, shortest: 16, long_literal: None };
        for &width in widths {
            let width = usize::from(width);
            if width > 0 {
                *tree.counts.get_mut(width).ok_or(Error::Invalid)? += 1;
                tree.depth = tree.depth.max(width);
                tree.shortest = tree.shortest.min(width as u8);
            }
        }
        let mut slots = 1usize;
        let mut offsets = [0; 16];
        let mut used = 0usize;
        for (next, &count) in offsets.iter_mut().zip(&tree.counts).skip(1) {
            *next = used;
            used += usize::from(count);
            slots = (slots * 2).checked_sub(count.into()).ok_or(Error::Invalid)?;
        }
        let empty = tree.depth == 0 && matches!(alphabet, Alphabet::Distances);
        let single = tree.depth == 1 && !matches!(alphabet, Alphabet::Lengths);
        if slots != 0 && !empty && !single {
            return Err(Error::Invalid);
        }
        for (symbol, &width) in widths.iter().enumerate() {
            if width != 0 {
                let at = &mut offsets[usize::from(width)];
                *tree.symbols.get_mut(*at).ok_or(Error::Invalid)? = symbol as u16;
                *at += 1;
            }
        }
        if matches!(alphabet, Alphabet::Lengths) {
            return Ok(tree);
        }
        // A common near-uniform alphabet uses eight bits for every
        // literal except one. Its two nine-bit codes (the missing
        // literal and end-of-block) both start with eight one bits.
        if matches!(alphabet, Alphabet::Literals) && widths.len() == 257 && tree.counts[8] == 255 && widths[256] == 9 && tree.counts[9] == 2 {
            tree.long_literal = widths[..256].iter().position(|&w| w == 9).map(|i| i as u8);
        }
        // Enumerate in canonical order, with the first bit of each
        // code in the low bit, as it occurs in the DEFLATE byte stream.
        let mut code = 0u16;
        let mut index = 0;
        for width in 1..=tree.depth.min(usize::from(LOOK)) {
            code <<= 1;
            for _ in 0..tree.counts[width] {
                let key = usize::from(code.reverse_bits() >> (16 - width));
                let packed = alphabet.entry(tree.symbols[index], width);
                for slot in tree.short[key..].iter_mut().step_by(1 << width) {
                    *slot = packed;
                }
                index += 1;
                code += 1;
            }
        }
        Ok(tree)
    }

    // Nearly uniform alphabets (noisy images and already compressed data)
    // can provide four literals without serial shifts. Only consume when
    // all four entries are eight-bit literals, never a length or end code.
    #[inline]
    pub(super) fn quad(&self, word: u64) -> Option<[u8; 4]> {
        if self.counts[8] < 200 {
            return None;
        }
        let get = |at: u32| self.short[(word >> at) as usize & (ENTRIES - 1)];
        let entries = [get(0), get(8), get(16), get(24)];
        if entries.iter().all(|&v| v & !0xff00 == 8) { Some(entries.map(|v| (v >> 8) as u8)) } else { None }
    }

    #[inline]
    pub(super) fn peek(&self, word: u64) -> Option<(usize, u8)> {
        let entry = self.short[word as usize & (ENTRIES - 1)];
        let width = (entry & 15) as u8;
        let extra = (entry >> 4 & 15) as u8;
        let value = (entry >> 8) as usize + ((word >> width) as usize & ((1 << extra) - 1));
        (entry != 0).then_some((value, width + extra))
    }

    pub(super) fn symbol<R: Read>(&self, bits: &mut Bits<R>) -> Result<u16, Error> {
        let mut skip = 0;
        if self.depth == 0 {
            return Err(Error::Invalid);
        }
        // Every symbol requires at least this many bits. Read them together
        // without looking into the next record, even on a short final code.
        let first = self.shortest;
        let mut offset = usize::from(bits.take(first)?.reverse_bits() >> (16 - first));
        for len in usize::from(first)..=self.depth {
            let count = usize::from(self.counts[len]);
            if offset < count {
                return Ok(self.symbols[skip + offset]);
            }
            if len == self.depth {
                break;
            }
            skip += count;
            offset = 2 * (offset - count) + usize::from(bits.take(1)?);
        }
        Err(Error::Invalid)
    }
}

pub(super) fn fixed() -> Result<(Tree, Tree), Error> {
    let mut widths = [8; 288];
    widths[144..256].fill(9);
    widths[256..280].fill(7);
    Ok((Tree::new(&widths, Alphabet::Literals)?, Tree::new(&[5; 32], Alphabet::Distances)?))
}

pub(super) fn dynamic<R: Read>(bits: &mut Bits<R>) -> Result<(Tree, Tree), Error> {
    const ORDER: [usize; 19] = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
    let nl = 257 + usize::from(bits.take(5)?);
    let nd = 1 + usize::from(bits.take(5)?);
    let nc = 4 + usize::from(bits.take(4)?);
    if nl > 286 {
        return Err(Error::Invalid);
    }
    let mut widths = [0; 19];
    for &index in &ORDER[..nc] {
        widths[index] = bits.take(3)? as u8;
    }
    let lengths = Tree::new(&widths, Alphabet::Lengths)?;
    let mut codes = [0u8; 286 + 32];
    let mut at = 0;
    while at < nl + nd {
        let (width, repeat) = match lengths.symbol(bits)? {
            v @ 0..=15 => (v as u8, 1),
            16 if at > 0 => (codes[at - 1], 3 + usize::from(bits.take(2)?)),
            17 => (0, 3 + usize::from(bits.take(3)?)),
            18 => (0, 11 + usize::from(bits.take(7)?)),
            _ => return Err(Error::Invalid),
        };
        if repeat > nl + nd - at {
            return Err(Error::Invalid);
        }
        codes[at..at + repeat].fill(width);
        at += repeat;
    }
    if codes[256] == 0 {
        return Err(Error::Invalid);
    }
    Ok((Tree::new(&codes[..nl], Alphabet::Literals)?, Tree::new(&codes[nl..nl + nd], Alphabet::Distances)?))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn four_literals_require_eight_bits_each_and_never_consume_control_codes() -> Result<(), Error> {
        // 255 byte codes and two nine-bit symbols sharing the last prefix.
        let mut lengths = [8; 257];
        lengths[255..].fill(9);
        let tree = Tree::new(&lengths, Alphabet::Literals)?;
        for i in 0..=254u8 {
            let bytes = [i, 0, 254, i];
            let encoded = u32::from_le_bytes(bytes.map(u8::reverse_bits));
            for next in [0, 1] {
                assert_eq!(tree.quad(u64::from(encoded) | (next << 32)), Some(bytes));
            }
        }
        // Give the end marker and one length the same width as the literals.
        let mut control = [8; 258];
        control[254..256].fill(0);
        let control = Tree::new(&control, Alphabet::Literals)?;
        for i in 0..4 {
            assert_eq!(tree.quad(255 << (8 * i)), None);
            for symbol in [254u8, 255] {
                assert_eq!(control.quad(u64::from(symbol.reverse_bits()) << (8 * i)), None);
            }
        }
        Ok(())
    }

    #[test]
    fn short_literal_batches_leave_the_long_code_intact() -> Result<(), Error> {
        use super::super::Output;
        use std::io::{BufRead, BufReader};
        let dist = Tree::new(&[1], Alphabet::Distances)?;
        for gap in [0u8, 1, 128, 254, 255] {
            let mut widths = [8; 257];
            widths[usize::from(gap)] = 9;
            widths[256] = 9;
            let tree = Tree::new(&widths, Alphabet::Literals)?;
            for left in 0..8 {
                // Thirty-two short symbols, then the end marker and padding.
                let ranks = std::array::from_fn::<u8, 32, _>(|i| ((i * 73 + left as usize) % 255) as u8);
                let mut wire = ranks.map(u8::reverse_bits).to_vec();
                wire.extend_from_slice(&[255, 1, 0, 0, 0, 0, 0, 0, 0]);
                let bytes: Vec<_> = wire.windows(2).map(|p| (u16::from_le_bytes([p[0], p[1]]) >> left) as u8).collect();
                let mut bits = Bits { input: BufReader::new(&bytes[..]), word: u32::from(wire[0]) & ((1 << left) - 1), left };
                bits.input.fill_buf()?;
                let mut out = Output { data: vec![], limit: 48, prefix: false, window: 32768 };
                out.buffered(&mut bits, &tree, &dist, 48)?;
                assert_eq!(out.data, ranks.map(|v| v + u8::from(v >= gap)));
                assert_eq!(bits.left, left);
                assert_eq!(tree.symbol(&mut bits)?, 256);
            }
        }
        Ok(())
    }

    #[test]
    fn repeated_matches_stop_before_end_and_respect_the_prefix() -> Result<(), Error> {
        use super::super::Output;
        use std::io::{BufRead, BufReader};
        let mut widths = [0; 286];
        widths[256] = 1;
        widths[285] = 1;
        let lit = Tree::new(&widths, Alphabet::Literals)?;
        let dist = Tree::new(&[1], Alphabet::Distances)?;
        // 60 pairs of (258 bytes, distance one), then an end code.
        let mut input = [0x55u8; 16];
        input[15] = 0xac;
        let full = 1 + 60 * 258;
        for limit in [515, 516, 517, 518, 4096, full - 1, full] {
            let mut bits = Bits { input: BufReader::new(&input[..]), word: 0, left: 0 };
            bits.input.fill_buf()?;
            let mut out = Output { data: vec![37], limit, prefix: limit != full, window: 32768 };
            out.compressed(&mut bits, &lit, &dist)?;
            assert_eq!(out.data, vec![37; limit]);
            if limit == full {
                assert_eq!(bits.take(7)?, 0x56);
            }
        }
        Ok(())
    }

    #[test]
    fn tree_rules() {
        assert!(Tree::new(&[1, 1, 1], Alphabet::Literals).is_err());
        assert!(Tree::new(&[2, 2], Alphabet::Literals).is_err());
        assert!(Tree::new(&[1], Alphabet::Lengths).is_err());
        assert!(Tree::new(&[1], Alphabet::Literals).is_ok());
        assert!(Tree::new(&[0], Alphabet::Distances).is_ok());
        assert!(Tree::new(&[0], Alphabet::Literals).is_err());
    }

    #[test]
    fn short_codes_preserve_reserved_values_and_extensions() -> Result<(), Error> {
        let (lit, dist) = fixed()?;
        // Compare every index with the full decoder at both extremes of
        // the remaining bits, including the longest distance extensions.
        for key in 0..ENTRIES {
            for high in [0u64, u64::MAX << LOOK] {
                let word = high | key as u64;
                let input = || Bits { input: std::io::BufReader::new(std::io::empty()), word: word as u32, left: 32 };
                let mut bits = input();
                let value = match lit.symbol(&mut bits)? {
                    byte @ 0..=256 => Some(usize::from(byte)),
                    token @ 257..=285 => {
                        let (base, extra) = length_base(token);
                        Some(256 + usize::from(base + bits.take(extra)?))
                    }
                    _ => None,
                };
                assert_eq!(lit.peek(word), value.map(|v| (v, 32 - bits.left)));
                let mut bits = input();
                let code = dist.symbol(&mut bits)?;
                if code < 30 {
                    let (base, extra) = distance_base(code);
                    let value = usize::from(base + bits.take(extra)?);
                    assert_eq!(dist.peek(word), Some((value, 32 - bits.left)));
                } else {
                    assert_eq!(dist.peek(word), None);
                }
            }
        }
        // A complete tree with two codes one bit beyond the lookup.
        let long = Tree::new(&[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10], Alphabet::Literals)?;
        assert_eq!(long.peek(0x1ff), None);
        Ok(())
    }

    #[test]
    fn fixed_symbols_consume_only_their_own_bits() -> Result<(), Error> {
        let (lit, dist) = fixed()?;
        // RFC 1951 section 3.2.6. A second code may already be buffered.
        for value in 0u16..288 {
            let (code, len) = match value {
                0..=143 => (48 + value, 8),
                144..=255 => (400 + value - 144, 9),
                256..=279 => (value - 256, 7),
                _ => (192 + value - 280, 8),
            };
            for following in 0u16..32 {
                let both = (code << 5) | following;
                let word = u32::from(both.reverse_bits() >> (16 - len - 5));
                let mut bits = Bits { input: std::io::BufReader::new(std::io::empty()), word, left: len + 5 };
                assert_eq!(lit.symbol(&mut bits)?, value);
                assert_eq!(bits.left, 5);
                assert_eq!(dist.symbol(&mut bits)?, following);
                assert_eq!(bits.left, 0);
            }
        }
        let empty = Tree::new(&[0], Alphabet::Distances)?;
        let mut bits = Bits { input: std::io::BufReader::new(std::io::empty()), word: 1, left: 1 };
        assert!(matches!(empty.symbol(&mut bits), Err(Error::Invalid)));
        assert_eq!(bits.left, 1);
        Ok(())
    }
}
