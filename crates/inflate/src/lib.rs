//! Bounded DEFLATE decoding for ZIP members and zlib-wrapped document data.
//! The caller supplies exactly one compressed member. Preset dictionaries
//! and gzip wrappers are unsupported.

use std::io::{self, BufRead, BufReader, Read};

mod codes;
use codes::{Tree, dynamic, fixed};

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
        let start = self.data.len();
        let count = self.chunk(len.into());
        self.space(count)?;
        self.data.resize(start + count, 0);
        bits.input.read_exact(&mut self.data[start..])?;
        Ok(())
    }

    fn copy(&mut self, distance: usize, count: usize) -> Result<(), Error> {
        if distance == 0 || distance > self.window || distance > self.data.len() {
            return Err(Error::Invalid);
        }
        let count = self.chunk(count);
        self.space(count)?;
        // Recompute the source on each step. An overlapping match repeats
        // bytes just emitted, including runs with a distance of one.
        for _ in 0..count {
            let value = self.data[self.data.len() - distance];
            self.data.push(value);
        }
        Ok(())
    }

    fn compressed<R: Read>(&mut self, bits: &mut Bits<R>, literals: &Tree, distances: &Tree) -> Result<(), Error> {
        loop {
            if self.complete() {
                return Ok(());
            }
            match literals.symbol(bits)? {
                byte @ 0..=255 => {
                    self.space(1)?;
                    self.data.push(byte as u8);
                }
                256 => return Ok(()),
                token @ 257..=285 => {
                    let count = length(bits, token)?;
                    let code = distances.symbol(bits)?;
                    let distance = match code {
                        0..=3 => usize::from(code) + 1,
                        4..=29 => {
                            let extra = (code / 2 - 1) as u8;
                            1 + (usize::from(2 + code % 2) << extra) + usize::from(bits.take(extra)?)
                        }
                        _ => return Err(Error::Invalid),
                    };
                    self.copy(distance, count)?;
                }
                _ => return Err(Error::Invalid),
            }
        }
    }
}

fn length<R: Read>(bits: &mut Bits<R>, token: u16) -> Result<usize, Error> {
    let n = token - 257;
    match n {
        0..=7 => Ok(usize::from(n) + 3),
        28 => Ok(258),
        _ => {
            let extra = (n / 4 - 1) as u8;
            Ok(3 + (usize::from(4 + n % 4) << extra) + usize::from(bits.take(extra)?))
        }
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
    if declared > limit {
        return Err(Error::Limit);
    }
    let (&[cmf, flags], payload) = input.split_first_chunk::<2>().ok_or(Error::Invalid)?;
    let (body, &trailer) = payload.split_last_chunk::<4>().ok_or(Error::Invalid)?;
    let header = u16::from_be_bytes([cmf, flags]);
    if cmf & 15 != 8 || cmf >> 4 > 7 || flags & 0x20 != 0 || !header.is_multiple_of(31) {
        return Err(Error::Invalid);
    }
    let window = 1usize << (8 + (cmf >> 4));
    let bytes = decode(body, declared as u64, false, window)?;
    if adler32(&bytes) != u32::from_be_bytes(trailer) {
        return Err(Error::Checksum);
    }
    Ok(bytes)
}

fn adler32(data: &[u8]) -> u32 {
    let (mut a, mut b) = (1u32, 0u32);
    // Even 4096 bytes of 0xff starting at the maximum residues fit in u32.
    for block in data.chunks(4096) {
        for &byte in block {
            a += u32::from(byte);
            b += a;
        }
        a %= 65_521;
        b %= 65_521;
    }
    (b << 16) | a
}

fn decode(input: impl Read, declared: u64, prefix: bool, window: usize) -> Result<Vec<u8>, Error> {
    let mut bits = Bits { input: BufReader::new(input), word: 0, left: 0 };
    let mut out = Output { data: Vec::new(), limit: usize::try_from(declared).unwrap_or(usize::MAX), prefix, window };
    let mut cached = None;
    while !out.complete() {
        let last = bits.take(1)? != 0;
        match bits.take(2)? {
            0 => out.stored(&mut bits)?,
            1 => {
                if cached.is_none() {
                    cached = Some(fixed()?);
                }
                let (lit, dist) = cached.as_ref().ok_or(Error::Invalid)?;
                out.compressed(&mut bits, lit, dist)?;
            }
            2 => {
                let (lit, dist) = dynamic(&mut bits)?;
                out.compressed(&mut bits, &lit, &dist)?;
            }
            _ => return Err(Error::Invalid),
        }
        if last {
            break;
        }
    }
    if !prefix && !bits.input.fill_buf()?.is_empty() {
        return Err(Error::Invalid);
    }
    if out.data.len() as u64 != declared {
        return Err(Error::Size);
    }
    Ok(out.data)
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

fn crc32(bytes: &[u8]) -> u32 {
    !bytes.iter().fold(u32::MAX, |v, &byte| (v >> 8) ^ CRC_TABLE[usize::from(v as u8 ^ byte)])
}
