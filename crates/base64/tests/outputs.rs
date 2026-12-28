//! Interoperability and output bounds for binary fields and URLs.

use std::fmt::{self, Write};

use nodalia_base64::{display, encode, encode_url_no_pad};

#[test]
fn url_alphabet_is_unpadded_and_canonical() {
    for (input, expected) in [(b"".as_slice(), ""), (b"f", "Zg"), (b"fo", "Zm8"), (b"foo", "Zm9v"), (&[251, 255], "-_8")] {
        assert_eq!(encode_url_no_pad(input), expected);
    }
    let bytes: Vec<u8> = (0..=255).cycle().take(515).collect();
    for end in 0..=bytes.len() {
        let expected = encode(&bytes[..end]).trim_end_matches('=').replace('+', "-").replace('/', "_");
        assert_eq!(encode_url_no_pad(&bytes[..end]), expected);
    }
}

#[derive(Default)]
struct Sink {
    output: String,
    calls: usize,
    fail: bool,
}

impl Write for Sink {
    fn write_str(&mut self, s: &str) -> fmt::Result {
        assert!(s.len() <= 1024);
        self.calls += 1;
        if self.fail && self.calls == 2 {
            return Err(fmt::Error);
        }
        self.output.push_str(s);
        Ok(())
    }
}

#[test]
fn streaming_preserves_triples_and_propagates_writer_errors() -> fmt::Result {
    let bytes: Vec<u8> = (0..=255).cycle().take(65_537).collect();
    for len in [0, 1, 2, 3, 767, 768, 769, 770, 1535, 1536, 1537, bytes.len()] {
        let mut sink = Sink::default();
        write!(sink, "{}", display(&bytes[..len]))?;
        assert_eq!(sink.output, encode(&bytes[..len]));
    }
    let mut sink = Sink { fail: true, ..Sink::default() };
    assert!(write!(sink, "{}", display(&bytes)).is_err());
    assert_eq!(sink.calls, 2);
    assert_eq!(sink.output, encode(&bytes[..768]));
    Ok(())
}
