//! Bounded DEFLATE decoding for ZIP members and zlib-wrapped document data.
//! Raw DEFLATE, zlib and gzip support incremental single-member reads.
//! Preset dictionaries are unsupported.

use std::io::{self, BufRead, BufReader, Read};

mod codes;
mod gzip;
use codes::{Tree, dynamic, fixed};
pub use gzip::{DeflateDecoder, GzDecoder, GzipFeed, ZlibDecoder, read_gzip_members, read_gzip_prefix};

/// A member could not be decoded and verified.
#[derive(Debug)]
pub enum Error {
    /// Error reading compressed bytes, including truncation.
    Input(io::Error),
    /// Malformed block or invalid back reference.
    Invalid,
    /// The output would exceed the supplied limit.
    Limit,
    /// The declared length does not match the output.
    Size,
    /// The output differs from the expected CRC-32 or Adler-32.
    Checksum,
    /// Could not reserve output space.
    Capacity,
}

impl From<io::Error> for Error {
    fn from(error: io::Error) -> Self {
        Self::Input(error)
    }
}
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(match self {
            Self::Input(e) => return write!(f, "reading DEFLATE member: {e}"),
            Self::Invalid => "invalid DEFLATE member",
            Self::Limit => "inflated size exceeds limit",
            Self::Size => "incorrect decompressed size",
            Self::Checksum => "incorrect decompressed checksum",
            Self::Capacity => "insufficient space to inflate entry",
        })
    }
}
impl std::error::Error for Error {}

// Consume exactly as many whole bytes as needed. Only the unused high bits
// of the most recently read byte may remain at a block boundary.
struct Bits<R> {
    input: BufReader<R>,
    word: u32,
    left: u8,
}

impl<R: Read> Bits<R> {
    fn take(&mut self, n: u8) -> Result<u16, Error> {
        while self.left < n {
            let mut byte = [0];
            self.input.read_exact(&mut byte)?;
            self.word |= u32::from(byte[0]) << self.left;
            self.left += 8;
        }
        let value = self.word & ((1 << n) - 1);
        self.word >>= n;
        self.left -= n;
        Ok(value as u16)
    }
}

struct Output {
    data: Vec<u8>,
    limit: usize,
    prefix: bool,
    window: usize,
}

impl Output {
    fn complete(&self) -> bool {
        self.prefix && self.data.len() == self.limit
    }

    fn chunk(&self, count: usize) -> usize {
        if self.prefix { count.min(self.limit - self.data.len()) } else { count }
    }

    fn space(&mut self, count: usize) -> Result<(), Error> {
        if count > self.limit - self.data.len() {
            return Err(Error::Limit);
        }
        if self.data.capacity() - self.data.len() < count {
            let grow = count.max(self.data.len().max(4096)).min(self.limit - self.data.len());
            self.data.try_reserve_exact(grow).map_err(|_| Error::Capacity)?;
        }
        Ok(())
    }

    fn stored<R: Read>(&mut self, bits: &mut Bits<R>) -> Result<(), Error> {
        bits.word = 0;
        bits.left = 0;
        let len = bits.take(16)?;
        if bits.take(16)? != !len {
            return Err(Error::Invalid);
        }
        let mut left = self.chunk(len.into());
        self.space(left)?;
        // A truncated stored block must expose only bytes actually read. Extending
        // with zeroes up front would make them indistinguishable from real data.
        while left > 0 {
            let buf = match bits.input.fill_buf() {
                Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
                result => result?,
            };
            if buf.is_empty() {
                return Err(io::Error::from(io::ErrorKind::UnexpectedEof).into());
            }
            let n = left.min(buf.len());
            self.data.extend_from_slice(&buf[..n]);
            bits.input.consume(n);
            left -= n;
        }
        Ok(())
    }

    fn copy(&mut self, distance: usize, count: usize) -> Result<(), Error> {
        if distance == 0 || distance > self.window || distance > self.data.len() {
            return Err(Error::Invalid);
        }
        let count = self.chunk(count);
        self.space(count)?;
        let start = self.data.len() - distance;
        if distance == 1 {
            let byte = self.data[start];
            self.data.resize(self.data.len() + count, byte);
        } else if distance == 4 && count >= 32 {
            // A repeated four-byte pixel or residual. Fill in one pass
            // rather than doubling the initialized range repeatedly.
            let pattern = [self.data[start], self.data[start + 1], self.data[start + 2], self.data[start + 3]];
            let offset = self.data.len();
            self.data.resize(offset + count, 0);
            let (whole, tail) = self.data[offset..].as_chunks_mut::<4>();
            whole.fill(pattern);
            tail.copy_from_slice(&pattern[..tail.len()]);
        } else {
            // Each batch appends whole repetitions of the original pattern
            // until the final (possibly partial) copy. The source grows in
            // place, so even a 258-byte match at distance two needs only
            // eight batches. space() reserved the entire match up front.
            let mut left = count;
            while left != 0 {
                let n = left.min(self.data.len() - start);
                self.data.extend_from_within(start..start + n);
                left -= n;
            }
        }
        Ok(())
    }

    fn compressed<R: Read>(&mut self, bits: &mut Bits<R>, literals: &Tree, distances: &Tree) -> Result<(), Error> {
        loop {
            self.buffered(bits, literals, distances, self.limit)?;
            if self.complete() {
                return Ok(());
            }
            if self.token(bits, literals, distances)? {
                return Ok(());
            }
        }
    }

    // A literal or a complete match fits in 48 bits (15 + 5 + 15 + 13).
    // Only inspect bytes already buffered. Fall back without consuming
    // anything when a code needs the full canonical table.
    fn buffered<R: Read>(&mut self, bits: &mut Bits<R>, literals: &Tree, distances: &Tree, end: usize) -> Result<(), Error> {
        let buf = bits.input.buffer();
        // A run of short literals consumes whole bytes and keeps the
        // same bit alignment. Stop before any nine-bit code, including
        // end-of-block, and let the normal decoder handle the boundary.
        if let Some(gap) = literals.long_literal
            && buf.len() >= 16
            && end - self.data.len() >= 16
        {
            let input = &buf[..buf.len().min(end - self.data.len())];
            let mut used = 0;
            let mut carry = bits.word;
            for &chunk in input.as_chunks::<16>().0 {
                let word = (u128::from_le_bytes(chunk) << bits.left) | u128::from(carry);
                if word.to_le_bytes().contains(&255) {
                    break;
                }
                let ranks = word.reverse_bits().swap_bytes().to_le_bytes();
                let bytes = ranks.map(|v| v.wrapping_add(u8::from(v >= gap)));
                self.space(16)?;
                self.data.extend_from_slice(&bytes);
                carry = u32::from(chunk[15]) >> (8 - bits.left);
                used += 16;
            }
            if used != 0 {
                bits.word = carry;
                bits.input.consume(used);
                return Ok(());
            }
        }
        let Some(&next) = buf.first_chunk::<8>() else {
            return Ok(());
        };
        let mut word = (u64::from_le_bytes(next) << bits.left) | u64::from(bits.word);
        let mut used = 0usize;
        let mut available = 64;
        while self.data.len() < end {
            let width = if end - self.data.len() >= 4
                && let Some(bytes) = literals.quad(word)
            {
                self.space(4)?;
                self.data.extend_from_slice(&bytes);
                32
            } else {
                let Some((token, mut width)) = literals.peek(word) else {
                    break;
                };
                match token {
                    byte @ 0..=255 => {
                        self.space(1)?;
                        self.data.push(byte as u8);
                    }
                    256 => break,
                    count => {
                        let Some((distance, size)) = distances.peek(word >> width) else { break };
                        width += size;
                        // Flat regions can repeat the same full-length
                        // match many times. Compare only complete tokens
                        // in the lookahead, and stay inside this batch.
                        let mut len = count - 256;
                        if len == 258 && width <= 12 && end - self.data.len() >= 516 {
                            let repeated = (word ^ (word >> width)).trailing_zeros() as u8;
                            let bits = available.min(63);
                            let copies = 1 + repeated.min(bits - width) / width;
                            let n = usize::from(copies).min((end - self.data.len()) / 258);
                            width *= n as u8;
                            len *= n;
                        }
                        self.copy(distance, len)?;
                    }
                }
                width
            };
            word >>= width;
            used += usize::from(width);
            available -= width;
            if literals.long_literal.is_some() && used >= 128 {
                break;
            }
            if available < codes::MATCH_BITS {
                let pos = used - usize::from(bits.left);
                let Some(&next) = buf[pos / 8..].first_chunk::<8>() else { break };
                let shift = (pos % 8) as u8;
                word = u64::from_le_bytes(next) >> shift;
                available = 64 - shift;
            }
        }
        // Leave all lookahead in the BufReader. Keep only the unused
        // high bits of the last consumed byte, including at a trailer.
        if used < usize::from(bits.left) {
            bits.word >>= used;
            bits.left -= used as u8;
            return Ok(());
        }
        let pos = used - usize::from(bits.left);
        bits.word = 0;
        bits.left = 0;
        if !pos.is_multiple_of(8) {
            bits.left = 8 - (pos % 8) as u8;
            bits.word = u32::from(buf[pos / 8] >> (pos % 8));
        }
        bits.input.consume(pos.div_ceil(8));
        Ok(())
    }

    // Consume one symbol or complete match. Only the end marker returns true.
    fn token<R: Read>(&mut self, bits: &mut Bits<R>, literals: &Tree, distances: &Tree) -> Result<bool, Error> {
        match literals.symbol(bits)? {
            byte @ 0..=255 => {
                self.space(1)?;
                self.data.push(byte as u8);
            }
            256 => return Ok(true),
            token @ 257..=285 => {
                let (base, extra) = codes::length_base(token);
                let count = usize::from(base + bits.take(extra)?);
                let code = distances.symbol(bits)?;
                if code > 29 {
                    return Err(Error::Invalid);
                }
                let (base, extra) = codes::distance_base(code);
                let distance = usize::from(base + bits.take(extra)?);
                self.copy(distance, count)?;
            }
            _ => return Err(Error::Invalid),
        }
        Ok(false)
    }
}

/// Expand a raw DEFLATE member and verify its ZIP size and CRC-32.
/// The output buffer grows only as bytes are decoded. Only the smaller of
/// `declared` and `limit` bytes may be produced, even for overlapping matches.
/// The input reader must end at the compressed entry boundary.
pub fn read_zip_member(input: impl Read, declared: u64, limit: u64, crc: u32) -> Result<Vec<u8>, Error> {
    if declared > limit {
        return Err(Error::Limit);
    }
    let data = decode(input, declared, false, 32_768)?;
    if crc32(&data) != crc {
        return Err(Error::Checksum);
    }
    Ok(data)
}

/// Read exactly the first `wanted` bytes of a raw DEFLATE entry for signature sniffing.
///
/// The caller must bound the compressed input to the entry and check its declared
/// size and remaining output budget before calling. This may stop inside a match
/// or stored block. It does not validate the remainder, final size or checksum.
/// Use [`read_zip_member`] when consuming the entry itself.
pub fn read_zip_prefix(input: impl Read, wanted: usize) -> Result<Vec<u8>, Error> {
    decode(input, wanted as u64, true, 32_768)
}

/// Expand one zlib stream (RFC 1950) of known uncompressed size, for example
/// an OfficeArt metafile. Verify the header, window, exact body boundary and
/// big-endian Adler-32. No allocation depends on a declared size alone.
pub fn read_zlib_member(input: &[u8], declared: usize, limit: usize) -> Result<Vec<u8>, Error> {
    let (payload, window) = zlib_header(input, declared, limit)?;
    // The exact API reserves the last four bytes first. A byte inserted
    // before the trailer is a framing error, not a bad Adler checksum.
    let (body, &trailer) = payload.split_last_chunk::<4>().ok_or(Error::Invalid)?;
    let bytes = decode(body, declared as u64, false, window)?;
    if adler32(&bytes) != u32::from_be_bytes(trailer) {
        return Err(Error::Checksum);
    }
    Ok(bytes)
}

fn zlib_header(input: &[u8], declared: usize, limit: usize) -> Result<(&[u8], usize), Error> {
    if declared > limit {
        return Err(Error::Limit);
    }
    let (&[cmf, flags], payload) = input.split_first_chunk::<2>().ok_or(Error::Invalid)?;
    Ok((payload, zlib_window([cmf, flags])?))
}

fn zlib_window([cmf, flags]: [u8; 2]) -> Result<usize, Error> {
    let header = u16::from_be_bytes([cmf, flags]);
    if cmf & 15 != 8 || cmf >> 4 > 7 || flags & 0x20 != 0 || !header.is_multiple_of(31) {
        return Err(Error::Invalid);
    }
    Ok(1usize << (8 + (cmf >> 4)))
}

/// Read one complete zlib record followed by other binary data, for example
/// the last tile of an XCF layer. Return the bytes after the verified Adler
/// trailer even if the buffered reader has already read ahead into them.
/// Use [read_zlib_member] when the container supplies an exact input boundary.
pub fn read_zlib_record(input: &[u8], declared: usize, limit: usize) -> Result<(Vec<u8>, &[u8]), Error> {
    zlib_record(input, limit, Some(declared))
}

/// Decode a zlib record whose expanded size is not stored in the container.
/// Enforce `limit` while decoding and return all bytes following the Adler-32
/// trailer. A shorter complete stream is valid, a truncated one is not.
pub fn read_zlib_bounded_record(input: &[u8], limit: usize) -> Result<(Vec<u8>, &[u8]), Error> {
    zlib_record(input, limit, None)
}

fn zlib_record(input: &[u8], limit: usize, expected: Option<usize>) -> Result<(Vec<u8>, &[u8]), Error> {
    let (payload, window) = zlib_header(input, expected.unwrap_or(0), limit)?;
    let (bytes, tail) = record(payload, expected.unwrap_or(limit), window)?;
    if expected.is_some_and(|size| size != bytes.len()) {
        return Err(Error::Size);
    }
    let (&checksum, remaining) = tail.split_first_chunk::<4>().ok_or(Error::Invalid)?;
    if adler32(&bytes) != u32::from_be_bytes(checksum) {
        return Err(Error::Checksum);
    }
    Ok((bytes, remaining))
}

/// Read the first raw DEFLATE stream and return any bytes after its last
/// block. For an exact compressed extent, prefer [read_deflate].
pub fn read_deflate_record(input: &[u8], limit: usize) -> Result<(Vec<u8>, &[u8]), Error> {
    record(input, limit, 32_768)
}

/// Damage found while reading a raw record for document recovery.
#[derive(Debug)]
pub struct DecodeFailure {
    /// Reason decoding stopped. Limits and allocation failures are always fatal.
    pub error: Error,
    /// Unverified prefix produced before malformed or incomplete input.
    /// Always empty for a size limit or allocation failure.
    pub partial: Vec<u8>,
}

/// Decode one raw DEFLATE record, retaining the prefix on damage for viewers
/// that explicitly support partial rendering. Ignore bytes after the final block.
/// No checksum is present. Do not use partial bytes as a verified archive member.
/// For strict callers use [read_deflate_record] or [read_zip_member].
pub fn recover_deflate_record(input: &[u8], limit: usize) -> Result<Vec<u8>, DecodeFailure> {
    let mut bits = Bits { input: BufReader::new(input), word: 0, left: 0 };
    let mut out = Output { data: Vec::new(), limit, prefix: false, window: 32_768 };
    match read_blocks(&mut bits, &mut out) {
        Ok(()) => Ok(out.data),
        Err(error) => {
            let partial = match error {
                Error::Invalid | Error::Input(_) => out.data,
                _ => Vec::new(),
            };
            Err(DecodeFailure { error, partial })
        }
    }
}

fn record(input: &[u8], limit: usize, window: usize) -> Result<(Vec<u8>, &[u8]), Error> {
    let mut bits = Bits { input: BufReader::new(input), word: 0, left: 0 };
    let bytes = blocks(&mut bits, limit as u64, false, window)?;
    // The logical end precedes any bytes already buffered for the next field.
    let remaining = bits.input.buffer().len() + bits.input.get_ref().len();
    Ok((bytes, &input[input.len() - remaining..]))
}

fn adler32(data: &[u8]) -> u32 {
    extend_adler32(1, data)
}

/// Extend an RFC 1950 checksum with the next uncompressed bytes. Start at 1.
pub fn extend_adler32(previous: u32, data: &[u8]) -> u32 {
    let (mut a, mut b) = (previous & 0xffff, previous >> 16);
    // Even 4096 bytes of 0xff starting at the maximum residues fit in u32.
    for block in data.chunks(4096) {
        // Filtered flat regions contain long all-zero spans. A is
        // unchanged and each zero contributes the same A to B.
        if block.len() >= 128 && block.as_chunks::<64>().0.iter().all(|v| *v == [0; 64]) && block.as_chunks::<64>().1.iter().all(|v| *v == 0) {
            b = (b + a * block.len() as u32) % 65521;
            a %= 65521;
            continue;
        }
        let mut tail = block;
        if block.len() >= 64 {
            // Independent partial sums avoid one loop-carried dependency per
            // byte. The previous groups contribute eight times to B.
            let (groups, rest) = block.as_chunks::<8>();
            tail = rest;
            let mut lanes = [0u32; 8];
            let mut prefix = [0u32; 8];
            for group in groups {
                for i in 0..8 {
                    prefix[i] += lanes[i];
                    lanes[i] += u32::from(group[i]);
                }
            }
            b += 8 * (prefix.into_iter().sum::<u32>() + a * groups.len() as u32);
            for (i, total) in lanes.into_iter().enumerate() {
                a += total;
                b += (8 - i as u32) * total;
            }
        }
        for &byte in tail {
            a += u32::from(byte);
            b += a;
        }
        a %= 65_521;
        b %= 65_521;
    }
    (b << 16) | a
}

// The fixed alphabets are the same across all ZIP, gzip and zlib
// records. Stored and dynamic blocks never trigger initialization.
static FIXED: std::sync::LazyLock<Result<(Tree, Tree), Error>> = std::sync::LazyLock::new(fixed);

fn decode(input: impl Read, declared: u64, prefix: bool, window: usize) -> Result<Vec<u8>, Error> {
    let bytes = bounded(input, declared, prefix, window)?;
    if bytes.len() as u64 != declared {
        return Err(Error::Size);
    }
    Ok(bytes)
}

/// Decode one complete raw RFC 1951 stream of unknown output size. Enforce
/// the limit for every literal, stored range and back reference. No trailing
/// bytes are accepted. Raw streams have no integrity check. For container
/// entries prefer a reader that also verifies the declared size and checksum.
pub fn read_deflate(input: impl Read, limit: u64) -> Result<Vec<u8>, Error> {
    bounded(input, limit, false, 32768)
}

fn bounded(input: impl Read, budget: u64, prefix: bool, window: usize) -> Result<Vec<u8>, Error> {
    let mut bits = Bits { input: BufReader::new(input), word: 0, left: 0 };
    let data = blocks(&mut bits, budget, prefix, window)?;
    if !prefix && !bits.input.fill_buf()?.is_empty() {
        return Err(Error::Invalid);
    }
    Ok(data)
}

fn blocks(bits: &mut Bits<impl Read>, budget: u64, prefix: bool, window: usize) -> Result<Vec<u8>, Error> {
    let mut out = Output { data: Vec::new(), limit: usize::try_from(budget).unwrap_or(usize::MAX), prefix, window };
    read_blocks(bits, &mut out)?;
    Ok(out.data)
}

fn read_blocks(bits: &mut Bits<impl Read>, out: &mut Output) -> Result<(), Error> {
    while !out.complete() {
        let last = bits.take(1)? != 0;
        match bits.take(2)? {
            0 => out.stored(bits)?,
            1 => {
                let (lit, dist) = FIXED.as_ref().map_err(|_| Error::Invalid)?;
                out.compressed(bits, lit, dist)?;
            }
            2 => {
                let (lit, dist) = dynamic(bits)?;
                out.compressed(bits, &lit, &dist)?;
            }
            _ => return Err(Error::Invalid),
        }
        if last {
            break;
        }
    }
    Ok(())
}

const CRC_TABLE: [u32; 256] = {
    let mut table = [0; 256];
    let mut i = 0;
    while i < 256 {
        let mut v = i as u32;
        let mut k = 0;
        while k < 8 {
            v = (v >> 1) ^ if v & 1 != 0 { 0xedb8_8320 } else { 0 };
            k += 1;
        }
        table[i] = v;
        i += 1;
    }
    table
};

/// ZIP CRC-32 of the uncompressed bytes, shared by readers and writers.
pub fn crc32(bytes: &[u8]) -> u32 {
    extend_crc32(0, bytes)
}

// Slice k advances one byte through k extra zero bytes. Keep the compact
// implementation in WebAssembly modules where download size matters.
#[cfg(not(target_arch = "wasm32"))]
static CRC_SLICES: [[u32; 256]; 16] = {
    let mut slices = [CRC_TABLE; 16];
    let mut k = 1;
    while k < 16 {
        let mut i = 0;
        while i < 256 {
            let v = slices[k - 1][i];
            slices[k][i] = (v >> 8) ^ CRC_TABLE[(v & 255) as usize];
            i += 1;
        }
        k += 1;
    }
    slices
};

/// Append bytes to a previously finalized ZIP CRC-32. Start with zero.
pub fn extend_crc32(previous: u32, bytes: &[u8]) -> u32 {
    let mut state = !previous;
    #[cfg(not(target_arch = "wasm32"))]
    let bytes = {
        let (groups, tail) = bytes.as_chunks::<16>();
        for block in groups {
            let mut bytes = *block;
            for (dst, mix) in bytes.iter_mut().zip(state.to_le_bytes()) {
                *dst ^= mix;
            }
            state = 0;
            for (slice, byte) in CRC_SLICES.iter().rev().zip(bytes) {
                state ^= slice[usize::from(byte)];
            }
        }
        tail
    };
    for &byte in bytes {
        state = (state >> 8) ^ CRC_TABLE[usize::from(state as u8 ^ byte)];
    }
    !state
}

#[cfg(test)]
mod tests {
    use super::{Error, Output, crc32, extend_crc32};

    #[test]
    fn adler_groups_match_scalar_at_block_and_row_boundaries() {
        let bytes: Vec<_> = (0..=255u8).cycle().take(8300).collect();
        for input in [&bytes[..], &[255; 8300][..], &[0; 8300][..]] {
            for len in (0..=150).chain(4080..=4112).chain(8180..=8220) {
                let data = &input[..len];
                let (mut a, mut b) = (65520u32, 65520u32);
                for &v in data {
                    a = (a + u32::from(v)) % 65521;
                    b = (b + a) % 65521;
                }
                for cut in [0, len / 3, len.saturating_sub(7), len] {
                    let before = super::extend_adler32(0xfff0_fff0, &data[..cut]);
                    assert_eq!(super::extend_adler32(before, &data[cut..]), a | (b << 16));
                }
            }
        }
    }

    #[test]
    fn sliced_crc_matches_the_polynomial_at_all_alignments() {
        assert_eq!(crc32(b"123456789"), 0xcbf4_3926);
        let data: Vec<_> = (0..=255u8).cycle().take(524).collect();
        for start in 0..16 {
            let mut state = u32::MAX;
            let bytes = &data[start..];
            for (i, &byte) in bytes.iter().enumerate() {
                state ^= u32::from(byte);
                for _ in 0..8 {
                    state = (state >> 1) ^ if state & 1 == 0 { 0 } else { 0xedb8_8320 };
                }
                let cut = i / 2;
                assert_eq!(extend_crc32(crc32(&bytes[..cut]), &bytes[cut..=i]), !state);
            }
        }
    }

    #[test]
    fn matches_repeat_the_original_period_for_every_length_and_prefix() -> Result<(), Error> {
        let seed: Vec<_> = (0..32_768u32).map(|i| (i ^ (i >> 8)) as u8).collect();
        let mut out = Output { data: seed.clone(), limit: seed.len() + 258, prefix: false, window: seed.len() };
        for distance in (1..=258).chain([259, 512, 4095, 8192, 32_767, 32_768]) {
            let pattern = &seed[seed.len() - distance..];
            let expected: Vec<_> = pattern.iter().copied().cycle().take(258).collect();
            for len in 0..=258 {
                out.data.truncate(seed.len());
                out.limit = seed.len() + len;
                out.prefix = true;
                out.copy(distance, 258)?;
                assert_eq!(&out.data[seed.len()..], &expected[..len]);
                if len >= 3 {
                    out.data.truncate(seed.len());
                    out.prefix = false;
                    out.copy(distance, len)?;
                    assert_eq!(&out.data[seed.len()..], &expected[..len]);
                }
            }
        }
        assert_eq!(&out.data[..seed.len()], seed);
        Ok(())
    }

    #[test]
    fn match_errors_leave_history_intact() {
        let mut out = Output { data: vec![11, 12, 13], limit: 6, prefix: false, window: 2 };
        for distance in [0, 3, 4, usize::MAX] {
            assert!(matches!(out.copy(distance, 3), Err(Error::Invalid)));
        }
        for distance in [1, 2] {
            assert!(matches!(out.copy(distance, 4), Err(Error::Limit)));
        }
        assert_eq!(out.data, [11, 12, 13]);
    }
}

#[cfg(test)]
mod record_tests {
    use super::{Error, read_deflate_record, read_zlib_bounded_record, read_zlib_member, read_zlib_record};

    // RFC 1950 wrapper around a fixed Huffman block encoding "hello".
    const HELLO: &[u8] = &[120, 156, 203, 72, 205, 201, 201, 7, 0, 6, 44, 2, 21];

    #[test]
    fn exact_and_embedded_boundaries() -> Result<(), Error> {
        assert_eq!(read_zlib_member(HELLO, 5, 5)?, b"hello");
        for size in [0, 1, 7, 8191, 8192, 9000, 64000] {
            let suffix = vec![42; size];
            let bytes = [HELLO, &suffix].concat();
            let (out, remaining) = read_zlib_record(&bytes, 5, 5)?;
            assert_eq!(out, b"hello");
            assert_eq!(remaining, suffix);
            assert_eq!(read_zlib_member(&bytes, 5, 5).is_ok(), size == 0);
        }
        let bytes = [HELLO, HELLO].concat();
        let (_, remaining) = read_zlib_record(&bytes, 5, 5)?;
        assert_eq!(read_zlib_member(remaining, 5, 5)?, b"hello");
        Ok(())
    }

    #[test]
    fn buffered_matches_respect_prefix_limits_and_leave_the_tail() -> Result<(), Error> {
        // Raw zlib compression of b"nodalia-svgz-" repeated 45 times.
        let stream = [203, 203, 79, 73, 204, 201, 76, 212, 45, 46, 75, 175, 210, 205, 27, 229, 140, 114, 200, 228, 0, 0];
        let plain = b"nodalia-svgz-".repeat(45);
        let suffix = b"following record";
        let input = [stream.as_slice(), suffix].concat();
        for n in 0..plain.len() {
            assert_eq!(super::read_zip_prefix(input.as_slice(), n)?, &plain[..n]);
            assert!(matches!(read_deflate_record(&input, n), Err(Error::Limit)));
        }
        assert_eq!(read_deflate_record(&input, plain.len())?, (plain.clone(), suffix.as_slice()));
        for cut in 0..stream.len() {
            assert!(read_deflate_record(&stream[..cut], plain.len()).is_err());
        }
        // Exercise both the canonical and the fast reader on the same bytes.
        for size in 1..=stream.len() {
            let mut bits = super::Bits { input: std::io::BufReader::with_capacity(size, stream.as_slice()), word: 0, left: 0 };
            assert_eq!(super::blocks(&mut bits, plain.len() as u64, false, 32768)?, plain);
        }
        Ok(())
    }

    #[test]
    fn bounded_records_preserve_following_instructions() -> Result<(), Error> {
        let raw = &HELLO[2..9];
        for size in [0, 1, 8191, 8192, 20000] {
            let suffix = vec![37; size];
            for framed in [false, true] {
                let data = if framed { HELLO } else { raw };
                let decode = if framed { read_zlib_bounded_record } else { read_deflate_record };
                let bytes = [data, &suffix].concat();
                let (pixels, rest) = decode(&bytes, 10)?;
                assert_eq!(pixels, b"hello");
                assert_eq!(rest, suffix);
                assert!(matches!(decode(&bytes, 4), Err(Error::Limit)));
                for cut in 0..data.len() {
                    assert!(decode(&data[..cut], 5).is_err());
                }
            }
        }
        let empty = [0x78, 0x9c, 3, 0, 0, 0, 0, 1, 42];
        assert_eq!(read_zlib_bounded_record(&empty, 0)?, (Vec::new(), &[42][..]));
        let mut bad = HELLO.to_vec();
        bad[12] ^= 1;
        assert!(matches!(read_zlib_bounded_record(&bad, 5), Err(Error::Checksum)));
        Ok(())
    }

    #[test]
    fn embedded_records_still_check_size_and_checksum() {
        for n in 0..HELLO.len() {
            assert!(read_zlib_record(&HELLO[..n], 5, 5).is_err());
        }
        let mut bad = HELLO.to_vec();
        bad[12] ^= 1;
        bad.extend_from_slice(HELLO);
        assert!(matches!(read_zlib_record(&bad, 5, 5), Err(Error::Checksum)));
        assert!(matches!(read_zlib_record(HELLO, 5, 4), Err(Error::Limit)));
        assert!(matches!(read_zlib_record(HELLO, 4, 8), Err(Error::Limit)));
        assert!(matches!(read_zlib_record(HELLO, 6, 8), Err(Error::Size)));
    }
}

#[cfg(test)]
mod recovery_tests {
    use super::{Error, read_deflate_record, recover_deflate_record};

    #[test]
    fn stored_blocks_keep_only_available_bytes_across_buffers() -> Result<(), Error> {
        let data: Vec<_> = (0..20_000).map(|i| (i % 251) as u8).collect();
        let mut raw = vec![1, 0x20, 0x4e, 0xdf, 0xb1];
        raw.extend_from_slice(&data);
        for n in [0, 1, 8186, 8187, 8192, 16384, 19999] {
            let cut = &raw[..5 + n];
            assert!(read_deflate_record(cut, data.len()).is_err());
            let failure = recover_deflate_record(cut, data.len()).err().ok_or(Error::Invalid)?;
            assert!(matches!(failure.error, Error::Input(ref e) if e.kind() == std::io::ErrorKind::UnexpectedEof));
            assert_eq!(failure.partial, &data[..n]);
        }
        raw.extend_from_slice(b"endstream");
        assert_eq!(recover_deflate_record(&raw, data.len()).ok(), Some(data));
        Ok(())
    }

    #[test]
    fn damage_and_output_limits_stay_distinct() -> Result<(), Error> {
        // A complete stored block followed by a reserved block type.
        let raw = [0, 2, 0, 253, 255, b'A', b'B', 7];
        let damage = recover_deflate_record(&raw, 2).err().ok_or(Error::Invalid)?;
        assert!(matches!(damage.error, Error::Invalid));
        assert_eq!(damage.partial, b"AB");
        // Append another stored block instead. A limit must hide even the valid prefix.
        let more = [&raw[..7], &[1, 1, 0, 254, 255, b'C']].concat();
        for n in 0..3 {
            let limit = recover_deflate_record(&more, n).err().ok_or(Error::Invalid)?;
            assert!(matches!(limit.error, Error::Limit));
            assert!(limit.partial.is_empty());
        }
        assert_eq!(recover_deflate_record(&more, 3).ok().as_deref(), Some(&b"ABC"[..]));
        assert_eq!(recover_deflate_record(&[3, 0], 0).ok(), Some(Vec::new()));
        Ok(())
    }
}
