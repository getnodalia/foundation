//! Bounded SYLK data import. Keep expressions symbolic and cached values intact.

use std::borrow::Cow;
use std::collections::BTreeMap;

use nodalia_sheet::{MAX_COLS, MAX_ROWS};

mod reference;
pub use reference::r1c1_formula_to_a1;

/// Input and expansion ceilings, in bytes.
pub const MAX_BYTES: usize = 512 << 20;
type Address = (u32, u32);

/// Why a sheet could not be opened.
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    /// Missing ID header.
    NotSylk,
    /// Input or expanded text over the workbook budget.
    TooLarge,
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(match self {
            Self::NotSylk => "missing SYLK identifier",
            Self::TooLarge => "SYLK data exceeds the workbook limit",
        })
    }
}

impl std::error::Error for Error {}

/// Stored cell content, independent of the formula.
#[derive(Debug, Default, PartialEq)]
pub enum Value {
    /// No cached value.
    #[default]
    Empty,
    /// A finite number.
    Number(f64),
    /// Literal text.
    Text(String),
    /// Boolean.
    Bool(bool),
    /// Error spelling to be interpreted by the host.
    Error(String),
}

/// Data associated with a coordinate.
#[derive(Debug, Default)]
pub struct Cell {
    /// Stored result.
    pub value: Value,
    /// Formula in A1 notation.
    pub formula: Option<String>,
    /// Number format string.
    pub format: Option<String>,
}

/// Inclusive column span, zero based.
#[derive(Debug, PartialEq)]
pub struct Width {
    /// First column.
    pub first: u32,
    /// Last column.
    pub last: u32,
    /// Width in characters.
    pub width: f64,
}

/// A sparse, single-sheet interchange document.
#[derive(Debug, Default)]
pub struct Sheet {
    /// Zero-based row and column coordinates.
    pub cells: BTreeMap<Address, Cell>,
    /// Column settings in document order.
    pub column_widths: Vec<Width>,
    /// Cell records outside the supported grid.
    pub skipped: usize,
}

fn index(t: &str, size: u32) -> Option<u32> {
    t.parse::<u32>().ok()?.checked_sub(1).filter(|&i| i < size)
}

fn width(t: &str) -> Option<Width> {
    let mut parts = t.split_ascii_whitespace();
    let first = index(parts.next()?, MAX_COLS)?;
    let last = index(parts.next()?, MAX_COLS)?;
    let width: f64 = parts.next()?.parse().ok()?;
    (last >= first && width.is_finite() && width >= 0.0).then_some(Width { first, last, width })
}

fn value(t: &str) -> Value {
    if let Some(inner) = t.strip_prefix('"').and_then(|s| s.strip_suffix('"')) {
        return Value::Text(inner.to_owned());
    }
    match t {
        "" => Value::Empty,
        "TRUE" => Value::Bool(true),
        "FALSE" => Value::Bool(false),
        _ if t.starts_with('#') => Value::Error(t.to_owned()),
        _ => match t.parse::<f64>() {
            Ok(number) if number.is_finite() => Value::Number(number),
            _ => Value::Text(t.to_owned()),
        },
    }
}

// Doubled semicolons are part of the current field, even outside quotes.
fn fields(mut text: &str) -> impl Iterator<Item = Cow<'_, str>> {
    std::iter::from_fn(move || {
        if text.is_empty() {
            return None;
        }
        let mut i = 0;
        let mut escaped = false;
        while let Some(delta) = text[i..].find(';') {
            i += delta;
            if !text[i..].starts_with(";;") {
                break;
            }
            escaped = true;
            i += 2;
        }
        if !text[i..].starts_with(';') {
            i = text.len();
        }
        let field = &text[..i];
        text = text[i..].strip_prefix(';').unwrap_or_default();
        Some(if escaped { Cow::Owned(field.replace(";;", ";")) } else { Cow::Borrowed(field) })
    })
}

fn charge(left: &mut usize, bytes: usize) -> Result<(), Error> {
    *left = left.checked_sub(bytes).ok_or(Error::TooLarge)?;
    Ok(())
}

#[derive(Default)]
struct Builder {
    sheet: Sheet,
    row: Option<u32>,
    col: Option<u32>,
    formats: Vec<String>,
    formulas: BTreeMap<Address, String>,
    shared: BTreeMap<Address, Address>,
    left: usize,
}

impl Builder {
    fn record(&mut self, kind: &str, body: &str) -> Result<(), Error> {
        let mut format = None;
        let mut cached = None;
        let mut expression = None;
        let (mut shared, mut source_row, mut source_col) = (false, None, None);
        for field in fields(body) {
            let Some((tag, data)) = field.split_at_checked(1) else { continue };
            match tag {
                "X" => self.col = index(data, MAX_COLS),
                "Y" => self.row = index(data, MAX_ROWS),
                "K" => cached = Some(value(data)),
                "E" => expression = Some(data.to_owned()),
                "S" => shared = true,
                "R" => source_row = index(data, MAX_ROWS),
                "C" => source_col = index(data, MAX_COLS),
                "P" => format = data.parse::<usize>().ok().and_then(|i| self.formats.get(i)),
                "W" if kind == "F" && self.sheet.column_widths.len() < 1024 => {
                    if let Some(w) = width(data)
                        && self.sheet.column_widths.last() != Some(&w)
                    {
                        self.sheet.column_widths.push(w);
                    }
                }
                _ => {}
            }
        }
        let Some(at) = self.row.zip(self.col) else {
            self.sheet.skipped += usize::from(kind == "C");
            return Ok(());
        };
        if let Some(code) = format {
            charge(&mut self.left, code.len())?;
            self.sheet.cells.entry(at).or_default().format = Some(code.clone());
        }
        if kind == "C" {
            let cell = self.sheet.cells.entry(at).or_default();
            if let Some(v) = cached {
                cell.value = v;
            }
            self.formulas.remove(&at);
            self.shared.remove(&at);
            if let Some(text) = expression {
                self.formulas.insert(at, text);
            } else if shared && let Some(source) = source_row.zip(source_col) {
                self.shared.insert(at, source);
            }
        }
        Ok(())
    }

    fn finish(mut self) -> Result<Sheet, Error> {
        for (&at, cell) in &mut self.sheet.cells {
            let source = self.shared.get(&at).unwrap_or(&at);
            if let Some(raw) = self.formulas.get(source) {
                charge(&mut self.left, raw.len())?;
                let result = r1c1_formula_to_a1(raw, at);
                charge(&mut self.left, result.len().saturating_sub(raw.len()))?;
                cell.formula = Some(result);
            }
        }
        Ok(self.sheet)
    }
}

/// Read values, formats, column widths and formulas. Resolve shared expressions
/// in a second pass so a master may occur after a dependent cell.
pub fn read(bytes: &[u8]) -> Result<Sheet, Error> {
    if bytes.len() > MAX_BYTES {
        return Err(Error::TooLarge);
    }
    let text = crate::decode(bytes);
    let mut lines = text.split(['\r', '\n']).filter(|s| !s.is_empty());
    let Some("ID") = lines.next().and_then(|s| s.split(';').next()) else { return Err(Error::NotSylk) };
    let mut builder = Builder { row: Some(0), col: Some(0), left: MAX_BYTES, ..Builder::default() };
    for line in lines {
        let (kind, body) = line.split_once(';').unwrap_or((line, ""));
        match kind {
            "E" => break,
            "P" => {
                if let Some(code) = fields(body).find(|f| f.starts_with('P')) {
                    builder.formats.push(code[1..].to_owned());
                }
            }
            "F" | "C" => builder.record(kind, body)?,
            _ => {}
        }
    }
    builder.finish()
}
