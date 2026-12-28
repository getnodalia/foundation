use super::{Bits, Error};
use std::io::Read;

// Canonical prefix codes are contiguous within each bit width. Store
// symbols by length and then by symbol number, without a 32K lookup table.
pub(super) struct Tree {
    counts: [u16; 16],
    symbols: [u16; 288],
    depth: usize,
}

enum Alphabet {
    Lengths,
    Literals,
    Distances,
}

impl Tree {
    fn new(widths: &[u8], alphabet: Alphabet) -> Result<Self, Error> {
        let mut tree = Self { counts: [0; 16], symbols: [0; 288], depth: 0 };
        for &width in widths {
            let width = usize::from(width);
            if width > 0 {
                *tree.counts.get_mut(width).ok_or(Error::Invalid)? += 1;
                tree.depth = tree.depth.max(width);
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
        Ok(tree)
    }

    pub(super) fn symbol<R: Read>(&self, bits: &mut Bits<R>) -> Result<u16, Error> {
        let mut skip = 0;
        let mut offset = 0;
        for len in 1..=self.depth {
            offset = 2 * offset + usize::from(bits.take(1)?);
            let count = usize::from(self.counts[len]);
            if offset < count {
                return Ok(self.symbols[skip + offset]);
            }
            skip += count;
            offset -= count;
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
    fn tree_rules() {
        assert!(Tree::new(&[1, 1, 1], Alphabet::Literals).is_err());
        assert!(Tree::new(&[2, 2], Alphabet::Literals).is_err());
        assert!(Tree::new(&[1], Alphabet::Lengths).is_err());
        assert!(Tree::new(&[1], Alphabet::Literals).is_ok());
        assert!(Tree::new(&[0], Alphabet::Distances).is_ok());
        assert!(Tree::new(&[0], Alphabet::Literals).is_err());
    }
}
