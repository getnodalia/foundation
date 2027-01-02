use gif::{DisposalMethod, Encoder, Frame};
use std::borrow::Cow;

pub const COLORS: &[u8] = &[11, 22, 33, 255, 0, 0, 0, 255, 0, 0, 0, 255];

pub fn animation(w: u16, h: u16, count: u16) -> Vec<u8> {
    let mut bytes = Vec::new();
    {
        let mut writer = Encoder::new(&mut bytes, w, h, COLORS).unwrap();
        writer.set_repeat(gif::Repeat::Infinite).unwrap();
        for n in 0..count {
            let width = if n == 0 { w } else { w.min(32) };
            let height = if n == 0 { h } else { h.min(24) };
            let pixels = (0..usize::from(width) * usize::from(height)).map(|k| ((k * 7 + usize::from(n)) % 4) as u8).collect();
            writer
                .write_frame(&Frame {
                    left: (n * 17) % (w - width + 1),
                    top: (n * 13) % (h - height + 1),
                    width,
                    height,
                    delay: n,
                    transparent: Some(0),
                    dispose: match n % 4 {
                        0 => DisposalMethod::Keep,
                        1 => DisposalMethod::Previous,
                        2 => DisposalMethod::Background,
                        _ => DisposalMethod::Any,
                    },
                    palette: (n % 3 == 2).then(|| COLORS.iter().rev().copied().collect()),
                    buffer: Cow::Owned(pixels),
                    ..Frame::default()
                })
                .unwrap();
        }
    }
    bytes
}
