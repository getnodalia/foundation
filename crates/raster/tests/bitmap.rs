//! Input contracts for borrowed BMP and QOI.
use nodalia_raster::{
    bmp,
    decode::{Decoder, Error},
    encode::Layout,
    qoi,
};

fn bitmap(w: u32, h: u32, layout: Layout, data: &[u8]) -> Result<Vec<u8>, Error> {
    bmp::samples8(w, h, layout, data).map_err(|_| Error::Invalid)
}

#[test]
fn padded_rows_signed_height_and_exact_budget() -> Result<(), Error> {
    let rgb = [10, 100, 255, 99, 2, 1];
    let mut file = bitmap(1, 2, Layout::Rgb, &rgb)?;
    let header = Decoder::bmp(&file[..54])?;
    assert_eq!(header.dimensions(), (1, 2));
    assert_eq!(header.samples8(6), Err(Error::Invalid));
    file[57] = 71;
    let d = Decoder::bmp(&file)?;
    assert_eq!(d.samples8(6)?, rgb);
    assert_eq!(d.rgba8(7), Err(Error::Limit));
    assert_eq!(d.samples8(5), Err(Error::Limit));
    file[22..26].copy_from_slice(&(-2i32).to_le_bytes());
    assert_eq!(Decoder::bmp(&file)?.rgba8(8)?, [99, 2, 1, 255, 10, 100, 255, 255]);
    Ok(())
}

#[test]
fn alpha_is_explicit_and_hidden_rgb_survives() -> Result<(), Error> {
    let pixels = [17, 21, 23, 0, 100, 200, 40, 130];
    let mut file = bitmap(2, 1, Layout::Rgba, &pixels)?;
    let d = Decoder::bmp(&file)?;
    assert_eq!(d.bytes_per_pixel(), 4);
    let mut dst = [0; 8];
    d.read_rgba8_into(&mut dst)?;
    assert_eq!(dst, pixels);
    assert_eq!(d.read_rgba8_into(&mut dst[..7]), Err(Error::Invalid));
    file[54] ^= 1;
    assert!(matches!(Decoder::bmp(&file), Err(Error::Unsupported)));
    file[30] = 0;
    let d = Decoder::bmp(&file)?;
    assert_eq!(d.samples8(6)?, [17, 21, 23, 100, 200, 40]);
    assert_eq!(d.rgba8(8)?, [17, 21, 23, 255, 100, 200, 40, 255]);
    Ok(())
}

#[test]
fn palette_in_file_order_packed_msb_first_and_narrow_tail() -> Result<(), Error> {
    let table = [[1, 2, 3], [7, 8, 9]];
    let mut file = bmp::indexed(3, 1, &[1, 0, 1], &table).map_err(|_| Error::Invalid)?;
    for (depth, packed) in [(8, [1, 0, 1]), (4, [0x10, 0x1f, 0]), (1, [0xbf, 0, 0])] {
        file[28] = depth;
        file[62..65].copy_from_slice(&packed);
        let d = Decoder::bmp(&file)?;
        assert_eq!(d.palette().as_deref(), Some(&table[..]));
        assert_eq!(d.samples8(9)?, [7, 8, 9, 1, 2, 3, 7, 8, 9]);
    }
    file[28] = 8;
    assert_eq!(Decoder::bmp(&file)?.samples8(9), Err(Error::Invalid));
    file[10] = 61;
    assert!(matches!(Decoder::bmp(&file), Err(Error::Invalid)));
    file[30] = 1;
    assert!(matches!(Decoder::bmp(&file), Err(Error::Invalid))); // RLE8 with the same overlapping palette.
    file[30] = 3;
    assert!(matches!(Decoder::bmp(&file), Err(Error::Unsupported)));
    Ok(())
}

#[test]
fn qoi_all_operations_and_wrapping_deltas() -> Result<(), Error> {
    // Opaque black twice, index of black, small delta, luma delta, RGB,
    // a transparent literal and the previously used RGB colour.
    let mut bytes = b"qoif\0\0\0\x08\0\0\0\x01\x04\x01".to_vec();
    bytes.extend_from_slice(&[
        0xc1,
        53,
        0x5b,
        0x9e,
        0x97,
        0xfe,
        90,
        100,
        70,
        0xff,
        30,
        40,
        0,
        0,
        (90u16 * 3 + 100 * 5 + 70 * 7 + 255 * 11) as u8 & 63,
    ]);
    bytes.extend_from_slice(&[0, 0, 0, 0, 0, 0, 0, 1]);
    let expected = [0, 0, 0, 255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 0, 1, 255, 254, 254, 254, 255, 90, 100, 70, 255, 30, 40, 0, 0, 90, 100, 70, 255];
    let d = Decoder::qoi(&bytes)?;
    assert_eq!(d.samples8(32)?, expected);
    assert_eq!(d.samples8(31), Err(Error::Limit));
    assert_eq!(Decoder::qoi(&qoi::samples8(4, 2, Layout::Rgba, &expected)?)?.rgba8(32)?, expected);
    Ok(())
}

#[test]
fn qoi_long_runs_split_and_bounds_are_checked() -> Result<(), Error> {
    let mut bytes = qoi::samples8(125, 1, Layout::Rgb, &[0; 375])?;
    assert_eq!(&bytes[14..17], &[0xfd, 0xfd, 0xc0]);
    assert_eq!(Decoder::qoi(&bytes)?.rgba8(500)?, [0, 0, 0, 255].repeat(125));
    for n in 0..bytes.len() {
        assert!(Decoder::qoi(&bytes[..n]).and_then(|d| d.samples8(375)).is_err());
    }
    bytes[16] = 0xc1;
    assert_eq!(Decoder::qoi(&bytes)?.samples8(375), Err(Error::Invalid));
    bytes[16] = 0xfe;
    assert_eq!(Decoder::qoi(&bytes)?.samples8(375), Err(Error::Invalid));
    bytes[16] = 0xc0;
    bytes.insert(17, 0);
    assert_eq!(Decoder::qoi(&bytes)?.samples8(375), Err(Error::Invalid));
    bytes[4..12].fill(0xff);
    assert_eq!(Decoder::qoi(&bytes)?.samples8(u64::MAX), Err(Error::Limit));
    assert_eq!(qoi::samples8(1, 1, Layout::Rgb, &[]), Err(Error::Invalid));
    Ok(())
}
