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
/// unary signs, percentages, arithmetic (+, -, *, /), concatenation, comparisons,
/// three-argument IF, AND, OR, NOT and the aggregate functions SUM,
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
    translate(raw, row_offset, col_offset, None)
}

/// A local OpenFormula expression compiled for repeated ODS rows or columns.
///
/// The fixed text is stored once. Locations in that text mark where to insert
/// the shifted addresses, so quoted strings are never scanned for references.
///
/// ```
/// use nodalia_sheet::formula::OdsFormula;
/// # fn example() -> Option<()> {
/// let f = OdsFormula::parse("of:=IF([.$A1]>0;[.B$1];0)")?;
/// assert_eq!(f.to_a1(2, 1).as_deref(), Some("IF($A3>0,C$1,0)"));
/// # Some(())
/// # }
/// # assert_eq!(example(), Some(()));
/// ```
#[derive(Debug)]
pub struct OdsFormula {
    literal: String,
    slots: Vec<Slot>,
}

#[derive(Debug)]
struct Slot {
    at: usize,
    first: Anchor,
    last: Option<Anchor>,
}

impl OdsFormula {
    /// Parse once after the document reader has resolved the namespace.
    pub fn parse(raw: &str) -> Option<Self> {
        let mut slots = Vec::new();
        let literal = translate(raw, 0, 0, Some(&mut slots))?;
        Some(Self { literal, slots })
    }

    /// Render one offset, refusing references outside the grid or overlong A1 output.
    pub fn to_a1(&self, row_offset: u32, col_offset: u32) -> Option<String> {
        let mut out = String::with_capacity((self.literal.len() + self.slots.len() * 6).min(MAX_BYTES));
        let mut start = 0;
        for slot in &self.slots {
            out.push_str(self.literal.get(start..slot.at)?);
            slot.write(&mut out, row_offset, col_offset)?;
            start = slot.at;
        }
        out.push_str(self.literal.get(start..)?);
        (out.len() <= MAX_BYTES).then_some(out)
    }

    /// Whether every copy in a block has the same A1 text, including mixed
    /// references that are absolute on the only axis that moves.
    pub fn is_invariant(&self, rows: u32, cols: u32) -> bool {
        let fixed = |a: Anchor| (rows <= 1 || a.row_abs) && (cols <= 1 || a.col_abs);
        self.slots.iter().all(|s| fixed(s.first) && s.last.is_none_or(fixed))
    }

    /// Count all referenced cells across the block, charging each occurrence.
    /// Uses constant work per reference. Overflow saturates at u64::MAX.
    /// This is a work estimate, not a check that each copy fits the grid.
    pub fn reference_cost(&self, rows: u32, cols: u32) -> u64 {
        let copies = u64::from(rows) * u64::from(cols);
        self.slots.iter().fold(0u64, |total, slot| {
            let Some(b) = slot.last else { return total.saturating_add(copies) };
            let a = slot.first;
            // Each height depends only on the row offset, each width only on
            // the column offset. The sum of areas factors into two sums.
            let height = span_sum(a.row, a.row_abs, b.row, b.row_abs, rows);
            let width = span_sum(a.col, a.col_abs, b.col, b.col_abs, cols);
            total.saturating_add(height.saturating_mul(width))
        })
    }
}

/// Sum inclusive interval lengths for one axis. A single moving endpoint
/// may pass the fixed one, so split the distance series at the crossing.
fn span_sum(a: u32, fixed_a: bool, b: u32, fixed_b: bool, count: u32) -> u64 {
    let n = u64::from(count);
    let distance = u64::from(a.abs_diff(b));
    if fixed_a == fixed_b {
        return n * (distance + 1);
    }
    let (moving, fixed) = if fixed_a { (b, a) } else { (a, b) };
    let triangle = |v: u64| v * v.saturating_sub(1) / 2;
    let distances = if moving >= fixed {
        (n * distance).saturating_add(triangle(n))
    } else {
        let left = n.min(distance);
        (left * distance - triangle(left)).saturating_add(triangle(n - left))
    };
    distances.saturating_add(n)
}

impl Slot {
    fn write(&self, out: &mut String, row: u32, col: u32) -> Option<()> {
        address(out, self.first, row, col)?;
        if let Some(b) = self.last {
            out.push(':');
            address(out, b, row, col)?;
        }
        (out.len() <= MAX_BYTES).then_some(())
    }
}

fn translate(raw: &str, row_offset: u32, col_offset: u32, slots: Option<&mut Vec<Slot>>) -> Option<String> {
    if raw.len() > MAX_BYTES {
        return None;
    }
    let mut t = Translator { rest: ods_expression(raw)?, out: String::with_capacity(raw.len()), row_offset, col_offset, slots };
    t.expression(0, false)?;
    (t.rest.is_empty() && t.out.len() <= MAX_BYTES).then_some(t.out)
}

struct Translator<'a, 'b> {
    slots: Option<&'b mut Vec<Slot>>,
    rest: &'a str,
    out: String,
    row_offset: u32,
    col_offset: u32,
}

impl Translator<'_, '_> {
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
        let mut compared = false;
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
            if self.rest.starts_with(['+', '-', '*', '/', '&']) {
                self.copy(1)?;
            } else if !compared && self.rest.starts_with(['=', '<', '>']) {
                let two = ["<=", ">=", "<>"].iter().any(|op| self.rest.starts_with(op));
                self.copy(if two { 2 } else { 1 })?;
                compared = true;
            } else {
                return Some(());
            }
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
            self.call(depth)?;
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

    fn call(&mut self, depth: usize) -> Option<()> {
        let len = self.rest.bytes().take_while(u8::is_ascii_alphabetic).count();
        let (raw, rest) = self.rest.split_at_checked(len)?;
        let name = ["SUM", "AVERAGE", "MIN", "MAX", "COUNT", "IF", "AND", "OR", "NOT"].into_iter().find(|f| f.eq_ignore_ascii_case(raw))?;
        let (min, max, ranges) = match name {
            "IF" => (3, 3, false),
            "NOT" => (1, 1, false),
            "AND" | "OR" => (1, 255, false),
            _ => (1, 255, true),
        };
        self.rest = rest;
        self.spaces();
        self.take('(').then_some(())?;
        self.out.push_str(name);
        self.out.push('(');
        for count in 1..=max {
            self.expression(depth + 1, ranges)?;
            if self.take(')') {
                self.out.push(')');
                return (count >= min).then_some(());
            }
            self.take(';').then_some(())?;
            self.out.push(',');
        }
        None
    }

    fn reference(&mut self, kind: RefKind) -> Option<bool> {
        let (first, last) = match kind {
            RefKind::Cell(a) => (a, None),
            RefKind::Range(a, b) => (a, Some(b)),
            _ => return None,
        };
        let slot = Slot { at: self.out.len(), first, last };
        if let Some(refs) = &mut self.slots {
            refs.push(slot);
        } else {
            slot.write(&mut self.out, self.row_offset, self.col_offset)?;
        }
        Some(last.is_some())
    }
}

fn address(out: &mut String, cell: Anchor, row_offset: u32, col_offset: u32) -> Option<()> {
    let row = if cell.row_abs { cell.row } else { cell.row.checked_add(row_offset)? };
    let col = if cell.col_abs { cell.col } else { cell.col.checked_add(col_offset)? };
    if row >= MAX_ROWS || col >= MAX_COLS {
        return None;
    }
    if cell.col_abs {
        out.push('$');
    }
    push_col(out, col);
    if cell.row_abs {
        out.push('$');
    }
    write!(out, "{}", row + 1).ok()
}
