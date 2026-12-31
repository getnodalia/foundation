//! Geometry, rounding and input integrity for reduced rasters.
use nodalia_raster::{
    encode::{self, Color, Layout},
    png::decode::{Error as DecodeError, Rows},
    reduce::{Error, thumbnail8, thumbnail16, triangle_rgba8},
};

#[test]
fn triangle_rounds_once_and_normalizes_edges() -> Result<(), Error> {
    let source = [0, 255, 1, 0, 100, 0, 3, 255, 200, 255, 5, 0];
    assert_eq!(triangle_rgba8(&source, (3, 1), (2, 1))?, [38, 159, 2, 96, 163, 159, 4, 96]);
    assert_eq!(triangle_rgba8(&source, (1, 3), (1, 2))?, [38, 159, 2, 96, 163, 159, 4, 96]);
    assert_eq!(triangle_rgba8(&[0; 4], (1, 1), (1, 1))?, [0; 4]);
    let grid = [[0; 4], [0; 4], [0; 4], [1; 4]].concat();
    assert_eq!(triangle_rgba8(&grid, (2, 2), (1, 1))?, [0; 4]);
    Ok(())
}

#[test]
fn invalid_inputs_fail_before_allocating() {
    assert_eq!(triangle_rgba8(&[], (1, 1), (1, 1)), Err(Error::Geometry));
    assert_eq!(triangle_rgba8(&[1; 4], (1, 1), (0, 1)), Err(Error::Geometry));
    assert_eq!(triangle_rgba8(&[1; 4], (1, 1), (2, 1)), Err(Error::Geometry));
    assert_eq!(triangle_rgba8(&[], (u32::MAX, 1), (1, 1)), Err(Error::Limit));
}

#[test]
fn thumbnail_shares_boundaries_and_validates_the_last_row() -> Result<(), DecodeError> {
    let mut bytes =
        encode::samples8(5, 2, Layout::Gray, &[0, 10, 20, 30, 40, 1, 11, 21, 31, 41], Color::Untagged).map_err(|_| DecodeError::Invalid)?;
    let rows = || Rows::progressive(bytes.as_slice(), 10, 10);
    assert_eq!(thumbnail8(rows()?, (2, 1))?, [11, 36]);
    assert_eq!(thumbnail8(rows()?, (5, 1))?, [1, 11, 21, 31, 41]);
    assert_eq!(thumbnail16(rows()?, (1, 1)), Err(DecodeError::Invalid));
    assert_eq!(thumbnail8(rows()?, (6, 1)), Err(DecodeError::Invalid));
    let mut partial = rows()?;
    partial.read_row(&mut [0; 5])?;
    assert_eq!(thumbnail8(partial, (1, 1)), Err(DecodeError::Invalid));
    let end = bytes.len() - 13;
    bytes[end] ^= 1;
    assert!(Rows::progressive(bytes, 10, 10).and_then(|r| thumbnail8(r, (1, 1))).is_err());
    Ok(())
}

#[test]
fn deep_thumbnail_keeps_colour_and_alpha_independent() -> Result<(), DecodeError> {
    let data = [65535, 0, 0, 255, 60000, 65535];
    let bytes = encode::samples16(3, 1, Layout::GrayAlpha, &data, Color::Untagged).map_err(|_| DecodeError::Invalid)?;
    let rows = || Rows::progressive(bytes.as_slice(), 3, 12);
    assert_eq!(thumbnail16(rows()?, (2, 1))?, [32768, 128, 60000, 65535]);
    assert_eq!(thumbnail8(rows()?, (1, 1)), Err(DecodeError::Invalid));
    Ok(())
}

#[test]
fn an_exact_block_boundary_never_counts_a_pixel_twice() -> Result<(), DecodeError> {
    // At 125/24, computing the right edge as 23 * step + step in f32
    // produces 125.00001. Pixel 125 belongs only to the next cell.
    let mut line = [0; 250];
    line[125] = 252;
    let bytes = encode::samples8(250, 1, Layout::Gray, &line, Color::Untagged).map_err(|_| DecodeError::Invalid)?;
    let result = thumbnail8(Rows::progressive(bytes, 250, 250)?, (48, 1))?;
    assert_eq!(result[23], 0);
    assert_eq!(result[24], 42);
    assert_eq!(result.iter().filter(|&&c| c != 0).count(), 1);
    Ok(())
}

#[test]
fn streamed_triangles_match_resident_rgba_at_uneven_edges() -> Result<(), DecodeError> {
    use nodalia_raster::{png::decode::Decoder, reduce::triangle_png_rgba8};
    for (w, h) in [(1, 13), (11, 1), (7, 9), (19, 31), (257, 3), (3, 257)] {
        for (layout, channels) in [(Layout::Gray, 1), (Layout::GrayAlpha, 2), (Layout::Rgb, 3), (Layout::Rgba, 4)] {
            let data = (0..w * h * channels).map(|i| ((i * 1171) ^ (i / 3)) as u16).collect::<Vec<_>>();
            let bytes = data.iter().map(|&v| v as u8).collect::<Vec<_>>();
            for file in [encode::samples8(w, h, layout, &bytes, Color::Untagged), encode::samples16(w, h, layout, &data, Color::Untagged)] {
                let b = file.map_err(|_| DecodeError::Invalid)?;
                let pixels = Decoder::new(&b, 1000, 8000)?.rgba8(4000)?;
                for to in [(w, h), (1, 1), (w, 1), (1, h), (w.div_ceil(2), h.div_ceil(3)), ((w - 1).max(1), (h - 1).max(1))] {
                    let expected = triangle_rgba8(&pixels, (w, h), to).map_err(|_| DecodeError::Invalid)?;
                    assert_eq!(triangle_png_rgba8(Rows::progressive(&b, 1000, 8000)?, to)?, expected, "{w}x{h} to {to:?}");
                }
            }
        }
    }
    Ok(())
}

#[test]
fn streamed_triangles_check_geometry_and_do_not_return_partial_output() -> Result<(), DecodeError> {
    use nodalia_raster::reduce::triangle_png_rgba8;
    let mut file = encode::samples8(4, 8, Layout::Gray, &[42; 32], Color::Untagged).map_err(|_| DecodeError::Invalid)?;
    let fresh = || Rows::progressive(file.as_slice(), 32, 32);
    for to in [(0, 1), (3, 0), (5, 1), (2, 9)] {
        assert_eq!(triangle_png_rgba8(fresh()?, to), Err(DecodeError::Invalid));
    }
    let mut partial = fresh()?;
    partial.read_row(&mut [0; 4])?;
    assert_eq!(triangle_png_rgba8(partial, (1, 1)), Err(DecodeError::Invalid));
    let end = file.len() - 13;
    file[end] ^= 1;
    assert!(Rows::progressive(file, 32, 32).and_then(|r| triangle_png_rgba8(r, (1, 1))).is_err());
    Ok(())
}
