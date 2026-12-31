// SPDX-License-Identifier: MIT OR Apache-2.0
#[path = "../bitmap.rs"]
mod bitmap;

#[test]
fn same_straight_rgba_for_both_row_orders_and_every_padding_length() {
    for bits in [1, 4, 8, 24, 32] {
        for width in (1..=35).chain([255, 256, 257, 3073]) {
            for height in [-11, 11] {
                let input = bitmap::file(width, height, bits);
                assert_eq!(bitmap::native(&input), bitmap::reference(&input), "{width} x {height}, {bits} bits");
            }
        }
    }
}

#[test]
fn explicit_alpha_preserves_all_values_including_transparent_colour() {
    use nodalia_raster::{bmp::samples8, encode::Layout};
    let pixels: Vec<_> = (0..=u8::MAX).flat_map(|a| [!a, a.rotate_left(3), a ^ 53, a]).collect();
    for width in [1, 2, 4, 8, 16, 32, 256] {
        let input = samples8(width, 256 / width, Layout::Rgba, &pixels).unwrap();
        assert_eq!(bitmap::reference(&input), pixels);
        assert_eq!(bitmap::native(&input), pixels);
    }
}
