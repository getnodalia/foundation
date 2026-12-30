//! Single-member RFC 1950, RFC 1951 and RFC 1952 input. Share the raw decoder's alphabet validation,
//! token handling and overlapping match copies with the exact-size readers.

use super::{Bits, Error, FIXED, Output, Tree, crc32, dynamic, extend_crc32};
use std::io::{self, BufRead, BufReader, Read};

mod feed;
pub use feed::GzipFeed;

const WINDOW: usize = 32768;
const BATCH: usize = 32768;
// At most one match can span the last requested byte.
const CAPACITY: usize = WINDOW + BATCH + 257;

enum State {
    Header,
    Block,
    Stored(usize),
    Fixed,
    Dynamic(Box<(Tree, Tree)>),
    Trailer,
    Done,
    Failed(Option<io::Error>),
}

enum Check {
    Raw,
    Gzip { crc: u32, size: u32 },
    Zlib(u32),
}

impl Check {
    fn update(&mut self, data: &[u8]) {
        match self {
            Self::Raw => {}
            Self::Gzip { crc, size } => {
                *crc = extend_crc32(*crc, data);
                *size = size.wrapping_add(data.len() as u32);
            }
            Self::Zlib(sum) => *sum = super::extend_adler32(*sum, data),
        }
    }

    fn trailer(&self, reader: &mut impl Read) -> Result<(), Error> {
        match self {
            Self::Raw => {}
            Self::Gzip { crc, size } => {
                let mut trailer = [0; 8];
                reader.read_exact(&mut trailer)?;
                if trailer[..4] != crc.to_le_bytes() {
                    return Err(Error::Checksum);
                }
                if trailer[4..] != size.to_le_bytes() {
                    return Err(Error::Size);
                }
            }
            Self::Zlib(adler) => {
                let mut trailer = [0; 4];
                reader.read_exact(&mut trailer)?;
                if trailer != adler.to_be_bytes() {
                    return Err(Error::Checksum);
                }
            }
        }
        Ok(())
    }
}

/// Incrementally decode a single raw DEFLATE record (RFC 1951).
///
/// Provide input restricted to the compressed record and bound the output at
/// the caller. There is no checksum in raw DEFLATE. When reading ZIP entries,
/// verify the uncompressed length and CRC-32 from the containing archive.
pub struct DeflateDecoder<R>(GzDecoder<R>);

impl<R: Read> DeflateDecoder<R> {
    /// Start a raw record. Input can be read ahead into an internal buffer.
    pub fn new(input: R) -> Self {
        Self(GzDecoder { check: Check::Raw, ..GzDecoder::new(input) })
    }

    /// Reject a truncated stream, unread output or any bytes after its final
    /// block. Call this after reading the expected number of decoded bytes.
    pub fn finish_exact(self) -> io::Result<()> {
        self.0.finish_record("excess DEFLATE data")
    }
}

impl<R: Read> Read for DeflateDecoder<R> {
    fn read(&mut self, dst: &mut [u8]) -> io::Result<usize> {
        self.0.read(dst)
    }
}

/// Read one zlib stream without retaining its entire output. Read to EOF
/// for Adler validation. Bound untrusted output and any accepted padding.
/// The reader can buffer input beyond the end of the record.
pub struct ZlibDecoder<R>(GzDecoder<R>);

impl<R: Read> ZlibDecoder<R> {
    /// Start a decoder with a window constrained by the RFC 1950 header.
    pub fn new(input: R) -> Self {
        Self(GzDecoder { check: Check::Zlib(1), ..GzDecoder::new(input) })
    }

    /// Require exactly the expected output, a valid Adler checksum and no
    /// further bytes (including buffered input) in the supplied record.
    pub fn finish_exact(self) -> io::Result<()> {
        self.0.finish_record("excess zlib data")
    }
}
impl<R: Read> Read for ZlibDecoder<R> {
    fn read(&mut self, dst: &mut [u8]) -> io::Result<usize> {
        self.0.read(dst)
    }
}

/// Incrementally decode one gzip member. Read until EOF to verify the CRC
/// and length. Use [Read::take] to bound output for untrusted input. The
/// decoder may buffer compressed bytes beyond the first member and does
/// not concatenate additional members.
pub struct GzDecoder<R> {
    bits: Bits<R>,
    state: State,
    last: bool,
    history: Output,
    cursor: usize,
    check: Check,
}

impl<R: Read> GzDecoder<R> {
    /// Start a stream. The first nonempty read validates the header.
    pub fn new(input: R) -> Self {
        Self {
            bits: Bits { input: BufReader::new(input), word: 0, left: 0 },
            state: State::Header,
            last: false,
            history: Output { data: Vec::new(), limit: CAPACITY, prefix: false, window: WINDOW },
            cursor: 0,
            check: Check::Gzip { crc: 0, size: 0 },
        }
    }

    /// Verify that the requested bytes are the entire decoded payload and
    /// that there is no data after this member, including buffered input.
    /// Use with a reader bounded to exactly one independently framed record.
    pub fn finish_exact(self) -> io::Result<()> {
        self.finish_record("excess gzip data")
    }

    fn finish_record(mut self, message: &'static str) -> io::Result<()> {
        if self.read(&mut [0])? != 0 || !self.bits.input.fill_buf()?.is_empty() {
            return Err(io::Error::new(io::ErrorKind::InvalidData, message));
        }
        Ok(())
    }

    fn next_block(&self) -> State {
        if self.last { State::Trailer } else { State::Block }
    }

    fn block(&mut self) -> Result<State, Error> {
        self.last = self.bits.take(1)? != 0;
        match self.bits.take(2)? {
            0 => {
                self.bits.word = 0;
                self.bits.left = 0;
                let len = self.bits.take(16)?;
                if self.bits.take(16)? != !len {
                    return Err(Error::Invalid);
                }
                Ok(State::Stored(usize::from(len)))
            }
            1 => Ok(State::Fixed),
            2 => Ok(State::Dynamic(Box::new(dynamic(&mut self.bits)?))),
            _ => Err(Error::Invalid),
        }
    }

    // Keep at least one history window, compacting only once per batch even
    // for callers reading one byte at a time.
    fn fill(&mut self, wanted: usize, ready: impl Fn(&State, &BufReader<R>) -> bool) -> Result<(), Error> {
        if self.cursor >= WINDOW + BATCH {
            let start = self.cursor - WINDOW;
            self.history.data.copy_within(start.., 0);
            self.history.data.truncate(WINDOW);
            self.cursor = WINDOW;
        }
        let end = self.cursor + wanted.min(WINDOW + BATCH - self.cursor);
        while self.history.data.len() < end && ready(&self.state, &self.bits.input) {
            match &mut self.state {
                State::Header => {
                    match self.check {
                        Check::Raw => {}
                        Check::Gzip { .. } => header(&mut self.bits.input)?,
                        Check::Zlib(_) => {
                            let mut pair = [0; 2];
                            self.bits.input.read_exact(&mut pair)?;
                            self.history.window = super::zlib_window(pair)?;
                        }
                    }
                    self.state = State::Block;
                }
                State::Block => self.state = self.block()?,
                State::Stored(left) => {
                    // Commit only bytes actually received. A cut-off stored
                    // block must never expose uninitialised or padded bytes.
                    let n = (*left).min(end - self.history.data.len());
                    if n > 0 {
                        let chunk = self.bits.input.fill_buf()?;
                        if chunk.is_empty() {
                            return Err(io::Error::from(io::ErrorKind::UnexpectedEof).into());
                        }
                        let take = n.min(chunk.len());
                        self.history.space(take)?;
                        self.history.data.extend_from_slice(&chunk[..take]);
                        self.bits.input.consume(take);
                        *left -= take;
                    }
                    if *left == 0 {
                        self.state = self.next_block();
                    }
                }
                State::Fixed | State::Dynamic(_) => {
                    let (lit, dist) = match &self.state {
                        State::Dynamic(tables) => tables.as_ref(),
                        _ => FIXED.as_ref().map_err(|_| Error::Invalid)?,
                    };
                    let before = self.history.data.len();
                    self.history.buffered(&mut self.bits, lit, dist, end)?;
                    if self.history.data.len() == before && self.history.token(&mut self.bits, lit, dist)? {
                        self.state = self.next_block();
                    }
                }
                State::Trailer => {
                    // The running checksum counts bytes delivered to the caller.
                    if self.history.data.len() != self.cursor {
                        break;
                    }
                    self.check.trailer(&mut self.bits.input)?;
                    self.state = State::Done;
                }
                State::Done => break,
                State::Failed(_) => return Err(Error::Invalid),
            }
        }
        Ok(())
    }
}

impl<R: Read> Read for GzDecoder<R> {
    fn read(&mut self, dst: &mut [u8]) -> io::Result<usize> {
        if dst.is_empty() {
            return Ok(0);
        }
        if self.cursor == self.history.data.len() {
            if let State::Failed(error) = &mut self.state {
                return Err(error.take().unwrap_or_else(|| io::ErrorKind::InvalidData.into()));
            }
            if let Err(failure) = self.fill(dst.len(), |_, _| true) {
                let error = match failure {
                    Error::Input(error) => error,
                    other => io::Error::new(io::ErrorKind::InvalidData, other),
                };
                if self.cursor == self.history.data.len() {
                    self.state = State::Failed(None);
                    return Err(error);
                }
                // Read cannot return bytes and an error together. Deliver the
                // good prefix first, then fail all subsequent nonempty reads.
                self.state = State::Failed(Some(error));
            }
        }
        let n = dst.len().min(self.history.data.len() - self.cursor);
        dst[..n].copy_from_slice(&self.history.data[self.cursor..self.cursor + n]);
        self.cursor += n;
        self.check.update(&dst[..n]);
        Ok(n)
    }
}

fn header(reader: &mut impl BufRead) -> Result<(), Error> {
    let mut fixed = [0; 10];
    reader.read_exact(&mut fixed)?;
    let flags = fixed[3];
    if fixed[..3] != [31, 139, 8] || flags & 0xe0 != 0 {
        return Err(Error::Invalid);
    }
    let mut crc = crc32(&fixed);
    if flags & 4 != 0 {
        let mut size = [0; 2];
        reader.read_exact(&mut size)?;
        crc = extend_crc32(crc, &size);
        let mut left = usize::from(u16::from_le_bytes(size));
        let mut buffer = [0; 512];
        while left > 0 {
            let n = left.min(buffer.len());
            reader.read_exact(&mut buffer[..n])?;
            crc = extend_crc32(crc, &buffer[..n]);
            left -= n;
        }
    }
    for mask in [8, 16] {
        if flags & mask == 0 {
            continue;
        }
        loop {
            let bytes = reader.fill_buf()?;
            if bytes.is_empty() {
                return Err(Error::Invalid);
            }
            let nul = bytes.iter().position(|&b| b == 0);
            let n = nul.map_or(bytes.len(), |i| i + 1);
            crc = extend_crc32(crc, &bytes[..n]);
            reader.consume(n);
            if nul.is_some() {
                break;
            }
        }
    }
    if flags & 2 != 0 {
        let mut low = [0; 2];
        reader.read_exact(&mut low)?;
        if low != (crc as u16).to_le_bytes() {
            return Err(Error::Checksum);
        }
    }
    Ok(())
}

/// Decode all RFC 1952 members within a single output budget. Every member
/// has its own DEFLATE window, header and checksum. Empty input, a truncated
/// member and non-gzip trailing bytes are errors. Never preallocate from ISIZE.
pub fn read_gzip_members(input: &[u8], limit: u64) -> Result<Vec<u8>, Error> {
    members(input, limit, false)
}

/// Decode consecutive gzip members at the start of a padded document.
/// The first header is required. After a verified member, bytes that do not
/// form another valid header are ignored. Once a header is accepted, any
/// invalid body or trailer fails the whole document. The output limit applies
/// to the sum of all members. For strict input use [read_gzip_members].
pub fn read_gzip_prefix(input: &[u8], limit: u64) -> Result<Vec<u8>, Error> {
    members(input, limit, true)
}

fn members(input: &[u8], limit: u64, allow_tail: bool) -> Result<Vec<u8>, Error> {
    let mut decoder = GzDecoder::new(input);
    let mut output = Vec::new();
    let mut scratch = [0; 16384];
    loop {
        let left = limit.saturating_sub(output.len() as u64);
        let wanted = (scratch.len() as u64).min(left.saturating_add(1)) as usize;
        let n = decoder.read(&mut scratch[..wanted])?;
        if n > 0 {
            if n as u64 > left {
                return Err(Error::Limit);
            }
            output.try_reserve(n).map_err(|_| Error::Capacity)?;
            output.extend_from_slice(&scratch[..n]);
            continue;
        }
        if decoder.bits.input.fill_buf()?.is_empty() {
            return Ok(output);
        }
        // Keep the buffered compressed bytes and allocated history storage.
        // No bit, distance or checksum from one member survives into the next.
        decoder.bits.word = 0;
        decoder.bits.left = 0;
        decoder.last = false;
        decoder.check = Check::Gzip { crc: 0, size: 0 };
        decoder.cursor = 0;
        decoder.history.data.clear();
        decoder.state = if allow_tail {
            // Validate only the header here. Decoder errors after that point
            // belong to a real member and must never be treated as padding.
            if header(&mut decoder.bits.input).is_err() {
                return Ok(output);
            }
            State::Block
        } else {
            State::Header
        };
    }
}
#[cfg(test)]
mod tests {
    use super::{DeflateDecoder, Error, Read, io, read_gzip_members, read_gzip_prefix};

    #[test]
    fn padded_documents_still_require_complete_members() -> Result<(), Error> {
        // Python gzip.compress(b"svg", mtime=0).
        let member = [31, 139, 8, 0, 0, 0, 0, 0, 0, 255, 43, 46, 75, 7, 0, 144, 37, 69, 3, 3, 0, 0, 0];
        let mut data = member.repeat(2);
        assert!(read_gzip_prefix(&[], 0).is_err());
        assert!(read_gzip_prefix(&member[..9], 3).is_err());
        assert_eq!(read_gzip_members(&data, 6)?, b"svgsvg");
        assert!(matches!(read_gzip_prefix(&data, 5), Err(Error::Limit)));
        for tail in [&[0; 20][..], &member[..9], &[31, 139, 255, 255]] {
            let padded = [data.as_slice(), tail].concat();
            assert!(read_gzip_members(&padded, 6).is_err());
            assert_eq!(read_gzip_prefix(&padded, 6)?, b"svgsvg");
        }
        // Every truncation following a valid second header is an error.
        for end in member.len() + 10..data.len() {
            assert!(read_gzip_prefix(&data[..end], 6).is_err());
        }
        data[member.len() + 15] ^= 1;
        assert!(read_gzip_prefix(&data, 6).is_err());
        Ok(())
    }

    #[test]
    fn exact_record_requires_end_of_output_and_end_of_input() -> io::Result<()> {
        // "hello" as a fixed block, then as two stored blocks.
        for bytes in [&[203, 72, 205, 201, 201, 7, 0][..], &[0, 2, 0, 253, 255, b'h', b'e', 1, 3, 0, 252, 255, b'l', b'l', b'o']] {
            let mut reader = DeflateDecoder::new(bytes);
            let mut five = [0; 5];
            assert_eq!(reader.read(&mut [])?, 0);
            for slot in &mut five {
                reader.read_exact(std::slice::from_mut(slot))?;
            }
            assert_eq!(&five, b"hello");
            reader.finish_exact()?;

            let mut short = DeflateDecoder::new(bytes);
            short.read_exact(&mut five[..4])?;
            assert!(short.finish_exact().is_err());
            for n in 0..bytes.len() {
                let mut cut = DeflateDecoder::new(&bytes[..n]);
                let mut out = Vec::new();
                assert!(cut.read_to_end(&mut out).is_err());
                assert!(b"hello".starts_with(&out));
                assert!(cut.finish_exact().is_err());
            }
            let extra = [bytes, &[0]].concat();
            let mut padded = DeflateDecoder::new(extra.as_slice());
            padded.read_exact(&mut five)?;
            assert!(padded.finish_exact().is_err());
        }
        DeflateDecoder::new(&[3, 0][..]).finish_exact()
    }

    #[test]
    fn a_bounded_reader_leaves_the_following_record_alone() -> io::Result<()> {
        let mut input = &[3, 0, 3, 0][..];
        DeflateDecoder::new(input.by_ref().take(2)).finish_exact()?;
        assert_eq!(input, &[3, 0]);
        DeflateDecoder::new(input).finish_exact()
    }
}
