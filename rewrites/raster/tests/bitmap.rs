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
