use std::fmt::{self, Write};

use crate::formula::Anchor;

/// Height of the modern Excel grid.
pub const MAX_ROWS: u32 = 1 << 20;
/// Width of the modern Excel grid.
pub const MAX_COLS: u32 = 1 << 14;

/// Origin-relative position, sorted by row first.
#[derive(Debug, Default, PartialEq, Eq, PartialOrd, Ord, Clone, Copy, Hash)]
pub struct CellRef {
    /// Vertical offset from the top.
    pub row: u32,
    /// Horizontal offset from the left.
    pub col: u32,
}

// Bijective base 26. Subtract the bias before dividing, so even the
// last u32 column can be encoded without computing col + 1.
fn write_column(out: &mut impl Write, mut index: u32) -> fmt::Result {
    let mut digits = [0; 7];
    let mut count = 0;
    for digit in &mut digits {
        *digit = b'A' + (index % 26) as u8;
        count += 1;
        if index < 26 {
            break;
        }
        index = index / 26 - 1;
    }
    for &byte in digits[..count].iter().rev() {
        out.write_char(char::from(byte))?;
    }
    Ok(())
}

/// Append a column label to an existing buffer.
pub fn push_col(s: &mut String, col: u32) {
    // Writing into a String is infallible.
    let _ = write_column(s, col);
}

/// Uppercase column label (0 is A, 26 is AA).
pub fn col_letters(col: u32) -> String {
    let mut result = String::with_capacity(3);
    push_col(&mut result, col);
    result
}

/// Decode a bare column label within the grid, ignoring ASCII case.
pub fn col_from_letters(s: &str) -> Option<u32> {
    if !(1..=3).contains(&s.len()) {
        return None;
    }
    let mut n = 0;
    for c in s.bytes() {
        if !c.is_ascii_alphabetic() {
            return None;
        }
        n = n * 26 + u32::from(c.to_ascii_uppercase() - b'A' + 1);
    }
    (n <= MAX_COLS).then_some(n - 1)
}

fn unanchor(text: &str) -> &str {
    text.strip_prefix('$').unwrap_or(text)
}

fn row_index(text: &str) -> Option<u32> {
    if text.len() > 7 || !text.as_bytes().first()?.is_ascii_digit() {
        return None;
    }
    let row = text.parse::<u32>().ok()?.checked_sub(1)?;
    (row < MAX_ROWS).then_some(row)
}

// Only consume ASCII bytes. The cut is always on a character boundary,
// and an oversized token fails without scanning the rest of the formula.
fn token(s: &str, limit: usize, accept: fn(&u8) -> bool) -> Option<(&str, &str)> {
    let len = s.as_bytes().iter().take(limit + 1).take_while(|b| accept(b)).count();
    (1..=limit).contains(&len).then(|| s.split_at(len))
}

impl Anchor {
    /// Read one A1 endpoint and return the untouched suffix of the formula.
    /// Both dollar markers are optional and independent.
    pub fn parse_prefix(s: &str) -> Option<(Self, &str)> {
        let col_abs = s.starts_with('$');
        let (letters, rest) = token(unanchor(s), 3, u8::is_ascii_alphabetic)?;
        let row_abs = rest.starts_with('$');
        let (digits, suffix) = token(unanchor(rest), 7, u8::is_ascii_digit)?;
        let row = row_index(digits)?;
        let col = col_from_letters(letters)?;
        Some((Self { row, col, row_abs, col_abs }, suffix))
    }

    /// Parse a complete A1 endpoint including its copy rules.
    pub fn parse(s: &str) -> Option<Self> {
        let (anchor, "") = Self::parse_prefix(s)? else {
            return None;
        };
        Some(anchor)
    }
}

impl CellRef {
    /// Store offsets without applying a file format's bounds.
    pub const fn new(row: u32, col: u32) -> Self {
        Self { row, col }
    }

    /// Parse the first address of a formula, retaining the unconsumed suffix.
    pub fn parse_prefix(s: &str) -> Option<(Self, &str)> {
        let (anchor, suffix) = Anchor::parse_prefix(s)?;
        Some((Self::new(anchor.row, anchor.col), suffix))
    }

    /// Parse a whole A1 address. Absolute markers do not affect its position.
    pub fn parse(s: &str) -> Option<Self> {
        let (cell, "") = Self::parse_prefix(s)? else {
            return None;
        };
        Some(cell)
    }

    /// Return the canonical A1 label.
    pub fn a1(self) -> String {
        let mut label = String::with_capacity(10);
        self.push_a1(&mut label);
        label
    }

    /// Append the canonical A1 label without an intermediate string.
    pub fn push_a1(self, s: &mut String) {
        let _ = write!(s, "{self}");
    }
}

impl fmt::Display for CellRef {
    fn fmt(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        write_column(out, self.col)?;
        write!(out, "{}", u64::from(self.row) + 1)
    }
}

/// A rectangle including both corner cells.
#[derive(Debug, Default, Clone, Copy, Hash, Eq, PartialEq)]
pub struct Range {
    /// Top left corner.
    pub first: CellRef,
    /// Bottom right corner.
    pub last: CellRef,
}

impl Range {
    /// Normalize both axes independently, including diagonal selections.
    pub fn new(a: CellRef, b: CellRef) -> Self {
        Self { first: CellRef::new(a.row.min(b.row), a.col.min(b.col)), last: CellRef::new(a.row.max(b.row), a.col.max(b.col)) }
    }

    /// Parse one cell, a pair of cells, or entire columns or rows.
    pub fn parse(s: &str) -> Option<Self> {
        let text = s.trim();
        let Some((a, b)) = text.split_once(':') else {
            let cell = CellRef::parse(text)?;
            return Some(Self::new(cell, cell));
        };
        if let Some(first) = CellRef::parse(a) {
            return Some(Self::new(first, CellRef::parse(b)?));
        }
        let (start, end) = (unanchor(a), unanchor(b));
        let (left, right) = if let Some(col) = col_from_letters(start) {
            (CellRef::new(0, col), CellRef::new(MAX_ROWS - 1, col_from_letters(end)?))
        } else {
            (CellRef::new(row_index(start)?, 0), CellRef::new(row_index(end)?, MAX_COLS - 1))
        };
        Some(Self::new(left, right))
    }

    /// Test membership, including the edges.
    pub fn contains(&self, c: CellRef) -> bool {
        (self.first.row..=self.last.row).contains(&c.row) && (self.first.col..=self.last.col).contains(&c.col)
    }

    /// Whether both corners identify the same cell.
    pub fn is_single(&self) -> bool {
        self.first == self.last
    }

    /// Number of cells, without enumerating them. Manually inverted bounds
    /// are empty. Areas exceeding u64 outside the workbook grid saturate.
    pub fn count(&self) -> u64 {
        let span = |lo: u32, hi: u32| (u64::from(hi) + 1).saturating_sub(u64::from(lo));
        span(self.first.row, self.last.row).saturating_mul(span(self.first.col, self.last.col))
    }

    /// Format the expanded range, collapsing a single cell.
    pub fn a1(&self) -> String {
        self.to_string()
    }
}

impl fmt::Display for Range {
    fn fmt(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        self.first.fmt(out)?;
        if !self.is_single() {
            write!(out, ":{}", self.last)?;
        }
        Ok(())
    }
}

fn axis_label(text: &str) -> bool {
    let digits = |s: &str| s.bytes().all(|b| b.is_ascii_digit());
    if let Some(rest) = text.strip_prefix(['c', 'C']) {
        return digits(rest);
    }
    let Some(rest) = text.strip_prefix(['r', 'R']) else {
        return false;
    };
    match rest.split_once(['c', 'C']) {
        Some((r, c)) => digits(r) && digits(c),
        None => digits(rest),
    }
}

/// Does a worksheet name need delimiters to avoid ambiguity in a formula?
pub fn sheet_needs_quotes(name: &str) -> bool {
    name.is_empty()
        || name.starts_with('.')
        || name.as_bytes().first().is_some_and(u8::is_ascii_digit)
        || name.chars().any(|c| !c.is_alphanumeric() && !matches!(c, '_' | '.'))
        || name.eq_ignore_ascii_case("true")
        || name.eq_ignore_ascii_case("false")
        || axis_label(name)
        || CellRef::parse(name).is_some()
}

/// Produce a formula-safe sheet name with embedded apostrophes doubled.
pub fn quote_sheet(name: &str) -> String {
    if !sheet_needs_quotes(name) {
        return name.to_owned();
    }
    let mut result = String::with_capacity(name.len() + 2);
    result.push('\'');
    for c in name.chars() {
        if c == '\'' {
            result.push(c);
        }
        result.push(c);
    }
    result.push('\'');
    result
}
