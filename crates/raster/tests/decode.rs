//! PNG conformance probes with explicit packed samples and filter residuals.
use nodalia_inflate::crc32;
use nodalia_raster::encode::{self, Color, Layout};
use nodalia_raster::png::decode::{Decoder, Error, Rows};

fn chunk(out: &mut Vec<u8>, name: &[u8; 4], body: &[u8]) {
    out.extend_from_slice(&(body.len() as u32).to_be_bytes());
    let start = out.len();
    out.extend_from_slice(name);
    out.extend_from_slice(body);
    out.extend_from_slice(&crc32(&out[start..]).to_be_bytes());
}

fn header(w: u8, h: u8, depth: u8, kind: u8, interlace: u8) -> Vec<u8> {
    let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
    chunk(&mut out, b"IHDR", &[0, 0, 0, w, 0, 0, 0, h, depth, kind, 0, 0, interlace]);
    out
}

fn finish(mut out: Vec<u8>, data: &[u8]) -> Vec<u8> {
    for b in data {
        chunk(&mut out, b"IDAT", &[*b]);
        chunk(&mut out, b"IDAT", &[]);
    }
    chunk(&mut out, b"IEND", &[]);
    out
}

fn png(head: Vec<u8>, rows: &[u8]) -> Vec<u8> {
    finish(head, &nodalia_zlib::compress(rows, 6))
}

fn pixels(bytes: &[u8]) -> Result<Vec<u8>, Error> {
    Decoder::new(bytes, 1024, 4096)?.samples8()
}

#[test]
fn filters_wrap_and_read_across_single_byte_chunks() {
    let rows = [0, 255, 1, 1, 250, 10, 2, 7, 253, 3, 5, 7, 4, 0, 250];
    // Average predicts 0 and 3. Paeth predicts 5 and 10.
    let bytes = png(header(2, 5, 8, 0, 0), &rows);
    assert_eq!(pixels(&bytes), Ok(vec![255, 1, 250, 4, 1, 1, 5, 10, 5, 4]));
}

#[test]
fn adam7_restarts_prediction_even_with_missing_passes() {
    // 3x3 grayscale, top-left then top-right, bottom even columns,
    // odd columns, finally the complete middle row.
    let bytes = png(header(3, 3, 8, 0, 1), &[2, 1, 2, 3, 2, 7, 9, 2, 2, 2, 6, 2, 4, 5, 6]);
    assert_eq!(pixels(&bytes), Ok((1..=9).collect()));
}

#[test]
fn packed_palette_ignores_padding_and_defaults_alpha() -> Result<(), Error> {
    let mut head = header(3, 1, 2, 3, 0);
    chunk(&mut head, b"PLTE", &[1, 2, 3, 4, 5, 6, 7, 8, 9]);
    chunk(&mut head, b"tRNS", &[0, 118]);
    let bytes = png(head.clone(), &[0, 0b0001_1011]);
    let reader = Decoder::new(&bytes, 3, 12)?;
    assert_eq!(reader.dimensions(), (3, 1));
    assert_eq!(reader.layout(), Layout::Rgba);
    assert_eq!(reader.samples8()?, [1, 2, 3, 0, 4, 5, 6, 118, 7, 8, 9, 255]);
    assert_eq!(pixels(&png(head, &[0, 0xff])), Err(Error::Invalid));
    assert!(matches!(Decoder::new(&bytes, 3, 11), Err(Error::Limit)));
    assert!(matches!(Decoder::new(&bytes, 2, 12), Err(Error::Limit)));
    assert_eq!(reader.read_into(&mut [0; 11]), Err(Error::Invalid));
    Ok(())
}

#[test]
fn colour_keys_are_compared_at_original_precision() -> Result<(), Error> {
    let mut head = header(3, 1, 2, 0, 0);
    chunk(&mut head, b"tRNS", &[0, 1]);
    assert_eq!(pixels(&png(head, &[0, 0b0110_1100]))?, [85, 0, 170, 255, 255, 255]);
    let mut head = header(2, 1, 8, 2, 0);
    chunk(&mut head, b"tRNS", &[0, 7, 0, 9, 0, 11]);
    assert_eq!(pixels(&png(head, &[0, 7, 9, 11, 7, 9, 12]))?, [7, 9, 11, 0, 7, 9, 12, 255]);
    let mut head = header(2, 1, 16, 0, 0);
    chunk(&mut head, b"tRNS", &[1, 2]);
    let bytes = png(head, &[0, 1, 2, 1, 3]);
    let decoder = Decoder::new(&bytes, 2, 8)?;
    assert_eq!(decoder.samples16()?, [258, 0, 259, 65535]);
    let mut raw = [0; 8];
    decoder.read_into(&mut raw)?;
    assert_eq!(raw, [258u16, 0, 259, 65535].map(u16::to_ne_bytes).concat().as_slice());
    Ok(())
}

#[test]
fn native_layouts_survive_row_and_window_boundaries() -> Result<(), Error> {
    for (layout, n) in [(Layout::Gray, 1), (Layout::GrayAlpha, 2), (Layout::Rgb, 3), (Layout::Rgba, 4)] {
        let data: Vec<_> = (0..257 * 137 * n).map(|i| (i as u16).wrapping_mul(65521)).collect();
        let bytes = encode::samples16(257, 137, layout, &data, Color::Untagged).map_err(|_| Error::Invalid)?;
        let reader = Decoder::new(&bytes, 257 * 137, data.len() as u64 * 2)?;
        assert_eq!(reader.layout(), layout);
        assert!(reader.samples16()? == data);
        assert_eq!(reader.samples8(), Err(Error::Invalid));
    }
    Ok(())
}

#[test]
fn malformed_or_incomplete_images_never_return_partial_pixels() {
    let head = header(1, 1, 8, 0, 0);
    let bytes = png(head.clone(), &[0, 123]);
    for end in 0..bytes.len() {
        assert!(pixels(&bytes[..end]).is_err());
    }
    for rows in [&[0][..], &[5, 123], &[0, 123, 4]] {
        assert!(pixels(&png(head.clone(), rows)).is_err());
    }
    let mut bad_crc = bytes.clone();
    bad_crc[41] ^= 1;
    assert!(pixels(&bad_crc).is_err());
    let mut z = nodalia_zlib::compress(&[0, 123], 6);
    z.push(1);
    assert!(pixels(&finish(head.clone(), &z)).is_err());
    z.pop();
    let end = z.len() - 1;
    z[end] ^= 1;
    assert!(pixels(&finish(head, &z)).is_err());
}

#[test]
fn chunk_order_and_extensions_are_not_silently_discarded() {
    let mut head = header(1, 1, 8, 0, 0);
    chunk(&mut head, b"IDAT", &[]);
    chunk(&mut head, b"tEXt", b"A\0B");
    assert_eq!(pixels(&png(head, &[0, 1])), Err(Error::Invalid));
    let mut head = header(1, 1, 8, 0, 0);
    chunk(&mut head, b"acTL", &[0, 0, 0, 1, 0, 0, 0, 0]);
    assert_eq!(pixels(&png(head, &[0, 1])), Err(Error::Unsupported));
    let mut head = header(1, 1, 8, 0, 0);
    chunk(&mut head, b"iCCP", &[1, 0, 0]);
    assert!(Decoder::new(&png(head, &[0, 1]), 1, 1).is_ok_and(|r| r.has_icc()));
    assert_eq!(pixels(&png(header(1, 1, 4, 3, 0), &[0, 1])), Err(Error::Invalid));
}

#[test]
fn rgba_spans_keep_channel_order_and_round_all_sample_depths() -> Result<(), Error> {
    // Uneven row lengths exercise both full spans and short tails.
    const W: u32 = 67;
    const H: u32 = 3;
    let count = (W * H) as usize;
    for (layout, channels) in [(Layout::Gray, 1), (Layout::GrayAlpha, 2), (Layout::Rgb, 3), (Layout::Rgba, 4)] {
        let words: Vec<u16> = (0..count * channels).map(|i| (i * 7919 + 128) as u16).collect();
        let bytes: Vec<u8> = words.iter().map(|&v| v as u8).collect();
        let shallow = encode::samples8(W, H, layout, &bytes, Color::Untagged).map_err(|_| Error::Invalid)?;
        let deep = encode::samples16(W, H, layout, &words, Color::Untagged).map_err(|_| Error::Invalid)?;
        let rounded: Vec<u8> = words.iter().map(|&v| (f64::from(v) / 257.0).round() as u8).collect();
        for (png, samples) in [(shallow, bytes), (deep, rounded)] {
            let expected: Vec<u8> = samples
                .chunks_exact(channels)
                .flat_map(|p| match layout {
                    Layout::Gray => [p[0], p[0], p[0], 255],
                    Layout::GrayAlpha => [p[0], p[0], p[0], p[1]],
                    Layout::Rgb => [p[0], p[1], p[2], 255],
                    Layout::Rgba => [p[0], p[1], p[2], p[3]],
                })
                .collect();
            let cap = expected.len() as u64;
            let reader = Decoder::new(&png, count as u64, cap * 2)?;
            assert_eq!(reader.rgba8(cap)?, expected);
            let mut rows = Rows::new(&png, count as u64, cap * 2)?;
            let mut line = [0; W as usize * 4];
            for want in expected.chunks_exact(line.len()) {
                assert!(rows.read_rgba8(&mut line)?);
                assert_eq!(line, want);
            }
            assert!(!rows.read_rgba8(&mut line)?);
        }
    }
    Ok(())
}

#[test]
fn direct_rgba_checks_the_expanded_budget_and_preserves_hidden_colour() -> Result<(), Error> {
    let mut head = header(2, 1, 16, 2, 0);
    chunk(&mut head, b"tRNS", &[0, 128, 0, 129, 255, 255]);
    let bytes = png(head, &[0, 0, 128, 0, 129, 255, 255, 0, 128, 0, 130, 255, 255]);
    let r = Decoder::new(&bytes, 2, 16)?;
    r.validate()?;
    assert_eq!(r.rgba8(8)?, [0, 1, 255, 0, 0, 1, 255, 255]);
    assert_eq!(r.rgba8(7), Err(Error::Limit));
    assert_eq!(r.read_rgba8_into(&mut [0; 9]), Err(Error::Invalid));
    let mut buf = [1; 8];
    r.read_premultiplied_rgba8_into(&mut buf)?;
    assert_eq!(buf, [0, 0, 0, 0, 0, 1, 255, 255]);
    let gray = png(header(2, 1, 8, 4, 0), &[0, 127, 128, 128, 128]);
    Decoder::new(&gray, 2, 4)?.read_premultiplied_rgba8_into(&mut buf)?;
    assert_eq!(buf, [64, 64, 64, 128, 64, 64, 64, 128]);
    Ok(())
}

#[test]
fn validation_checks_filtered_indices_and_the_end_of_each_stream() -> Result<(), Error> {
    let mut head = header(3, 1, 8, 3, 0);
    chunk(&mut head, b"PLTE", &[0, 0, 0, 10, 20, 30]);
    for (delta, expected) in [(0, Ok(())), (1, Err(Error::Invalid))] {
        let bytes = png(head.clone(), &[1, 0, 1, delta]);
        assert_eq!(Decoder::new(&bytes, 3, 9)?.validate(), expected);
    }
    for raw in [&[5, 0][..], &[0], &[0, 3, 4]] {
        let bytes = png(header(1, 1, 8, 0, 0), raw);
        assert_eq!(Decoder::new(&bytes, 1, 1)?.validate(), Err(Error::Invalid));
    }
    let gray = encode::samples8(8193, 2, Layout::Gray, &[128; 16386], Color::Untagged).map_err(|_| Error::Invalid)?;
    Decoder::new(&gray, 16386, 16386)?.validate()
}

#[test]
fn damaged_transparency_names_cannot_silently_change_opacity() {
    let mut gray = header(1, 1, 8, 0, 0);
    let at = gray.len() + 4;
    chunk(&mut gray, b"tRNS", &[0, 37]);
    let good = png(gray, &[0, 37]);
    assert_eq!(pixels(&good), Ok(vec![37, 0]));
    for byte in at..at + 4 {
        for bit in 0..8 {
            let mut damaged = good.clone();
            damaged[byte] ^= 1 << bit;
            assert!(pixels(&damaged).is_err());
        }
    }
    let mut gray = header(1, 1, 8, 0, 0);
    chunk(&mut gray, b"vpAg", &[123]);
    assert_eq!(pixels(&png(gray, &[0, 37])), Ok(vec![37]));
}

#[test]
fn resume_rows_with_predictors_palette_and_transparency() -> Result<(), Error> {
    let mut head = header(3, 3, 2, 3, 0);
    chunk(&mut head, b"PLTE", &[1, 2, 3, 4, 5, 6, 7, 8, 9]);
    chunk(&mut head, b"tRNS", &[0, 118]);
    let bytes = png(head, &[0, 0x18, 2, 0x0c, 4, 0x60]);
    let expected = pixels(&bytes)?;
    assert!(matches!(Rows::new(&bytes, 9, 35), Err(Error::Limit)));
    let mut rows = Rows::new(bytes, 9, 36)?;
    assert_eq!(rows.dimensions(), (3, 3));
    assert_eq!(rows.row_bytes(), 12);
    assert_eq!(rows.layout(), Layout::Rgba);
    assert!(!rows.is_16_bit());
    assert_eq!(rows.read_row(&mut [0; 11]), Err(Error::Invalid));
    let mut row = [0; 12];
    for &want in expected.as_chunks::<12>().0 {
        assert!(rows.read_row(&mut row)?);
        assert_eq!(want, row);
    }
    assert!(!rows.read_row(&mut [])?);
    Ok(())
}

#[test]
fn native_rows_do_not_swap_the_predictor_history() -> Result<(), Error> {
    let bytes = png(header(2, 2, 16, 0, 0), &[0, 1, 2, 3, 4, 2, 1, 1, 2, 2]);
    let mut rows = Rows::new(bytes.as_slice(), 4, 8)?;
    assert!(rows.is_16_bit());
    let mut out = [0; 4];
    for want in [[258u16, 772], [515, 1286]] {
        assert!(rows.read_row(&mut out)?);
        assert_eq!(out, want.map(u16::to_ne_bytes).concat().as_slice());
    }
    assert!(!rows.read_row(&mut out)?);
    Ok(())
}

#[test]
fn last_row_requires_exact_zlib_and_valid_checksums() -> Result<(), Error> {
    let head = header(1, 1, 8, 0, 0);
    let adam = png(header(1, 1, 8, 0, 1), &[0, 1]);
    assert!(matches!(Rows::new(adam, 1, 1), Err(Error::Unsupported)));
    let mut damaged = png(head.clone(), &[0, 9]);
    damaged[41] ^= 1;
    assert!(matches!(Rows::new(damaged, 1, 1), Err(Error::Checksum)));
    let mut z = nodalia_zlib::compress(&[0, 7], 6);
    let mut extra = z.clone();
    extra.push(0);
    let end = z.len() - 1;
    z[end] ^= 1;
    for data in [z, extra, nodalia_zlib::compress(&[0, 7, 3], 6), nodalia_zlib::compress(&[5, 7], 6)] {
        let mut rows = Rows::new(finish(head.clone(), &data), 1, 1)?;
        assert_eq!(rows.read_row(&mut [0]), Err(Error::Invalid));
        assert_eq!(rows.read_row(&mut [0]), Err(Error::Invalid));
    }
    Ok(())
}

#[test]
fn progressive_crc_is_checked_by_the_last_row() -> Result<(), Error> {
    let mut raw = vec![0; 251 * 250];
    let mut seed = 1u32;
    for line in raw.as_chunks_mut::<251>().0 {
        for v in &mut line[1..] {
            seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
            *v = (seed >> 24) as u8;
        }
    }
    let payload = nodalia_zlib::compress(&raw, 6);
    assert!(payload.len() > 32768);
    let mut bytes = header(250, 250, 8, 0, 0);
    chunk(&mut bytes, b"IDAT", &payload);
    let checksum = bytes.len() - 1;
    chunk(&mut bytes, b"IDAT", &[]);
    let empty = bytes.len() - 1;
    chunk(&mut bytes, b"IEND", &[]);
    let mut reader = Rows::progressive(&bytes, 62500, 62500)?;
    let mut row = [0; 250];
    for line in raw.as_chunks::<251>().0 {
        assert!(reader.read_row(&mut row)?);
        assert_eq!(row, line[1..]);
    }
    for at in [checksum, empty] {
        let mut bad = bytes.clone();
        bad[at] ^= 1;
        assert!(matches!(Rows::new(&bad, 62500, 62500), Err(Error::Checksum)));
        let mut reader = Rows::progressive(&bad, 62500, 62500)?;
        assert!(reader.read_row(&mut row)?);
        assert!((1..250).any(|_| reader.read_row(&mut row).is_err()));
        bad.truncate(bad.len() - 12);
        assert!(matches!(Rows::progressive(&bad, 62500, 62500), Err(Error::Checksum)));
    }
    Ok(())
}

#[test]
fn paeth_runs_follow_the_scalar_predictor_across_edges_and_tails() -> Result<(), Error> {
    for w in 8..=81u8 {
        let n = usize::from(w) * 4;
        let mut raw = vec![];
        let mut want = vec![0u8; n];
        for y in 0..12usize {
            raw.push(4);
            for x in 0..n {
                let residual = match y {
                    0 => {
                        if x < 4 {
                            (11 * x + 9) as u8
                        } else {
                            0
                        }
                    }
                    1 => {
                        if x == 0 {
                            57
                        } else {
                            0
                        }
                    }
                    2 | 3 | 5 | 9 => 0,
                    _ if (x + y) % 89 < 5 => (7 * x + y) as u8,
                    _ => 0,
                };
                raw.push(residual);
                let up = want[y * n + x];
                let (left, corner) = if x < 4 { (0, 0) } else { (want[(y + 1) * n + x - 4], want[y * n + x - 4]) };
                let p = i32::from(left) + i32::from(up) - i32::from(corner);
                let predictor = [left, up, corner].into_iter().min_by_key(|&v| (p - i32::from(v)).abs()).ok_or(Error::Invalid)?;
                want.push(residual.wrapping_add(predictor));
            }
        }
        let bytes = png(header(w, 12, 8, 6, 0), &raw);
        let mut rows = Rows::progressive(&bytes, 1024, 4096)?;
        let mut got = vec![0; 12 * n];
        for dst in got.chunks_exact_mut(n) {
            assert!(rows.read_row(dst)?);
        }
        assert_eq!(got, want[n..]);
        assert_eq!(pixels(&bytes)?, got);
    }
    Ok(())
}

#[test]
fn preflight_accounts_for_transparency_without_touching_pixels() -> Result<(), Error> {
    use nodalia_raster::png::decode::header as inspect;
    for (depth, kind, alpha, layout, bpp) in [
        (1, 0, &[0, 1][..], Layout::GrayAlpha, 2),
        (16, 2, &[0, 0, 1, 1, 2, 2][..], Layout::Rgba, 8),
        (8, 2, &[][..], Layout::Rgb, 3),
        (2, 3, &[42][..], Layout::Rgba, 4),
        (16, 4, &[][..], Layout::GrayAlpha, 4),
    ] {
        let mut file = header(17, 11, depth, kind, 1);
        if kind == 3 {
            chunk(&mut file, b"PLTE", &[9, 8, 7]);
        }
        if !alpha.is_empty() {
            chunk(&mut file, b"tRNS", alpha);
        }
        let crc = file.len() - 1;
        file.extend_from_slice(b"\0\0\x01\0IDAT");
        let probe = inspect(&file)?;
        assert!(probe.interlaced && !probe.has_exif);
        assert_eq!((probe.width, probe.height, probe.layout, probe.bytes_per_pixel()), (17, 11, layout, bpp));
        assert!(Decoder::new(&file, u64::MAX, u64::MAX).is_err());
        file[crc] ^= 1;
        assert!(inspect(&file).is_err());
    }
    let mut oriented = header(1, 1, 8, 2, 0);
    chunk(&mut oriented, b"eXIf", b"II");
    oriented.extend_from_slice(b"\0\0\0\0IDAT");
    let probe = inspect(&oriented)?;
    assert!(!probe.interlaced && probe.has_exif);
    let mut bad = header(1, 1, 1, 3, 0);
    bad.extend_from_slice(b"\0\0\0\0IDAT");
    assert_eq!(inspect(&bad), Err(Error::Invalid));
    Ok(())
}

#[test]
fn palette_prefix_and_rgba_rows_share_sample_conversion() -> Result<(), Error> {
    use nodalia_raster::png::decode::prefix;
    let mut head = header(3, 1, 2, 3, 0);
    chunk(&mut head, b"PLTE", &[1, 2, 3, 4, 5, 6, 7, 8, 9]);
    chunk(&mut head, b"tRNS", &[0, 118]);
    let bytes = png(head, &[0, 0b0001_1011]);
    let info = prefix(&bytes)?;
    assert_eq!(info.stored_bits, 2);
    let palette = info.palette.ok_or(Error::Invalid)?;
    assert_eq!(palette.colors, &[[1, 2, 3], [4, 5, 6], [7, 8, 9]]);
    assert_eq!(palette.alpha, &[0, 118]);
    let mut rows = Rows::progressive(&bytes, 3, 12)?;
    let mut line = [0; 12];
    assert_eq!(rows.read_rgba8(&mut line[..11]), Err(Error::Invalid));
    assert!(rows.read_rgba8(&mut line)?);
    assert_eq!(line, [1, 2, 3, 0, 4, 5, 6, 118, 7, 8, 9, 255]);
    assert!(!rows.read_rgba8(&mut [])?);
    Ok(())
}

#[test]
fn direct_rows_round_deep_words_and_check_the_last_payload() -> Result<(), Error> {
    let mut bytes =
        encode::samples16(2, 2, Layout::GrayAlpha, &[128, 0, 129, 65535, 65535, 128, 51400, 129], Color::Untagged).map_err(|_| Error::Invalid)?;
    let mut dst = [0; 16];
    let mut rows = Rows::progressive(&bytes, 4, 16)?;
    for line in dst.as_chunks_mut::<8>().0 {
        assert!(rows.read_rgba8(line)?);
    }
    assert_eq!(dst, [0, 0, 0, 0, 1, 1, 1, 255, 255, 255, 255, 0, 200, 200, 200, 1]);
    let crc = bytes.len() - 13;
    bytes[crc] ^= 1;
    let mut rows = Rows::progressive(&bytes, 4, 16)?;
    assert!(rows.read_rgba8(&mut dst[..8]).is_err() || rows.read_rgba8(&mut dst[8..]).is_err());
    Ok(())
}

#[test]
fn static_metadata_shares_one_budget_and_distinguishes_late_exif() -> Result<(), Error> {
    use nodalia_raster::png::metadata::inspect;
    let mut bytes = header(1, 1, 8, 0, 0);
    let profile = [b"profile\0\0".as_slice(), &nodalia_zlib::compress(b"abcd", 6)].concat();
    chunk(&mut bytes, b"iCCP", &profile);
    chunk(&mut bytes, b"pHYs", &[0, 0, 0, 1, 0, 0, 0, 2, 1]);
    chunk(&mut bytes, b"IDAT", &nodalia_zlib::compress(&[0, 23], 6));
    chunk(&mut bytes, b"eXIf", b"xyz");
    chunk(&mut bytes, b"IEND", &[]);
    let (info, meta) = inspect(&bytes, 7)?;
    assert_eq!(info.stored_bits, 8);
    assert!(!info.header.has_exif && meta.late_exif);
    assert_eq!(meta.density, Some((1, 2)));
    assert_eq!(meta.icc.as_deref(), Some(b"abcd".as_slice()));
    assert_eq!(meta.exif.as_deref(), Some(b"xyz".as_slice()));
    assert_eq!(inspect(&bytes, 6), Err(Error::Limit));
    assert_eq!(inspect(&bytes, 2), Err(Error::Limit));
    let end = bytes.len() - 13;
    bytes[end] ^= 1;
    assert_eq!(inspect(&bytes, 7), Err(Error::Checksum));
    Ok(())
}

#[test]
fn ambiguous_metadata_and_animation_require_a_compatibility_reader() {
    use nodalia_raster::png::metadata::inspect;
    for kind in [b"acTL", b"eXIf"] {
        let mut bytes = header(1, 1, 8, 0, 0);
        chunk(&mut bytes, b"eXIf", b"first");
        chunk(&mut bytes, kind, b"second");
        let bytes = png(bytes, &[0, 1]);
        assert_eq!(inspect(&bytes, 64), Err(Error::Unsupported));
    }
}
