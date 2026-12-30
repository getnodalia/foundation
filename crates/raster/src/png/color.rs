//! PNG colour hints before the palette or image data. The application
//! decides which colour spaces it understands and how to handle conflicts.

use super::{chunk, header};
use nodalia_inflate::{crc32, read_zlib_bounded_record};

/// The file's colour declarations. Matching ICC, sRGB and gamma policies
/// belong to the consumer. No profile is inflated until explicitly requested.
#[derive(Clone, Copy, Debug, Default)]
pub struct Hints<'a> {
    /// sRGB rendering intent, in the range 0 through 3.
    pub srgb: Option<u8>,
    /// Image gamma, as stored (not its reciprocal).
    pub gamma: Option<f32>,
    /// White, red, green and blue xy coordinates, in that order.
    pub primaries: Option<[(f32, f32); 4]>,
    profile: Option<&'a [u8]>,
}

impl Hints<'_> {
    /// A complete, independently checksummed ICC payload within the byte
    /// limit. The consumer must still validate its ICC structure.
    pub fn icc(&self, limit: usize) -> Option<Vec<u8>> {
        let (bytes, rest) = read_zlib_bounded_record(self.profile?, limit).ok()?;
        (rest.is_empty() && !bytes.is_empty()).then_some(bytes)
    }
}

fn scaled(bytes: [u8; 4]) -> f32 {
    u32::from_be_bytes(bytes) as f32 / 100_000.0
}

pub(super) fn profile(data: &[u8]) -> Option<&[u8]> {
    let n = data.iter().take(80).position(|&b| b == 0)?;
    let name = &data[..n];
    if name.is_empty()
        || name.starts_with(b" ")
        || name.ends_with(b" ")
        || name.windows(2).any(|p| p == b"  ")
        || !name.iter().all(|v| matches!(v, 32..=126 | 161..=255))
    {
        return None;
    }
    data[n + 1..].strip_prefix(&[0]).filter(|p| !p.is_empty())
}

/// Read the first valid hint of each kind. Verify the header and relevant
/// CRCs, skip unrelated chunks by length and never touch compressed pixels.
pub fn hints(bytes: &[u8]) -> Hints<'_> {
    let mut hints = Hints::default();
    let Some(mut rest) = header(bytes) else { return hints };
    while let Some(c) = chunk(&mut rest) {
        match c.kind {
            b"PLTE" | b"IDAT" | b"IEND" | b"IHDR" => break,
            b"sRGB" if hints.srgb.is_none() && c.data.len() == 1 && c.data[0] <= 3 && crc32(c.tagged) == c.crc => hints.srgb = Some(c.data[0]),
            b"gAMA" if hints.gamma.is_none() && c.data.len() == 4 && crc32(c.tagged) == c.crc => {
                if let Ok(word) = c.data.try_into() {
                    let gamma = scaled(word);
                    if gamma > 0.0 {
                        hints.gamma = Some(gamma);
                    }
                }
            }
            b"cHRM" if hints.primaries.is_none() && c.data.len() == 32 && crc32(c.tagged) == c.crc => {
                let mut points = [(0.0, 0.0); 4];
                for (pair, point) in c.data.as_chunks::<8>().0.iter().zip(&mut points) {
                    let &[x0, x1, x2, x3, y0, y1, y2, y3] = pair;
                    *point = (scaled([x0, x1, x2, x3]), scaled([y0, y1, y2, y3]));
                }
                hints.primaries = Some(points);
            }
            b"iCCP" if hints.profile.is_none() && crc32(c.tagged) == c.crc => hints.profile = profile(c.data),
            _ => {}
        }
    }
    hints
}
