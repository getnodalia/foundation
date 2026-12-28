//! Translate a limited OpenFormula expression into A1 syntax. Only functions with
//! a known spelling and argument separator are emitted. No workbook lookup occurs.

use std::fmt::Write;

use super::{Anchor, RefKind, ods_area, ods_expression};
use crate::{MAX_COLS, MAX_ROWS, push_col};

const MAX_BYTES: usize = 8192;
const MAX_DEPTH: usize = 32;

/// Translate a local ODS cell formula for the host's A1 parser, without a leading
/// equals sign. The offsets are the zero-based indices within a repeated row and
/// cell, not absolute sheet coordinates. Absolute axes do not move.
///
/// Supports finite numeric literals, quoted text, local references, parentheses,
/// unary signs, percentages, arithmetic (+, -, *, /), concatenation and SUM,
/// AVERAGE, MIN, MAX and COUNT. Ranges must be complete aggregate arguments.
/// Returns `None` on unsupported syntax, outside-grid references or excessive
/// input. The host should then keep the cached value and report the limitation.
/// The caller must first resolve any XML namespace alias on the formula marker.
///
/// ```
/// use nodalia_sheet::formula::ods_to_a1;
/// let formula = "of:=SUM([.$A1:.B$4];2)";
/// assert_eq!(ods_to_a1(formula, 1, 2).as_deref(), Some("SUM($A2:D$4,2)"));
/// ```
pub fn ods_to_a1(raw: &str, row_offset: u32, col_offset: u32) -> Option<String> {
    if raw.len() > MAX_BYTES {
        return None;
    }
    let mut t = Translator { rest: ods_expression(raw)?, out: String::new(), row_offset, col_offset };
    t.expression(0, false)?;
    (t.rest.is_empty() && t.out.len() <= MAX_BYTES).then_some(t.out)
}

struct Translator<'a> {
    rest: &'a str,
    out: String,
    row_offset: u32,
    col_offset: u32,
}

impl Translator<'_> {
    fn spaces(&mut self) {
        self.rest = self.rest.trim_start_matches([' ', '\t', '\n', '\r']);
    }

    fn take(&mut self, ch: char) -> bool {
        if let Some(after) = self.rest.strip_prefix(ch) {
            self.rest = after;
            return true;
        }
        false
    }

    fn expression(&mut self, depth: usize, argument: bool) -> Option<()> {
        if depth > MAX_DEPTH {
            return None;
        }
        let mut first = true;
        loop {
            self.spaces();
            let sign = self.rest.starts_with(['+', '-']);
            if sign {
                self.copy(1)?;
                self.spaces();
            }
            let range = self.primary(depth)?;
            self.spaces();
            if range {
                return (argument && first && !sign && self.rest.starts_with([';', ')'])).then_some(());
            }
            if self.take('%') {
                self.out.push('%');
                self.spaces();
            }
            if !self.rest.starts_with(['+', '-', '*', '/', '&']) {
                return Some(());
            }
            self.copy(1)?;
            first = false;
        }
    }

    fn copy(&mut self, n: usize) -> Option<()> {
        let (part, after) = self.rest.split_at_checked(n)?;
        self.out.push_str(part);
        self.rest = after;
        Some(())
    }

    /// Return true only if this operand is a rectangular range.
    fn primary(&mut self, depth: usize) -> Option<bool> {
        if self.take('[') {
            let (body, after) = self.rest.split_once(']')?;
            self.rest = after;
            return self.reference(ods_area(body)?);
        }
        if self.take('(') {
            self.out.push('(');
            self.expression(depth + 1, false)?;
            self.take(')').then_some(())?;
            self.out.push(')');
        } else if self.rest.starts_with('"') {
            self.quoted()?;
        } else if self.rest.as_bytes().first()?.is_ascii_alphabetic() {
            self.aggregate(depth)?;
        } else {
            self.number()?;
        }
        Some(false)
    }

    fn quoted(&mut self) -> Option<()> {
        self.copy(1)?;
        loop {
            let end = self.rest.find('"')?;
            self.copy(end + 1)?;
            if !self.rest.starts_with('"') {
                return Some(());
            }
            self.copy(1)?;
        }
    }

    fn number(&mut self) -> Option<()> {
        let mut len = self.rest.bytes().take_while(|c| c.is_ascii_digit() || *c == b'.').count();
        let tail = self.rest.get(len..)?;
        if let Some(exponent) = tail.strip_prefix(['e', 'E']) {
            let digits = exponent.strip_prefix(['+', '-']).unwrap_or(exponent);
            len += tail.len() - digits.len() + digits.bytes().take_while(u8::is_ascii_digit).count();
        }
        let number = self.rest.get(..len)?.parse::<f64>().ok()?;
        number.is_finite().then_some(())?;
        self.copy(len)
    }

    fn aggregate(&mut self, depth: usize) -> Option<()> {
        let n = self.rest.bytes().take_while(u8::is_ascii_alphabetic).count();
        let name = self.rest.get(..n)?.to_ascii_uppercase();
        if !matches!(name.as_str(), "SUM" | "AVERAGE" | "MIN" | "MAX" | "COUNT") {
            return None;
        }
        self.rest = self.rest.get(n..)?;
        self.spaces();
        self.take('(').then_some(())?;
        self.out.push_str(&name);
        self.out.push('(');
        for _ in 0..255 {
            self.expression(depth + 1, true)?;
            if self.take(')') {
                self.out.push(')');
                return Some(());
            }
            self.take(';').then_some(())?;
            self.out.push(',');
        }
        None
    }

    fn reference(&mut self, kind: RefKind) -> Option<bool> {
        match kind {
            RefKind::Cell(a) => {
                self.address(a)?;
                Some(false)
            }
            RefKind::Range(a, b) => {
                self.address(a)?;
                self.out.push(':');
                self.address(b)?;
                Some(true)
            }
            _ => None,
        }
    }

    fn address(&mut self, cell: Anchor) -> Option<()> {
        let row = if cell.row_abs { cell.row } else { cell.row.checked_add(self.row_offset)? };
        let col = if cell.col_abs { cell.col } else { cell.col.checked_add(self.col_offset)? };
        if row >= MAX_ROWS || col >= MAX_COLS {
            return None;
        }
        if cell.col_abs {
            self.out.push('$');
        }
        push_col(&mut self.out, col);
        if cell.row_abs {
            self.out.push('$');
        }
        write!(self.out, "{}", row + 1).ok()
    }
}
