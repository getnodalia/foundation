//! Streaming, data-only BIFF12 reader for XLSB parts. The caller opens the
//! container and resolves its relationships. A reader belongs to one workbook.
mod wire;

use std::fmt;
use std::sync::Arc;

use wire::{Fields, Part};

use crate::{CellRef, MAX_COLS, MAX_ROWS, Range, Value, Visibility, biff8};

/// A malformed record or a resource limit, located within the uncompressed part.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Error {
    /// Byte offset of the record, or the end of the part for missing records.
    pub offset: usize,
    /// True for a resource limit.
    pub limit: bool,
    /// Description without any text from the file.
    pub reason: &'static str,
}

impl fmt::Display for Error {
    fn fmt(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(out, "{} at byte {}", self.reason, self.offset)
    }
}

impl std::error::Error for Error {}

/// Limits applied before retaining data. Repeated inline text is charged on every use.
#[derive(Clone, Copy, Debug)]
pub struct Limits {
    /// Physical records per part, including skipped extensions.
    pub records: usize,
    /// Sheet entries per workbook.
    pub sheets: usize,
    /// Entries in the shared string table.
    pub strings: usize,
    /// Total UTF-8 bytes in the string table and inline cell text.
    pub text: usize,
    /// Nonempty cells across all worksheets.
    pub cells: usize,
    /// Valid merged ranges per worksheet.
    pub merges: usize,
}

impl Default for Limits {
    fn default() -> Self {
        Self { records: 5_000_000, sheets: 1024, strings: 1_000_000, text: 64 * 1024 * 1024, cells: 1_000_000, merges: 100_000 }
    }
}

/// Workbook metadata in file order.
#[derive(Debug, Default)]
pub struct Book {
    /// Whether day zero is 1904-01-01.
    pub date_1904: bool,
    /// Entries in the worksheet directory.
    pub sheets: Vec<SheetInfo>,
}

/// Description of a workbook entry before resolving its relationship.
#[derive(Debug)]
pub struct SheetInfo {
    /// Display name.
    pub name: String,
    /// Package relationship ID, absent for some module sheets.
    pub rel: Option<String>,
    /// Visibility recorded in the directory.
    pub visibility: Visibility,
}

/// A worksheet event. Formula values are saved scalars and never executed.
#[derive(Debug, PartialEq)]
pub enum Item {
    /// An occupied cell, with its zero-based position.
    Cell(CellRef, Value),
    /// A valid merged range.
    Merge(Range),
    /// A malformed merged range that the caller may skip with a warning.
    InvalidMerge,
}

/// Per-workbook string table and remaining cell and text allowances.
#[derive(Default)]
pub struct Reader {
    limits: Limits,
    strings: Vec<Arc<str>>,
    skipped: bool,
}

#[derive(Default)]
struct TextCache<'a>(Option<(&'a [u8], Arc<str>)>);

impl<'a> TextCache<'a> {
    fn read(&mut self, body: &mut Fields<'a>, rich: bool, remaining: &mut usize) -> Result<Arc<str>, Error> {
        let bytes = if rich { body.rich()? } else { body.wide(32767)? };
        let text = match &self.0 {
            Some((prior, decoded)) if *prior == bytes => Arc::clone(decoded),
            _ => {
                let decoded: Arc<str> = body.decode(bytes, *remaining)?.into();
                self.0 = Some((bytes, Arc::clone(&decoded)));
                decoded
            }
        };
        *remaining = remaining.checked_sub(text.len()).ok_or_else(|| body.limit("decoded text exceeds its limit"))?;
        Ok(text)
    }
}

#[derive(Default, Eq, PartialEq)]
enum Section {
    #[default]
    Before,
    Inside,
    After,
}

impl Reader {
    /// Start a fresh import. Use a separate reader for each file.
    pub fn new(limits: Limits) -> Self {
        Self { limits, ..Self::default() }
    }

    /// Whether any part contained alternate content or future records.
    pub fn skipped_extensions(&self) -> bool {
        self.skipped
    }

    /// Parse the workbook directory without opening any referenced parts.
    pub fn workbook(&mut self, data: &[u8]) -> Result<Book, Error> {
        let mut part = Part::new(data, self.limits.records);
        part.start(131)?;
        let mut book = Book::default();
        let mut section = Section::Before;
        let mut ids = std::collections::BTreeSet::new();
        while let Some((id, mut body)) = part.read()? {
            match id {
                132 if section == Section::After => {
                    part.end(body)?;
                    self.skipped |= part.skipped;
                    return Ok(book);
                }
                143 if section == Section::Before => section = Section::Inside,
                144 if section == Section::Inside => section = Section::After,
                132 | 143 | 144 => return Err(body.invalid("invalid worksheet directory boundaries")),
                153 => {
                    book.date_1904 = body.word()? & 1 != 0;
                    body.word()?;
                    let name = body.wide(31)?;
                    body.decode(name, usize::MAX)?;
                }
                156 => {
                    if section != Section::Inside {
                        return Err(body.invalid("worksheet outside the worksheet list"));
                    }
                    if book.sheets.len() >= self.limits.sheets {
                        return Err(body.limit("too many worksheet entries"));
                    }
                    let visibility = match body.word()? {
                        0 => Visibility::Visible,
                        1 => Visibility::Hidden,
                        2 => Visibility::VeryHidden,
                        _ => return Err(body.invalid("invalid sheet visibility")),
                    };
                    let key = body.word()?;
                    if !(1..=65535).contains(&key) || !ids.insert(key) {
                        return Err(body.invalid("invalid or duplicate worksheet ID"));
                    }
                    let rel = body.relation()?;
                    let wide = body.wide(31)?;
                    let name = body.decode(wide, usize::MAX)?;
                    book.sheets.push(SheetInfo { name, rel, visibility });
                }
                _ => continue,
            }
            body.finish()?;
        }
        Err(part.eof("missing workbook end record"))
    }

    /// Install the shared string table only after its declared count, payloads
    /// and end marker agree. A failed parse leaves the previous table intact.
    pub fn shared_strings(&mut self, data: &[u8]) -> Result<(), Error> {
        let mut part = Part::new(data, self.limits.records);
        let (tag, mut header) = part.read()?.ok_or_else(|| part.eof("missing shared-string begin record"))?;
        if tag != 159 {
            return Err(header.invalid("missing shared-string begin record"));
        }
        let total = header.word()?;
        let unique = header.word()?;
        if unique > total || unique as usize > self.limits.strings {
            return Err(header.limit("invalid or oversized shared-string count"));
        }
        header.finish()?;
        let mut values = Vec::new();
        let mut cache = TextCache::default();
        let mut remaining = self.limits.text;
        while let Some((id, mut body)) = part.read()? {
            match id {
                19 if values.len() < unique as usize => {
                    values.push(cache.read(&mut body, true, &mut remaining)?);
                    body.finish()?;
                }
                160 if values.len() == unique as usize => {
                    part.end(body)?;
                    self.skipped |= part.skipped;
                    self.limits.text = remaining;
                    self.strings = values;
                    return Ok(());
                }
                19 | 160 => return Err(body.invalid("shared-string count does not match records")),
                _ => return Err(body.invalid("unexpected shared-string record")),
            }
        }
        Err(part.eof("missing shared-string end record"))
    }

    /// Visit one worksheet in file order without buffering its rows. Stage
    /// emitted items until this returns success. Discard the sheet on error.
    pub fn worksheet(&mut self, data: &[u8], mut emit: impl FnMut(Item)) -> Result<(), Error> {
        let mut part = Part::new(data, self.limits.records);
        part.start(129)?;
        let mut sheet = Sheet::default();
        let mut limits = self.limits;
        let mut section = Section::Before;
        while let Some((id, mut body)) = part.read()? {
            match id {
                130 if section == Section::After => {
                    part.end(body)?;
                    self.skipped |= part.skipped;
                    self.limits.text = limits.text;
                    self.limits.cells = limits.cells;
                    return Ok(());
                }
                145 if section == Section::Before => section = Section::Inside,
                146 if section == Section::Inside => section = Section::After,
                130 | 145 | 146 => return Err(body.invalid("invalid worksheet boundaries")),
                0..=11 | 62 if section != Section::Inside => return Err(body.invalid("row or cell outside worksheet data")),
                0 => sheet.row(&mut body)?,
                1..=11 | 62 => {
                    let pos = sheet.position(&mut body)?;
                    let value = sheet.value(id, &mut body, &self.strings, &mut limits.text)?;
                    body.finish()?;
                    if !value.is_empty() {
                        limits.cells = limits.cells.checked_sub(1).ok_or_else(|| body.limit("too many cells"))?;
                        emit(Item::Cell(pos, value));
                    }
                    continue;
                }
                176 if section == Section::Inside => return Err(body.invalid("merge inside worksheet data")),
                176 => {
                    let item = merged(&mut body, &mut limits.merges)?;
                    body.finish()?;
                    emit(item);
                    continue;
                }
                _ => continue,
            }
            body.finish()?;
        }
        Err(part.eof("missing worksheet end record"))
    }
}

fn merged(body: &mut Fields<'_>, remaining: &mut usize) -> Result<Item, Error> {
    let (top, bottom) = (body.word()?, body.word()?);
    let (left, right) = (body.word()?, body.word()?);
    if top > bottom || left > right || bottom >= MAX_ROWS || right >= MAX_COLS {
        return Ok(Item::InvalidMerge);
    }
    *remaining = remaining.checked_sub(1).ok_or_else(|| body.limit("too many merges"))?;
    Ok(Item::Merge(Range::new(CellRef::new(top, left), CellRef::new(bottom, right))))
}

#[derive(Default)]
struct Sheet<'a> {
    row: Option<u32>,
    column: Option<u32>,
    text: TextCache<'a>,
}

impl<'a> Sheet<'a> {
    fn row(&mut self, body: &mut Fields<'_>) -> Result<(), Error> {
        let row = body.word()?;
        if row >= MAX_ROWS || self.row.is_some_and(|last| row <= last) {
            return Err(body.invalid("row is out of bounds or unordered"));
        }
        body.skip(1, 9)?;
        let spans = body.word()?;
        if spans > 16 {
            return Err(body.invalid("too many row spans"));
        }
        body.skip(spans, 8)?;
        self.row = Some(row);
        self.column = None;
        Ok(())
    }

    fn position(&mut self, body: &mut Fields<'_>) -> Result<CellRef, Error> {
        let row = self.row.ok_or_else(|| body.invalid("cell before row header"))?;
        let column = body.word()?;
        if column >= MAX_COLS || self.column.is_some_and(|last| column <= last) {
            return Err(body.invalid("column is out of bounds or unordered"));
        }
        body.word()?;
        self.column = Some(column);
        Ok(CellRef::new(row, column))
    }

    fn value(&mut self, id: u16, body: &mut Fields<'a>, strings: &[Arc<str>], text: &mut usize) -> Result<Value, Error> {
        let scalar = match id {
            1 => Value::Empty,
            2 => match biff8::rk(body.word()?) {
                Value::Number(n) => Value::Number(n),
                _ => return Err(body.invalid("nonfinite RK number")),
            },
            3 | 11 => Value::Error(biff8::error_code(body.byte()?).ok_or_else(|| body.invalid("unknown cell error code"))?),
            4 | 10 => match body.byte()? {
                0 => Value::Bool(false),
                1 => Value::Bool(true),
                _ => return Err(body.invalid("invalid boolean value")),
            },
            5 | 9 => Value::Number(body.number()?),
            6 | 8 | 62 => Value::Text(self.text.read(body, id == 62, text)?),
            7 => {
                let index = body.word()? as usize;
                Value::Text(strings.get(index).cloned().ok_or_else(|| body.invalid("shared-string index is out of bounds"))?)
            }
            _ => return Err(body.invalid("unsupported cell record")),
        };
        if (8..=11).contains(&id) {
            body.formula_tail()?;
        }
        Ok(scalar)
    }
}
