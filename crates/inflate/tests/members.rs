//! Independent raw DEFLATE vectors generated with zlib.
use nodalia_inflate::{Error, read_zip_member as read};
const DIGITS: &[u8] = &[51, 52, 50, 54, 49, 53, 51, 183, 176, 4, 0];
const REPEAT: &[u8] = &[237, 193, 1, 13, 0, 0, 0, 194, 160, 108, 239, 95, 202, 28, 110, 64, 1, 0, 0, 0, 0, 0, 0, 0, 0, 192, 191, 1];

#[test]
fn stored_fixed_and_empty() -> Result<(), Error> {
    assert_eq!(read(DIGITS, 9, 10, 0xcbf43926)?, b"123456789");
    assert_eq!(read(&[1, 3, 0, 252, 255, b'a', b'b', b'c'][..], 3, 3, 0x352441c2)?, b"abc");
    assert!(read(&[3, 0][..], 0, 0, 0)?.is_empty());
    let blocks = [&[0, 0, 0, 255, 255][..], DIGITS].concat();
    assert_eq!(read(blocks.as_slice(), 9, 9, 0xcbf43926)?, b"123456789");
    Ok(())
}
#[test]
fn overlapping_copies() -> Result<(), Error> {
    assert_eq!(read(REPEAT, 10_000, 10_000, 1011075309)?, vec![b'A'; 10000]);
    let data = &[237, 195, 49, 13, 0, 0, 8, 3, 48, 43, 88, 27, 243, 239, 1, 25, 60, 109, 210, 108, 39, 170, 170, 170, 234, 235, 3];
    assert_eq!(read(data.as_slice(), 4000, 4000, 4167221127)?, b"abc ".repeat(1000));
    Ok(())
}
#[test]
fn refuses_bad_length_or_checksum() {
    assert!(matches!(read(REPEAT, 10_000, 20, 0), Err(Error::Limit)));
    assert!(matches!(read(REPEAT, 9999, 10000, 0), Err(Error::Limit)));
    assert!(matches!(read(DIGITS, u64::MAX, u64::MAX, 0), Err(Error::Size)));
    assert!(matches!(read(DIGITS, 9, 9, 0), Err(Error::Checksum)));
    assert!(matches!(read(&[1, 3, 0, 0, 0][..], 3, 3, 0), Err(Error::Invalid)));
}
#[test]
fn rejects_truncated_reserved_and_trailing_data() {
    for n in 0..REPEAT.len() {
        assert!(read(&REPEAT[..n], 10000, 10000, 1011075309).is_err());
    }
    for v in [&[7][..], &[3, 0, 0], &[5, 0, 0, 0, 0], &[3, 2, 0]] {
        assert!(read(v, 0, 0, 0).is_err());
    }
}
#[test]
fn one_byte_reads() -> Result<(), Error> {
    struct Tiny(&'static [u8]);
    impl std::io::Read for Tiny {
        fn read(&mut self, buf: &mut [u8]) -> std::io::Result<usize> {
            let n = buf.len().min(1);
            self.0.read(&mut buf[..n])
        }
    }
    assert_eq!(read(Tiny(DIGITS), 9, 9, 0xcbf43926)?, b"123456789");
    Ok(())
}
