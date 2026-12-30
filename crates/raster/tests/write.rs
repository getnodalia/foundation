//! Progressive PNG framing, including metadata and destination failures.
use nodalia_raster::{
    encode::Layout,
    png::{
        self,
        decode::Decoder,
        write::{Format, Metadata, Writer},
    },
};
use std::io::{self, Write};

const RGB: Format<'static> = Format::Direct { layout: Layout::Rgb, deep: false };

#[test]
fn metadata_and_split_data_round_trip() -> io::Result<()> {
    let mut out = vec![];
    let meta = Metadata { icc: Some(b"test profile"), exif: Some(b"II*\0"), density: Some((3500, 4250)), stereo: Some(1) };
    let mut w = Writer::new(&mut out, 1, 1, RGB, true, meta)?;
    w.text("Título", "café", false)?;
    w.text("Notes", "明日", false)?;
    w.text("XML:com.adobe.xmp", "<x/>", true)?;
    let wire = nodalia_zlib::compress(&[0, 1, 2, 3], 6);
    w.image_data(&wire[..1], 0)?;
    assert!(w.text("late", "text", false).is_err());
    w.image_data(&wire[1..], 2)?;
    w.finish()?;
    assert_eq!(png::pixels_per_metre(&out), Some((3500, 4250)));
    assert_eq!(png::color::hints(&out).icc(100).as_deref(), Some(&b"test profile"[..]));
    let chunks: Vec<_> = png::chunks(&out).collect();
    for &(k, v) in &[
        (b"tEXt", b"T\xedtulo\0caf\xe9".as_slice()),
        (b"iTXt", "Notes\0\0\0\0\0明日".as_bytes()),
        (b"iTXt", b"XML:com.adobe.xmp\0\0\0\0\0<x/>"),
        (b"eXIf", b"II*\0"),
        (b"sTER", &[1]),
    ] {
        assert!(chunks.contains(&(k.as_slice(), v)));
    }
    assert!(chunks.iter().filter(|(k, _)| *k == b"IDAT").all(|(_, v)| v.len() <= 2));
    assert_eq!(chunks.last(), Some(&(b"IEND".as_slice(), &[][..])));
    assert_eq!(Decoder::new(&out, 1, 3).and_then(|d| d.samples8()), Ok(vec![1, 2, 3]));
    Ok(())
}

#[test]
fn indexed_rows_keep_the_full_palette_and_transparent_slot() -> io::Result<()> {
    let palette = &[[3, 5, 7], [11, 13, 17], [19, 23, 29]];
    let mut out = Vec::new();
    let indexed = |bits, transparent| Format::Indexed { bits, palette, transparent };
    assert!(Writer::new(&mut out, 3, 1, indexed(1, None), false, Metadata::default()).is_err());
    assert!(Writer::new(&mut out, 3, 1, indexed(2, Some(3)), false, Metadata::default()).is_err());
    assert!(Writer::new(&mut out, 0, 1, RGB, false, Metadata::default()).is_err());
    assert!(out.is_empty());
    let mut w = Writer::new(&mut out, 3, 1, indexed(2, Some(1)), false, Metadata::default())?;
    w.image_data(&nodalia_zlib::compress(&[0, 0b00010000], 1), usize::MAX)?;
    w.finish()?;
    assert!(png::chunks(&out).any(|(k, v)| k == b"PLTE" && v == palette.as_flattened()));
    assert_eq!(Decoder::new(&out, 3, 12).and_then(|d| d.samples8()), Ok(vec![3, 5, 7, 255, 11, 13, 17, 0, 3, 5, 7, 255]));
    Ok(())
}

struct Sink(usize);
impl Write for Sink {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        let count = self.0.min(buf.len()).min(3);
        self.0 -= count;
        Ok(count)
    }
    fn flush(&mut self) -> io::Result<()> {
        Err(io::Error::other("flush"))
    }
}
#[test]
fn never_finalizes_an_incomplete_write() -> io::Result<()> {
    let open = |sink| Writer::new(sink, 1, 1, RGB, false, Metadata::default());
    let mut w = open(Sink(50))?;
    w.image_data(&[1], 1)?;
    assert!(w.image_data(&[2; 10], 10).is_err());
    assert!(w.finish().is_err());
    let mut empty = open(Sink(100))?;
    empty.image_data(&[], 5)?;
    assert_eq!(empty.finish().err().map(|e| e.kind()), Some(io::ErrorKind::InvalidInput));
    let mut w = open(Sink(100))?;
    assert!(w.text("bad\0keyword", "abc", false).is_err());
    w.image_data(&[1], 1)?;
    assert_eq!(w.finish().err().map(|e| e.to_string()).as_deref(), Some("flush"));
    Ok(())
}
