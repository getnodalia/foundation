//! Formula storage and reference semantics. These routines neither evaluate text
//! nor open linked workbooks.

use crate::CellRef;

mod openformula;
pub use openformula::{OdsFormula, ods_to_a1};

/// How a SpreadsheetML cell stores its expression.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum FormulaKind {
    /// A standalone expression.
    #[default]
    Normal,
    /// Group with a shared index and a single master expression.
    Shared,
    /// Expression producing a rectangular result.
    Array,
    /// What-if analysis with one or two inputs.
    DataTable,
}

impl FormulaKind {
    /// Interpret a cell formula's optional type.
    pub fn from_xml(value: Option<&str>) -> Self {
        match value {
            Some("array") => Self::Array,
            Some("shared") => Self::Shared,
            Some("dataTable") => Self::DataTable,
            _ => Self::Normal,
        }
    }

    /// Omit the attribute for ordinary expressions.
    pub fn xml_name(self) -> Option<&'static str> {
        match self {
            Self::Array => Some("array"),
            Self::Shared => Some("shared"),
            Self::DataTable => Some("dataTable"),
            Self::Normal => None,
        }
    }
}

/// A cell position plus its independent copy rules.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Anchor {
    /// Zero-based row.
    pub row: u32,
    /// Zero-based column.
    pub col: u32,
    /// Keep the row fixed when copying.
    pub row_abs: bool,
    /// Keep the column fixed when copying.
    pub col_abs: bool,
}

/// An unqualified Excel reference.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum RefKind {
    /// One cell.
    Cell(Anchor),
    /// Both endpoints in file order.
    Range(Anchor, Anchor),
    /// Row indices paired with their absolute flags.
    Rows(u32, bool, u32, bool),
    /// Column indices paired with their absolute flags.
    Cols(u32, bool, u32, bool),
}

/// Resolve a BIFF8 coordinate. Only offset-bearing records translate relative
/// axes. The legacy grid wraps at 2^16 rows and 2^8 columns.
pub fn anchor(row: u16, column: u16, origin: CellRef, offsets: bool) -> Anchor {
    let row_abs = column & 0x8000 == 0;
    let col_abs = column & 0x4000 == 0;
    let x = column as u8;
    let col = if offsets && !col_abs { x.wrapping_add(origin.col as u8) } else { x };
    let row = if offsets && !row_abs { row.wrapping_add(origin.row as u16) } else { row };
    Anchor { row: row.into(), col: col.into(), row_abs, col_abs }
}

/// Interpret a BIFF8 area after translating each endpoint independently.
pub fn area(r0: u16, r1: u16, c0: u16, c1: u16, origin: CellRef, offsets: bool) -> RefKind {
    let start = anchor(r0, c0, origin, offsets);
    let end = anchor(r1, c1, origin, offsets);
    match (start.row, end.row, start.col, end.col) {
        (0, 65535, x, y) => RefKind::Cols(x, start.col_abs, y, end.col_abs),
        (x, y, 0, 255) => RefKind::Rows(x, start.row_abs, y, end.row_abs),
        _ => RefKind::Range(start, end),
    }
}

macro_rules! operators {
    ($name:ident, $($token:literal => $variant:ident = $symbol:literal),+ $(,)?) => {
        #[doc = concat!(stringify!($name), " operators in Excel formulas.")]
        #[derive(Debug, Clone, Copy, PartialEq, Eq)]
        pub enum $name {
            $(#[doc = concat!("Excel operator ", stringify!($variant), ".")] $variant,)+
        }
        impl $name {
            /// Decode a BIFF expression token of this arity.
            pub fn from_token(token: u8) -> Option<Self> {
                match token { $($token => Some(Self::$variant),)+ _ => None }
            }
            /// Canonical spelling in an A1 expression.
            pub fn symbol(self) -> &'static str {
                match self { $(Self::$variant => $symbol,)+ }
            }
        }
    };
}

operators!(BinOp,
    3 => Add = "+", 4 => Sub = "-", 5 => Mul = "*", 6 => Div = "/", 7 => Pow = "^",
    8 => Concat = "&", 9 => Lt = "<", 10 => Le = "<=", 11 => Eq = "=", 12 => Ge = ">=",
    13 => Gt = ">", 14 => Ne = "<>", 15 => Intersect = " ", 16 => Union = ",", 17 => Range = ":",
);
operators!(UnOp, 18 => Plus = "+", 19 => Neg = "-", 20 => Percent = "%");

/// Extract the expression from an ODS formula with a conventional OpenFormula,
/// legacy Calc or unqualified marker. Preserve all text inside the expression.
/// Other namespace prefixes need document-level resolution and are left opaque.
pub fn ods_expression(raw: &str) -> Option<&str> {
    let source = raw.trim();
    let body = source.strip_prefix("of:=").or_else(|| source.strip_prefix("oooc:=")).or_else(|| source.strip_prefix('='))?.trim();
    (!body.is_empty()).then_some(body)
}

/// Extract local cell and rectangular references in an OpenFormula expression.
/// Accept a bare expression body, without the namespace marker. Quoted string
/// literals are skipped. The iterator stops with an error on an external,
/// unsupported or incomplete reference; callers must discard partial results.
pub fn ods_references(expression: &str) -> impl Iterator<Item = Result<RefKind, UnsupportedReference>> + '_ {
    let mut chars = expression.char_indices().peekable();
    let mut finished = false;
    std::iter::from_fn(move || {
        if finished {
            return None;
        }
        let mut quoted = false;
        while let Some((at, ch)) = chars.next() {
            match ch {
                '"' if quoted && chars.next_if(|(_, c)| *c == '"').is_some() => {}
                '"' => quoted = !quoted,
                '[' if !quoted => {
                    let end = chars.by_ref().find(|(_, c)| *c == ']').map(|(i, _)| i);
                    let item = end.and_then(|end| ods_area(&expression[at + 1..end]));
                    finished = item.is_none();
                    return Some(item.ok_or(UnsupportedReference));
                }
                ']' if !quoted => {
                    finished = true;
                    return Some(Err(UnsupportedReference));
                }
                _ => {}
            }
        }
        finished = true;
        quoted.then_some(Err(UnsupportedReference))
    })
}

/// The formula may contain references outside the supported local A1 subset.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct UnsupportedReference;

fn ods_area(text: &str) -> Option<RefKind> {
    fn cell(s: &str) -> Option<Anchor> {
        let address = s.strip_prefix('.')?;
        let pos = CellRef::parse(address)?;
        let col_abs = address.starts_with('$');
        let row_abs = address.strip_prefix('$').unwrap_or(address).contains('$');
        Some(Anchor { row: pos.row, col: pos.col, col_abs, row_abs })
    }
    match text.split_once(':') {
        None => Some(RefKind::Cell(cell(text)?)),
        Some((a, b)) => Some(RefKind::Range(cell(a)?, cell(b)?)),
    }
}
