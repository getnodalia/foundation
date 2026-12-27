//! Count non-blank lines of UTF-8 input without allocating per line.
pub const MAX_BYTES: usize = 1024 * 1024;

pub fn count(bytes: &[u8]) -> Result<usize, &'static str> {
    if bytes.len() > MAX_BYTES {
        return Err("input exceeds 1 MiB");
    }
    let text = std::str::from_utf8(bytes).map_err(|_| "invalid UTF-8")?;
    Ok(text.lines().filter(|line| !line.trim().is_empty()).count())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_lines_and_rejects_bad_input() {
        assert_eq!(count("águila\r\n \nmar".as_bytes()), Ok(2));
        assert!(count(&[0xff]).is_err());
        assert_eq!(count(&vec![b'a'; MAX_BYTES]), Ok(1));
        assert!(count(&vec![b'a'; MAX_BYTES + 1]).is_err());
    }
}
