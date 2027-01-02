#[path = "../fixtures.rs"]
mod fixtures;
use image::{AnimationDecoder, codecs::gif::GifDecoder};
use nodalia_raster::gif::{Decoder, Limits};
use std::{borrow::Cow, io::Cursor};

const LIMITS: Limits = Limits { max_pixels: 4_000_000, max_frames: 100, max_total_pixels: 100_000_000 };

fn compare(bytes: &[u8], count: usize) {
    let mut ours = Decoder::new(bytes, LIMITS).unwrap();
    let mut reference = GifDecoder::new(Cursor::new(bytes)).unwrap().into_frames();
    for index in 0..count {
        let expected = reference.next().unwrap().unwrap();
        let actual = ours.next_frame().unwrap().unwrap();
        let (num, den) = expected.delay().numer_denom_ms();
        assert_eq!(u32::from(actual.delay_cs) * 10 * den, num);
        let rgba = expected.buffer().as_raw();
        assert_eq!(actual.rgba.len(), rgba.len());
        assert_eq!(actual.rgba.iter().zip(rgba).position(|(a, b)| a != b), None, "frame {index}");
    }
    assert!(reference.next().is_none());
    assert!(ours.next_frame().unwrap().is_none());
    let expected = image::load_from_memory(bytes).unwrap().into_rgba8();
    let first = Decoder::new(bytes, LIMITS).unwrap().into_first_rgba8().unwrap();
    assert_eq!(first.len(), expected.len());
    assert_eq!(first.iter().zip(expected.as_raw()).position(|(a, b)| a != b), None, "still");
}

#[test]
fn partial_rectangles_transparency_disposal_and_delays() {
    for (w, h) in [(1, 1), (3, 7), (33, 25), (91, 56), (320, 240)] {
        compare(&fixtures::animation(w, h, 17), 17);
    }
}

#[test]
fn interlaced_rows_and_dictionary_transitions() {
    let mut state = 73u32;
    for bits in 1..=8 {
        let palette: Vec<u8> = (0..(3 << bits)).map(|i| (i * 37) as u8).collect();
        for height in [1, 2, 3, 5, 8, 239] {
            let width = 317;
            let pixels = (0..usize::from(width) * usize::from(height))
                .map(|_| {
                    state = state.wrapping_mul(1664525).wrapping_add(1013904223);
                    (state >> (32 - bits)) as u8
                })
                .collect();
            let mut bytes = Vec::new();
            {
                let mut writer = gif::Encoder::new(&mut bytes, width, height, &palette).unwrap();
                writer.write_frame(&gif::Frame { width, height, interlaced: true, buffer: Cow::Owned(pixels), ..gif::Frame::default() }).unwrap();
            }
            compare(&bytes, 1);
        }
    }
}
