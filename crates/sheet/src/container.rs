//! Workbook discovery after the archive layer has resolved names and enforced its limits.
//! OPC iterators supply (target, external) pairs. No external target is dereferenced.

/// Spreadsheet part selected from the package root.
#[derive(Debug, PartialEq, Eq)]
pub enum WorkbookPart<'a> {
    /// SpreadsheetML, possibly using the conventional missing-relationship fallback.
    Xml(&'a str),
    /// Binary workbook. The caller must still check its declared content type.
    Binary(&'a str),
}

/// Resolve the main part without collecting the entire list of relationships.
/// XML producers sometimes omit the root relationship. A binary workbook requires a unique one.
pub fn office_document<'a>(mut links: impl Iterator<Item = (&'a str, bool)>) -> Result<WorkbookPart<'a>, &'static str> {
    let Some((path, false)) = links.next() else {
        return Ok(WorkbookPart::Xml("xl/workbook.xml"));
    };
    if !path.as_bytes().last_chunk::<4>().is_some_and(|s| s.eq_ignore_ascii_case(b".bin")) {
        return Ok(WorkbookPart::Xml(path));
    }
    if links.next().is_some() {
        return Err("expected one workbook relationship");
    }
    Ok(WorkbookPart::Binary(path))
}

/// Binary shared strings are optional, but duplicates and external targets are invalid.
pub fn binary_strings<'a>(mut links: impl Iterator<Item = (&'a str, bool)>) -> Result<Option<&'a str>, &'static str> {
    let Some((path, external)) = links.next() else { return Ok(None) };
    if links.next().is_some() {
        Err("multiple shared-string relationships")
    } else if external {
        Err("external shared-string relationship")
    } else {
        Ok(Some(path))
    }
}

/// Excel stream found directly under the compound file root.
#[derive(Debug, PartialEq, Eq)]
pub enum ExcelStream<T> {
    /// Workbook stream supported by the BIFF8 reader.
    Workbook(T),
    /// Older file detected by its Book stream.
    Legacy,
}

/// Select a workbook using the compound file's own name comparison.
/// The lookup must return stream entries only, never storages.
pub fn excel_stream<T>(mut lookup: impl FnMut(&str) -> Option<T>) -> Option<ExcelStream<T>> {
    match lookup("Workbook") {
        Some(id) => Some(ExcelStream::Workbook(id)),
        None => lookup("Book").map(|_| ExcelStream::Legacy),
    }
}

/// Identify the content part of a spreadsheet document or template.
pub fn ods_content(mime: Option<&str>) -> Option<&'static str> {
    match mime? {
        "application/vnd.oasis.opendocument.spreadsheet" | "application/vnd.oasis.opendocument.spreadsheet-template" => Some("content.xml"),
        _ => None,
    }
}
