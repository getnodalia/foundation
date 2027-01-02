use super::*;

const LIMITS: Limits = Limits { max_pixels: 256, max_frames: 8, max_total_pixels: 512 };
const HEADER: &[u8] = b"GIF87a\x01\0\x01\0\x80\0\0\x01\x02\x03\x04\x05\x06";
const BLACK: &[u8] = b"\x2c\0\0\0\0\x01\0\x01\0\0\x02\x02\x44\x01\0";
const WHITE: &[u8] = b"\x2c\0\0\0\0\x01\0\x01\0\0\x02\x02\x4c\x01\0";

#[test]
fn sub_blocks_do_not_reset_codes_and_a_header_does_not_prove_a_still() {
    assert_eq!(dimensions(HEADER), Ok((1, 1)));
    assert_eq!(Decoder::new(HEADER, LIMITS).unwrap().into_first_rgba8(), Err(Error::Truncated));
    let bytes = [HEADER, &BLACK[..11], b"\x01\x44\x01\x01\0;"].concat();
    let mut dec = Decoder::new(&bytes, LIMITS).unwrap();
    assert_eq!(dec.next_frame().unwrap().unwrap().rgba, [1, 2, 3, 255]);
    assert!(dec.next_frame().unwrap().is_none());
    assert!(dec.next_frame().unwrap().is_none());
    for end in 0..bytes.len() - 1 {
        assert!(Decoder::new(&bytes[..end], LIMITS).and_then(Decoder::into_first_rgba8).is_err());
    }
}

#[test]
fn transparency_depends_on_whether_the_first_frame_is_edited_or_played() {
    let control = b"\x21\xf9\x04\x01\x12\x01\x01\0";
    let bytes = [HEADER, control, b"\x21\xfe\x02hi\0", WHITE, WHITE, b";"].concat();
    assert_eq!(Decoder::new(&bytes, LIMITS).unwrap().into_first_rgba8().unwrap(), [4, 5, 6, 0]);
    let mut dec = Decoder::new(&bytes, LIMITS).unwrap();
    let first = dec.next_frame().unwrap().unwrap();
    assert_eq!(first.rgba, [0; 4]);
    assert_eq!(first.delay_cs, 274);
    let next = dec.next_frame().unwrap().unwrap();
    assert_eq!(next.rgba, [4, 5, 6, 255]);
    assert_eq!(next.delay_cs, 0);
}

#[test]
fn tiny_updates_spend_the_full_screen_budget() {
    let mut bytes = [HEADER, BLACK, WHITE, b";"].concat();
    bytes[6] = 8;
    bytes[8] = 4;
    assert!(matches!(Decoder::new(&bytes, Limits { max_pixels: 31, ..LIMITS }), Err(Error::Limit)));
    for limits in [Limits { max_frames: 1, ..LIMITS }, Limits { max_total_pixels: 63, ..LIMITS }] {
        let mut dec = Decoder::new(&bytes, limits).unwrap();
        assert_eq!(dec.next_frame().unwrap().unwrap().rgba.len(), 128);
        assert!(matches!(dec.next_frame(), Err(Error::Limit)));
        assert!(dec.next_frame().unwrap().is_none());
    }
    let mut dec = Decoder::new(&bytes, Limits { max_total_pixels: 64, max_frames: 2, ..LIMITS }).unwrap();
    for _ in 0..2 {
        assert!(dec.next_frame().unwrap().is_some())
    }
    assert!(dec.next_frame().unwrap().is_none());
}

#[test]
fn local_palette_without_a_global_one() {
    let mut header = HEADER[..13].to_vec();
    header[10] = 0;
    let data = [header.as_slice(), &WHITE[..9], b"\x80", &HEADER[13..], &WHITE[10..], b";"].concat();
    assert_eq!(Decoder::new(&data, LIMITS).unwrap().into_first_rgba8().unwrap(), [4, 5, 6, 255]);
    let data = [header.as_slice(), WHITE, b";"].concat();
    assert_eq!(Decoder::new(&data, LIMITS).unwrap().into_first_rgba8(), Err(Error::Invalid));
}

#[test]
fn malformed_image_never_yields_an_incomplete_screen() {
    for (offset, value) in [
        (1, 1),
        (3, 1),
        (5, 0),
        (7, 0), // Outside the screen or empty.
        (10, 1),
        (10, 9),    // LZW minimum code size.
        (12, 0x54), // Transparent flag absent and index 2 is not in the palette.
        (12, 0x7c), // Forward reference.
        (12, 0x74), // Reference to the next phrase directly after a clear.
        (12, 0x2c), // Early end.
        (12, 0x04), // Two indices for one pixel.
    ] {
        let mut bad = BLACK.to_vec();
        bad[offset] = value;
        let bytes = [HEADER, WHITE, &bad, WHITE, b";"].concat();
        let mut dec = Decoder::new(&bytes, LIMITS).unwrap();
        assert!(dec.next_frame().unwrap().is_some());
        assert!(matches!(dec.next_frame(), Err(Error::Invalid)), "{offset} {value}");
        assert!(dec.next_frame().unwrap().is_none());
    }
}

#[test]
fn repeated_phrase_and_clear_in_the_middle_of_a_byte() {
    let mut bytes = [HEADER, &BLACK[..11], b"\x02\x84\x0b\0;"].concat();
    // 3-bit clear, 0, next (00), end.
    bytes[6] = 3;
    bytes[HEADER.len() + 5] = 3;
    assert_eq!(Decoder::new(&bytes, LIMITS).unwrap().into_first_rgba8().unwrap(), [1, 2, 3, 255].repeat(3));
    // 3-bit clear, 0, clear, 1, end.
    let mut bytes = [HEADER, &BLACK[..11], b"\x02\x04\x53\0;"].concat();
    bytes[6] = 2;
    bytes[HEADER.len() + 5] = 2;
    assert_eq!(Decoder::new(&bytes, LIMITS).unwrap().into_first_rgba8().unwrap(), [1, 2, 3, 255, 4, 5, 6, 255]);
}

#[test]
fn incomplete_blocks_are_not_an_implicit_trailer() {
    let bytes = [HEADER, BLACK].concat();
    let mut dec = Decoder::new(&bytes, LIMITS).unwrap();
    assert!(dec.next_frame().unwrap().is_some());
    assert!(matches!(dec.next_frame(), Err(Error::Truncated)));
    for extension in [b"\x21\xf9\x03".as_slice(), b"\x21\xf9\x04\x00\x00\x00\x00\x01", b"\x21\xfe\xff"] {
        let bytes = [HEADER, extension, WHITE, b";"].concat();
        assert!(Decoder::new(&bytes, LIMITS).unwrap().next_frame().is_err());
    }
}

#[test]
fn a_missing_end_code_requires_exact_output_and_a_block_terminator() {
    let prefix = &BLACK[..11];
    let bytes = [HEADER, prefix, b"\x01\x44\0;"].concat();
    assert_eq!(Decoder::new(&bytes, LIMITS).unwrap().into_first_rgba8().unwrap(), [1, 2, 3, 255]);
    let bytes = [HEADER, prefix, b"\x01\x44"].concat();
    assert_eq!(Decoder::new(&bytes, LIMITS).unwrap().into_first_rgba8(), Err(Error::Truncated));
}

#[test]
fn disposal_restores_only_the_touched_rectangle() {
    let mut header = HEADER.to_vec();
    header[6] = 2;
    let mut right = BLACK.to_vec();
    right[1] = 1;
    let restore = b"\x21\xf9\x04\x0c\0\0\0\0";
    let clear = b"\x21\xf9\x04\x08\0\0\0\0";
    let bytes = [header.as_slice(), BLACK, restore, WHITE, clear, &right, WHITE, b";"].concat();
    let mut dec = Decoder::new(&bytes, LIMITS).unwrap();
    for expected in [[1, 2, 3, 255, 0, 0, 0, 0], [4, 5, 6, 255, 0, 0, 0, 0], [1, 2, 3, 255, 1, 2, 3, 255], [4, 5, 6, 255, 0, 0, 0, 0]] {
        assert_eq!(dec.next_frame().unwrap().unwrap().rgba, expected);
    }
}
