//! Synthetic zlib members generated independently with Python's zlib.compress.

use nodalia_inflate::{Error, read_zlib_member};

const DYNAMIC: &str = concat!(
    "789cedc4470d0000080430adc7f06f011d24eda3a99e8d2449922449922449922449922449922449922449922449",
    "92244992244992244992244992244992244992244992244992244992244992244992244992244992244992244992",
    "244992244992244992244992244992244992244992244992244992244992244992244992244992f4ab03401d5288",
);

fn fixture(hex: &str) -> Vec<u8> {
    let (pairs, rest) = hex.as_bytes().as_chunks::<2>();
    assert!(rest.is_empty(), "incomplete byte in zlib fixture");
    pairs
        .iter()
        .map(|pair| {
            let digit = |c: u8| char::from(c).to_digit(16).unwrap_or_default() as u8;
            (digit(pair[0]) << 4) | digit(pair[1])
        })
        .collect()
}

#[test]
fn stored_fixed_and_dynamic_streams_obey_the_same_budget() -> Result<(), Error> {
    for (hex, bytes) in [
        ("789c030000000001", Vec::new()),
        ("7801010700f8ff4e6f64616c69610ab202b9", b"Nodalia".to_vec()),
        ("789c63601805a360140c77000003e80001", vec![0; 1000]),
        (DYNAMIC, b"abcde".repeat(15_000)),
    ] {
        let input = fixture(hex);
        let size = bytes.len();
        assert_eq!(read_zlib_member(&input, size, size)?, bytes);
        assert!(matches!(read_zlib_member(&input, size + 1, size), Err(Error::Limit)));
        assert!(matches!(read_zlib_member(&input, size + 1, size + 1), Err(Error::Size)));
        if size > 0 {
            assert!(matches!(read_zlib_member(&input, size - 1, size), Err(Error::Limit)));
        }
        for end in 0..input.len() {
            assert!(read_zlib_member(&input[..end], size, size).is_err());
        }
    }
    Ok(())
}

#[test]
fn bad_headers_trailing_data_and_checksum_mismatches_are_distinct() {
    let valid = fixture("789c63601805a360140c77000003e80001");
    for header in [[0x78, 0x9d], [0x78, 0x20], [0x88, 0x1c], [0x77, 0x09]] {
        let mut bad = valid.clone();
        bad[..2].copy_from_slice(&header);
        assert!(matches!(read_zlib_member(&bad, 1000, 1000), Err(Error::Invalid)));
    }
    let mut extra = valid.clone();
    extra.insert(extra.len() - 4, 0);
    assert!(matches!(read_zlib_member(&extra, 1000, 1000), Err(Error::Invalid)));
    let mut bad = valid;
    let last = bad.len() - 1;
    bad[last] ^= 1;
    assert!(matches!(read_zlib_member(&bad, 1000, 1000), Err(Error::Checksum)));
}

#[test]
fn smaller_declared_window_rejects_long_distances() -> Result<(), Error> {
    let mut input = fixture("789c4bcb2c2a2e51c84d2cca4e2daa1805448334a47003005e999635");
    let bytes = read_zlib_member(&input, 324, 324)?;
    assert_eq!(&bytes[..12], b"first marker");
    assert_eq!(&bytes[312..], b"first marker");
    input[..2].copy_from_slice(&[0x08, 0x1d]);
    assert!(matches!(read_zlib_member(&input, 324, 324), Err(Error::Invalid)));
    Ok(())
}
