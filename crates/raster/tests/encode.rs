//! Check PNG framing, channel conversion and colour declarations.
use nodalia_inflate::read_zlib_member;
use nodalia_raster::encode::{Color, premultiplied_rgba8};
use nodalia_raster::filters::FilterError;
use nodalia_raster::png::chunks;

#[test]
fn rejects_bad_surfaces_before_allocating() {
    for (w, h) in [(0, 1), (1, 0), (2, 1), (1, 2), (u32::MAX, u32::MAX)] {
        assert_eq!(premultiplied_rgba8(w, h, &[0; 4], Color::Untagged), Err(FilterError::Geometry));
    }
    assert!(premultiplied_rgba8(1, 1, &[0; 5], Color::Srgb).is_err());
    assert!(premultiplied_rgba8(1, 1, &[0; 4], Color::Profile { icc: &[], cicp: [0; 4] }).is_err());
}

#[test]
fn alpha_rounding_and_row_prediction() -> Result<(), FilterError> {
    for (pixel, expected) in
        [([0, 0, 0, 0], [0; 4]), ([31, 32, 63, 64], [124, 128, 251, 64]), ([1, 0, 2, 1], [255, 0, 255, 1]), ([50, 51, 52, 255], [50, 51, 52, 255])]
    {
        let png = premultiplied_rgba8(1, 2, &pixel.repeat(2), Color::Untagged)?;
        let list: Vec<_> = chunks(&png).collect();
        assert_eq!(list.len(), 3);
        assert_eq!(list[0].0, b"IHDR");
        assert_eq!(list[1].0, b"IDAT");
        assert_eq!(list[2], (b"IEND".as_slice(), &[][..]));
        let expected_tag = if expected == [0; 4] { 0 } else { 2 };
        let raw = [&[0][..], &expected, &[expected_tag, 0, 0, 0, 0]].concat();
        assert_eq!(read_zlib_member(list[1].1, 10, 10).ok(), Some(raw));
    }
    Ok(())
}

#[test]
fn colors_precede_data_and_profile_is_lossless() -> Result<(), FilterError> {
    let icc = b"synthetic test payload";
    let cicp = [12, 13, 0, 1];
    let png = premultiplied_rgba8(1, 1, &[0; 4], Color::Profile { icc, cicp })?;
    let list: Vec<_> = chunks(&png).collect();
    assert_eq!(list[1], (b"cICP".as_slice(), cicp.as_slice()));
    assert_eq!(list[2].0, b"iCCP");
    let payload = list[2].1.strip_prefix(b"ICC Profile\0\0").unwrap_or_default();
    assert_eq!(read_zlib_member(payload, icc.len(), icc.len()).ok().as_deref(), Some(icc.as_slice()));
    assert_eq!(list[3].0, b"IDAT");
    let png = premultiplied_rgba8(1, 1, &[0; 4], Color::Srgb)?;
    assert_eq!(chunks(&png).nth(1), Some((b"sRGB".as_slice(), [0].as_slice())));
    Ok(())
}
