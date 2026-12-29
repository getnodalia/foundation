//! PNG resolution in pixels per metre. Skip image data and unrelated
//! ancillary chunks by their lengths. Only fixed-size metadata needs a CRC.

use nodalia_inflate::crc32;

const SIGNATURE: &[u8] = b"\x89PNG\r\n\x1a\n";
const AFTER_HEADER: usize = 8 + 12 + 13;
const MAX_CHUNKS: usize = 4096;
const METRES_PER_INCH: f64 = 0.0254;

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
    Some((f64::from(x) * METRES_PER_INCH, f64::from(y) * METRES_PER_INCH))
}

fn can_stamp(bytes: &[u8]) -> Option<()> {
    let mut rest = header(bytes)?;
    let mut image = false;
    for _ in 0..MAX_CHUNKS {
        let c = chunk(&mut rest)?;
        match c.kind {
            b"pHYs" | b"IHDR" => return None,
            b"IDAT" => image = true,
            b"IEND" => return (image && c.data.is_empty() && crc32(c.tagged) == c.crc).then_some(()),
            _ => {}
        }
    }
    None
}

/// Insert one metric pHYs immediately after IHDR in the caller's buffer.
/// Return false without modifying the input if a density already exists,
/// framing is incomplete, the scan budget is exhausted or allocation fails.
/// The IDAT payloads are neither validated nor recompressed.
pub fn insert_dpi(bytes: &mut Vec<u8>, dpi: f64) -> bool {
    let ppm = (dpi / METRES_PER_INCH).round();
    if !(1.0..=f64::from(u32::MAX)).contains(&ppm) || can_stamp(bytes).is_none() {
        return false;
    }
    let axis = (ppm as u32).to_be_bytes();
    let mut field = [0u8; 21];
    field[..4].copy_from_slice(&9u32.to_be_bytes());
    field[4..8].copy_from_slice(b"pHYs");
    field[8..12].copy_from_slice(&axis);
    field[12..16].copy_from_slice(&axis);
    field[16] = 1;
    let crc = crc32(&field[4..17]);
    field[17..].copy_from_slice(&crc.to_be_bytes());
    if bytes.try_reserve(field.len()).is_err() {
        return false;
    }
    let old_len = bytes.len();
    bytes.resize(old_len + field.len(), 0);
    bytes.copy_within(AFTER_HEADER..old_len, AFTER_HEADER + field.len());
    bytes[AFTER_HEADER..AFTER_HEADER + field.len()].copy_from_slice(&field);
    true
}
