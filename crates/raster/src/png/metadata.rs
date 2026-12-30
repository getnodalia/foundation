//! Ancillary data for a static PNG. Skip compressed pixels and text by
//! length so a host can stream them with separate, incremental budgets.
use super::{
    SIGNATURE, chunk, color,
    decode::{Error, Prefix, prefix},
};
use nodalia_inflate::{crc32, read_zlib_bounded_record};

/// The optional metadata a static reader needs for colour, placement and orientation.
#[derive(Debug, Default, PartialEq, Eq)]
pub struct Metadata {
    /// Uncompressed ICC payload. The host chooses how to interpret it.
    pub icc: Option<Vec<u8>>,
    /// TIFF payload, before or after the image data.
    pub exif: Option<Vec<u8>>,
    /// True if EXIF was only declared after IDAT. A streaming consumer
    /// should apply that orientation after all the pixels arrive.
    pub late_exif: bool,
    /// Pixels per metre on both axes, when the unit and densities are known.
    pub density: Option<(u32, u32)>,
}

/// Inspect a static PNG through IEND. This never decodes pixels, verifies
/// IDAT checksums or allocates for text. Use [super::decode::Decoder] or
/// [super::decode::Rows] for pixels, including their integrity checks.
/// The combined size of returned EXIF and expanded ICC cannot exceed
/// `limit`. Ambiguous declarations and animation need a compatibility reader.
pub fn inspect(bytes: &[u8], limit: usize) -> Result<(Prefix<'_>, Metadata), Error> {
    let layout = prefix(bytes)?;
    let mut rest = bytes.strip_prefix(SIGNATURE).ok_or(Error::Invalid)?;
    chunk(&mut rest).ok_or(Error::Invalid)?;
    let mut meta = Metadata::default();
    let mut pixels = false;
    let mut seen_palette = false;
    let mut seen_density = false;
    let mut srgb = false;
    let mut exif = None;
    let mut icc = None;
    loop {
        let c = chunk(&mut rest).ok_or(Error::Invalid)?;
        if c.data.len() > i32::MAX as usize {
            return Err(Error::Invalid);
        }
        if matches!(c.kind, b"eXIf" | b"pHYs" | b"iCCP") && crc32(c.tagged) != c.crc {
            return Err(Error::Checksum);
        }
        match c.kind {
            b"acTL" | b"fcTL" | b"fdAT" => return Err(Error::Unsupported),
            b"PLTE" => seen_palette = true,
            b"IDAT" => pixels = true,
            b"IEND" if pixels && c.data.is_empty() && rest.is_empty() => break,
            b"IEND" | b"IHDR" => return Err(Error::Invalid),
            b"sRGB" => srgb = true,
            b"eXIf" => {
                if exif.is_some() {
                    return Err(Error::Unsupported);
                }
                exif = Some(c.data);
                meta.late_exif = pixels;
            }
            b"iCCP" => {
                if pixels || seen_palette || icc.is_some() {
                    return Err(Error::Unsupported);
                }
                icc = Some(color::profile(c.data).ok_or(Error::Unsupported)?);
            }
            b"pHYs" => {
                if pixels || seen_density {
                    return Err(Error::Unsupported);
                }
                seen_density = true;
                let (&x, tail) = c.data.split_first_chunk::<4>().ok_or(Error::Invalid)?;
                let (&y, unit) = tail.split_first_chunk::<4>().ok_or(Error::Invalid)?;
                let (x, y) = (u32::from_be_bytes(x), u32::from_be_bytes(y));
                match unit {
                    [1] if x != 0 && y != 0 => meta.density = Some((x, y)),
                    [0] | [1] => {}
                    _ => return Err(Error::Unsupported),
                }
            }
            _ if c.kind[0].is_ascii_uppercase() => return Err(Error::Unsupported),
            _ => {}
        }
    }
    let available = limit.checked_sub(exif.map_or(0, <[u8]>::len)).ok_or(Error::Limit)?;
    if let Some(data) = icc {
        if srgb {
            return Err(Error::Unsupported);
        }
        let (profile, tail) = read_zlib_bounded_record(data, available).map_err(|e| match e {
            nodalia_inflate::Error::Limit | nodalia_inflate::Error::Capacity => Error::Limit,
            _ => Error::Invalid,
        })?;
        if profile.is_empty() || !tail.is_empty() {
            return Err(Error::Invalid);
        }
        meta.icc = Some(profile);
    }
    if let Some(data) = exif {
        let mut copy = Vec::new();
        copy.try_reserve_exact(data.len()).map_err(|_| Error::Limit)?;
        copy.extend_from_slice(data);
        meta.exif = Some(copy);
    }
    Ok((layout, meta))
}
