//! Small, synthetic BIFF12 parts. All fixtures fit in a one-byte length.
use std::sync::Arc;

use nodalia_sheet::xlsb::{Error, Item, Limits, Reader};
use nodalia_sheet::{CellRef, Value, Visibility};

fn record(id: u16, bytes: &[u8]) -> Vec<u8> {
    assert!(bytes.len() < 128);
    let mut out = if id < 128 { vec![id as u8] } else { vec![(id as u8) | 128, (id >> 7) as u8] };
    out.push(bytes.len() as u8);
    out.extend_from_slice(bytes);
    out
}

fn text(word: &str) -> Vec<u8> {
    let mut out = (word.encode_utf16().count() as u32).to_le_bytes().to_vec();
    out.extend(word.encode_utf16().flat_map(u16::to_le_bytes));
    out
}

fn sheet(cells: Vec<u8>) -> Vec<u8> {
    [record(129, &[]), record(145, &[]), record(0, &[0; 17]), cells, record(146, &[]), record(130, &[])].concat()
}

fn cell(tag: u16, column: u32, data: &[u8]) -> Vec<u8> {
    let mut bytes = column.to_le_bytes().to_vec();
    bytes.extend([0; 4]);
    bytes.extend_from_slice(data);
    record(tag, &bytes)
}

#[test]
fn inline_reuse_charges_real_utf8_bytes_and_rolls_back_after_failure() -> Result<(), Error> {
    let word = text("🦀é");
    let pair = sheet([cell(6, 0, &word), cell(6, 1, &word)].concat());
    let mut reader = Reader::new(Limits { text: 12, cells: 2, ..Limits::default() });
    let mut values = Vec::new();
    let mut trailing = pair.clone();
    trailing.extend(record(0, &[]));
    assert!(reader.worksheet(&trailing, |_| {}).is_err());
    reader.worksheet(&pair, |item| {
        if let Item::Cell(_, Value::Text(value)) = item {
            values.push(value);
        }
    })?;
    assert_eq!(values.len(), 2);
    assert_eq!(&*values[0], "🦀é");
    assert!(Arc::ptr_eq(&values[0], &values[1]));
    assert!(reader.worksheet(&sheet(cell(4, 0, &[1])), |_| {}).is_err_and(|e| e.limit));
    let mut short = Reader::new(Limits { text: 11, ..Limits::default() });
    assert!(short.worksheet(&pair, |_| {}).is_err_and(|e| e.limit));
    Ok(())
}

#[test]
fn aliases_and_hidden_sheets_keep_their_metadata() -> Result<(), Error> {
    let mut entry = 1u32.to_le_bytes().to_vec();
    entry.extend(19u32.to_le_bytes());
    entry.extend(text("rId7"));
    entry.extend(text("Año"));
    let begin = [record(131, &[]), record(153, &[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]), record(143, &[])].concat();
    let end = [record(144, &[]), record(132, &[])].concat();
    let one = record(156, &entry);
    let mut reader = Reader::default();
    let book = reader.workbook(&[begin.clone(), one.clone(), end.clone()].concat())?;
    assert!(book.date_1904);
    assert_eq!(book.sheets.len(), 1);
    let info = &book.sheets[0];
    assert_eq!(info.name, "Año");
    assert_eq!(info.rel.as_deref(), Some("rId7"));
    assert_eq!(info.visibility, Visibility::Hidden);
    assert!(reader.workbook(&[begin, one.repeat(2), end].concat()).is_err());
    Ok(())
}

#[test]
fn table_is_atomic_and_shared_cells_do_not_duplicate_text() -> Result<(), Error> {
    let mut item = vec![0];
    item.extend(text("abc"));
    let table = [record(159, &[2, 0, 0, 0, 1, 0, 0, 0]), record(19, &item), record(160, &[])].concat();
    let mut reader = Reader::new(Limits { text: 3, ..Limits::default() });
    assert!(reader.shared_strings(&table[..table.len() - 1]).is_err());
    reader.shared_strings(&table)?;
    assert!(reader.shared_strings(&[0x9f, 1, 0]).is_err());
    let mut saved = Vec::new();
    reader.worksheet(&sheet([cell(7, 0, &[0; 4]), cell(7, 2, &[0; 4])].concat()), |item| saved.push(item))?;
    assert_eq!(saved, [Item::Cell(CellRef::new(0, 0), Value::text("abc")), Item::Cell(CellRef::new(0, 2), Value::text("abc"))]);
    Ok(())
}

#[test]
fn extension_records_use_the_same_budget_and_preserve_framing() -> Result<(), Error> {
    let future = record(35, &[0; 4]);
    let alternate = record(37, &[1, 0, 0, 0, 0, 0]);
    let nested = [future.clone(), alternate, record(130, &[]), record(38, &[]), record(36, &[])].concat();
    let doc = sheet(nested);
    let mut reader = Reader::new(Limits { records: 10, ..Limits::default() });
    reader.worksheet(&doc, |_| {})?;
    assert!(reader.skipped_extensions());
    let mut fewer = Reader::new(Limits { records: 9, ..Limits::default() });
    assert!(fewer.worksheet(&doc, |_| {}).is_err_and(|e| e.limit));
    for n in [64, 65] {
        let data = sheet([future.repeat(n), record(36, &[]).repeat(n)].concat());
        assert_eq!(Reader::default().worksheet(&data, |_| {}).is_ok(), n == 64);
    }
    Ok(())
}

#[test]
fn errors_identify_the_record_and_skipped_phonetics_are_checked() {
    let mut reader = Reader::default();
    let bad = sheet(cell(4, 0, &[7]));
    assert!(reader.worksheet(&bad, |_| {}).is_err_and(|e| e.offset == 25 && !e.limit));
    let mut phonetic = vec![2];
    phonetic.extend(text("abc"));
    phonetic.extend([1, 0, 0, 0, 0, 0xd8, 0, 0, 0, 0]);
    assert!(reader.worksheet(&sheet(cell(62, 0, &phonetic)), |_| {}).is_err());
    let good = sheet(cell(6, 0, &text("✓")));
    for end in 0..good.len() {
        assert!(reader.worksheet(&good[..end], |_| {}).is_err());
    }
    assert!(reader.worksheet(&good, |_| {}).is_ok());
}
