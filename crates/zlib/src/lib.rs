//! RFC 1950 streams for embedded image data. Raw DEFLATE, zlib and gzip
//! use different framing and may not be substituted for each other.
//!
//! For large documents, append each band with [Encoder::push]. Complete
//! bytes can be drained after any push. Call [Encoder::finish] exactly once.

pub use nodalia_inflate::{Error, ZlibDecoder, read_zlib_bounded_record, read_zlib_member, read_zlib_record};

/// An RFC 1950 writer. It retains at most one raw block for the final flag.
pub struct Encoder {
    inner: nodalia_deflate::Encoder,
    checksum: u32,
    header: Option<[u8; 2]>,
}

impl Encoder {
    /// Compression effort, clamped to 0 through 9. Use 0 for stored blocks.
    pub fn new(level: u8) -> Self {
        // DEFLATE, 32 KiB window, no dictionary. The flag byte encodes the
        // effort indicator and FCHECK so the header is divisible by 31.
        let flags = match level {
            0..=1 => 0x01,
            2..=5 => 0x5e,
            6 => 0x9c,
            _ => 0xda,
        };
        Self { inner: nodalia_deflate::Encoder::new(level), checksum: 1, header: Some([0x78, flags]) }
    }

    fn start(&mut self, out: &mut Vec<u8>) {
        if let Some(header) = self.header.take() {
            out.extend_from_slice(&header);
        }
    }

    /// Append to the stream without introducing a boundary between bands.
    pub fn push(&mut self, out: &mut Vec<u8>, bytes: &[u8]) {
        self.start(out);
        self.checksum = nodalia_inflate::extend_adler32(self.checksum, bytes);
        self.inner.push(out, bytes);
    }

    /// End the stream and append the big-endian Adler-32 trailer.
    pub fn finish(self, out: &mut Vec<u8>) {
        self.finish_with(out, &[]);
    }

    /// Finish with a borrowed final band, including it in the trailer checksum.
    pub fn finish_with(mut self, out: &mut Vec<u8>, bytes: &[u8]) {
        self.start(out);
        let checksum = nodalia_inflate::extend_adler32(self.checksum, bytes);
        self.inner.finish_with(out, bytes);
        out.extend_from_slice(&checksum.to_be_bytes());
    }
}

/// Encode one in-memory resource. No timestamp or metadata is added.
pub fn compress(data: &[u8], level: u8) -> Vec<u8> {
    let mut buffer = Vec::new();
    Encoder::new(level).finish_with(&mut buffer, data);
    buffer
}
