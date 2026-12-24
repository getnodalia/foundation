// SPDX-License-Identifier: MIT OR Apache-2.0
//! Characters, names, references and escaping.

/// Whether XML 1.0 can carry the character (production 2).
pub fn is_xml_char(c: char) -> bool {
    matches!(c, '\t' | '\n' | '\r' | '\u{20}'..='\u{d7ff}' | '\u{e000}'..='\u{fffd}' | '\u{10000}'..)
}

fn is_name_start(c: char) -> bool {
    matches!(c,
        ':' | 'A'..='Z' | '_' | 'a'..='z' | '\u{c0}'..='\u{d6}' | '\u{d8}'..='\u{f6}' | '\u{f8}'..='\u{2ff}' | '\u{370}'..='\u{37d}'
        | '\u{37f}'..='\u{1fff}' | '\u{200c}'..='\u{200d}' | '\u{2070}'..='\u{218f}' | '\u{2c00}'..='\u{2fef}' | '\u{3001}'..='\u{d7ff}'
        | '\u{f900}'..='\u{fdcf}' | '\u{fdf0}'..='\u{fffd}' | '\u{10000}'..='\u{effff}')
}

fn is_name_char(c: char) -> bool {
    is_name_start(c) || matches!(c, '-' | '.' | '0'..='9' | '\u{b7}' | '\u{300}'..='\u{36f}' | '\u{203f}'..='\u{2040}')
}

/// Whether `s` is an XML name (productions 4, 4a and 5); colons are allowed.
pub fn is_name(s: &str) -> bool {
    let mut chars = s.chars();
    chars.next().is_some_and(is_name_start) && chars.all(is_name_char)
}

/// XML white space.
pub(crate) fn is_space(b: u8) -> bool {
    matches!(b, b' ' | b'\t' | b'\r' | b'\n')
}

pub(crate) fn is_blank(s: &str) -> bool {
    s.bytes().all(is_space)
}

/// The character named between `&` and `;`: one of the five predefined entities, or a numeric
/// reference to a character XML can carry.
pub fn entity(name: &str) -> Option<char> {
    let c = match name {
        "amp" => '&',
        "lt" => '<',
        "gt" => '>',
        "quot" => '"',
        "apos" => '\'',
        _ => {
            let number = name.strip_prefix('#')?;
            let (digits, radix) = match number.strip_prefix('x').or_else(|| number.strip_prefix('X')) {
                Some(hex) => (hex, 16),
                None => (number, 10),
            };
            if digits.is_empty() {
                return None;
            }
            let mut value = 0u32;
            for d in digits.chars() {
                value = value.checked_mul(radix)?.checked_add(d.to_digit(radix)?)?;
            }
            return char::from_u32(value).filter(|c| is_xml_char(*c));
        }
    };
    Some(c)
}

/// The length of the reference that starts `s` (which begins with `&`), without the `&` and `;`,
/// or `None` if the `&` stands for itself.
pub(crate) fn reference(s: &str) -> Option<usize> {
    let body = s.as_bytes().get(1..)?;
    let len = body.iter().position(|&b| !(b.is_ascii_alphanumeric() || matches!(b, b'#' | b'_' | b':' | b'.' | b'-') || b >= 0x80))?;
    (body.get(len) == Some(&b';')).then_some(len)
}

/// Replaces the predefined and numeric references in `s`; everything else is kept as written.
pub fn unescape(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while let Some(at) = memchr::memchr(b'&', rest.as_bytes()) {
        let (head, tail) = rest.split_at_checked(at).unwrap_or((rest, ""));
        out.push_str(head);
        match reference(tail).and_then(|len| Some((entity(tail.get(1..len + 1)?)?, len))) {
            Some((c, len)) => {
                out.push(c);
                rest = tail.get(len + 2..).unwrap_or_default();
            }
            None => {
                out.push('&');
                rest = tail.get(1..).unwrap_or_default();
            }
        }
    }
    out.push_str(rest);
    out
}

/// Which bytes need attention when escaping: control characters, the markup characters and the
/// lead byte of U+FFFE and U+FFFF.
const fn specials(attr: bool) -> [bool; 256] {
    let mut table = [false; 256];
    let mut i = 0;
    while i < 0x20 {
        table[i] = attr || (i != b'\t' as usize && i != b'\n' as usize);
        i += 1;
    }
    table[b'&' as usize] = true;
    table[b'<' as usize] = true;
    table[b'>' as usize] = true;
    table[b'"' as usize] = attr;
    table[0xef] = true;
    table
}

const TEXT: [bool; 256] = specials(false);
const ATTR: [bool; 256] = specials(true);

const fn every_byte(b: u8) -> u64 {
    u64::from_ne_bytes([b; 8])
}

/// The high bit of each byte of `v` that is zero.
fn zero_bytes(v: u64) -> u64 {
    let low = every_byte(0x7f);
    !(((v & low) + low) | v | low)
}

/// The high bit of each byte that may need escaping: controls, `"` and `&`, `<` and `>`, and the
/// lead byte of U+FFFE. Eight bytes are looked at at once; the table has the last word.
fn candidates(word: u64) -> u64 {
    zero_bytes(word & every_byte(0xe0))
        | zero_bytes((word | every_byte(0x04)) ^ every_byte(b'&'))
        | zero_bytes((word | every_byte(0x02)) ^ every_byte(b'>'))
        | zero_bytes(word ^ every_byte(0xef))
}

fn push_escaped(o: &mut String, s: &str, table: &[bool; 256]) {
    let bytes = s.as_bytes();
    o.reserve(s.len() + s.len() / 8);
    let mut copied = 0;
    let mut visit = |i: usize, b: u8| {
        // `i < copied` skips the rest of a sequence already dealt with.
        if !table[usize::from(b)] || i < copied {
            return;
        }
        let (replacement, len) = match b {
            b'&' => ("&amp;", 1),
            b'<' => ("&lt;", 1),
            b'>' => ("&gt;", 1),
            b'"' => ("&quot;", 1),
            b'\t' => ("&#9;", 1),
            b'\n' => ("&#10;", 1),
            b'\r' => ("&#13;", 1),
            0xef if matches!(bytes.get(i + 1..i + 3), Some([0xbf, 0xbe | 0xbf])) => ("", 3),
            0xef => return,
            _ => ("", 1),
        };
        o.push_str(s.get(copied..i).unwrap_or_default());
        o.push_str(replacement);
        copied = i + len;
    };
    let (words, rest) = bytes.as_chunks::<8>();
    for (n, word) in words.iter().enumerate() {
        let mut found = candidates(u64::from_le_bytes(*word));
        while found != 0 {
            let at = (found.trailing_zeros() / 8) as usize;
            visit(n * 8 + at, word[at % 8]);
            found &= found - 1;
        }
    }
    for (i, &b) in rest.iter().enumerate() {
        visit(words.len() * 8 + i, b);
    }
    o.push_str(s.get(copied..).unwrap_or_default());
}

/// Appends `s` escaped as element content, leaving out characters XML cannot carry.
pub fn push_esc(o: &mut String, s: &str) {
    push_escaped(o, s, &TEXT);
}

/// Appends `s` escaped as an attribute value in double quotes, leaving out characters XML cannot
/// carry.
pub fn push_esc_attr(o: &mut String, s: &str) {
    push_escaped(o, s, &ATTR);
}

/// [`push_esc`] into a new string.
pub fn esc(s: &str) -> String {
    let mut o = String::new();
    push_esc(&mut o, s);
    o
}

/// [`push_esc_attr`] into a new string.
pub fn esc_attr(s: &str) -> String {
    let mut o = String::new();
    push_esc_attr(&mut o, s);
    o
}
