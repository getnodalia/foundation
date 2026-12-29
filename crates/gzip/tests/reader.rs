//! Single-member gzip reads at field, symbol and output boundaries.

use nodalia_gzip::{Gz, GzDecoder};
use std::io::{self, Read, Write};

// RFC 1952, stored DEFLATE block, ASCII "123456789" and its standard CRC.
const SAMPLE: &[u8] = &[31, 139, 8, 0, 0, 0, 0, 0, 0, 255, 1, 9, 0, 246, 255, 49, 50, 51, 52, 53, 54, 55, 56, 57, 38, 57, 244, 203, 9, 0, 0, 0];

fn decode(bytes: &[u8]) -> io::Result<Vec<u8>> {
    let mut output = Vec::new();
    GzDecoder::new(bytes).read_to_end(&mut output)?;
    Ok(output)
}

#[test]
fn truncated_and_corrupt_members_do_not_report_eof() -> io::Result<()> {
    for n in 0..SAMPLE.len() {
        assert!(decode(&SAMPLE[..n]).is_err(), "truncated at {n}");
    }
    for i in [0, 1, 2, 3, 11, 14, 17, 24, 28] {
        let mut bad = SAMPLE.to_vec();
        bad[i] ^= 128;
        let mut stream = GzDecoder::new(bad.as_slice());
        assert!(stream.read_to_end(&mut Vec::new()).is_err());
        assert!(stream.read(&mut [0]).is_err());
    }
    assert_eq!(decode(&[SAMPLE, SAMPLE].concat())?, b"123456789");
    Ok(())
}

#[test]
fn optional_header_fields_span_input_buffers() -> io::Result<()> {
    let mut bytes = SAMPLE[..10].to_vec();
    bytes[3] = 31;
    bytes.extend_from_slice(&513u16.to_le_bytes());
    bytes.extend_from_slice(&[0; 513]);
    bytes.extend_from_slice(&[b'x'; 9000]);
    bytes.extend_from_slice(b".pluma\0comment\0");
    bytes.extend_from_slice(&(nodalia_inflate::crc32(&bytes) as u16).to_le_bytes());
    bytes.extend_from_slice(&SAMPLE[10..]);
    assert_eq!(decode(&bytes)?, b"123456789");
    bytes[42] ^= 1;
    assert!(decode(&bytes).is_err());
    assert!(decode(&bytes[..1000]).is_err());
    Ok(())
}

struct OneByte<'a>(&'a [u8]);
impl Read for OneByte<'_> {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        let n = buf.len().min(1);
        self.0.read(&mut buf[..n])
    }
}

#[test]
fn matches_survive_tiny_reads_compaction_and_mode_changes() -> io::Result<()> {
    let mut bytes = Vec::new();
    let mut writer = Gz::new(&mut bytes)?;
    let data = b"abc123456789".repeat(28000);
    writer.write_all(&data)?;
    writer.packed(true)?;
    writer.write_all(&data[..65536])?;
    writer.packed(false)?;
    writer.write_all(b"tail")?;
    writer.finish()?;
    let expected = [data.as_slice(), &data[..65536], b"tail"].concat();
    for size in [1, 17, 257, 32768, 65537] {
        let mut source = GzDecoder::new(OneByte(&bytes));
        let mut scratch = vec![0; size];
        let mut offset = 0;
        loop {
            let n = source.read(&mut scratch)?;
            if n == 0 {
                break;
            }
            assert_eq!(scratch[..n], expected[offset..offset + n]);
            offset += n;
        }
        assert_eq!(offset, expected.len());
        assert_eq!(source.read(&mut scratch)?, 0);
    }
    Ok(())
}

#[test]
fn prefix_limit_does_not_consume_or_validate_the_trailer() -> io::Result<()> {
    let mut reader = GzDecoder::new(&SAMPLE[..24]);
    let mut prefix = Vec::new();
    assert_eq!(reader.read(&mut [])?, 0);
    (&mut reader).take(4).read_to_end(&mut prefix)?;
    assert_eq!(prefix, b"1234");
    assert!(reader.read_to_end(&mut Vec::new()).is_err());
    Ok(())
}

#[test]
fn truncated_stored_prefix_is_independent_of_read_size() {
    for cut in 15..=24 {
        for size in [1, 4, 256, 65536] {
            let mut reader = GzDecoder::new(&SAMPLE[..cut]);
            let mut buf = vec![0; size];
            let mut got = Vec::new();
            while let Ok(n) = reader.read(&mut buf) {
                assert_ne!(n, 0, "missing trailer must fail");
                got.extend_from_slice(&buf[..n]);
            }
            assert_eq!(got, &SAMPLE[15..cut]);
            assert!(reader.read(&mut [0]).is_err());
        }
    }
}

#[test]
fn incomplete_huffman_prefix_survives_a_large_read() -> io::Result<()> {
    let source = b"document prefix, followed by many other fields ".repeat(17);
    let mut member = Vec::new();
    let mut writer = Gz::new(&mut member)?;
    writer.write_all(&source)?;
    writer.finish()?;
    assert_ne!(member[10] & 6, 0);
    for cut in 10..member.len() {
        let partial = |size| -> io::Result<Vec<u8>> {
            let mut reader = GzDecoder::new(&member[..cut]);
            let mut out = Vec::new();
            let mut buf = vec![0; size];
            while let Ok(n) = reader.read(&mut buf) {
                assert_ne!(n, 0);
                out.extend_from_slice(&buf[..n]);
            }
            assert!(source.starts_with(&out));
            Ok(out)
        };
        assert_eq!(partial(1)?, partial(4096)?, "cut {cut}");
    }
    Ok(())
}

#[test]
fn explicit_record_end_checks_buffered_and_unbuffered_bytes() -> io::Result<()> {
    for suffix in [&[][..], b"x", SAMPLE] {
        let bytes = [SAMPLE, suffix].concat();
        for input in [&mut bytes.as_slice() as &mut dyn Read, &mut OneByte(&bytes) as &mut dyn Read] {
            let mut reader = GzDecoder::new(input);
            reader.read_exact(&mut [0; 9])?;
            assert_eq!(reader.finish_exact().is_ok(), suffix.is_empty());
        }
    }
    let mut reader = GzDecoder::new(SAMPLE);
    reader.read_exact(&mut [0; 8])?;
    assert!(reader.finish_exact().is_err());
    let mut reader = GzDecoder::new(&SAMPLE[..27]);
    reader.read_exact(&mut [0; 9])?;
    assert!(reader.finish_exact().is_err());
    Ok(())
}

#[test]
fn concatenation_checks_every_trailer_and_tracks_one_limit() -> Result<(), Box<dyn std::error::Error>> {
    use nodalia_inflate::{Error, read_gzip_members};
    let mut archive = Vec::new();
    let mut plain = Vec::new();
    for data in [&[][..], b"svg", &b"abc".repeat(93000), b"", b"end", b""] {
        let mut writer = Gz::new(&mut archive)?;
        writer.write_all(data)?;
        writer.finish()?;
        plain.extend_from_slice(data);
        let limit = plain.len() as u64;
        assert!(read_gzip_members(&archive, limit)? == plain);
        if limit > 0 {
            assert!(matches!(read_gzip_members(&archive, limit - 1), Err(Error::Limit)));
        }
        let mut corrupt = archive.clone();
        let checksum = corrupt.len() - 8;
        corrupt[checksum] ^= 1;
        assert!(read_gzip_members(&corrupt, limit).is_err());
        assert!(read_gzip_members(&archive[..archive.len() - 1], limit).is_err());
    }
    archive.push(0);
    assert!(read_gzip_members(&archive, u64::MAX).is_err());
    assert!(read_gzip_members(&[], 0).is_err());
    assert_eq!(read_gzip_members(&SAMPLE.repeat(2000), 18000)?, b"123456789".repeat(2000));
    Ok(())
}

#[test]
fn raw_streams_require_a_complete_member_within_budget() -> Result<(), Box<dyn std::error::Error>> {
    use nodalia_inflate::{Error, read_deflate};
    let bytes = b"outline and metrics".repeat(22000);
    for level in [0, 6, 9] {
        let mut deflater = nodalia_deflate::Encoder::new(level);
        let mut coded = Vec::new();
        deflater.push(&mut coded, &bytes);
        deflater.finish(&mut coded);
        let length = bytes.len() as u64;
        assert!(read_deflate(coded.as_slice(), length)? == bytes);
        assert!(matches!(read_deflate(coded.as_slice(), length - 1), Err(Error::Limit)));
        assert!(read_deflate(&coded[..coded.len() - 1], length).is_err());
        coded.push(0);
        assert!(read_deflate(coded.as_slice(), length).is_err());
    }
    Ok(())
}

#[test]
fn high_effort_streams_survive_partition_and_write_boundaries() -> Result<(), Box<dyn std::error::Error>> {
    use nodalia_deflate::Encoder;
    let mut input = Vec::new();
    let mut v = 81923u32;
    for base in [0u8, 128, 64, 192, 32, 96, 0, 192] {
        for _ in 0..41000 {
            v = v.wrapping_mul(1664525).wrapping_add(1013904223);
            input.push(base + (v >> 27) as u8);
        }
    }
    let encode = |stride| {
        let mut writer = Encoder::new(9);
        let mut out = Vec::new();
        for part in input.chunks(stride) {
            writer.push(&mut out, part);
        }
        writer.finish(&mut out);
        out
    };
    let encoded = encode(input.len());
    assert!(encoded == encode(113));
    assert!(nodalia_inflate::read_deflate(encoded.as_slice(), input.len() as u64)? == input);
    Ok(())
}
