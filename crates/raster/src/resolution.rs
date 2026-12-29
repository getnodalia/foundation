//! Physical sizing of stored pixels, without applying EXIF orientation.
//! Each editor decides its own fallback scale and metadata precedence.

pub(crate) const INCH: f64 = 0.0254;

/// Convert an absolute density to a representable metric axis.
pub fn to_ppm(dpi: f64) -> Option<u32> {
    let metric = (dpi / INCH).round();
    (1.0..=f64::from(u32::MAX)).contains(&metric).then_some(metric as u32)
}

/// Recover a whole DPI only if writing it reproduces the stored axis.
/// Retain fractional DPI when the value lies between whole-number bins.
pub fn from_ppm(ppm: u32) -> f64 {
    let dpi = f64::from(ppm) * INCH;
    let whole = dpi.round();
    if to_ppm(whole) == Some(ppm) { whole } else { dpi }
}

fn le32(field: &[u8]) -> Option<u32> {
    Some(u32::from_le_bytes(*field.first_chunk::<4>()?))
}

/// Positive horizontal and vertical metrics of a BITMAPINFOHEADER or later.
pub fn bmp(bytes: &[u8]) -> Option<(f64, f64)> {
    let header = bytes.strip_prefix(b"BM")?.get(12..)?;
    if le32(header)? < 40 {
        return None;
    }
    let axis = |at| le32(header.get(at..)?).filter(|v| (1..=i32::MAX as u32).contains(v)).map(from_ppm);
    Some((axis(24)?, axis(28)?))
}

/// Read the first WebP EXIF chunk. Respect odd-byte padding and keep all
/// offsets relative to the remaining slice, including on 32-bit targets.
pub fn webp(bytes: &[u8]) -> Option<(f64, f64)> {
    let mut rest = bytes.strip_prefix(b"RIFF")?.get(4..)?.strip_prefix(b"WEBP")?;
    loop {
        let (tag, fields) = rest.split_first_chunk::<4>()?;
        let n = usize::try_from(le32(fields)?).ok()?;
        let (body, next) = fields.get(4..)?.split_at_checked(n)?;
        if tag == b"EXIF" {
            return tiff(body.strip_prefix(b"Exif\0\0").unwrap_or(body));
        }
        rest = next.get((n & 1)..)?;
    }
}

/// Read XResolution, YResolution and ResolutionUnit from classic TIFF IFD0.
/// Ignore unrelated fields. A missing unit defaults to inches. A missing Y
/// axis inherits X, but an explicitly invalid rational does not.
pub fn tiff(bytes: &[u8]) -> Option<(f64, f64)> {
    type Word = fn([u8; 2]) -> u16;
    type Long = fn([u8; 4]) -> u32;
    let (word, long): (Word, Long) = match bytes.first_chunk::<4>()? {
        b"II*\0" => (u16::from_le_bytes, u32::from_le_bytes),
        b"MM\0*" => (u16::from_be_bytes, u32::from_be_bytes),
        _ => return None,
    };
    let offset = |raw| bytes.get(usize::try_from(long(raw)).ok()?..);
    let (count, mut rows) = offset(*bytes.get(4..)?.first_chunk::<4>()?)?.split_first_chunk::<2>()?;
    let (mut x, mut y, mut unit) = (None, None, 2);
    for _ in 0..word(*count) {
        let (row, next) = rows.split_first_chunk::<12>()?;
        rows = next;
        let tag = word(*row.first_chunk::<2>()?);
        if !matches!(tag, 282 | 283 | 296) {
            continue;
        }
        if long(*row.get(4..)?.first_chunk::<4>()?) != 1 {
            return None;
        }
        let kind = word(*row.get(2..)?.first_chunk::<2>()?);
        let field = row.last_chunk::<4>()?;
        match (tag, kind) {
            (296, 3) => unit = word(*field.first_chunk::<2>()?),
            (282 | 283, 5) => {
                let (n, tail) = offset(*field)?.split_first_chunk::<4>()?;
                let (n, d) = (long(*n), long(*tail.first_chunk::<4>()?));
                if n == 0 || d == 0 {
                    return None;
                }
                let value = Some(f64::from(n) / f64::from(d));
                if tag == 282 {
                    x = value;
                } else {
                    y = value;
                }
            }
            _ => return None,
        }
    }
    let factor = match unit {
        2 => 1.0,
        3 => 2.54,
        _ => return None,
    };
    let x = x?;
    Some((x * factor, y.unwrap_or(x) * factor))
}
