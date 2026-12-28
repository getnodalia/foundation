//! Canonical, length-limited prefix codes for the three DEFLATE alphabets.

use std::cmp::Reverse;
use std::collections::BinaryHeap;

use super::Bits;

pub(super) struct Tree {
    pub(super) lengths: Vec<u8>,
    codes: Vec<u32>,
}

impl Tree {
    pub(super) fn from_lengths(lengths: Vec<u8>) -> Self {
        let mut codes = vec![0; lengths.len()];
        let mut next = 0;
        for width in 1..=15 {
            next <<= 1;
            for (slot, &len) in codes.iter_mut().zip(&lengths) {
                if len == width {
                    *slot = next;
                    next += 1;
                }
            }
        }
        Self { lengths, codes }
    }

    pub(super) fn build(freq: &[u32], max: u8) -> Self {
        let mut weights = freq.to_vec();
        // Keep the alphabet complete, even for an all-literal block.
        let mut missing = 2usize.saturating_sub(weights.iter().filter(|&&w| w != 0).count());
        for v in &mut weights {
            if missing != 0 && *v == 0 {
                *v = 1;
                missing -= 1;
            }
        }
        loop {
            let mut queue = BinaryHeap::new();
            for (symbol, &weight) in weights.iter().enumerate() {
                if weight != 0 {
                    queue.push(Reverse((weight, symbol)));
                }
            }
            // A stable tie-break by node number makes bytes independent of the platform.
            let mut links = Vec::new();
            while let (Some(Reverse((a, left))), Some(Reverse((b, right)))) = (queue.pop(), queue.pop()) {
                queue.push(Reverse((a + b, weights.len() + links.len())));
                links.push((left, right));
            }
            let mut lengths = vec![0u8; weights.len() + links.len()];
            for (i, &(left, right)) in links.iter().enumerate().rev() {
                let depth = lengths[weights.len() + i] + 1;
                lengths[left] = depth;
                lengths[right] = depth;
            }
            lengths.truncate(weights.len());
            if lengths.iter().all(|&n| n <= max) {
                while lengths.last() == Some(&0) {
                    lengths.pop();
                }
                return Self::from_lengths(lengths);
            }
            // Move towards equal weights only if the unconstrained optimum
            // exceeds the format's limit. No nonzero frequency disappears.
            for w in &mut weights {
                *w = w.div_ceil(2);
            }
        }
    }

    pub(super) fn emit(&self, out: &mut Bits<'_>, symbol: usize) {
        out.code(self.codes[symbol], self.lengths[symbol].into());
    }

    pub(super) fn cost(&self, freq: &[u32]) -> usize {
        self.lengths.iter().zip(freq).map(|(&n, &f)| usize::from(n) * f as usize).sum()
    }
}

// Order specified by RFC 1951 section 3.2.7.
const ORDER: [usize; 19] = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];

struct Run {
    symbol: usize,
    value: u32,
    bits: u32,
}

fn describe(widths: &[u8]) -> Vec<Run> {
    let mut runs = Vec::new();
    for group in widths.chunk_by(|a, b| a == b) {
        let symbol = usize::from(group[0]);
        let mut n = group.len();
        if symbol == 0 {
            while n >= 11 {
                let take = n.min(138);
                runs.push(Run { symbol: 18, value: (take - 11) as u32, bits: 7 });
                n -= take;
            }
            if n >= 3 {
                runs.push(Run { symbol: 17, value: (n - 3) as u32, bits: 3 });
                n = 0;
            }
        } else {
            runs.push(Run { symbol, value: 0, bits: 0 });
            n -= 1;
            while n >= 3 {
                let take = n.min(6);
                runs.push(Run { symbol: 16, value: (take - 3) as u32, bits: 2 });
                n -= take;
            }
        }
        runs.extend((0..n).map(|_| Run { symbol, value: 0, bits: 0 }));
    }
    runs
}

pub(super) struct Header {
    tree: Tree,
    runs: Vec<Run>,
    used: usize,
    pub(super) cost: usize,
}

impl Header {
    pub(super) fn new(literal: &Tree, distance: &Tree) -> Self {
        let runs = describe(&[literal.lengths.as_slice(), distance.lengths.as_slice()].concat());
        let mut freq = [0; 19];
        let mut extra = 0;
        for run in &runs {
            freq[run.symbol] += 1;
            extra += run.bits as usize;
        }
        let tree = Tree::build(&freq, 7);
        let used = ORDER.iter().rposition(|&i| tree.lengths.get(i).is_some_and(|&n| n > 0)).map_or(4, |i| (i + 1).max(4));
        let cost = 14 + used * 3 + tree.cost(&freq) + extra;
        Self { tree, runs, used, cost }
    }

    pub(super) fn write(&self, bits: &mut Bits<'_>, literal: &Tree, distance: &Tree) {
        bits.put((literal.lengths.len() - 257) as u32, 5);
        bits.put((distance.lengths.len() - 1) as u32, 5);
        bits.put((self.used - 4) as u32, 4);
        for &i in &ORDER[..self.used] {
            bits.put(self.tree.lengths.get(i).copied().unwrap_or(0).into(), 3);
        }
        for run in &self.runs {
            self.tree.emit(bits, run.symbol);
            bits.put(run.value, run.bits);
        }
    }
}
