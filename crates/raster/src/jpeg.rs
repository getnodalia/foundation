//! Walk JPEG headers up to the start of scan, without decoding pixels.

// Header probes can end in a thumbnail. Editors need whole segments so
// that lengths, following markers and compressed data are never conflated.
struct Markers<'a> {
    rest: &'a [u8],
    allow_prefix: bool,
}

impl<'a> Markers<'a> {
    fn new(bytes: &'a [u8]) -> Option<Self> {
        Some(Self { rest: bytes.strip_prefix(&[0xff, 0xd8])?, allow_prefix: true })
    }
}

impl<'a> Iterator for Markers<'a> {
    type Item = (u8, &'a [u8]);

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            let input = std::mem::take(&mut self.rest).strip_prefix(&[0xff])?;
            let (&code, tail) = input.split_first()?;
            match code {
                0xff => self.rest = input,
                0x01 | 0xd0..=0xd8 => self.rest = tail,
                0x00 | 0xd9 | 0xda => return None,
                _ => {
                    let (&len, payload) = tail.split_first_chunk::<2>()?;
                    let n = usize::from(u16::from_be_bytes(len)).checked_sub(2)?;
                    let (part, rest) = payload.split_at_checked(if self.allow_prefix { n.min(payload.len()) } else { n })?;
                    self.rest = rest;
                    return Some((code, part));
                }
            }
        }
    }
}

/// Borrow complete (marker code, payload) pairs before the first scan.
/// Skip fill bytes and standalone markers. A bad length ends iteration.
pub fn segments(bytes: &[u8]) -> impl Iterator<Item = (u8, &[u8])> {
    Markers { rest: bytes.strip_prefix(&[0xff, 0xd8]).unwrap_or_default(), allow_prefix: false }
}

/// Physical density of a JFIF APP0 payload. Unitless aspect ratios and
/// missing axes cannot establish physical size.
pub fn jfif_dpi(data: &[u8]) -> Option<(f64, f64)> {
    let &[_, _, unit, a, b, c, d] = data.strip_prefix(b"JFIF\0")?.first_chunk::<7>()?;
    let scale = match unit {
        1 => 1.0,
        2 => 2.54,
        _ => return None,
    };
    let (x, y) = (u16::from_be_bytes([a, b]), u16::from_be_bytes([c, d]));
    (x != 0 && y != 0).then_some((f64::from(x) * scale, f64::from(y) * scale))
}

/// JFIF horizontal and vertical dots per inch. The 12-byte prefix
/// through Ydensity suffices even when no thumbnail bytes are available.
pub fn dpi(bytes: &[u8]) -> Option<(f64, f64)> {
    let (_, payload) = Markers::new(bytes)?.find(|(code, data)| *code == 0xe0 && data.starts_with(b"JFIF\0"))?;
    jfif_dpi(payload)
}

/// Remove JFIF APP0 records for a four-component JPEG. Keep other APP0
/// records, colour markers and the complete first scan and following bytes.
/// Compact retained spans once, even with repeated JFIF markers.
pub fn strip_jfif(bytes: &mut Vec<u8>) {
    if !bytes.starts_with(&[0xff, 0xd8]) {
        return;
    }
    let mut at = 2;
    let (mut kept, mut copied) = (0, 0);
    loop {
        let mut iter = Markers { rest: &bytes[at..], allow_prefix: false };
        let Some((code, data)) = iter.next() else { break };
        at = bytes.len() - iter.rest.len();
        if code == 0xe0 && data.starts_with(b"JFIF\0") {
            // A complete marker includes FF, code, the two length bytes
            // and its declared payload. Do not remove preceding fill bytes.
            let start = at - data.len() - 4;
            if copied != kept {
                bytes.copy_within(kept..start, copied);
            }
            copied += start - kept;
            kept = at;
        }
    }
    if kept != 0 {
        bytes.copy_within(kept.., copied);
        bytes.truncate(copied + (bytes.len() - kept));
    }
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
