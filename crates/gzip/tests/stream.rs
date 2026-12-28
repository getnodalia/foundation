//! Exercise the wire format independently of the document serializer.

use nodalia_deflate::BLOCK_SIZE;
use nodalia_gzip::Gz;
use std::io::{self, ErrorKind, Write};

fn check(gz: &[u8], source: &[u8]) -> io::Result<()> {
    assert_eq!(&gz[..10], &[31, 139, 8, 0, 0, 0, 0, 0, 0, 255]);
    let end = gz.len() - 8;
    let crc = nodalia_inflate::crc32(source);
    assert_eq!(&gz[end..end + 4], &crc.to_le_bytes());
    assert_eq!(&gz[end + 4..], &(source.len() as u32).to_le_bytes());
    let data = nodalia_inflate::read_zip_member(&gz[10..end], source.len() as u64, source.len() as u64, crc).map_err(io::Error::other)?;
    assert_eq!(data, source);
    Ok(())
}

#[test]
fn empty_and_standard_check_value() -> io::Result<()> {
    let mut empty = Vec::new();
    Gz::new(&mut empty)?.finish()?;
    assert_eq!(&empty[10..], &[3, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
    let mut bytes = Vec::new();
    let mut gz = Gz::new(&mut bytes)?;
    gz.write_all(b"123456789")?;
    gz.finish()?;
    assert_eq!(&bytes[bytes.len() - 8..], &[0x26, 0x39, 0xf4, 0xcb, 9, 0, 0, 0]);
    Ok(())
}

#[test]
fn packed_transitions_and_irregular_writes_produce_one_member() -> io::Result<()> {
    let doc = b"{\"layer\":42}".repeat(30_000);
    let image = vec![7; 65_536];
    let input = [&doc[..], &image, b"end"].concat();
    let mut reference = Vec::new();
    for split in [usize::MAX, 17, 1, BLOCK_SIZE] {
        let mut bytes = Vec::new();
        let mut stream = Gz::new(&mut bytes)?;
        for (packed, part) in [(false, doc.as_slice()), (true, &image[..]), (false, b"end")] {
            stream.packed(packed)?;
            for chunk in part.chunks(split) {
                stream.write_all(chunk)?;
            }
        }
        assert_eq!(stream.written(), input.len() as u64);
        stream.finish()?;
        check(&bytes, &input)?;
        assert!(bytes.len() > image.len() && bytes.len() < image.len() + 4096);
        if reference.is_empty() {
            reference = bytes;
        } else {
            assert_eq!(bytes, reference);
        }
    }
    Ok(())
}

#[test]
fn flush_exposes_a_decodable_prefix_and_keeps_writing() -> io::Result<()> {
    let mut stream = Gz::new(Vec::new())?;
    stream.flush()?;
    stream.finish()?;
    let mut bytes = Vec::new();
    let mut stream = Gz::new(&mut bytes)?;
    stream.write_all(b"header")?;
    stream.flush()?;
    stream.flush()?;
    stream.write_all(&vec![8; BLOCK_SIZE])?;
    stream.finish()?;
    check(&bytes, &[b"header".as_slice(), &vec![8; BLOCK_SIZE]].concat())?;
    let mut prefix = Vec::new();
    {
        let mut unfinished = Gz::new(&mut prefix)?;
        unfinished.write_all(b"header")?;
        unfinished.flush()?;
    }
    assert!(bytes.starts_with(&prefix));
    assert_eq!(nodalia_inflate::read_zip_prefix(&prefix[10..], 6).map_err(io::Error::other)?, b"header");
    Ok(())
}

struct ShortSink(usize);
impl Write for ShortSink {
    fn write(&mut self, data: &[u8]) -> io::Result<usize> {
        if self.0 == 0 {
            return Err(ErrorKind::StorageFull.into());
        }
        let n = self.0.min(data.len()).min(3);
        self.0 -= n;
        Ok(n)
    }

    fn flush(&mut self) -> io::Result<()> {
        Err(ErrorKind::BrokenPipe.into())
    }
}

#[test]
fn partial_failures_are_terminal() -> io::Result<()> {
    assert!(Gz::new(ShortSink(9)).is_err());
    let mut writer = Gz::new(ShortSink(11))?;
    writer.write_all(b"document")?;
    assert_eq!(writer.packed(true).map_err(|e| e.kind()), Err(ErrorKind::StorageFull));
    assert!(writer.write_all(b"ignored").is_err());
    assert_eq!(writer.written(), 8);
    assert!(writer.finish().is_err());
    assert_eq!(Gz::new(ShortSink(100))?.finish().map_err(|e| e.kind()), Err(ErrorKind::BrokenPipe));
    Ok(())
}
