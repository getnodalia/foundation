#[path = "../../support/bench.rs"]
mod bench;
#[path = "../fixtures.rs"]
mod fixtures;
use image::{AnimationDecoder, codecs::gif::GifDecoder};
use nodalia_raster::gif::{Decoder, Limits};
use std::io::Cursor;

fn main() {
    let limits = Limits { max_pixels: 4_000_000, max_frames: 100, max_total_pixels: 100_000_000 };
    for (w, h) in [(32, 24), (1280, 720)] {
        let data = fixtures::animation(w, h, 30);
        let mut ours = Decoder::new(&data, limits).unwrap();
        let legacy = || GifDecoder::new(Cursor::new(&data)).unwrap().into_frames();
        let mut expected = legacy();
        for _ in 0..30 {
            let frame = expected.next().unwrap().unwrap();
            assert!(ours.next_frame().unwrap().unwrap().rgba == frame.buffer().as_raw());
        }
        assert!(ours.next_frame().unwrap().is_none());
        assert!(expected.next().is_none());
        // Both consumers copy each displayed screen to the same reusable destination.
        let mut dest = vec![0; usize::from(w) * usize::from(h) * 4];
        bench::run(&format!("image {w}x{h} x30"), || {
            for frame in legacy() {
                dest.copy_from_slice(frame.unwrap().buffer());
                std::hint::black_box(&dest);
            }
        });
        bench::run(&format!("Nodalia {w}x{h} x30"), || {
            let mut decoder = Decoder::new(&data, limits).unwrap();
            while let Some(frame) = decoder.next_frame().unwrap() {
                dest.copy_from_slice(frame.rgba);
                std::hint::black_box(&dest);
            }
        });
    }
}
