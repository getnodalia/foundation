//! Independent PNG colour declarations, corrupt chunks and bounded ICC expansion.
use nodalia_inflate::crc32;
use nodalia_raster::png::color::hints;

fn chunk(out: &mut Vec<u8>, kind: &[u8; 4], bytes: &[u8]) {
    out.extend_from_slice(&(bytes.len() as u32).to_be_bytes());
    let start = out.len();
    out.extend_from_slice(kind);
    out.extend_from_slice(bytes);
    out.extend_from_slice(&crc32(&out[start..]).to_be_bytes());
}
fn header() -> Vec<u8> {
    let mut png = b"\x89PNG\r\n\x1a\n".to_vec();
    chunk(&mut png, b"IHDR", &[0, 0, 0, 1, 0, 0, 0, 1, 8, 2, 0, 0, 0]);
    png
}

#[test]
fn hints_check_crc_units_and_palette_boundary() {
    let mut png = header();
    chunk(&mut png, b"sRGB", &[4]);
    chunk(&mut png, b"gAMA", &100000u32.to_be_bytes());
    let crc_end = png.len() - 1;
    png[crc_end] ^= 1;
    chunk(&mut png, b"cHRM", &[0; 31]);
    let first = hints(&png);
    assert_eq!((first.gamma, first.srgb, first.primaries), (None, None, None));
    chunk(&mut png, b"gAMA", &45455u32.to_be_bytes());
    let primaries: Vec<_> = [31270u32, 32900, 64000, 33000, 30000, 60000, 15000, 6000].into_iter().flat_map(u32::to_be_bytes).collect();
    chunk(&mut png, b"cHRM", &primaries);
    chunk(&mut png, b"PLTE", &[0; 3]);
    chunk(&mut png, b"sRGB", &[0]);
    let color = hints(&png);
    assert_eq!(color.srgb, None);
    assert_eq!(color.gamma, Some(0.45455));
    assert_eq!(color.primaries, Some([(0.3127, 0.329), (0.64, 0.33), (0.3, 0.6), (0.15, 0.06)]));
}

#[test]
fn profile_extraction_requires_one_complete_record_within_budget() {
    let icc = [42; 8193];
    let packed = nodalia_zlib::compress(&icc, 6);
    let mut png = header();
    chunk(&mut png, b"iCCP", &[b"profile\0\0".as_slice(), &packed].concat());
    chunk(&mut png, b"sRGB", &[1]);
    let color = hints(&png);
    assert_eq!(color.srgb, Some(1));
    assert!(color.icc(8193).is_some_and(|p| p == icc));
    assert!(color.icc(8192).is_none());
    for name in [b"\0\0".as_slice(), b"name\0\x01", b"bad  name\0\0", b"bad\0", b" bad\0\0"] {
        let mut bad = header();
        chunk(&mut bad, b"iCCP", &[name, &packed].concat());
        assert!(hints(&bad).icc(9000).is_none());
    }
    let mut extra = header();
    chunk(&mut extra, b"iCCP", &[b"x\0\0".as_slice(), &packed, &[1]].concat());
    assert!(hints(&extra).icc(9000).is_none());
    for len in 0..png.len() {
        let _ = hints(&png[..len]).icc(4096);
    }
}
