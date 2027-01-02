//! Bounded GIF87a and GIF89a decoding. Callers control playback and looping.
//! See the [format specification](https://www.w3.org/Graphics/GIF/spec-gif89a.txt).

mod lzw;
#[cfg(test)]
mod tests;

/// Caller budgets. Each frame, even a small update, is charged for its entire screen.
#[derive(Clone, Copy, Debug)]
pub struct Limits {
    /// Largest permitted logical screen, in pixels.
    pub max_pixels: u64,
    /// Number of images that can be decoded.
    pub max_frames: usize,
    /// Cumulative logical screen pixels across all images.
    pub max_total_pixels: u64,
}

/// Reasons decoding can stop before the trailer.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    /// A block ended prematurely.
    Truncated,
    /// Invalid structure, palette, rectangle or LZW data.
    Invalid,
    /// A budget, allocation or address space limit was reached.
    Limit,
}

/// One complete display screen, valid until the decoder advances.
#[derive(Debug)]
pub struct Frame<'a> {
    /// Straight RGBA8 in row-major order. Untouched pixels start at transparent black.
    pub rgba: &'a [u8],
    /// Raw frame delay in hundredths of a second, possibly zero.
    pub delay_cs: u16,
}

type Pixel = [u8; 4];
type Palette<'a> = &'a [[u8; 3]];

struct Input<'a>(&'a [u8]);

impl<'a> Input<'a> {
    fn take(&mut self, n: usize) -> Result<&'a [u8], Error> {
        let (data, rest) = self.0.split_at_checked(n).ok_or(Error::Truncated)?;
        self.0 = rest;
        Ok(data)
    }

    fn byte(&mut self) -> Result<u8, Error> {
        let (&value, rest) = self.0.split_first().ok_or(Error::Truncated)?;
        self.0 = rest;
        Ok(value)
    }

    fn word(&mut self) -> Result<u16, Error> {
        Ok(u16::from_le_bytes([self.byte()?, self.byte()?]))
    }

    fn palette(&mut self, packed: u8) -> Result<Palette<'a>, Error> {
        let size = if packed & 0x80 != 0 { 2 << (packed & 7) } else { 0 };
        Ok(self.take(3 * size)?.as_chunks::<3>().0)
    }

    fn skip_blocks(&mut self) -> Result<(), Error> {
        loop {
            let count = self.byte()?;
            if count == 0 {
                return Ok(());
            }
            self.take(usize::from(count))?;
        }
    }

    fn header(&mut self) -> Result<((u32, u32), Palette<'a>), Error> {
        if !matches!(self.take(6)?, b"GIF87a" | b"GIF89a") {
            return Err(Error::Invalid);
        }
        let width = u32::from(self.word()?);
        let height = u32::from(self.word()?);
        if width == 0 || height == 0 {
            return Err(Error::Invalid);
        }
        let packed = self.byte()?;
        self.take(2)?; // Background index and pixel aspect ratio.
        Ok(((width, height), self.palette(packed)?))
    }

    fn extension(&mut self, control: &mut Control) -> Result<(), Error> {
        match self.byte()? {
            0xf9 => {
                if self.byte()? != 4 {
                    return Err(Error::Invalid);
                }
                let packed = self.byte()?;
                control.disposal = (packed >> 2) & 7;
                control.delay = self.word()?;
                control.transparent = (packed & 1 != 0).then_some(self.byte()?);
                if self.byte()? != 0 {
                    return Err(Error::Invalid);
                }
                Ok(())
            }
            label => {
                // Only a graphic rendering block consumes a graphic control extension.
                if label == 0x01 {
                    *control = Control::default()
                }
                self.skip_blocks()
            }
        }
    }
}

/// Read the logical screen size without allocating or validating image data.
pub fn dimensions(bytes: &[u8]) -> Result<(u32, u32), Error> {
    Ok(Input(bytes).header()?.0)
}

#[derive(Default)]
struct Control {
    delay: u16,
    transparent: Option<u8>,
    disposal: u8,
}

#[derive(Clone, Copy)]
struct Rect {
    x: usize,
    y: usize,
    width: usize,
    height: usize,
}

impl Rect {
    fn read(input: &mut Input, screen: (u32, u32)) -> Result<Self, Error> {
        let x = usize::from(input.word()?);
        let y = usize::from(input.word()?);
        let width = usize::from(input.word()?);
        let height = usize::from(input.word()?);
        if width == 0 || height == 0 || x + width > screen.0 as usize || y + height > screen.1 as usize {
            return Err(Error::Invalid);
        }
        Ok(Self { x, y, width, height })
    }

    // Rectangles stay inside a screen whose complete RGBA size fits in memory.
    fn rows(self, stride: usize) -> impl Iterator<Item = std::ops::Range<usize>> {
        (self.y..self.y + self.height).map(move |y| {
            let start = y * stride + self.x;
            start..start + self.width
        })
    }
}

/// A single-pass GIF reader with one reusable screen. Restore-previous frames
/// also save their affected rectangle, at most one screen.
pub struct Decoder<'a> {
    input: Input<'a>,
    screen: (u32, u32),
    global: Palette<'a>,
    remaining: Limits,
    canvas: Vec<Pixel>,
    saved: Vec<Pixel>,
    disposal: Option<Rect>,
    finished: bool,
}

impl<'a> Decoder<'a> {
    /// Validate the header and screen budget. Allocation waits for the first image.
    pub fn new(bytes: &'a [u8], limits: Limits) -> Result<Self, Error> {
        let mut input = Input(bytes);
        let (screen, global) = input.header()?;
        let pixels = u64::from(screen.0) * u64::from(screen.1);
        if pixels > limits.max_pixels || pixels > (isize::MAX as u64) / 4 {
            return Err(Error::Limit);
        }
        Ok(Self { input, screen, global, remaining: limits, canvas: Vec::new(), saved: Vec::new(), disposal: None, finished: false })
    }

    /// The dimensions of every returned screen, in pixels.
    pub fn dimensions(&self) -> (u32, u32) {
        self.screen
    }

    /// Decode the first image as a still, retaining the palette colour even
    /// under transparent pixels. This transfers the canvas without cloning.
    pub fn into_first_rgba8(mut self) -> Result<Vec<u8>, Error> {
        if !self.canvas.is_empty() || self.finished || self.advance(true)?.is_none() {
            return Err(Error::Invalid);
        }
        Ok(self.canvas.into_flattened())
    }

    /// Borrow the next composited frame. After a trailer or error the decoder
    /// always returns `Ok(None)`. A missing trailer is a truncation error.
    pub fn next_frame(&mut self) -> Result<Option<Frame<'_>>, Error> {
        if self.finished {
            return Ok(None);
        }
        self.finished = true;
        let Some(delay_cs) = self.advance(false)? else { return Ok(None) };
        self.finished = false;
        Ok(Some(Frame { rgba: self.canvas.as_flattened(), delay_cs }))
    }

    fn advance(&mut self, still: bool) -> Result<Option<u16>, Error> {
        let mut control = Control::default();
        loop {
            match self.input.byte()? {
                0 => continue,
                0x21 => self.input.extension(&mut control)?,
                0x3b => return Ok(None),
                0x2c => break,
                _ => return Err(Error::Invalid),
            }
        }
        let (w, h) = self.screen;
        let pixels = u64::from(w) * u64::from(h);
        self.remaining.max_frames = self.remaining.max_frames.checked_sub(1).ok_or(Error::Limit)?;
        self.remaining.max_total_pixels = self.remaining.max_total_pixels.checked_sub(pixels).ok_or(Error::Limit)?;
        let area = Rect::read(&mut self.input, self.screen)?;
        let flags = self.input.byte()?;
        let local = self.input.palette(flags)?;
        let palette = if local.is_empty() { self.global } else { local };
        if palette.is_empty() {
            return Err(Error::Invalid);
        }
        if self.canvas.is_empty() {
            self.canvas.try_reserve_exact(pixels as usize).map_err(|_| Error::Limit)?;
            self.canvas.resize(pixels as usize, [0; 4]);
        }
        if !still {
            self.prepare(area, control.disposal)?;
        }
        let stride = w as usize;
        let mut rows = display_rows(area.height, flags & 0x40 != 0);
        let (mut offset, mut end) = (0, 0);
        lzw::decode(&mut self.input, area.width * area.height, |index| {
            if offset == end {
                let row = rows.next().ok_or(Error::Invalid)?;
                offset = (area.y + row) * stride + area.x;
                end = offset + area.width;
            }
            let transparent = Some(index) == control.transparent;
            if !transparent || still {
                let &[r, g, b] = palette.get(usize::from(index)).ok_or(Error::Invalid)?;
                let pixel = self.canvas.get_mut(offset).ok_or(Error::Invalid)?;
                *pixel = [r, g, b, if transparent { 0 } else { 255 }];
            }
            offset += 1;
            Ok(())
        })?;
        Ok(Some(control.delay))
    }

    fn prepare(&mut self, area: Rect, disposal: u8) -> Result<(), Error> {
        let stride = self.screen.0 as usize;
        // An empty snapshot for a pending rectangle means restore to background.
        if let Some(previous) = self.disposal.take() {
            let mut saved = self.saved.chunks_exact(previous.width);
            for range in previous.rows(stride) {
                let row = self.canvas.get_mut(range).ok_or(Error::Invalid)?;
                if let Some(old) = saved.next() { row.copy_from_slice(old) } else { row.fill([0; 4]) }
            }
            self.saved.clear();
        }
        if disposal == 3 {
            self.saved.try_reserve_exact(area.width * area.height).map_err(|_| Error::Limit)?;
            for range in area.rows(stride) {
                self.saved.extend_from_slice(self.canvas.get(range).ok_or(Error::Invalid)?);
            }
        }
        self.disposal = matches!(disposal, 2 | 3).then_some(area);
        Ok(())
    }
}

fn display_rows(height: usize, interlaced: bool) -> impl Iterator<Item = usize> {
    let passes: &[(usize, usize)] = if interlaced { &[(0, 8), (4, 8), (2, 4), (1, 2)] } else { &[(0, 1)] };
    passes.iter().flat_map(move |&(first, step)| (first..height).step_by(step))
}
