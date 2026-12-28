//! RFC 1951 fixed codes with a bounded 32 KiB match search. Write into
//! the final archive. Never stage the entire uncompressed member.

struct Bits<'a> {
    out: &'a mut Vec<u8>,
    pending: u32,
    used: u32,
}

impl Bits<'_> {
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

    fn symbol(&mut self, n: u32) {
        match n {
            0..=143 => self.code(48 + n, 8),
            144..=255 => self.code(400 + n - 144, 9),
            256..=279 => self.code(n - 256, 7),
            _ => self.code(192 + n - 280, 8),
        }
    }

    fn repeat(&mut self, length: u32, distance: u32) {
        match length {
            3..=10 => self.symbol(257 + length - 3),
            258 => self.symbol(285),
            _ => {
                let v = length - 3;
                let bits = v.ilog2() - 2;
                self.symbol(257 + bits * 4 + (v >> bits));
                self.put(v, bits);
            }
        }
        let v = distance - 1;
        if v < 4 {
            self.code(v, 5);
        } else {
            let bits = v.ilog2() - 1;
            self.code(bits * 2 + (v >> bits), 5);
            self.put(v, bits);
        }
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

fn fixed(out: &mut Vec<u8>, data: &[u8], depth: usize) {
    let mut history = History::new(data.len());
    let mut bits = Bits { out, pending: 0, used: 0 };
    bits.put(3, 3);
    let mut at = 0;
    while at < data.len() {
        let (n, distance) = history.best(data, at, depth);
        if distance == 0 {
            bits.symbol(u32::from(data[at]));
            at += 1;
        } else {
            bits.repeat(n as u32, distance as u32);
            for i in at + 1..at + n {
                history.insert(data, i);
            }
            at += n;
        }
    }
    bits.symbol(256);
    if bits.used != 0 {
        bits.out.push(bits.pending as u8);
    }
}

pub(super) fn append(out: &mut Vec<u8>, data: &[u8], level: u8) {
    let start = out.len();
    let chunk = usize::from(u16::MAX);
    if level != 0 || data.is_empty() {
        fixed(out, data, 1 << (level / 2));
        if data.is_empty() || out.len() - start <= data.len() + 5 * data.len().div_ceil(chunk) {
            return;
        }
        out.truncate(start);
    }
    // Retain method 8 even for incompressible images: use raw DEFLATE blocks.
    let mut blocks = data.chunks(chunk).peekable();
    while let Some(block) = blocks.next() {
        let len = block.len() as u16;
        out.push(u8::from(blocks.peek().is_none()));
        out.extend_from_slice(&len.to_le_bytes());
        out.extend_from_slice(&(!len).to_le_bytes());
        out.extend_from_slice(block);
    }
}
