//! Physical density in classic TIFF, WebP and BMP containers.
use nodalia_raster::resolution::{bmp, from_ppm, tiff, to_ppm, webp};

#[test]
fn metric_axes_keep_fractional_values_and_recover_whole_dpi() {
    for dpi in 1..=100_000 {
        let v = f64::from(dpi);
        assert_eq!(to_ppm(v).map(from_ppm), Some(v));
    }
    assert_eq!(from_ppm(4000), 101.6);
    for dpi in [0., -1., f64::INFINITY, f64::NAN, f64::MAX] {
        assert_eq!(to_ppm(dpi), None);
    }
}

// One XResolution rational at byte 38, and a resolution unit.
const BE: &[u8] = b"MM\0*\0\0\0\x08\0\x02\x01\x1a\0\x05\0\0\0\x01\0\0\0\x26\x01\x28\0\x03\0\0\0\x01\0\x03\0\0\0\0\0\0\0\0\0\xc8\0\0\0\x02";
const LE: &[u8] = b"II*\0\x08\0\0\0\x02\0\x1a\x01\x05\0\x01\0\0\0\x26\0\0\0\x28\x01\x03\0\x01\0\0\0\x02\0\0\0\0\0\0\0\x2c\x01\0\0\x01\0\0\0";

#[test]
fn tiff_types_endianness_units_and_bounds() {
    assert_eq!(tiff(BE), Some((254., 254.)));
    assert_eq!(tiff(LE), Some((300., 300.)));
    for data in [BE, LE] {
        for end in 0..data.len() {
            assert_eq!(tiff(&data[..end]), None);
        }
    }
    for at in [0, 2, 4, 12, 14, 18, 30, 42] {
        let mut changed = LE.to_vec();
        changed[at] = if at == 42 { 0 } else { 255 };
        assert_eq!(tiff(&changed), None);
    }
}

#[test]
fn webp_padding_and_wrapped_exif() {
    let mut image = [b"RIFFJ\0\0\0WEBPJUNK\x01\0\0\0A\0EXIF\x34\0\0\0Exif\0\0".as_slice(), LE].concat();
    assert_eq!(webp(&image), Some((300., 300.)));
    image[16..20].copy_from_slice(&u32::MAX.to_le_bytes());
    assert_eq!(webp(&image), None);
}

#[test]
fn bmp_requires_two_positive_metric_axes() {
    let mut v = [0u8; 54];
    v[..2].copy_from_slice(b"BM");
    v[14] = 40;
    v[38..42].copy_from_slice(&11811i32.to_le_bytes());
    v[42..46].copy_from_slice(&5669i32.to_le_bytes());
    assert_eq!(bmp(&v), Some((300., 144.)));
    v[42..46].copy_from_slice(&(-1i32).to_le_bytes());
    assert_eq!(bmp(&v), None);
}
