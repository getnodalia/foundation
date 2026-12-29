//! Walk JPEG headers up to the start of scan, without decoding pixels.

struct Markers<'a>(&'a [u8]);

impl<'a> Markers<'a> {
    fn new(bytes: &'a [u8]) -> Option<Self> {
        bytes.strip_prefix(&[0xff, 0xd8]).map(Self)
    }
}

impl<'a> Iterator for Markers<'a> {
    type Item = (u8, &'a [u8]);

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            let input = std::mem::take(&mut self.0).strip_prefix(&[0xff])?;
            let (&code, tail) = input.split_first()?;
            match code {
                0xff => self.0 = input,
                0x01 | 0xd0..=0xd8 => self.0 = tail,
                0x00 | 0xd9 | 0xda => return None,
                _ => {
                    let (&len, payload) = tail.split_first_chunk::<2>()?;
                    let n = usize::from(u16::from_be_bytes(len)).checked_sub(2)?;
                    // A header probe may end before the thumbnail. Never
                    // borrow bytes from the next marker as metadata.
                    let (part, rest) = payload.split_at(n.min(payload.len()));
                    self.0 = rest;
                    return Some((code, part));
                }
            }
        }
    }
}

/// JFIF horizontal and vertical dots per inch. The 12-byte prefix
/// through Ydensity suffices even when no thumbnail bytes are available.
/// Unitless ratios and zero densities do not establish physical size.
pub fn dpi(bytes: &[u8]) -> Option<(f64, f64)> {
    for (marker, data) in Markers::new(bytes)? {
        if marker != 0xe0 || !data.starts_with(b"JFIF\0") {
            continue;
        }
        let &[_, _, _, _, _, _, _, unit, a, b, c, d] = data.first_chunk::<12>()?;
        let scale = match unit {
            1 => 1.0,
            2 => 2.54,
            _ => return None,
        };
        let (x, y) = (u16::from_be_bytes([a, b]), u16::from_be_bytes([c, d]));
        return (x != 0 && y != 0).then_some((f64::from(x) * scale, f64::from(y) * scale));
    }
    None
}

/// Whether a progressive frame samples any component more finely than
/// its first on either axis. Baseline frames are deliberately excluded.
/// This is a compatibility check for decoders with restricted upsampling.
pub fn progressive_finer_than_first(bytes: &[u8]) -> bool {
    let Some(markers) = Markers::new(bytes) else { return false };
    for (marker, data) in markers {
        match marker {
            0xc2 | 0xc6 | 0xca | 0xce => {
                let Some((header, components)) = data.split_first_chunk::<6>() else { return false };
                let count = usize::from(header[5]);
                let mut sampling = components.chunks(3).take(count).filter_map(|c| c.get(1).copied());
                let Some(first) = sampling.next() else { return false };
                return sampling.any(|s| s >> 4 > first >> 4 || s & 15 > first & 15);
            }
            0xc0..=0xc3 | 0xc5..=0xc7 | 0xc9..=0xcb | 0xcd..=0xcf => break,
            _ => {}
        }
    }
    false
}
