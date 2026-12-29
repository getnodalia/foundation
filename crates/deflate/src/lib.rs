//! DEFLATE blocks with a bounded 32 KiB match search, one-position
//! lookahead and a choice of stored, fixed or dynamic coding.

mod huffman;
use std::sync::OnceLock;

use huffman::{Header, Tree};

const BLOCK: usize = 256 << 10;

struct Bits<'a> {
    out: &'a mut Vec<u8>,
    pending: u32,
    used: u32,
}

impl Bits<'_> {
    fn align(&mut self) {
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

struct History<const FILTER: bool> {
    latest: Vec<u32>,
    shift: u32,
    seen: Vec<u64>,
    back: Vec<u16>,
}

impl<const FILTER: bool> History<FILTER> {
    fn new(size: usize) -> Self {
        let n = size.clamp(16, WINDOW).next_power_of_two();
        Self { latest: vec![u32::MAX; n], shift: 32 - n.ilog2(), seen: if FILTER { vec![0; n / 2] } else { Vec::new() }, back: vec![0; n] }
    }

    fn key(&self, data: &[u8], at: usize) -> (u32, usize) {
        let key = u32::from_le_bytes([data[at], data[at + 1], data[at + 2], 0]).wrapping_mul(0x9e37_79b1);
        (key, (key >> self.shift) as usize)
    }

    // Only three-byte prefixes enter the chain. Zero denotes end of chain.
    fn insert(&mut self, data: &[u8], at: usize) -> usize {
        if data.len() - at < 3 {
            return 0;
        }
        let (key, bucket) = self.key(data, at);
        // Positions are relative to the current block and its history.
        let old = std::mem::replace(&mut self.latest[bucket], at as u32);
        let delta = at.wrapping_sub(old as usize);
        let distance = if delta <= WINDOW && delta <= at { delta } else { 0 };
        let slot = at & (self.back.len() - 1);
        self.back[slot] = distance as u16;
        if !FILTER {
            return distance;
        }
        // A missing bit proves this prefix has never occurred in the block.
        // Keep all chain links anyway so a later lookup has the same depth.
        let word = (key as usize >> 6) & (self.seen.len() - 1);
        let mask = 1u64 << (key & 63);
        let found = self.seen[word] & mask;
        self.seen[word] |= mask;
        if found == 0 { 0 } else { distance }
    }

    // A distance-one match repeats a single byte. All internal triples have
    // the same bucket and a predecessor exactly one byte away. Set the links
    // together, leaving the two triples crossing the end to normal insertion.
    fn finish_match(&mut self, data: &[u8], mut from: usize, end: usize, distance: usize) {
        if distance == 1 && end - from >= 16 {
            let stop = end - 2;
            self.insert(data, stop - 1);
            let slot = from & (self.back.len() - 1);
            let count = stop - from;
            let first = count.min(self.back.len() - slot);
            self.back[slot..slot + first].fill(1);
            self.back[..count - first].fill(1);
            from = stop;
        } else if end - from >= 96 && (2..=24).contains(&distance) {
            // Every complete triple inside a long overlapping match also
            // occurred one period earlier. Even when two triples hash to
            // the same bucket, their predecessor gaps repeat each period.
            // Start the chain normally, then update bucket heads using the
            // final period and overwrite its temporary gaps with the real
            // ones. Keep wrapping ranges on the scalar path.
            let stop = end - 2;
            let slot = from & (self.back.len() - 1);
            let count = stop - from;
            if slot + count <= self.back.len() {
                for i in from..from + distance {
                    self.insert(data, i);
                }
                for i in stop - distance..stop {
                    self.insert(data, i);
                }
                let links = &mut self.back[slot..slot + count];
                let mut filled = distance;
                while filled < count {
                    let n = filled.min(count - filled);
                    links.copy_within(..n, filled);
                    filled += n;
                }
                from = stop;
            }
        }
        for i in from..end {
            self.insert(data, i);
        }
    }

    // A longer match must include the first mismatching byte. Probe the
    // triple ending there to skip unrelated candidates sharing the initial
    // prefix. Only use triples already inserted, including on overlaps.
    // None keeps the old chain. Some(0) means no longer match exists.
    fn next_longer(&self, data: &[u8], at: usize, len: usize, distance: usize) -> Option<usize> {
        let shift = len - 2;
        if shift > distance {
            return None;
        }
        let pos = at + shift;
        let (_, bucket) = self.key(data, pos);
        let head = self.latest[bucket];
        if head == u32::MAX {
            return Some(0);
        }
        let mut next = pos - head as usize;
        // Bound the extra work to one link. If the bucket is still busy
        // with nearer candidates, stay on the original chain instead.
        if next <= distance {
            let prev = self.back[head as usize & (self.back.len() - 1)];
            if prev == 0 {
                return Some(0);
            }
            next += usize::from(prev);
        }
        (next > distance).then_some(next)
    }

    fn best(&mut self, data: &[u8], at: usize, depth: usize) -> (usize, usize) {
        let mut distance = self.insert(data, at);
        let mut best = (2, 0);
        let mut offset = 0;
        let max = (data.len() - at).min(258);
        for _ in 0..depth {
            if distance == 0 || distance > WINDOW || distance > at {
                break;
            }
            let start = at - distance;
            if data[start + best.0] == data[at + best.0] {
                let n = common_prefix(&data[start..start + max], &data[at..at + max]);
                if n > best.0 && (n > 3 || distance <= 4096) {
                    best = (n, distance);
                    if n == max {
                        break;
                    }
                    if n >= 5
                        && let Some(next) = self.next_longer(data, at, n, distance)
                    {
                        offset = n - 2;
                        distance = next;
                        continue;
                    }
                }
            }
            let back = self.back[(start + offset) & (self.back.len() - 1)];
            if back == 0 || distance == WINDOW {
                break;
            }
            distance += usize::from(back);
        }
        best
    }
}

// Compare unaligned words safely. Little-endian order puts the earliest
// differing byte in the lowest nonzero byte, including on big-endian hosts.
fn common_prefix(left: &[u8], right: &[u8]) -> usize {
    let (a, tail) = left.as_chunks::<8>();
    let (b, rest) = right.as_chunks::<8>();
    for (i, (&x, &y)) in a.iter().zip(b).enumerate() {
        let diff = u64::from_le_bytes(x) ^ u64::from_le_bytes(y);
        if diff != 0 {
            return i * 8 + diff.trailing_zeros() as usize / 8;
        }
    }
    a.len() * 8 + tail.iter().zip(rest).take_while(|(x, y)| x == y).count()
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

// A zero distance stores a literal. Otherwise the pair is a length and distance.
type Item = (u16, u16);

fn parse(data: &[u8], level: u8, prefix: usize) -> Vec<Item> {
    // Broad alphabets often cause long walks through unrelated triples.
    // The sample only chooses a lookup strategy, never a compression level.
    if data.len() >= 8192 {
        let mut alphabet = [false; 256];
        for &b in &data[..512] {
            alphabet[usize::from(b)] = true;
        }
        if alphabet.iter().filter(|&&b| b).count() >= 192 {
            return parse_block::<true>(data, level, prefix);
        }
    }
    parse_block::<false>(data, level, prefix)
}

fn parse_block<const FILTER: bool>(data: &[u8], level: u8, prefix: usize) -> Vec<Item> {
    let depth = 1 << level;
    let mut history = History::<FILTER>::new(data.len());
    let mut result = Vec::with_capacity(data.len().min(4096));
    for i in 0..prefix {
        history.insert(data, i);
    }
    let mut at = prefix;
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
            result.push((data[at].into(), 0));
            at += 1;
        } else {
            result.push((len as u16, dist as u16));
            history.finish_match(data, at + 1 + usize::from(look), at + len, dist);
            at += len;
        }
    }
    result
}

struct Counts {
    literal: [u32; 286],
    distance: [u32; 30],
    extra: usize,
}

impl Counts {
    // Each child includes its own end marker. A merged block needs just one.
    fn combine(&mut self, other: &Self) {
        for (total, n) in self.literal.iter_mut().zip(&other.literal) {
            *total += n;
        }
        self.literal[256] = 1;
        for (total, n) in self.distance.iter_mut().zip(&other.distance) {
            *total += n;
        }
        self.extra += other.extra;
    }
    fn cost(&self, lit: &Tree, dist: &Tree) -> usize {
        lit.cost(&self.literal) + dist.cost(&self.distance) + self.extra
    }

    fn frequencies(items: &[Item]) -> Self {
        let mut stats = Self { literal: [0; 286], distance: [0; 30], extra: 0 };
        for &(value, distance) in items {
            if distance == 0 {
                stats.literal[usize::from(value)] += 1;
            } else {
                let (l, a) = length_code(value.into());
                let (d, b) = distance_code(distance.into());
                stats.literal[l] += 1;
                stats.distance[d] += 1;
                stats.extra += (a + b) as usize;
            }
        }
        stats.literal[256] = 1;
        stats
    }
}

fn write_items(items: &[Item], bits: &mut Bits<'_>, literal: &Tree, distance: &Tree) {
    for &(value, back) in items {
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

struct Tables {
    literal: Tree,
    distance: Tree,
    header: Header,
}

struct Segment<'a> {
    items: &'a [Item],
    tables: Option<Tables>,
    bits: usize,
}

impl<'a> Segment<'a> {
    // Account for the block flags, trees and terminators, not just symbol cost.
    fn new(items: &'a [Item], stats: &Counts, adaptive: bool) -> Self {
        let (lit, dist) = fixed();
        let mut bits = 3 + stats.cost(lit, dist);
        let mut tables = None;
        if adaptive {
            let literal = Tree::build(&stats.literal, 15);
            let distance = Tree::build(&stats.distance, 15);
            let header = Header::new(&literal, &distance);
            let cost = 3 + header.cost + stats.cost(&literal, &distance);
            if cost < bits {
                bits = cost;
                tables = Some(Tables { literal, distance, header });
            }
        }
        Self { bits, items, tables }
    }

    fn emit(self, bits: &mut Bits<'_>, last: bool) {
        if let Some(t) = self.tables {
            bits.put(u32::from(last) | 4, 3);
            t.header.write(bits, &t.literal, &t.distance);
            write_items(self.items, bits, &t.literal, &t.distance);
        } else {
            bits.put(u32::from(last) | 2, 3);
            let (lit, dist) = fixed();
            write_items(self.items, bits, lit, dist);
        }
    }
}

// Compare complete Huffman descriptions at each node, retaining
// the parent on ties. The leaves share one match parse. No boundary can
// split a match or reset its history. At most 128 leaves per input block.
const SPLIT_AT: usize = 4096;

fn partition<'a>(items: &'a [Item], plan: &mut Vec<Segment<'a>>) -> (Counts, usize) {
    let start = plan.len();
    let (counts, split_cost) = if items.len() >= SPLIT_AT {
        let (left, right) = items.split_at(items.len() / 2);
        let (mut counts, a) = partition(left, plan);
        let (rest, b) = partition(right, plan);
        counts.combine(&rest);
        (counts, a + b)
    } else {
        (Counts::frequencies(items), usize::MAX)
    };
    let whole = Segment::new(items, &counts, true);
    if split_cost < whole.bits {
        return (counts, split_cost);
    }
    let cost = whole.bits;
    plan.truncate(start);
    plan.push(whole);
    (counts, cost)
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

fn block(bits: &mut Bits<'_>, data: &[u8], level: u8, last: bool, prefix: usize) {
    if level == 0 && !data.is_empty() {
        return stored(bits, data, last);
    }
    let items = parse(data, level, prefix);
    let data = &data[prefix..];
    let mut segments = Vec::new();
    // At default effort, compare trees only for blocks where matches
    // already halve the item count. Avoid extra tree builds for noise.
    let adaptive = level == 9 || (level >= 6 && items.len() <= data.len() / 2);
    let (cost, single) = if adaptive && items.len() >= SPLIT_AT {
        (partition(&items, &mut segments).1, None)
    } else {
        let whole = Segment::new(&items, &Counts::frequencies(&items), data.len() >= 256);
        (whole.bits, Some(whole))
    };
    let chunks = data.len().div_ceil(usize::from(u16::MAX));
    let compressed = (bits.used as usize + cost).div_ceil(8);
    let raw = (bits.used as usize + 3).div_ceil(8) + chunks * 5 + data.len() - 1;
    if !data.is_empty() && compressed > raw {
        stored(bits, data, last);
    } else if let Some(single) = single {
        single.emit(bits, last);
    } else {
        let count = segments.len();
        for (index, segment) in segments.into_iter().enumerate() {
            segment.emit(bits, last && index + 1 == count);
        }
    }
}

/// Amount of input held back to choose the final block flag. Callers writing
/// to an external sink can drain the emitted bytes after every push.
pub const BLOCK_SIZE: usize = BLOCK;

/// Raw DEFLATE stream. Supply the output buffer on each call. Its complete
/// bytes may be drained at any time. Partial bits remain in the encoder.
/// At levels 4–9 the last 32 KiB of a full block may prefix the pending
/// input as match history. A sync or level change drops this history.
pub struct Encoder {
    level: u8,
    input: Vec<u8>,
    // Bytes already emitted at the front of the current slice.
    prefix: usize,
    pending: u32,
    used: u32,
}

impl Encoder {
    /// Level zero stores input. Higher levels increase match search up to nine.
    pub fn new(level: u8) -> Self {
        Self { level: level.min(9), input: Vec::new(), prefix: 0, pending: 0, used: 0 }
    }

    fn emit(&mut self, out: &mut Vec<u8>, data: &[u8], last: bool) {
        let mut bits = Bits { out, pending: self.pending, used: self.used };
        block(&mut bits, data, self.level, last, self.prefix);
        if last {
            bits.align();
        }
        self.pending = bits.pending;
        self.used = bits.used;
    }

    fn drain(&mut self, out: &mut Vec<u8>, last: bool, keep: usize) {
        let mut input = std::mem::take(&mut self.input);
        self.emit(out, &input, last);
        if keep != 0 {
            let start = input.len() - keep;
            input.copy_within(start.., 0);
        }
        input.truncate(keep);
        self.prefix = keep;
        self.input = input;
    }

    // Emit all but the last block directly from the caller's slice once
    // any partial block from the previous call has been filled.
    fn push_blocks<'a>(&mut self, out: &mut Vec<u8>, mut data: &'a [u8]) -> &'a [u8] {
        let keep = if self.level >= 4 { WINDOW } else { 0 };
        // If a write spans a boundary, its own bytes can usually supply
        // the next dictionary. Otherwise carry the window in the buffer.
        while !self.input.is_empty() {
            let need = BLOCK + self.prefix - self.input.len();
            if data.len() <= need {
                self.input.extend_from_slice(data);
                return &[];
            }
            self.input.extend_from_slice(&data[..need]);
            if need >= keep {
                self.drain(out, false, 0);
                self.prefix = keep;
                data = &data[need - keep..];
                break;
            }
            self.drain(out, false, keep);
            data = &data[need..];
        }
        while data.len() > BLOCK + self.prefix {
            let end = BLOCK + self.prefix;
            self.emit(out, &data[..end], false);
            self.prefix = keep;
            data = &data[end - keep..];
        }
        data
    }

    /// Append data. Keep a complete block until another byte arrives, so
    /// splitting the same input across writes leaves the encoded bytes intact.
    pub fn push(&mut self, out: &mut Vec<u8>, data: &[u8]) {
        let tail = self.push_blocks(out, data);
        self.input.extend_from_slice(tail);
    }

    /// Change effort at the next byte. An unchanged level is a no-op.
    pub fn set_level(&mut self, out: &mut Vec<u8>, level: u8) {
        let next = level.min(9);
        if next != self.level {
            if !self.input.is_empty() {
                self.drain(out, false, 0);
            }
            self.level = next;
        }
    }

    /// Make all prior input decodable without ending the stream. An empty
    /// non-final stored block supplies the alignment padding (RFC 1951 §3.2.4).
    pub fn sync(&mut self, out: &mut Vec<u8>) {
        if !self.input.is_empty() {
            self.drain(out, false, 0);
        }
        if self.used != 0 {
            let mut bits = Bits { out, pending: self.pending, used: self.used };
            bits.put(0, 3);
            bits.align();
            bits.out.extend_from_slice(&[0, 0, 255, 255]);
            self.pending = 0;
            self.used = 0;
        }
    }

    /// Append the final block and byte padding, including for empty streams.
    pub fn finish(self, out: &mut Vec<u8>) {
        self.finish_with(out, &[]);
    }

    /// Append the final bytes and end the stream. With no pending input
    /// the entire slice is borrowed, including its last block.
    pub fn finish_with(mut self, out: &mut Vec<u8>, data: &[u8]) {
        let tail = self.push_blocks(out, data);
        if self.input.is_empty() {
            self.emit(out, tail, true);
        } else {
            self.drain(out, true, 0);
        }
    }
}

/// Encode one in-memory resource as a complete raw RFC 1951 stream.
/// Use [Encoder] for chunked input or to drain complete bytes as you go.
pub fn compress(data: &[u8], level: u8) -> Vec<u8> {
    let mut out = Vec::new();
    Encoder::new(level).finish_with(&mut out, data);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn word_comparison_stops_at_every_possible_match_end() {
        let bytes = [0x51; 259];
        for n in 0..=258 {
            let mut other = bytes;
            other[n] ^= 0x80;
            assert_eq!(common_prefix(&bytes[1..], &other[..258]), n);
            assert_eq!(common_prefix(&bytes[1..1 + n], &other[..n]), n);
        }
    }

    #[test]
    fn bulk_links_match_scalar_insertions_across_the_window_edge() {
        let mut data = vec![0x34; WINDOW + 300];
        let at = WINDOW - 81;
        let end = at + 258;
        data[end..end + 2].copy_from_slice(&[21, 92]);
        for skip in [1, 2] {
            let mut bulk = History::<true>::new(data.len());
            let mut scalar = History::<true>::new(data.len());
            for i in 0..at + skip {
                bulk.insert(&data, i);
            }
            bulk.finish_match(&data, at + skip, end, 1);
            for i in 0..end {
                scalar.insert(&data, i);
            }
            assert_eq!(bulk.latest, scalar.latest);
            assert_eq!(bulk.seen, scalar.seen);
            assert_eq!(bulk.back, scalar.back);
        }
    }

    #[test]
    fn periodic_match_links_equal_scalar_history() {
        fn check<const FILTER: bool>(at: usize, period: usize, len: usize, skip: usize) {
            let end = at + len;
            let mut data = vec![0; end + 2];
            for (i, byte) in data[..end].iter_mut().enumerate() {
                // Repeated triples at several phases exercise shared buckets.
                *byte = if i % period < 4 { 92 } else { (i % period) as u8 };
            }
            let mut bulk = History::<FILTER>::new(data.len());
            let mut scalar = History::<FILTER>::new(data.len());
            for i in at - period..at + skip {
                bulk.insert(&data, i);
            }
            bulk.finish_match(&data, at + skip, end, period);
            for i in at - period..end {
                scalar.insert(&data, i);
            }
            assert_eq!(bulk.latest, scalar.latest);
            assert_eq!(bulk.seen, scalar.seen);
            assert_eq!(bulk.back, scalar.back);
        }
        for period in 2..=25 {
            for len in [96, 97, 98, 127, 257, 258] {
                for skip in [1, 2] {
                    check::<false>(64, period, len, skip);
                    check::<true>(WINDOW - 123, period, len, skip);
                    check::<true>(WINDOW + 1, period, len, skip);
                }
            }
        }
    }

    #[test]
    fn final_slice_preserves_partial_and_exact_block_boundaries() {
        let input: Vec<_> = (0..=255u8).cycle().take(2 * BLOCK + 1).collect();
        for level in [0, 6] {
            for len in [0, 1, BLOCK - 1, BLOCK, BLOCK + 1, 2 * BLOCK, input.len()] {
                let (data, _) = input.split_at(len);
                let mut expected = Vec::new();
                let mut encoder = Encoder::new(level);
                for part in data.chunks(8191) {
                    encoder.push(&mut expected, part);
                }
                encoder.finish(&mut expected);
                for split in [0, 1, BLOCK - 1, BLOCK, BLOCK + 1, len] {
                    if split <= len {
                        let mut out = Vec::new();
                        let mut encoder = Encoder::new(level);
                        encoder.push(&mut out, &data[..split]);
                        encoder.finish_with(&mut out, &data[split..]);
                        assert!(out == expected, "level {level}, length {len}, split {split}");
                    }
                }
            }
        }
    }

    #[test]
    fn longer_chain_agrees_with_exhaustive_search() {
        let mut data = Vec::new();
        for i in 0..96u8 {
            data.extend_from_slice(b"recurring-header");
            data.extend_from_slice(&[i % 7, i % 5, i % 11]);
        }
        data.extend_from_slice(&[42; 300]);
        let mut history = History::<true>::new(data.len());
        for at in 0..data.len() {
            let limit = (data.len() - at).min(258);
            let mut best = (2, 0);
            for distance in 1..=at {
                let pos = at - distance;
                let n = common_prefix(&data[pos..pos + limit], &data[at..at + limit]);
                if n > best.0 {
                    best = (n, distance);
                }
                if n == limit {
                    break;
                }
            }
            assert_eq!(history.best(&data, at, data.len()), best, "position {at}");
        }
    }

    #[test]
    fn a_full_window_survives_write_boundaries_but_not_sync() {
        let mut seed = 7u32;
        let mut bytes = vec![0; BLOCK + WINDOW];
        for byte in &mut bytes[..BLOCK] {
            seed ^= seed << 13;
            seed ^= seed >> 17;
            seed ^= seed << 5;
            *byte = seed as u8;
        }
        bytes.copy_within(BLOCK - WINDOW..BLOCK, BLOCK);
        let packed = compress(&bytes, 6);
        assert!(packed.len() < BLOCK + 1024);
        for split in [1, BLOCK - WINDOW, BLOCK - 3, BLOCK, BLOCK + 1] {
            let mut encoder = Encoder::new(6);
            let mut out = Vec::new();
            encoder.push(&mut out, &bytes[..split]);
            encoder.finish_with(&mut out, &bytes[split..]);
            assert!(out == packed, "split {split}");
        }
        let mut encoder = Encoder::new(6);
        let mut out = Vec::new();
        encoder.push(&mut out, &bytes);
        encoder.sync(&mut out);
        let boundary = out.len();
        encoder.finish_with(&mut out, &bytes[BLOCK..]);
        assert!(out.len() >= boundary + WINDOW);
    }

    #[test]
    fn prefix_filter_never_changes_the_match_parse() {
        let mut value = 17u32;
        let mut bytes = vec![0; WINDOW * 2 + 257];
        for (i, byte) in bytes.iter_mut().enumerate() {
            value ^= value << 13;
            value ^= value >> 17;
            value ^= value << 5;
            *byte = if i % 997 < 90 { 0 } else { value as u8 };
        }
        bytes.copy_within(5..5 + 4096, WINDOW + 5);
        for effort in [1, 4, 6, 9] {
            assert_eq!(parse_block::<true>(&bytes, effort, 0), parse_block::<false>(&bytes, effort, 0));
        }
    }

    #[test]
    fn tables_pay_for_their_boundaries() {
        let items: Vec<_> = (0..SPLIT_AT * 4)
            .map(|i| {
                let base = if i < SPLIT_AT * 2 { 0 } else { 160 };
                (base + (i % 32) as u16, 0)
            })
            .collect();
        let all = Counts::frequencies(&items);
        let mut plan = Vec::new();
        let (sum, cost) = partition(&items, &mut plan);
        assert_eq!(sum.literal, all.literal);
        assert_eq!(sum.distance, all.distance);
        assert_eq!(sum.extra, all.extra);
        assert_eq!(plan.len(), 2);
        assert!(cost < Segment::new(&items, &all, true).bits);
        let mut output = Vec::new();
        let mut bits = Bits { out: &mut output, pending: 1, used: 1 };
        for segment in plan {
            segment.emit(&mut bits, false);
        }
        assert_eq!(bits.out.len() * 8 + bits.used as usize, 1 + cost);
    }

    #[test]
    fn uniform_data_does_not_pay_for_redundant_trees() {
        let mut items = vec![(0, 0); SPLIT_AT * 2];
        for i in (0..items.len()).step_by(4) {
            items[i] = (258, 1);
        }
        let mut plan = Vec::new();
        let (sum, cost) = partition(&items, &mut plan);
        let stats = Counts::frequencies(&items);
        assert_eq!(sum.distance, stats.distance);
        assert_eq!(sum.extra, stats.extra);
        assert_eq!(cost, Segment::new(&items, &stats, true).bits);
        assert_eq!(plan.len(), 1);
    }
}
