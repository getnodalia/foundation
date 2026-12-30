//! PNG resolution in pixels per metre. Skip image data and unrelated
//! ancillary chunks by their lengths. Only fixed-size metadata needs a CRC.

pub mod decode;

use crate::resolution::{INCH, to_ppm};
use nodalia_inflate::crc32;

const SIGNATURE: &[u8] = b"\x89PNG\r\n\x1a\n";
const AFTER_HEADER: usize = 8 + 12 + 13;
const MAX_CHUNKS: usize = 4096;

struct Chunk<'a> {
    kind: &'a [u8; 4],
    data: &'a [u8],
    tagged: &'a [u8],
    crc: u32,
}

fn chunk<'a>(rest: &mut &'a [u8]) -> Option<Chunk<'a>> {
    let (&length, tail) = rest.split_first_chunk::<4>()?;
    let length = usize::try_from(u32::from_be_bytes(length)).ok()?;
    let (tagged, tail) = tail.split_at_checked(length.checked_add(4)?)?;
    let (kind, data) = tagged.split_first_chunk::<4>()?;
    let (&crc, tail) = tail.split_first_chunk::<4>()?;
    *rest = tail;
    Some(Chunk { kind, data, tagged, crc: u32::from_be_bytes(crc) })
}

fn header(bytes: &[u8]) -> Option<&[u8]> {
    let mut rest = bytes.strip_prefix(SIGNATURE)?;
    let ihdr = chunk(&mut rest)?;
    (ihdr.kind == b"IHDR" && ihdr.data.len() == 13 && crc32(ihdr.tagged) == ihdr.crc).then_some(rest)
}

/// Read a metric pHYs before the first image data. Reject damaged, relative
/// and zero densities. Keep both integer axes for callers testing equality.
pub fn pixels_per_metre(bytes: &[u8]) -> Option<(u32, u32)> {
    let mut rest = header(bytes)?;
    for _ in 0..MAX_CHUNKS {
        let c = chunk(&mut rest)?;
        match c.kind {
            b"IDAT" | b"IEND" | b"IHDR" => break,
            b"pHYs" => {
                let (&x, tail) = c.data.split_first_chunk::<4>()?;
                let (&y, unit) = tail.split_first_chunk::<4>()?;
                let (x, y) = (u32::from_be_bytes(x), u32::from_be_bytes(y));
                return (unit == [1] && x != 0 && y != 0 && crc32(c.tagged) == c.crc).then_some((x, y));
            }
            _ => {}
        }
    }
    None
}

/// Read horizontal and vertical dots per inch without rounding.
pub fn dpi(bytes: &[u8]) -> Option<(f64, f64)> {
    let (x, y) = pixels_per_metre(bytes)?;
    Some((f64::from(x) * INCH, f64::from(y) * INCH))
}

/// Borrow complete PNG chunk types and payloads up to and including IEND.
/// No payload CRC is implied here. Use pixels_per_metre for a checked density.
pub fn chunks(bytes: &[u8]) -> impl Iterator<Item = (&[u8], &[u8])> {
    let mut rest = bytes.strip_prefix(SIGNATURE).unwrap_or_default();
    std::iter::from_fn(move || {
        let c = chunk(&mut rest)?;
        if c.kind == b"IEND" {
            rest = &[];
        }
        Some((c.kind.as_slice(), c.data))
    })
}

/// A metric pHYs chunk with independent axes, including framing and CRC.
pub fn density_chunk(x: u32, y: u32) -> [u8; 21] {
    let mut field = [0u8; 21];
    field[..4].copy_from_slice(&9u32.to_be_bytes());
    field[4..8].copy_from_slice(b"pHYs");
    field[8..12].copy_from_slice(&x.to_be_bytes());
    field[12..16].copy_from_slice(&y.to_be_bytes());
    field[16] = 1;
    let crc = crc32(&field[4..17]);
    field[17..].copy_from_slice(&crc.to_be_bytes());
    field
}

// Validate the frame before any edit. Visit each density span, including
// misplaced or duplicate ones. Never search inside compressed data.
fn inspect(bytes: &[u8], mut density: impl FnMut(usize, usize) -> Option<()>) -> Option<()> {
    let mut rest = header(bytes)?;
    let mut image = false;
    for _ in 0..MAX_CHUNKS {
        let start = bytes.len() - rest.len();
        let c = chunk(&mut rest)?;
        match c.kind {
            b"pHYs" => density(start, bytes.len() - rest.len())?,
            b"IHDR" => return None,
            b"IDAT" => image = true,
            b"IEND" => return (image && c.data.is_empty() && crc32(c.tagged) == c.crc).then_some(()),
            _ => {}
        }
    }
    None
}

/// Return a PNG with exactly one metric density tag after IHDR.
/// Preserve image data, other chunks and trailing bytes verbatim. Return
/// None on incomplete framing, a zero axis or an exhausted scan budget.
pub fn with_density(bytes: &[u8], x: u32, y: u32) -> Option<Vec<u8>> {
    if x == 0 || y == 0 {
        return None;
    }
    let mut begin = AFTER_HEADER;
    let mut out = Vec::new();
    let start = || {
        let mut v = Vec::new();
        v.try_reserve_exact(bytes.len().checked_add(21)?).ok()?;
        v.extend_from_slice(bytes.get(..AFTER_HEADER)?);
        v.extend_from_slice(&density_chunk(x, y));
        Some(v)
    };
    inspect(bytes, |at, end| {
        if out.is_empty() {
            out = start()?;
        }
        out.extend_from_slice(bytes.get(begin..at)?);
        begin = end;
        Some(())
    })?;
    if out.is_empty() {
        out = start()?;
    }
    out.extend_from_slice(bytes.get(begin..)?);
    Some(out)
}

/// Insert one metric pHYs immediately after IHDR in the caller's buffer.
/// Return false without modifying the input if a density already exists,
/// framing is incomplete, the scan budget is exhausted or allocation fails.
/// The IDAT payloads are neither validated nor recompressed.
pub fn insert_dpi(bytes: &mut Vec<u8>, dpi: f64) -> bool {
    let Some(ppm) = to_ppm(dpi) else { return false };
    if inspect(bytes, |_, _| None).is_none() {
        return false;
    }
    let field = density_chunk(ppm, ppm);
    if bytes.try_reserve(field.len()).is_err() {
        return false;
    }
    let old_len = bytes.len();
    bytes.resize(old_len + field.len(), 0);
    bytes.copy_within(AFTER_HEADER..old_len, AFTER_HEADER + field.len());
    bytes[AFTER_HEADER..AFTER_HEADER + field.len()].copy_from_slice(&field);
    true
}
