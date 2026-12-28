use nodalia_sheet::{MAX_COLS, MAX_ROWS, formula::Anchor, push_col};
use std::fmt::Write;

#[derive(Clone, Copy)]
struct Axis {
    index: Option<u32>,
    absolute: bool,
}

// Parse the part after R or C. An absent coordinate means the host axis.
// Preserve malformed syntax for the formula parser, but spell an out-of-grid
// coordinate as a reference error.
fn axis(s: &str, host: u32, limit: u32) -> Option<(Axis, &str)> {
    let (value, absolute, tail) = if let Some(after) = s.strip_prefix('[') {
        let n = after.bytes().take_while(|c| c.is_ascii_digit() || matches!(c, b'+' | b'-')).count();
        let delta = after[..n].parse::<i64>().ok()?;
        (i64::from(host).checked_add(delta), false, after[n..].strip_prefix(']')?)
    } else {
        let n = s.bytes().take_while(u8::is_ascii_digit).count();
        if n == 0 {
            (Some(i64::from(host)), false, s)
        } else {
            (s[..n].parse::<i64>().ok().and_then(|v| v.checked_sub(1)), true, &s[n..])
        }
    };
    let index = value.and_then(|v| u32::try_from(v).ok()).filter(|&v| v < limit);
    Some((Axis { index, absolute }, tail))
}

fn name(c: char) -> bool {
    c.is_alphanumeric() || matches!(c, '_' | '.' | '\\')
}

fn reference<'a>(s: &'a str, host: (u32, u32), after_colon: bool, out: &mut String) -> Option<&'a str> {
    let (row, rest) = if let Some(t) = s.strip_prefix(['R', 'r']) {
        let (r, rest) = axis(t, host.0, MAX_ROWS)?;
        (Some(r), rest)
    } else {
        (None, s)
    };
    let (column, tail) = if let Some(t) = rest.strip_prefix(['C', 'c']) {
        let (c, tail) = axis(t, host.1, MAX_COLS)?;
        (Some(c), tail)
    } else {
        (None, rest)
    };
    if tail.starts_with(name) || tail.starts_with(['!', '(', '[']) {
        return None;
    }
    match (row, column) {
        (Some(r), Some(c)) => match (r.index, c.index) {
            (Some(row), Some(col)) => Anchor { row, col, row_abs: r.absolute, col_abs: c.absolute }.push_a1(out),
            _ => out.push_str("#REF!"),
        },
        (Some(a), None) | (None, Some(a)) => {
            let Some(i) = a.index else {
                out.push_str("#REF!");
                return Some(tail);
            };
            let start = out.len();
            if a.absolute {
                out.push('$');
            }
            if row.is_some() {
                let _ = write!(out, "{}", i + 1);
            } else {
                push_col(out, i);
            }
            if !after_colon && !tail.starts_with(':') {
                let end = out.len();
                out.push(':');
                out.extend_from_within(start..end);
            }
        }
        (None, None) => return None,
    }
    Some(tail)
}

/// Rebase R1C1 references at a zero-based cell, retaining absolute axes.
/// Skip literal strings, quoted sheet names, function names and identifiers.
pub fn r1c1_formula_to_a1(input: &str, host: (u32, u32)) -> String {
    let mut out = String::new();
    let mut rest = input;
    let mut quote = None;
    while let Some(c) = rest.chars().next() {
        let previous = input[..input.len() - rest.len()].chars().next_back();
        if let Some(q) = quote {
            if q == c {
                quote = None;
            }
        } else if matches!(c, '"' | '\'') {
            quote = Some(c);
        } else if matches!(c, 'R' | 'r' | 'C' | 'c')
            && !previous.is_some_and(name)
            && let Some(tail) = reference(rest, host, previous == Some(':'), &mut out)
        {
            rest = tail;
            continue;
        }
        out.push(c);
        rest = &rest[c.len_utf8()..];
    }
    out
}
