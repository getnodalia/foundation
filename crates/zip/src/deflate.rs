//! DEFLATE blocks with a bounded 32 KiB match search, one-position
//! lookahead and a choice of stored, fixed or dynamic coding.

mod huffman;
use std::sync::OnceLock;

use huffman::{Header, Tree};

pub(super) const BLOCK: usize = 256 << 10;

pub(super) struct Bits<'a> {
    pub(super) out: &'a mut Vec<u8>,
    pending: u32,
    used: u32,
}

impl<'a> Bits<'a> {
    pub(super) fn new(out: &'a mut Vec<u8>) -> Self {
        Self { out, pending: 0, used: 0 }
    }

    pub(super) fn align(&mut self) {
        if self.used != 0 {
            self.out.push(self.pending as u8);
            self.pending = 0;
            self.used = 0;
        }
    }

    fn put(&mut self, value: u32, count: u32) {
        self.pending |= (value & ((1 << count) - 1)) << self.used;
        self.used += count;
        while self.used >= 8 {
            self.out.push(self.pending as u8);
            self.pending >>= 8;
            self.used -= 8;
        }
    }

    fn code(&mut self, value: u32, count: u32) {
        self.put(value.reverse_bits() >> (32 - count), count);
    }
}

const WINDOW: usize = 32768;

struct History {
    latest: Vec<usize>,
    back: Vec<u16>,
}

impl History {
    fn new(size: usize) -> Self {
        let n = size.clamp(16, WINDOW).next_power_of_two();
        Self { latest: vec![usize::MAX; n], back: vec![0; n] }
    }

    // Only three-byte prefixes enter the chain. Zero denotes end of chain.
    fn insert(&mut self, data: &[u8], at: usize) -> usize {
        if data.len() - at < 3 {
            return 0;
        }
        let key = u32::from_le_bytes([data[at], data[at + 1], data[at + 2], 0]).wrapping_mul(0x9e37_79b1);
        let bucket = (key >> (32 - self.latest.len().ilog2())) as usize;
        let old = std::mem::replace(&mut self.latest[bucket], at);
        let delta = at.wrapping_sub(old);
        let distance = if old != usize::MAX && delta <= WINDOW { delta } else { 0 };
        let slot = at & (self.back.len() - 1);
        self.back[slot] = distance as u16;
        distance
    }

    fn best(&mut self, data: &[u8], at: usize, depth: usize) -> (usize, usize) {
        let mut distance = self.insert(data, at);
        let mut best = (2, 0);
        let max = (data.len() - at).min(258);
        for _ in 0..depth {
            if distance == 0 || distance > WINDOW || distance > at {
                break;
            }
            let start = at - distance;
            if data[start + best.0] == data[at + best.0] {
                let mut n = 0;
                while n < max && data[start + n] == data[at + n] {
                    n += 1;
                }
                if n > best.0 && (n > 3 || distance <= 4096) {
                    best = (n, distance);
                    if n == max {
                        break;
                    }
                }
            }
            let back = self.back[start & (self.back.len() - 1)];
            if back == 0 || distance == WINDOW {
                break;
            }
            distance += usize::from(back);
        }
        best
    }
}

fn length_code(length: u32) -> (usize, u32) {
    match length {
        3..=10 => (257 + length as usize - 3, 0),
        258 => (285, 0),
        _ => {
            let v = length - 3;
            let bits = v.ilog2() - 2;
            (257 + (bits * 4 + (v >> bits)) as usize, bits)
        }
    }
}

fn distance_code(distance: u32) -> (usize, u32) {
    let v = distance - 1;
    let bits = if v < 4 { 0 } else { v.ilog2() - 1 };
    ((bits * 2 + (v >> bits)) as usize, bits)
}

struct Parse {
    // A zero distance stores a literal. Otherwise the pair is a length and distance.
    items: Vec<(u16, u16)>,
    literal: [u32; 286],
    distance: [u32; 30],
    extra: usize,
}

impl Parse {
    fn new(data: &[u8], level: u8) -> Self {
        let depth = 1 << level;
        let mut history = History::new(data.len());
        let mut result = Self { items: Vec::with_capacity(data.len().min(4096)), literal: [0; 286], distance: [0; 30], extra: 0 };
        let mut at = 0;
        let mut next = None;
        while at < data.len() {
            let (len, dist) = next.take().unwrap_or_else(|| history.best(data, at, depth));
            let look = dist != 0 && level >= 4 && len < depth.min(258);
            if look {
                let candidate = history.best(data, at + 1, depth);
                if candidate.0 > len {
                    next = Some(candidate);
                }
            }
            if dist == 0 || next.is_some() {
                result.items.push((data[at].into(), 0));
                result.literal[usize::from(data[at])] += 1;
                at += 1;
            } else {
                let (l, a) = length_code(len as u32);
                let (d, b) = distance_code(dist as u32);
                result.items.push((len as u16, dist as u16));
                result.literal[l] += 1;
                result.distance[d] += 1;
                result.extra += (a + b) as usize;
                for i in at + 1 + usize::from(look)..at + len {
                    history.insert(data, i);
                }
                at += len;
            }
        }
        result.literal[256] = 1;
        result
    }

    fn cost(&self, lit: &Tree, dist: &Tree) -> usize {
        lit.cost(&self.literal) + dist.cost(&self.distance) + self.extra
    }

    fn write(&self, bits: &mut Bits<'_>, literal: &Tree, distance: &Tree) {
        for &(value, back) in &self.items {
            if back == 0 {
                literal.emit(bits, value.into());
            } else {
                let (l, a) = length_code(value.into());
                let (d, b) = distance_code(back.into());
                literal.emit(bits, l);
                bits.put(u32::from(value) - 3, a);
                distance.emit(bits, d);
                bits.put(u32::from(back) - 1, b);
            }
        }
        literal.emit(bits, 256);
    }
}

fn fixed() -> &'static (Tree, Tree) {
    static TABLES: OnceLock<(Tree, Tree)> = OnceLock::new();
    TABLES.get_or_init(|| {
        let mut sizes = vec![8; 288];
        sizes[144..256].fill(9);
        sizes[256..280].fill(7);
        (Tree::from_lengths(sizes), Tree::from_lengths(vec![5; 32]))
    })
}

fn stored(bits: &mut Bits<'_>, data: &[u8], last: bool) {
    let mut blocks = data.chunks(usize::from(u16::MAX)).peekable();
    while let Some(block) = blocks.next() {
        let len = block.len() as u16;
        bits.put(u32::from(last && blocks.peek().is_none()), 3);
        bits.align();
        bits.out.extend_from_slice(&len.to_le_bytes());
        bits.out.extend_from_slice(&(!len).to_le_bytes());
        bits.out.extend_from_slice(block);
    }
}

pub(super) fn block(bits: &mut Bits<'_>, data: &[u8], level: u8, last: bool) {
    if level == 0 && !data.is_empty() {
        return stored(bits, data, last);
    }
    let parsed = Parse::new(data, level);
    let (fixed_lit, fixed_dist) = fixed();
    let mut cost = parsed.cost(fixed_lit, fixed_dist);
    let mut dynamic = None;
    if data.len() >= 256 {
        let lit = Tree::build(&parsed.literal, 15);
        let dist = Tree::build(&parsed.distance, 15);
        let header = Header::new(&lit, &dist);
        let with_header = header.cost + parsed.cost(&lit, &dist);
        if with_header < cost {
            cost = with_header;
            dynamic = Some((lit, dist, header));
        }
    }
    let chunks = data.len().div_ceil(usize::from(u16::MAX));
    let compressed = (bits.used as usize + 3 + cost).div_ceil(8);
    let raw = (bits.used as usize + 3).div_ceil(8) + chunks * 5 + data.len() - 1;
    if !data.is_empty() && compressed > raw {
        stored(bits, data, last);
    } else if let Some((lit, dist, header)) = dynamic {
        bits.put(u32::from(last) | 4, 3);
        header.write(bits, &lit, &dist);
        parsed.write(bits, &lit, &dist);
    } else {
        bits.put(u32::from(last) | 2, 3);
        parsed.write(bits, fixed_lit, fixed_dist);
    }
}
