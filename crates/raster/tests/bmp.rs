//! BMP header, channel and stride contracts.
use nodalia_raster::{
    bmp::{Error, indexed, samples8},
    encode::Layout,
};

#[test]
fn indexed_preserves_unused_entries_and_zeroes_padding() -> Result<(), Error> {
    let table = [[1, 2, 3], [4, 5, 6], [7, 8, 9]];
    let file = indexed(3, 2, &[1, 0, 1, 0, 1, 0], &table)?;
    assert_eq!(&file[..14], b"BMJ\0\0\0\0\0\0\0B\0\0\0");
    assert_eq!(&file[46..50], &3u32.to_le_bytes());
    assert_eq!(&file[54..66], &[3, 2, 1, 0, 6, 5, 4, 0, 9, 8, 7, 0]);
    assert_eq!(&file[66..], &[0, 1, 0, 0, 1, 0, 1, 0]);
    assert_eq!(indexed(1, 1, &[3], &table), Err(Error::Palette));
    assert_eq!(indexed(1, 1, &[0], &[]), Err(Error::Palette));
    assert_eq!(indexed(1, 1, &[0], &[[0; 3]; 257]), Err(Error::Palette));
    Ok(())
}

#[test]
fn all_channel_layouts_and_transparent_colour() -> Result<(), Error> {
    let gray = samples8(1, 1, Layout::Gray, &[251])?;
    assert_eq!(&gray[1074..], &[255, 255, 255, 0, 251, 0, 0, 0]);
    let rgb = samples8(1, 1, Layout::Rgb, &[1, 2, 3])?;
    assert_eq!(&rgb[54..], &[3, 2, 1, 0]);
    let rgba = samples8(2, 1, Layout::Rgba, &[1, 2, 3, 0, 5, 6, 7, 128])?;
    assert_eq!(&rgba[66..70], &0xff000000u32.to_le_bytes());
    assert_eq!(&rgba[122..], &[3, 2, 1, 0, 7, 6, 5, 128]);
    assert_eq!(&samples8(1, 1, Layout::GrayAlpha, &[33, 99])?[122..], &[33, 33, 33, 99]);
    Ok(())
}

#[test]
fn malformed_geometry() {
    for (w, h) in [(0, 1), (1, 0), (1, 1), (u32::MAX, u32::MAX)] {
        assert_eq!(samples8(w, h, Layout::Rgba, &[1, 2, 3]), Err(Error::Geometry));
    }
}
