//! Interchange checks using independent PNG bytes generated with Python
//! zlib: one RGBA pixel (31, 34, 123, 255), and big-endian metadata fields.

use nodalia_raster::{jpeg, png};

const PIXEL: &[u8] = &[
    137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82, 0, 0, 0, 1, 0, 0, 0, 1, 8, 6, 0, 0, 0, 31, 21, 196, 137, 0, 0, 0, 13, 73, 68, 65,
    84, 120, 156, 99, 144, 87, 170, 254, 15, 0, 2, 220, 1, 188, 222, 183, 184, 205, 0, 0, 0, 0, 73, 69, 78, 68, 174, 66, 96, 130,
];
const RETINA: &[u8] = &[0u8, 0, 0, 9, 112, 72, 89, 115, 0, 0, 22, 37, 0, 0, 22, 37, 1, 73, 82, 36, 240];
const TEXT: &[u8] = &[0, 0, 0, 3, 116, 69, 88, 116, 65, 0, 66, 223, 106, 196, 19];

fn tagged(parts: &[&[u8]]) -> Vec<u8> {
    let (begin, end) = PIXEL.split_at(33);
    [begin, &parts.concat(), end].concat()
}

#[test]
fn stamps_once_in_the_same_allocation_with_exact_wire_bytes() {
    let mut bytes = Vec::with_capacity(PIXEL.len() + 21);
    bytes.extend_from_slice(PIXEL);
    let allocation = bytes.as_ptr();
    assert!(png::insert_dpi(&mut bytes, 144.0));
    assert_eq!(bytes.as_ptr(), allocation);
    assert_eq!(bytes, tagged(&[RETINA]));
    assert_eq!(png::pixels_per_metre(&bytes), Some((5669, 5669)));
    assert_eq!(png::dpi(&bytes).map(|(x, y)| (x.round(), y.round())), Some((144., 144.)));
    assert!(!png::insert_dpi(&mut bytes, 72.0));
    assert_eq!(bytes, tagged(&[RETINA]));
}

#[test]
fn respects_units_axes_size_and_checksums() {
    let different = tagged(&[&[0u8, 0, 0, 9, 112, 72, 89, 115, 0, 0, 22, 37, 0, 0, 11, 19, 1, 212, 176, 133, 166]]);
    assert_eq!(png::pixels_per_metre(&different), Some((5669, 2835)));
    let mut bad = RETINA.to_vec();
    bad[19] ^= 1;
    let mut length = RETINA.to_vec();
    length[3] = 8;
    for field in [
        &[0u8, 0, 0, 9, 112, 72, 89, 115, 0, 0, 22, 37, 0, 0, 22, 37, 0, 62, 85, 20, 102] as &[u8],
        &[0u8, 0, 0, 9, 112, 72, 89, 115, 0, 0, 0, 0, 0, 0, 22, 37, 1, 26, 61, 25, 129],
        &bad,
        &length,
    ] {
        let mut bytes = tagged(&[field]);
        assert_eq!(png::dpi(&bytes), None);
        assert!(!png::insert_dpi(&mut bytes, 144.0));
        assert_eq!(bytes, tagged(&[field]));
    }
}

#[test]
fn metadata_past_64_chunks_never_gets_a_second_density() {
    let mut file = tagged(&[&TEXT.repeat(100), RETINA]);
    assert_eq!(png::pixels_per_metre(&file), Some((5669, 5669)));
    assert!(!png::insert_dpi(&mut file, 72.0));
    let mut long = tagged(&[&TEXT.repeat(4096), RETINA]);
    let original = long.clone();
    assert_eq!(png::pixels_per_metre(&long), None);
    assert!(!png::insert_dpi(&mut long, 72.0));
    assert_eq!(long, original);
}

#[test]
fn invalid_or_incomplete_writes_leave_the_input_alone() {
    for dpi in [0., f64::NAN, -5., f64::INFINITY, f64::MAX] {
        let mut bytes = PIXEL.to_vec();
        assert!(!png::insert_dpi(&mut bytes, dpi));
        assert_eq!(bytes, PIXEL);
    }
    for end in 0..PIXEL.len() {
        let mut bytes = PIXEL[..end].to_vec();
        assert!(!png::insert_dpi(&mut bytes, 96.));
        assert_eq!(bytes, &PIXEL[..end]);
    }
    for at in [8, 29, 33, 66] {
        let mut bytes = PIXEL.to_vec();
        bytes[at] ^= 0xff;
        let original = bytes.clone();
        assert!(!png::insert_dpi(&mut bytes, 96.));
        assert_eq!(bytes, original);
    }
    let mut after_data = [&PIXEL[..58], RETINA, &PIXEL[58..]].concat();
    assert_eq!(png::dpi(&after_data), None);
    assert!(!png::insert_dpi(&mut after_data, 72.0));
}

#[test]
fn jfif_after_comments_and_fill_bytes() {
    let markers = b"\xff\xd8\xff\xfe\x00\x05abc\xff\xff\xe0\x00\x10JFIF\0\x01\x01\x02\0\x64\0\x32";
    assert_eq!(jpeg::dpi(markers), Some((254., 127.)));
    for end in 0..markers.len() {
        assert_eq!(jpeg::dpi(&markers[..end]), None);
    }
    let jfif = b"\xff\xe0\x00\x10JFIF\0\x01\x01\x01\0\x48\0\x60";
    assert_eq!(jpeg::dpi(&[b"\xff\xd8" as &[u8], jfif].concat()), Some((72., 96.)));
    for prefix in [b"\xff\xd8\xff\xda", b"\xff\xd8\xff\xd9"] {
        assert_eq!(jpeg::dpi(&[prefix.as_slice(), jfif].concat()), None);
    }
}

#[test]
fn only_progressive_frames_with_finer_secondary_sampling_are_flagged() {
    let mut frame = [255, 216, 255, 194, 0, 14, 8, 0, 8, 0, 8, 2, 1, 17, 0, 2, 17, 0];
    assert!(!jpeg::progressive_finer_than_first(&frame));
    for sampling in [0x12, 0x21, 0x22] {
        frame[16] = sampling;
        assert!(jpeg::progressive_finer_than_first(&frame));
    }
    frame[3] = 192;
    assert!(!jpeg::progressive_finer_than_first(&frame));
}

#[test]
fn replacing_density_preserves_all_other_bytes_and_stops_at_iend() {
    let both = [tagged(&[TEXT, RETINA, TEXT, RETINA]), b"tail".to_vec()].concat();
    let axes = [0u8, 0, 0, 9, 112, 72, 89, 115, 0, 0, 22, 37, 0, 0, 11, 19, 1, 212, 176, 133, 166];
    let expected = [tagged(&[&axes, TEXT, TEXT]), b"tail".to_vec()].concat();
    assert_eq!(png::with_density(&both, 5669, 2835), Some(expected.clone()));
    assert_eq!(png::with_density(&expected, 5669, 2835), Some(expected.clone()));
    assert_eq!(png::chunks(&expected).count(), 6);
    assert_eq!(png::with_density(PIXEL, 0, 1), None);
    assert_eq!(png::with_density(&tagged(&[&TEXT.repeat(4096)]), 1, 1), None);
    for end in 0..PIXEL.len() {
        assert_eq!(png::with_density(&PIXEL[..end], 72, 72), None);
    }
}

#[test]
fn cmyk_retains_other_app0_records_and_scan_bytes() {
    let jfif = b"\xff\xe0\x00\x10JFIF\0\x01\x01\x02\x00\x64\x00\x32\0\0".as_slice();
    let start = b"\xff\xd8\xff\xff\x01".as_slice();
    let other = b"\xff\xe0\x00\x07JFXX\0\xff\xee\x00\x07Adobe";
    let tail = b"\xff\xda\x00\x08sample";
    let mut image = [start, jfif, other, jfif, tail, jfif].concat();
    let ptr = image.as_ptr();
    assert_eq!(jpeg::segments(&image).count(), 4);
    assert_eq!(jpeg::jfif_dpi(&jfif[4..]), Some((254., 127.)));
    jpeg::strip_jfif(&mut image);
    assert_eq!(image.as_ptr(), ptr);
    assert_eq!(image, [start, other, tail, jfif].concat());
    jpeg::strip_jfif(&mut image);
    assert_eq!(image, [start, other, tail, jfif].concat());
}

#[test]
fn complete_segments_do_not_expose_a_truncated_header_probe() {
    let b = b"\xff\xd8\xff\xe0\x00\x10JFIF\0\x01\x01\x01\x00\x48\x00\x60";
    assert_eq!(jpeg::dpi(b), Some((72., 96.)));
    for end in 0..=b.len() {
        let mut v = b[..end].to_vec();
        assert_eq!(jpeg::segments(&v).count(), 0);
        jpeg::strip_jfif(&mut v);
        assert_eq!(v, &b[..end]);
    }
    for prefix in [b"XX", b"\xff\xd9", b"\xff\xda"] {
        let mut v = [prefix.as_slice(), &b[2..], b"\0\0"].concat();
        let clone = v.clone();
        jpeg::strip_jfif(&mut v);
        assert_eq!(v, clone);
    }
}
