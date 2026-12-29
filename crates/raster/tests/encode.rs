//! Check PNG framing, channel conversion and colour declarations.
use nodalia_inflate::read_zlib_member;
use nodalia_raster::encode::{Color, Layout, mapped_rgba8, premultiplied_rgba8, rgba8, samples8, samples16};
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

#[test]
fn straight_samples_keep_hidden_rgb_and_partial_alpha() -> Result<(), FilterError> {
    for px in [[222, 17, 198, 0], [187, 230, 128, 1], [9, 10, 11, 255]] {
        let png = rgba8(1, 1, &px, Color::Untagged)?;
        let data = chunks(&png).find(|(k, _)| *k == b"IDAT").map(|(_, data)| data).unwrap_or_default();
        assert_eq!(read_zlib_member(data, 5, 5).ok(), Some([&[0][..], &px].concat()));
    }
    Ok(())
}

#[test]
fn mapped_pixels_visit_once_in_order_and_match_borrowed_samples() -> Result<(), FilterError> {
    let source: Vec<u32> = (0..257 * 31).map(|i: u32| i.wrapping_mul(123456789)).collect();
    let packed: Vec<_> = source.iter().flat_map(|i| i.to_le_bytes()).collect();
    let mut count = 0;
    let png = mapped_rgba8(257, 31, &source, Color::Srgb, |pixel| {
        assert_eq!(*pixel, source[count]);
        count += 1;
        pixel.to_le_bytes()
    })?;
    assert_eq!(count, source.len());
    assert_eq!(png, rgba8(257, 31, &packed, Color::Srgb)?);
    Ok(())
}

#[test]
fn malformed_input_never_calls_the_converter() {
    let mut calls = 0;
    for (w, h) in [(0, 1), (1, 0), (2, 2), (1, 3), (1, 1), (u32::MAX, u32::MAX)] {
        let png = mapped_rgba8(w, h, &[1, 2], Color::Untagged, |_| {
            calls += 1;
            [0; 4]
        });
        assert_eq!(png, Err(FilterError::Geometry));
        assert_eq!(rgba8(w, h, &[0; 8], Color::Untagged), Err(FilterError::Geometry));
    }
    assert_eq!(calls, 0);
}

#[test]
fn packed_samples_preserve_channels_and_network_byte_order() -> Result<(), FilterError> {
    for (layout, count, kind) in [(Layout::Gray, 1, 0), (Layout::GrayAlpha, 2, 4), (Layout::Rgb, 3, 2), (Layout::Rgba, 4, 6)] {
        let bytes = &[0xab, 0x45, 0x67, 0][..count];
        let words = &[0xabcdu16, 0x4567, 0x6789, 0x0001][..count];
        let small = samples8(1, 2, layout, &bytes.repeat(2), Color::Untagged)?;
        let large = samples16(1, 2, layout, &words.repeat(2), Color::Untagged)?;
        let network: Vec<_> = words.iter().flat_map(|v| v.to_be_bytes()).collect();
        for (png, depth, row) in [(&small, 8, bytes), (&large, 16, network.as_slice())] {
            let list: Vec<_> = chunks(png).collect();
            assert_eq!(list.len(), 3);
            assert_eq!(&list[0].1[8..], &[depth, kind, 0, 0, 0]);
            let expected = [&[0][..], row, &[2], &vec![0; row.len()]].concat();
            assert_eq!(read_zlib_member(list[1].1, expected.len(), expected.len()).ok(), Some(expected));
        }
    }
    Ok(())
}

#[test]
fn packed_samples_reject_bad_lengths_and_dimensions() {
    for (width, height) in [(0, 2), (2, 0), (1, 1), (2, 3), (u32::MAX, u32::MAX)] {
        assert_eq!(samples8(width, height, Layout::Rgb, &[0; 6], Color::Srgb), Err(FilterError::Geometry));
        assert_eq!(samples16(width, height, Layout::Rgb, &[0; 6], Color::Srgb), Err(FilterError::Geometry));
    }
}
