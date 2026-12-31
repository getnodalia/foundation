//! Borrowed BMP and QOI input. Reading dimensions does not allocate or
//! require the last pixel. Validate payload bounds before reserving output.
use crate::{encode::Layout, qoi};
mod bmp;

/// Failure to read an image.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Error {
    /// Invalid header, missing bytes or inconsistent pixels.
    Invalid,
    /// Size overflow, allocation failure or the caller's budget was exceeded.
    Limit,
    /// A BMP variant requiring a compatibility reader.
    Unsupported,
}

use Error::{Invalid, Limit};

enum Source<'a> {
    Bmp(bmp::Bitmap<'a>),
    Qoi(&'a [u8]),
}

/// Holds only the parsed layout and references into the original file.
pub struct Decoder<'a> {
    width: u32,
    height: u32,
    layout: Layout,
    source: Source<'a>,
}

impl<'a> Decoder<'a> {
    /// Parse a Windows BMP header and its colour table, including RLE4 and RLE8.
    pub fn bmp(bytes: &'a [u8]) -> Result<Self, Error> {
        bmp::parse(bytes)
    }

    /// Parse the 14-byte QOI header. The colour space flag never changes samples.
    pub fn qoi(bytes: &'a [u8]) -> Result<Self, Error> {
        let header = bytes.get(..14).ok_or(Invalid)?;
        if !header.starts_with(b"qoif") || header[13] > 1 {
            return Err(Invalid);
        }
        let width = u32::from_be_bytes(header[4..8].try_into().map_err(|_| Invalid)?);
        let height = u32::from_be_bytes(header[8..12].try_into().map_err(|_| Invalid)?);
        let layout = match header[12] {
            3 => Layout::Rgb,
            4 => Layout::Rgba,
            _ => return Err(Invalid),
        };
        if width == 0 || height == 0 {
            return Err(Invalid);
        }
        Ok(Self { width, height, layout, source: Source::Qoi(&bytes[14..]) })
    }

    /// Width and height before any scaling.
    pub fn dimensions(&self) -> (u32, u32) {
        (self.width, self.height)
    }

    /// Output layout after expanding palettes and dropping reserved bytes.
    pub fn layout(&self) -> Layout {
        self.layout
    }

    /// Number of bytes each decoded pixel takes.
    pub fn bytes_per_pixel(&self) -> u64 {
        self.layout.channels() as u64
    }

    /// RGB colour table in file order, including unused entries.
    pub fn palette(&self) -> Option<Vec<[u8; 3]>> {
        match &self.source {
            Source::Bmp(b) => b.palette(),
            Source::Qoi(_) => None,
        }
    }

    /// Check BMP row bounds or RLE packet geometry, or the end marker and minimum
    /// possible compressed size for QOI. Pixel content still needs decoding.
    pub fn check_payload(&self) -> Result<(), Error> {
        match &self.source {
            Source::Bmp(b) => b.check_payload(self.width, self.height),
            Source::Qoi(data) => qoi::payload(data, u64::from(self.width) * u64::from(self.height)).map(|_| ()),
        }
    }

    /// Decoded RGB or RGBA, tightly packed top to bottom.
    pub fn samples8(&self, max_bytes: u64) -> Result<Vec<u8>, Error> {
        self.collect(self.layout.channels(), max_bytes)
    }

    /// Straight RGBA, including RGB under zero opacity.
    pub fn rgba8(&self, max_bytes: u64) -> Result<Vec<u8>, Error> {
        self.collect(4, max_bytes)
    }

    /// Fill an existing straight RGBA surface of exactly width × height × 4
    /// bytes. Discard its contents if the method returns an error.
    pub fn read_rgba8_into(&self, out: &mut [u8]) -> Result<(), Error> {
        if out.len() != self.length(4, u64::MAX)? {
            return Err(Invalid);
        }
        self.read(4, out)
    }

    fn length(&self, channels: usize, max_bytes: u64) -> Result<usize, Error> {
        let pixels = u64::from(self.width) * u64::from(self.height);
        let bytes = pixels.checked_mul(channels as u64).ok_or(Limit)?;
        if bytes > max_bytes || bytes > isize::MAX as u64 {
            return Err(Limit);
        }
        Ok(bytes as usize)
    }

    fn collect(&self, channels: usize, max_bytes: u64) -> Result<Vec<u8>, Error> {
        let len = self.length(channels, max_bytes)?;
        self.check_payload()?;
        let mut out = Vec::new();
        out.try_reserve_exact(len).map_err(|_| Limit)?;
        out.resize(len, 0);
        self.read(channels, &mut out)?;
        Ok(out)
    }

    fn read(&self, channels: usize, out: &mut [u8]) -> Result<(), Error> {
        match &self.source {
            Source::Bmp(b) => b.read(self.width, self.height, channels, out),
            Source::Qoi(data) => qoi::read(data, self.layout, channels, out),
        }
    }
}
