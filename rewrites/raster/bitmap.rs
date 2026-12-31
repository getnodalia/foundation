// SPDX-License-Identifier: MIT OR Apache-2.0
//! Windows BMP fixtures independent of either encoder. The random bytes
//! include unused tail bits and non-zero row padding.
pub fn file(w: u32, h: i32, bits: u16) -> Vec<u8> {
    let count = if bits <= 8 { 1u32 << bits } else { 0 };
    let offset = 54 + 4 * count;
    let size = (w * u32::from(bits)).div_ceil(32) * 4 * h.unsigned_abs();
    let mut bytes = b"BM".to_vec();
    for word in [offset + size, 0, offset, 40, w, h as u32, 1 + (u32::from(bits) << 16), 0, size, 0, 0, count, 0] {
        bytes.extend(word.to_le_bytes());
    }
    for i in 0..count {
        let v = i as u8;
        bytes.extend([!v, v.rotate_left(2), v, 0]);
    }
    let mut state = 7331u32;
    bytes.extend((0..size).map(|_| {
        state = state.wrapping_mul(1664525).wrapping_add(1013904223);
        (state >> 24) as u8
    }));
    bytes
}

pub fn reference(bytes: &[u8]) -> Vec<u8> {
    image::load_from_memory_with_format(bytes, image::ImageFormat::Bmp).unwrap().into_rgba8().into_raw()
}

pub fn native(bytes: &[u8]) -> Vec<u8> {
    nodalia_raster::decode::Decoder::bmp(bytes).unwrap().rgba8(u64::MAX).unwrap()
}
