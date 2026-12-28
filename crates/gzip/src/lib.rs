//! Single-member gzip input and output for documents (RFC 1952).
//!
//! Call [Gz::finish] to write the trailer and flush the sink. Dropping an
//! unfinished writer performs no I/O. Discard its output on any I/O failure.

use std::io::{self, Write};

use nodalia_deflate::{BLOCK_SIZE, Encoder};
pub use nodalia_inflate::GzDecoder;

const DEFAULT_LEVEL: u8 = 6;

/// A deterministic gzip member with optional stored runs for compressed media.
/// Memory use depends on the DEFLATE block size, independent of document size.
pub struct Gz<W> {
    sink: W,
    encoder: Encoder,
    ready: Vec<u8>,
    size: u64,
    crc: u32,
    failed: bool,
}

impl<W: Write> Gz<W> {
    /// Write a gzip header with no timestamp, filename or OS-specific metadata.
    pub fn new(mut sink: W) -> io::Result<Self> {
        sink.write_all(&[0x1f, 0x8b, 8, 0, 0, 0, 0, 0, 0, 255])?;
        Ok(Self { sink, encoder: Encoder::new(DEFAULT_LEVEL), ready: Vec::new(), size: 0, crc: 0, failed: false })
    }

    /// Total accepted input before compression. Includes the pending block.
    pub fn written(&self) -> u64 {
        self.size
    }

    fn check(&self) -> io::Result<()> {
        if self.failed {
            return Err(io::Error::other("gzip output was interrupted"));
        }
        Ok(())
    }

    fn send(&mut self) -> io::Result<()> {
        if !self.ready.is_empty() {
            // A partial write cannot be replayed safely into a sequential sink.
            self.failed = true;
            self.sink.write_all(&self.ready)?;
            self.ready.clear();
            self.failed = false;
        }
        Ok(())
    }

    /// Set true for JPEG, PNG and other precompressed ranges. This switches
    /// block coding inside one member without resetting the CRC or byte count.
    pub fn packed(&mut self, packed: bool) -> io::Result<()> {
        self.check()?;
        self.encoder.set_level(&mut self.ready, if packed { 0 } else { DEFAULT_LEVEL });
        self.send()
    }

    /// Finish the member, write CRC-32 and ISIZE modulo 2³², then flush.
    pub fn finish(mut self) -> io::Result<()> {
        self.check()?;
        self.encoder.finish(&mut self.ready);
        self.ready.extend_from_slice(&self.crc.to_le_bytes());
        self.ready.extend_from_slice(&(self.size as u32).to_le_bytes());
        self.sink.write_all(&self.ready)?;
        self.sink.flush()
    }
}

impl<W: Write> Write for Gz<W> {
    fn write(&mut self, input: &[u8]) -> io::Result<usize> {
        self.check()?;
        let data = &input[..input.len().min(BLOCK_SIZE)];
        let size = self.size.checked_add(data.len() as u64).ok_or_else(|| io::Error::other("gzip input too large"))?;
        self.encoder.push(&mut self.ready, data);
        self.send()?;
        self.crc = nodalia_inflate::extend_crc32(self.crc, data);
        self.size = size;
        Ok(data.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        self.check()?;
        self.encoder.sync(&mut self.ready);
        self.send()?;
        self.failed = true;
        self.sink.flush()?;
        self.failed = false;
        Ok(())
    }
}
