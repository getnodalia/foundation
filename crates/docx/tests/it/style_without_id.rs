//! Styles that have a name and no `w:styleId`, as SQL Server Reporting Services writes them.

use std::io::Write;

#[test]
fn a_style_without_an_id_is_found_by_its_name() {
    let rels = r#"<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>"#;
    let doc_rels = r#"<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>"#;
    let ns = r#"xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main""#;
    let doc = format!(r#"<?xml version="1.0"?><w:document {ns}><w:body><w:p><w:pPr><w:pStyle w:val="Spacer"/></w:pPr></w:p></w:body></w:document>"#);
    let styles = format!(r#"<?xml version="1.0"?><w:styles {ns}><w:style><w:name w:val="Spacer"/><w:rPr><w:sz w:val="2"/></w:rPr></w:style></w:styles>"#);
    let mut zw = zip::ZipWriter::new(std::io::Cursor::new(Vec::new()));
    for (name, text) in [("_rels/.rels", rels), ("word/_rels/document.xml.rels", doc_rels), ("word/document.xml", &doc), ("word/styles.xml", &styles)] {
        zw.start_file(name, zip::write::SimpleFileOptions::default()).unwrap();
        zw.write_all(text.as_bytes()).unwrap();
    }
    let d = nodalia_docx::read(&zw.finish().unwrap().into_inner()).unwrap();
    let style = d.styles.styles.iter().find(|s| s.id == "Spacer").expect("the style is kept");
    assert_eq!(style.chr.size, Some(1.0));
}
