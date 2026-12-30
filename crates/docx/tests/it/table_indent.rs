//! `w:tblInd` widths that aren't lengths (ECMA-376 Part 1 §17.4.50, §17.18.90).

use std::io::Write;

fn indent(tbl_ind: &str) -> Option<f32> {
    let root = r#"<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>"#;
    let doc = format!(
        r#"<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:tbl><w:tblPr>{tbl_ind}</w:tblPr><w:tblGrid><w:gridCol w:w="2000"/></w:tblGrid><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl><w:p/></w:body></w:document>"#
    );
    let mut zw = zip::ZipWriter::new(std::io::Cursor::new(Vec::new()));
    for (name, bytes) in [("_rels/.rels", root), ("word/document.xml", doc.as_str())] {
        zw.start_file(name, zip::write::SimpleFileOptions::default()).unwrap();
        zw.write_all(bytes.as_bytes()).unwrap();
    }
    let d = nodalia_docx::read(&zw.finish().unwrap().into_inner()).unwrap();
    d.body[0].as_table().unwrap().props.indent
}

#[test]
fn only_a_length_indents_a_table() {
    assert_eq!(indent(r#"<w:tblInd w:w="720" w:type="dxa"/>"#), Some(36.0));
    assert_eq!(indent(r#"<w:tblInd w:w="720"/>"#), Some(36.0));
    assert_eq!(indent(r#"<w:tblInd w:w="1234" w:type="nil"/>"#), Some(0.0));
    assert_eq!(indent(r#"<w:tblInd w:w="5678" w:type="pct"/>"#), None);
    assert_eq!(indent(r#"<w:tblInd w:w="9012" w:type="auto"/>"#), None);
}
