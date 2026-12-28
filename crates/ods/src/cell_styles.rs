//! Stream table-cell style definitions without retaining the XML tree.

use crate::Error;
use nodalia_sheet::ods_style::{Catalog, Definition};
use nodalia_xml::{Canonical, Doctype, Event, Options as XmlOptions};

#[derive(Default)]
pub(crate) struct Styles {
    active: bool,
    pending: Option<(Option<String>, Definition)>,
}

impl Styles {
    pub(crate) fn start(&mut self, depth: usize, name: &str, attrs: &[(String, String)], automatic: bool) -> Result<(), Error> {
        if depth == 1 {
            self.active = name == if automatic { "office:automatic-styles" } else { "office:styles" };
        }
        if !self.active {
            return Ok(());
        }
        if depth == 2 {
            let attr = |key: &str| attrs.iter().find(|(k, _)| k == key).map(|(_, v)| v.as_str());
            if attr("style:family") != Some("table-cell") {
                return Ok(());
            }
            let bounded =
                |text: &str| if text.len() <= 512 { Ok(text.to_owned()) } else { Err(Error::TooLarge("ODS style name exceeds 512 bytes".into())) };
            let key = match name {
                "style:style" => Some(bounded(attr("style:name").unwrap_or_default())?),
                "style:default-style" if !automatic => None,
                _ => return Ok(()),
            };
            let parent = attr("style:parent-style-name").map(bounded).transpose()?;
            self.pending = Some((key, Definition { parent, ..Definition::default() }));
        } else if depth == 3
            && let Some((_, definition)) = &mut self.pending
        {
            for (key, value) in attrs {
                definition.properties.apply(name, key, value);
            }
        }
        Ok(())
    }

    pub(crate) fn end(&mut self, depth: usize, automatic: bool, book: &mut Catalog) -> Result<(), Error> {
        if depth == 1 {
            self.active = false;
        }
        if depth == 2
            && let Some((name, definition)) = self.pending.take()
        {
            if let Some(key) = name {
                book.insert(key, automatic, definition).map_err(|_| Error::TooLarge("ODS cell style limit exceeded".into()))?;
            } else {
                book.defaults = definition.properties;
            }
        }
        Ok(())
    }
}

pub(crate) fn named(bytes: &[u8], catalog: &mut Catalog) -> Result<(), Error> {
    let ns = Canonical::new(crate::content::NAMESPACES);
    let xml = XmlOptions { doctype: Doctype::Reject, ..XmlOptions::canonical(&ns).strict() };
    let text = nodalia_xml::to_utf8(bytes);
    let mut events = xml.events(&text);
    let mut styles = Styles::default();
    let mut depth = 0usize;
    let mut root = false;
    let invalid = || Error::Xml("invalid ODS styles document".into());
    while let Some(event) = events.next().map_err(|e| Error::Xml(e.to_string()))? {
        match event {
            Event::Start { name, attrs } => {
                if depth == 0 {
                    if root || name != "office:document-styles" {
                        return Err(invalid());
                    }
                    root = true;
                }
                styles.start(depth, &name, &attrs, false)?;
                depth += 1;
            }
            Event::End { .. } => {
                depth = depth.checked_sub(1).ok_or_else(invalid)?;
                styles.end(depth, false, catalog)?;
            }
            _ => {}
        }
    }
    if !root || depth != 0 {
        return Err(invalid());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use nodalia_sheet::ods_style::{Align, Background};
    const NS: &str = r#"xmlns:o="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:t="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:s="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:f="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0""#;

    #[test]
    fn read_cell_and_inherit_common_style() -> Result<(), Error> {
        let xml = format!(
            r#"<o:document-content {NS}>
        <o:automatic-styles>
          <s:style s:name="ce1" s:family="table-cell" s:parent-style-name="Base">
            <s:text-properties f:font-weight="normal"/>
            <s:table-cell-properties f:background-color="transparent"/>
          </s:style>
        </o:automatic-styles>
        <o:body><o:spreadsheet><t:table><t:table-row>
        <t:table-cell t:style-name="ce1" t:formula="of:=SUM([.A2:.A4])" o:value-type="float" o:value="24"/>
        </t:table-row></t:table></o:spreadsheet></o:body></o:document-content>"#
        );
        let mut book = crate::content::read_content(xml.as_bytes(), &crate::Options::default())?;
        let styles = format!(
            r##"<o:document-styles {NS}><o:styles>
        <s:default-style s:family="table-cell"><s:text-properties f:color="#FFA001"/></s:default-style>
        <s:style s:name="Base" s:family="paragraph"><s:paragraph-properties f:text-align="start"/></s:style>
        <s:style s:name="Base" s:family="table-cell">
        <s:paragraph-properties f:text-align="center"/>
        <s:text-properties f:font-weight="bold"/>
        <s:table-cell-properties f:background-color="#FFFFFF"/>
        </s:style></o:styles></o:document-styles>"##
        );
        named(styles.as_bytes(), &mut book.styles)?;
        let cell = book.sheets.first().and_then(|s| s.cells.values().next()).ok_or_else(|| Error::Invalid("missing test cell".into()))?;
        let style = book.styles.resolve(cell.style.as_deref());
        assert_eq!(style.color, Some(0xffa001));
        assert_eq!(style.bold, Some(false));
        assert_eq!(style.horizontal, Some(Align::Center));
        assert_eq!(style.background, Some(Background::Transparent));
        assert_eq!(cell.value(), Some(nodalia_sheet::Value::Number(24.0)));
        assert!(matches!(cell.formula_references().and_then(|mut r| r.next()), Some(Ok(nodalia_sheet::formula::RefKind::Range(..)))));
        Ok(())
    }

    #[test]
    fn reject_invalid_style_document() {
        for value in ["<x/>", "<!DOCTYPE x><x/>", "<office:document-styles>"] {
            assert!(named(value.as_bytes(), &mut Catalog::default()).is_err());
        }
    }
}
