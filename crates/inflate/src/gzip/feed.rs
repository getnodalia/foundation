//! Push-driven decoder for packaged WebAssembly and other single-member downloads.
use std::collections::VecDeque;
use std::io::{self, BufReader};

use super::{BATCH, Error, GzDecoder, State, header};

// Bound optional names and comments when the sender has not yet supplied a terminator.
const HEADER_LIMIT: usize = 128 << 10;

/// Feed one gzip member in arbitrary chunks. The output cap applies to the whole
/// download. Headers including optional metadata may occupy at most 128 KiB.
/// Always call [Self::finish] to verify the trailer before accepting the result.
/// A failed or finished stream refuses further writes.
pub struct GzipFeed {
    decoder: GzDecoder<VecDeque<u8>>,
    remaining: usize,
    probe: usize,
    closed: bool,
}

impl GzipFeed {
    /// Set the maximum total number of uncompressed bytes. Does not reserve that amount.
    pub fn new(limit: usize) -> Self {
        Self { decoder: GzDecoder::new(VecDeque::new()), remaining: limit, probe: 10, closed: false }
    }

    /// Return bytes ready so far. Even a nonempty chunk may yield no output.
    pub fn push(&mut self, data: &[u8]) -> io::Result<Vec<u8>> {
        self.feed(data, false)
    }

    /// Signal EOF, check CRC-32 and ISIZE, reject truncation or extra input,
    /// and return the final bytes.
    pub fn finish(&mut self) -> io::Result<Vec<u8>> {
        self.feed(&[], true)
    }

    fn feed(&mut self, data: &[u8], last: bool) -> io::Result<Vec<u8>> {
        if self.closed {
            return Err(io::ErrorKind::BrokenPipe.into());
        }
        self.closed = true;
        let mut out = Vec::new();
        for part in data.chunks(BATCH) {
            let input = self.decoder.bits.input.get_mut();
            input.try_reserve(part.len()).map_err(|_| io::ErrorKind::OutOfMemory)?;
            input.extend(part);
            self.pump(false, &mut out).map_err(invalid)?;
        }
        if last {
            self.pump(true, &mut out).map_err(invalid)?;
        }
        self.closed = last;
        Ok(out)
    }

    fn pump(&mut self, last: bool, out: &mut Vec<u8>) -> Result<(), Error> {
        let d = &mut self.decoder;
        if matches!(d.state, State::Header) {
            // No read-ahead yet. Probe on a borrowed slice so an incomplete
            // optional header doesn't consume input or require a second copy.
            let queue = d.bits.input.get_mut();
            let size = queue.len().min(HEADER_LIMIT);
            if size < self.probe && !last {
                return Ok(());
            }
            let mut prefix = &queue.make_contiguous()[..size];
            if size >= 10 && (prefix[..3] != [31, 139, 8] || prefix[3] & 0xe0 != 0) {
                return Err(Error::Invalid);
            }
            if let Err(error) = header(&mut prefix) {
                if last || size == HEADER_LIMIT {
                    return Err(error);
                }
                // Retry geometrically even when the network delivers one byte at a time.
                self.probe = (size * 2).min(HEADER_LIMIT);
                return Ok(());
            }
            let consumed = size - prefix.len();
            queue.drain(..consumed);
            d.state = State::Block;
        }
        loop {
            let wanted = self.remaining.saturating_add(1).min(BATCH);
            d.fill(wanted, |state, input| last || ready(state, available(input)))?;
            let produced = &d.history.data[d.cursor..];
            if produced.len() > self.remaining {
                return Err(Error::Limit);
            }
            if produced.is_empty() {
                if matches!(d.state, State::Done) && available(&d.bits.input) != 0 {
                    return Err(Error::Invalid);
                }
                return Ok(());
            }
            out.try_reserve(produced.len()).map_err(|_| Error::Capacity)?;
            out.extend_from_slice(produced);
            self.remaining -= produced.len();
            d.check.update(produced);
            d.cursor += produced.len();
        }
    }
}

fn available(input: &BufReader<VecDeque<u8>>) -> usize {
    input.buffer().len() + input.get_ref().len()
}

// Never start a variable-width operation unless it can complete without
// another network chunk. At EOF the ordinary reader checks exact lengths.
fn ready(state: &State, bytes: usize) -> bool {
    let need = match state {
        // 3 flag bits, 14 counts, 19 three-bit lengths and at most 318
        // seven-bit codes. Repeat codes cost fewer bits per output length.
        State::Block => 300,
        // Literal/length, length extras, distance and its extras use at most 48 bits.
        State::Fixed | State::Dynamic(_) => 6,
        State::Stored(n) => usize::from(*n != 0),
        State::Trailer => 8,
        State::Header | State::Failed(_) | State::Done => 0,
    };
    bytes >= need
}

fn invalid(error: Error) -> io::Error {
    match error {
        Error::Input(e) => e,
        other => io::Error::new(io::ErrorKind::InvalidData, other),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::crc32;

    fn stored(plain: &[u8]) -> Vec<u8> {
        let mut bytes = vec![31, 139, 8, 0, 0, 0, 0, 0, 0, 255, 1];
        let n = plain.len() as u16;
        bytes.extend(n.to_le_bytes());
        bytes.extend((!n).to_le_bytes());
        bytes.extend_from_slice(plain);
        bytes.extend(crc32(plain).to_le_bytes());
        bytes.extend((plain.len() as u32).to_le_bytes());
        bytes
    }

    fn collect(data: &[u8], cut: usize, limit: usize) -> io::Result<Vec<u8>> {
        let mut decoder = GzipFeed::new(limit);
        let mut out = Vec::new();
        for part in data.chunks(cut) {
            out.extend(decoder.push(part)?);
        }
        out.extend(decoder.finish()?);
        Ok(out)
    }

    #[test]
    fn fragmented_member_streams_before_the_trailer() -> io::Result<()> {
        let plain: Vec<_> = (0..=255u8).cycle().take(65000).collect();
        let data = stored(&plain);
        for cut in [1, 7, 8191, BATCH, data.len()] {
            assert_eq!(collect(&data, cut, plain.len())?, plain);
        }
        let mut decoder = GzipFeed::new(plain.len());
        let mut out = decoder.push(&data[..400])?;
        assert!(!out.is_empty());
        out.extend(decoder.push(&data[400..])?);
        out.extend(decoder.finish()?);
        assert_eq!(out, plain);
        assert!(decoder.push(&[]).is_err());
        assert!(decoder.finish().is_err());
        assert!(collect(&data, 47, plain.len() - 1).is_err());
        assert_eq!(collect(&stored(&[]), 1, 0)?, b"");
        Ok(())
    }

    #[test]
    fn optional_header_and_trailer_are_checked_across_pushes() -> io::Result<()> {
        let mut data = stored(b"sample");
        data[3] = 30;
        data.splice(10..10, *b"\x03\0xyzfile\0comment\0");
        let at = data.len() - 19;
        let check = crc32(&data[..at]) as u16;
        data.splice(at..at, check.to_le_bytes());
        assert_eq!(collect(&data, 1, 6)?, b"sample");
        for i in 0..data.len() {
            assert!(collect(&data[..i], 1, 6).is_err());
        }
        for i in [at, data.len() - 8, data.len() - 1] {
            data[i] ^= 1;
            assert!(collect(&data, 2, 6).is_err());
            data[i] ^= 1;
        }
        data.push(0);
        assert!(collect(&data, 1, 6).is_err());
        let mut decoder = GzipFeed::new(1);
        assert!(decoder.push(&data).is_err() || decoder.finish().is_err());
        assert!(decoder.push(&stored(&[])).is_err());
        Ok(())
    }

    #[test]
    fn fixed_and_dynamic_blocks_survive_byte_at_a_time_input() -> io::Result<()> {
        // Independent RFC 1951 streams for "hello" and 32769 copies of 'A'.
        let mut dynamic = vec![237, 193, 129, 0, 0, 0, 0, 128, 32, 182, 253, 165, 22, 169, 10];
        dynamic.resize(46, 0);
        dynamic.push(104);
        for (plain, block) in [(b"hello".to_vec(), vec![203, 72, 205, 201, 201, 7, 0]), (vec![65; 32769], dynamic)] {
            let mut data = stored(&plain);
            data.splice(10..data.len() - 8, block);
            assert_eq!(collect(&data, 1, plain.len())?, plain);
            assert!(collect(&data, 1, plain.len() - 1).is_err());
        }
        Ok(())
    }

    #[test]
    fn name_without_a_terminator_does_not_buffer_forever() {
        let mut data = vec![31, 139, 8, 8, 0, 0, 0, 0, 0, 255];
        data.resize(HEADER_LIMIT, 1);
        let mut decoder = GzipFeed::new(0);
        assert!(decoder.push(&data).is_err());
    }
}
