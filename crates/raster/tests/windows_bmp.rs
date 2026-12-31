//! Synthetic Windows bitmaps. Each stream here is independent of the BMP writer.
use nodalia_raster::decode::{Decoder, Error};

fn file(w: u32, h: i32, bits: u16, compression: u32, table: &[u32], pixels: &[u8]) -> Vec<u8> {
    let mut b = b"BM".to_vec();
    let offset = 54 + 4 * table.len() as u32;
    let size = pixels.len() as u32;
    let used = if bits <= 8 { table.len() as u32 } else { 0 };
    for word in [offset + size, 0, offset, 40, w, h as u32, 1 + (u32::from(bits) << 16), compression, size, 0, 0, used, 0].iter().chain(table) {
        b.extend(word.to_le_bytes());
    }
    b.extend(pixels);
    b
}

const COLORS: [u32; 3] = [0x112233, 0x445566, 0x778899];

#[test]
fn rle4_and_rle8_expand_bottom_up_runs_and_word_aligned_literals() -> Result<(), Error> {
    // Top row has an odd number of literal bytes. The last low nibble
    // and the pad byte are deliberately outside the three-colour table.
    for b in [
        file(5, 2, 4, 2, &COLORS, &[5, 0x12, 0, 0, 0, 5, 0x02, 0x10, 0x2f, 255, 0, 1]),
        file(5, 2, 8, 1, &COLORS, &[1, 1, 1, 2, 1, 1, 1, 2, 1, 1, 0, 0, 0, 5, 0, 2, 1, 0, 2, 255, 0, 0, 0, 1]),
    ] {
        let d = Decoder::bmp(&b)?;
        assert_eq!(d.dimensions(), (5, 2));
        assert_eq!(d.bytes_per_pixel(), 3);
        let expected = [0, 2, 1, 0, 2, 1, 2, 1, 2, 1].map(|i| COLORS[i].to_be_bytes());
        assert_eq!(d.samples8(30)?, expected.iter().flat_map(|p| &p[1..]).copied().collect::<Vec<_>>());
        assert_eq!(d.samples8(29), Err(Error::Limit));
        assert_eq!(d.rgba8(39), Err(Error::Limit));
        assert_eq!(Decoder::bmp(&b[..66])?.check_payload(), Err(Error::Invalid));
        for n in 66..b.len() {
            assert_eq!(Decoder::bmp(&b[..n])?.samples8(30), Err(Error::Invalid));
        }
    }
    Ok(())
}

#[test]
fn deltas_and_early_end_clear_a_reused_surface_to_opaque_black() -> Result<(), Error> {
    // One colour in the bottom left, skip a row, then a different colour in the top right.
    let mut b = file(3, 3, 4, 2, &COLORS, &[1, 0x1f, 0, 2, 1, 2, 1, 0x0f, 0, 1]);
    b[34..38].fill(0);
    let d = Decoder::bmp(&b)?;
    let mut rgba = [27; 36];
    d.read_rgba8_into(&mut rgba)?;
    let mut expected = [[0, 0, 0, 255]; 9];
    expected[2] = [17, 34, 51, 255];
    expected[6] = [68, 85, 102, 255];
    assert_eq!(rgba, expected.as_flattened());
    assert_eq!(d.rgba8(36)?, rgba);
    assert_eq!(d.palette(), Some(vec![[17, 34, 51], [68, 85, 102], [119, 136, 153]]));
    assert_eq!(Decoder::bmp(&file(1, 1, 8, 1, &COLORS, &[1, 2, 0, 0]))?.samples8(3)?, [119, 136, 153]);
    Ok(())
}

#[test]
fn reject_invalid_packets_before_allocating_and_bound_sparse_images() -> Result<(), Error> {
    for bytes in [
        &[4, 0, 0, 1][..],
        &[0, 2, 1],
        &[0, 2, 4, 0, 0, 1],
        &[0, 2, 0, 1, 0, 1],
        &[0, 0, 1, 0, 0, 1],
        &[0, 3, 1, 2, 1],
        &[0, 3, 1, 2, 1, 0, 0],
        &[3, 1],
        &[0, 0, 0, 0, 0, 1],
    ] {
        let b = file(3, 1, 8, 1, &COLORS, bytes);
        let d = Decoder::bmp(&b)?;
        assert_eq!(d.check_payload(), Err(Error::Invalid), "{bytes:?}");
        assert_eq!(d.rgba8(12), Err(Error::Invalid));
    }
    let b = file(3, 1, 4, 2, &COLORS, &[2, 0x1f, 0, 1]);
    assert_eq!(Decoder::bmp(&b)?.rgba8(12), Err(Error::Invalid));
    let b = file(3, 1, 8, 1, &COLORS, &[0, 3, 1, 3, 0, 0, 0, 1]);
    assert_eq!(Decoder::bmp(&b)?.samples8(9), Err(Error::Invalid));
    assert!(matches!(Decoder::bmp(&file(3, -1, 8, 1, &COLORS, &[0, 1])), Err(Error::Invalid)));
    let mut b = file(3, 1, 8, 1, &COLORS, &[3, 1, 0, 1]);
    b[34] = 2;
    assert_eq!(Decoder::bmp(&b)?.check_payload(), Err(Error::Invalid));
    let mut b = file(30000, 30000, 8, 1, &COLORS, &[0, 1]);
    b.resize(1 << 18, 0); // Trailing bytes cannot pay for a nearly empty canvas.
    assert_eq!(Decoder::bmp(&b)?.check_payload(), Err(Error::Limit));
    Ok(())
}

#[test]
fn packed_16_bit_masks_round_to_nearest_and_ignore_row_padding() -> Result<(), Error> {
    let rgb555 = [0x7c00, 0x03e0, 0x001f];
    let rgb565 = [0xf800, 0x07e0, 0x001f];
    for b in [
        file(1, 2, 16, 0, &[], &[3, 0x80, 255, 255, 0, 0x7c, 255, 255]),
        file(1, 2, 16, 3, &rgb555, &[3, 0x80, 255, 255, 0, 0x7c, 255, 255]),
        file(1, -2, 16, 3, &rgb565, &[0, 0xf8, 255, 255, 3, 0, 255, 255]),
    ] {
        let d = Decoder::bmp(&b)?;
        assert_eq!(d.samples8(6)?, [255, 0, 0, 0, 0, 25]);
        assert_eq!(d.rgba8(8)?, [255, 0, 0, 255, 0, 0, 25, 255]);
        assert_eq!(Decoder::bmp(&b[..b.len() - 1])?.samples8(6), Err(Error::Invalid));
    }
    let b = file(2, 1, 16, 3, &rgb565, &[0xe0, 7, 0, 4]);
    assert_eq!(Decoder::bmp(&b)?.samples8(6)?, [0, 255, 0, 0, 130, 0]);
    let b = file(2, 1, 16, 3, &[0xf00, 0xf0, 0xf], &[0; 4]);
    assert!(matches!(Decoder::bmp(&b), Err(Error::Unsupported)));
    Ok(())
}

#[test]
fn rle8_accepts_dword_padding_only_at_the_end_of_a_row() -> Result<(), Error> {
    // ImageMagick writes the zero indices of a padded scanline as part of
    // the RLE8 stream. They may share a run with the last visible pixel.
    let stream = [2, 1, 2, 0, 0, 0, 3, 2, 1, 0, 0, 0, 0, 1];
    let b = file(3, 2, 8, 1, &COLORS, &stream);
    let expected = [2, 2, 2, 1, 1, 0].map(|i| COLORS[i].to_be_bytes());
    assert_eq!(Decoder::bmp(&b)?.samples8(18)?, expected.iter().flat_map(|p| &p[1..]).copied().collect::<Vec<_>>());
    // A run of zeros can split at the 255-pixel packet limit.
    let split = file(253, 1, 8, 1, &COLORS, &[255, 0, 1, 0, 0, 0, 0, 1]);
    let mut surface = [42; 253 * 4];
    Decoder::bmp(&split)?.read_rgba8_into(&mut surface)?;
    assert_eq!(surface, [[17, 34, 51, 255]; 253].as_flattened());
    for bytes in [
        &[4, 1, 0, 0, 0, 1][..], // nonzero overflow
        &[5, 0, 0, 0, 0, 1],     // past the aligned width
        &[4, 0, 0, 1],           // missing explicit end of line
        &[4, 0, 1, 0, 0, 0, 0, 1],
    ] {
        let b = file(3, 1, 8, 1, &COLORS, bytes);
        assert_eq!(Decoder::bmp(&b)?.check_payload(), Err(Error::Invalid));
    }
    for stream in [&[2, 0, 0, 0, 0, 1][..], &[2, 0, 2, 1, 0, 0, 0, 1]] {
        let b = file(1, 1, 8, 1, &COLORS, stream);
        assert_eq!(Decoder::bmp(&b)?.check_payload(), Err(Error::Invalid));
    }
    Ok(())
}

#[test]
fn indexed_scanlines_cover_every_byte_and_ignore_unused_bits() -> Result<(), Error> {
    for bits in [1u16, 4, 8] {
        let n = 8 / usize::from(bits);
        let colors: Vec<u32> = (0..1 << bits).map(|i| 0x81000000 | (i * 0x010013) ^ 0x005500).collect();
        // Non-zero reserved palette bytes must never become alpha.
        let mut packed: Vec<u8> = (0..=255).collect();
        packed.extend((0..=255).rev());
        for width in (256 * n - n + 1)..=256 * n {
            for height in [-2, 2] {
                let b = file(width as u32, height, bits, 0, &colors, &packed);
                let d = Decoder::bmp(&b)?;
                let mut expected = Vec::new();
                for y in 0..2 {
                    let row = if height < 0 { y } else { 1 - y };
                    for x in 0..width {
                        let shift = 8 - (1 + x % n) * usize::from(bits);
                        let index = usize::from(packed[row * 256 + x / n] >> shift) % colors.len();
                        let [_, r, g, b] = colors[index].to_be_bytes();
                        expected.push([r, g, b, 255]);
                    }
                }
                let mut dst = vec![99; width * 8];
                d.read_rgba8_into(&mut dst)?;
                assert_eq!(dst, expected.as_flattened());
                assert_eq!(d.samples8((width * 6) as u64)?, expected.iter().flat_map(|p| &p[..3]).copied().collect::<Vec<_>>());
            }
        }
    }
    Ok(())
}

#[test]
fn missing_palette_entries_are_rejected_only_for_visible_pixels() -> Result<(), Error> {
    for (bits, width, row) in [(1, 9, [0, 0x40, 0, 0]), (4, 3, [0, 1, 0, 0]), (8, 2, [0, 0, 1, 0])] {
        let b = file(width, 1, bits, 0, &COLORS[..1], &row);
        assert_eq!(Decoder::bmp(&b)?.rgba8(64)?, [17, 34, 51, 255].repeat(width as usize));
        let b = file(width + 1, 1, bits, 0, &COLORS[..1], &row);
        assert_eq!(Decoder::bmp(&b)?.rgba8(64), Err(Error::Invalid));
        assert_eq!(Decoder::bmp(&b)?.samples8(64), Err(Error::Invalid));
    }
    Ok(())
}
