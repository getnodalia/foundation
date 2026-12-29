//! Streaming and strict zlib contracts for images and document resources.
use nodalia_zlib::{Encoder, ZlibDecoder, compress, read_zlib_member};
use std::io::{self, Read};

fn read(input: &[u8]) -> io::Result<Vec<u8>> {
    let mut out = Vec::new();
    ZlibDecoder::new(input).read_to_end(&mut out)?;
    Ok(out)
}

#[test]
fn headers_adler_and_every_truncation() -> io::Result<()> {
    // One "hello" fixture from an independent zlib encoder.
    let bytes = [120, 156, 203, 72, 205, 201, 201, 7, 0, 6, 44, 2, 21];
    assert_eq!(read(&bytes)?, b"hello");
    for cut in 0..bytes.len() {
        assert!(read(&bytes[..cut]).is_err());
    }
    for at in [0, 1, 9, 10, 11, 12] {
        let mut bad = bytes;
        bad[at] ^= 1;
        assert!(read(&bad).is_err());
    }
    assert!(read(&[0x78, 0x20, 0, 0, 0, 0, 3, 0, 0, 0, 0, 1]).is_err());
    let mut empty = Vec::new();
    Encoder::new(0).finish(&mut empty);
    assert_eq!(read(&empty)?, b"");
    for level in 0..=9 {
        let stream = compress(b"123456789", level);
        assert_eq!(&stream[stream.len() - 4..], &[0x09, 0x1e, 0x01, 0xde]);
        assert_eq!(read(&stream)?, b"123456789");
    }
    Ok(())
}

#[test]
fn independent_bands_and_small_reads_share_one_stream() -> Result<(), Box<dyn std::error::Error>> {
    let pixels = b"rgb\0abcdefg".repeat(57000);
    for level in [0, 3, 6, 9] {
        let whole = compress(&pixels, level);
        let mut encoder = Encoder::new(level);
        let mut pieces = Vec::new();
        for band in pixels.chunks(7603) {
            let mut chunk = Vec::new();
            encoder.push(&mut chunk, band);
            pieces.extend(chunk);
        }
        encoder.finish(&mut pieces);
        assert!(pieces == whole);
        let mut final_band = Vec::new();
        let mut encoder = Encoder::new(level);
        let (first, rest) = pixels.split_at(7603);
        encoder.push(&mut final_band, first);
        encoder.finish_with(&mut final_band, rest);
        assert!(final_band == whole);
        assert!(read_zlib_member(&whole, pixels.len(), pixels.len())? == pixels);
        let mut decoder = ZlibDecoder::new(whole.as_slice());
        let mut n = 0;
        let mut buf = [0; 27];
        loop {
            let got = decoder.read(&mut buf)?;
            if got == 0 {
                break;
            }
            assert_eq!(buf[..got], pixels[n..n + got]);
            n += got;
        }
        assert_eq!(n, pixels.len());
    }
    Ok(())
}

#[test]
fn limits_do_not_imply_checksum_validation() -> io::Result<()> {
    let mut bytes = compress(&vec![42; 65536], 6);
    bytes.pop();
    let mut reader = ZlibDecoder::new(bytes.as_slice());
    let mut limited = Vec::new();
    (&mut reader).take(1000).read_to_end(&mut limited)?;
    assert_eq!(limited, vec![42; 1000]);
    assert!(reader.read_to_end(&mut Vec::new()).is_err());
    Ok(())
}
