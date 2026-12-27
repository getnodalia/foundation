//! Count lexical local references in a Windows-1252 list, one link per line.
//! This is an inspection only. It never follows a link or grants access.
pub const MAX_BYTES: usize = 1024 * 1024;

pub fn count(bytes: &[u8]) -> Result<usize, &'static str> {
    if bytes.len() > MAX_BYTES {
        return Err("input exceeds 1 MiB");
    }
    let text = nodalia_codepage::decode(1252, bytes);
    Ok(text
        .lines()
        .filter(|link| !link.trim().is_empty() && nodalia_docpath::is_local(link))
        .count())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_counts_local_references() {
        let list = b"caf\xe9.png\r\nhttps://example.org/a\n  \n//host/share/b\nfile:///tmp/c\n";
        assert_eq!(count(list), Ok(2));
        assert_eq!(count(b"NUL\nbad\0link\n"), Ok(0));
        assert!(count(&vec![0; MAX_BYTES + 1]).is_err());
    }
}
