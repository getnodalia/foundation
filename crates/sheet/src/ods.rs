//! OpenDocument typed cell content and day/time durations.
use crate::Value;

/// The office:value-type of a cell, including the LibreOffice error extension.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ValueType {
    /// Plain number.
    Float,
    /// Fraction formatted as a percentage.
    Percentage,
    /// Numeric value with a separate currency code.
    Currency,
    /// Calendar date with optional time.
    Date,
    /// ISO duration.
    Time,
    /// Logical value.
    Boolean,
    /// Raw or displayed text.
    String,
    /// Explicit absence of a value.
    Void,
    /// Calculation failure represented by the displayed text.
    Error,
}

impl ValueType {
    /// Match an ODF type name exactly.
    pub fn parse(name: &str) -> Option<Self> {
        use ValueType::*;
        [
            ("boolean", Boolean),
            ("currency", Currency),
            ("date", Date),
            ("error", Error),
            ("float", Float),
            ("percentage", Percentage),
            ("string", String),
            ("time", Time),
            ("void", Void),
        ]
        .into_iter()
        .find_map(|(key, value)| (name == key).then_some(value))
    }
}

/// Convert the typed attributes and paragraph fallback. Keep date-system policy
/// in the document adapter. None means the cell has no usable cached result.
pub fn value(
    kind: Option<ValueType>,
    raw: Option<&str>,
    display: &str,
    has_paragraph: bool,
    formula: bool,
    date: impl FnOnce(&str) -> Option<(f64, bool)>,
) -> Option<Value> {
    use ValueType::*;
    match kind {
        Some(Boolean) => match raw? {
            "1" | "true" => Some(Value::Bool(true)),
            "0" | "false" => Some(Value::Bool(false)),
            _ => None,
        },
        Some(Float | Currency | Percentage) => raw?.trim().parse::<f64>().ok().filter(|n| n.is_finite()).map(Value::Number),
        Some(Date) => Some(Value::Number(date(raw?)?.0)),
        Some(Time) => duration_days(raw?).map(Value::Number),
        Some(String) => match raw {
            Some(data) => Some(Value::text(data)),
            None if formula && !has_paragraph => None,
            None => Some(Value::text(display)),
        },
        None if !formula && !display.is_empty() => Some(Value::text(display)),
        None | Some(Void) if !formula => Some(Value::Empty),
        _ => None,
    }
}

/// Read an ODS scalar or a cached formula result for a 1900-system workbook.
/// Return its suggested number format, preserving the difference between
/// dates and explicit midnight. Unrecognized types and malformed attributes
/// return `None` so the importer can warn and retain the original text.
pub fn cached_cell(
    type_name: Option<&str>,
    raw: Option<&str>,
    display: &str,
    has_paragraph: bool,
    formula: bool,
) -> Option<(Value, Option<&'static str>)> {
    let kind = match type_name {
        Some(name) => Some(ValueType::parse(name)?),
        None => None,
    };
    let mut format = match kind {
        Some(ValueType::Percentage) => Some("0.00%"),
        Some(ValueType::Time) => Some("[h]:mm:ss.000"),
        _ => None,
    };
    if matches!(kind, Some(ValueType::Float | ValueType::Percentage | ValueType::Currency)) && raw.is_some_and(|s| s.trim() != s) {
        return None;
    }
    let scalar = value(kind, raw, display, has_paragraph, formula, |date| {
        let parsed = crate::calendar::ods_date(date)?;
        format = Some(if parsed.1 { "yyyy-mm-dd hh:mm:ss.000" } else { "yyyy-mm-dd" });
        Some(parsed)
    })?;
    Some((scalar, format))
}

fn digits(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_digit())
}

/// Parse signed day and clock components in order. Only seconds accept fractions.
/// Months and years require a calendar and cannot represent a fixed duration.
pub fn duration_days(input: &str) -> Option<f64> {
    let (sign, rest) = input.strip_prefix('-').map_or((1.0, input), |s| (-1.0, s));
    let body = rest.strip_prefix('P')?;
    let (days, clock) = body.split_once('T').map_or((body, None), |(d, t)| (d, Some(t)));
    let mut total = 0.0;
    if !days.is_empty() {
        let n = days.strip_suffix('D')?;
        if !digits(n) {
            return None;
        }
        total = n.parse::<f64>().ok()? * 86400.0;
    } else if clock.is_none() {
        return None;
    }
    if let Some(mut time) = clock {
        if time.is_empty() {
            return None;
        }
        let mut previous = 0;
        while !time.is_empty() {
            let at = time.find(['H', 'M', 'S'])?;
            let (literal, tail) = time.split_at(at);
            let (rank, factor) = match tail.as_bytes().first()? {
                b'H' => (1, 3600.0),
                b'M' => (2, 60.0),
                _ => (3, 1.0),
            };
            if rank <= previous {
                return None;
            }
            previous = rank;
            let integer = if let Some((whole, fraction)) = literal.split_once('.') {
                if rank != 3 || !digits(fraction) {
                    return None;
                }
                whole
            } else {
                literal
            };
            if !digits(integer) {
                return None;
            }
            total += literal.parse::<f64>().ok()? * factor;
            time = &tail[1..];
        }
    }
    let result = total / 86400.0;
    (result <= 2_958_465.0).then_some(sign * result)
}

use crate::{CellRef, MAX_COLS, MAX_ROWS, Range};

/// Why an ODF repeated range cannot be expanded.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum LayoutError {
    /// A zero dimension or an endpoint outside the grid.
    Bounds,
    /// Repeating a merged cell along the same axis would overlap it.
    Overlap,
}

/// Validate a repeated block before expanding it. The caller must enforce
/// its workbook budget before consuming the iterator. No grid is allocated.
pub fn placements(origin: CellRef, rows: u32, columns: u32, height: u32, width: u32) -> Result<impl Iterator<Item = Range>, LayoutError> {
    let axis = |start: u32, count: u32, span: u32, limit: u32| {
        if count == 0 || span == 0 || u64::from(start) + u64::from(count) + u64::from(span) > u64::from(limit) + 1 {
            return Err(LayoutError::Bounds);
        }
        Ok(start..start + count)
    };
    let vertical = axis(origin.row, rows, height, MAX_ROWS)?;
    let horizontal = axis(origin.col, columns, width, MAX_COLS)?;
    if (rows > 1 && height > 1) || (columns > 1 && width > 1) {
        return Err(LayoutError::Overlap);
    }
    Ok(vertical.flat_map(move |row| {
        horizontal.clone().map(move |col| Range { first: CellRef::new(row, col), last: CellRef::new(row + height - 1, col + width - 1) })
    }))
}
