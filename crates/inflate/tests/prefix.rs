//! Prefix reads stop at the byte budget without changing complete member validation.

use nodalia_inflate::{Error, read_zip_member, read_zip_prefix};

#[test]
fn stops_inside_stored_block_and_keeps_full_validation() {
    // A six-byte stored block with only its first three bytes available.
    let bytes = [1, 6, 0, 249, 255, b'a', b'b', b'c'];
    assert_eq!(read_zip_prefix(&bytes[..], 3).ok().as_deref(), Some(b"abc".as_slice()));
    assert!(matches!(read_zip_prefix(&bytes[..], 4), Err(Error::Input(_))));
    assert!(matches!(read_zip_member(&bytes[..], 3, 3, 0), Err(Error::Limit)));
}

#[test]
fn spans_blocks_and_reports_short_streams() {
    let bytes = [0, 1, 0, 254, 255, b'a', 1, 2, 0, 253, 255, b'b', b'c'];
    assert_eq!(read_zip_prefix(&bytes[..], 2).ok().as_deref(), Some(b"ab".as_slice()));
    assert!(matches!(read_zip_prefix(&bytes[..], 4), Err(Error::Size)));
    assert!(matches!(read_zip_member(&bytes[..], 3, 3, 0), Err(Error::Checksum)));
    assert_eq!(read_zip_prefix(std::io::empty(), 0).ok(), Some(vec![]));
    assert!(matches!(read_zip_prefix(&[7][..], 1), Err(Error::Invalid)));
}

#[test]
fn stops_inside_overlapping_match() {
    let bytes = [0x73, 0x74, 0xa4, 0x3d, 0x00, 0x00];
    for count in [1, 2, 3, 51, 99, 100] {
        assert_eq!(read_zip_prefix(&bytes[..], count).ok(), Some(vec![b'A'; count]));
    }
    assert!(matches!(read_zip_prefix(&bytes[..], 101), Err(Error::Size)));
}
