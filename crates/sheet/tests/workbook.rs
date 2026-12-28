//! Workbook discovery, style interchange and formula decoding contracts.
use nodalia_sheet::{BorderStyle, CellRef, HAlign, Pattern, Script, Underline, VAlign, container::*, formula::*, styles::*};

#[test]
fn workbook_discovery_is_bounded_and_internal() {
    use WorkbookPart::*;
    assert_eq!(office_document(std::iter::empty()), Ok(Xml("xl/workbook.xml")));
    assert_eq!(office_document([("https://example.invalid/a.bin", true)].into_iter()), Ok(Xml("xl/workbook.xml")));
    assert_eq!(office_document([("xl/本.xml", false)].into_iter()), Ok(Xml("xl/本.xml")));
    assert_eq!(office_document([("xl/本.BiN", false)].into_iter()), Ok(Binary("xl/本.BiN")));
    let mut links = [("a.bin", false), ("b.bin", false), ("c.bin", false)].into_iter();
    assert!(office_document(&mut links).is_err());
    assert_eq!(links.len(), 1);
    assert_eq!(binary_strings(std::iter::empty()), Ok(None));
    assert!(binary_strings([("a", true)].into_iter()).is_err());
    assert!(binary_strings([("a", false), ("a", false)].into_iter()).is_err());
    assert_eq!(binary_strings([("strings.bin", false)].into_iter()), Ok(Some("strings.bin")));
}

#[test]
fn root_stream_priority_and_ods_types() {
    assert_eq!(excel_stream(|_| None::<usize>), None);
    assert_eq!(excel_stream(|name| (name == "Book").then_some(3)), Some(ExcelStream::Legacy));
    let mut reads = 0;
    assert_eq!(
        excel_stream(|_| {
            reads += 1;
            Some(4)
        }),
        Some(ExcelStream::Workbook(4))
    );
    assert_eq!(reads, 1);
    for suffix in ["spreadsheet", "spreadsheet-template"] {
        assert_eq!(ods_content(Some(&format!("application/vnd.oasis.opendocument.{suffix}"))), Some("content.xml"));
    }
    assert_eq!(ods_content(None), None);
    assert_eq!(ods_content(Some("application/vnd.oasis.opendocument.text")), None);
}

#[test]
fn all_style_codes_round_trip_through_xml() {
    macro_rules! check {
        ($ty:ident, $ids:expr) => {
            for id in $ids {
                let v = $ty::from_biff(id);
                assert_eq!($ty::from_xml(v.xml_name()), Some(v));
            }
            assert_eq!($ty::from_biff(u32::MAX), $ty::default());
            assert_eq!($ty::from_xml("unknown"), None);
        };
    }
    check!(Underline, [0, 1, 2, 33, 34]);
    check!(Script, 0..=2);
    check!(BorderStyle, 0..=13);
    check!(HAlign, 0..=7);
    check!(VAlign, 0..=4);
    check!(Pattern, 0..=18);
    assert_eq!(HAlign::from_biff(6).xml_name(), "centerContinuous");
    assert_eq!(Pattern::from_biff(18), Pattern::Gray0625);
    assert_eq!(BorderStyle::from_biff(13), BorderStyle::SlantDashDot);
    assert_eq!(Underline::from_biff(33), Underline::SingleAccounting);
    assert_eq!(VAlign::from_biff(7), VAlign::Bottom);
}

#[test]
fn alpha_and_orientation() {
    assert_eq!(argb(" #af0010 "), Some(0xffaf0010));
    assert_eq!(argb("00010203"), Some(0x00010203));
    for v in ["+00000", "00XXXX", "fffffffff", "ffffff0", ""] {
        assert_eq!(argb(v), None);
    }
    assert_eq!([0, 90, 91, 180, 181, 255].map(rotation), [0, 90, -1, -90, 0, 255]);
}

#[test]
fn offsets_wrap_on_each_axis_independently() {
    let base = CellRef::new(65535, 255);
    let absolute = Anchor { row: 1, col: 1, row_abs: true, col_abs: true };
    assert_eq!(anchor(1, 1, base, true), absolute);
    assert_eq!(anchor(1, 0x4001, base, true), Anchor { col: 0, col_abs: false, ..absolute });
    assert_eq!(anchor(1, 0x8001, base, true), Anchor { row: 0, row_abs: false, ..absolute });
    assert_eq!(anchor(1, 0xc001, base, false), Anchor { row_abs: false, col_abs: false, ..absolute });
    assert_eq!(anchor(65535, 0xffff, CellRef::new(0, 0), true), Anchor { row: 65535, col: 255, row_abs: false, col_abs: false });
    assert_eq!(area(0, 65535, 2, 0x4003, base, false), RefKind::Cols(2, true, 3, false));
    assert_eq!(area(0, 1, 0, 0x80ff, base, false), RefKind::Rows(0, true, 1, false));
    assert_eq!(area(1, 1, 1, 1, base, true), RefKind::Range(absolute, absolute));
}

#[test]
fn operators_keep_arity_and_spelling() {
    for token in 0..=255 {
        assert_eq!(BinOp::from_token(token).is_some(), (3..=17).contains(&token));
        assert_eq!(UnOp::from_token(token).is_some(), (18..=20).contains(&token));
    }
    assert_eq!(
        (3..=17).filter_map(BinOp::from_token).map(BinOp::symbol).collect::<Vec<_>>(),
        ["+", "-", "*", "/", "^", "&", "<", "<=", "=", ">=", ">", "<>", " ", ",", ":"]
    );
    assert_eq!((18..=20).filter_map(UnOp::from_token).map(UnOp::symbol).collect::<Vec<_>>(), ["+", "-", "%"]);
}

#[test]
fn formula_storage_is_distinct_from_its_value() {
    for kind in [FormulaKind::Array, FormulaKind::Normal, FormulaKind::Shared, FormulaKind::DataTable] {
        assert_eq!(FormulaKind::from_xml(kind.xml_name()), kind);
    }
    assert_eq!(FormulaKind::from_xml(Some("future")), FormulaKind::Normal);
    assert_eq!(ods_expression(" of:=SUM([.A1:.B2]) "), Some("SUM([.A1:.B2])"));
    assert_eq!(ods_expression("oooc:=1+1"), Some("1+1"));
    assert_eq!(ods_expression("=\"a:=b\""), Some("\"a:=b\""));
    for s in ["of:=  ", "other:=42", "42"] {
        assert_eq!(ods_expression(s), None);
    }
}

#[test]
fn odf_references_preserve_anchors_and_ignore_quoted_lookalikes() {
    let refs = ods_references(r#"IF([.$A1]="a""[.Z9]";SUM([.B$2:.$C$3]);0)"#).collect::<Vec<_>>();
    let a = Anchor { row: 0, col: 0, col_abs: true, row_abs: false };
    let b = Anchor { row: 1, col: 1, col_abs: false, row_abs: true };
    let c = Anchor { row: 2, col: 2, col_abs: true, row_abs: true };
    assert_eq!(refs, [Ok(RefKind::Cell(a)), Ok(RefKind::Range(b, c))]);
    for value in ["[.XFE1]", "[.A0]", "[.A1:Book.A2]", "[.A1", "[Other.A1]", "[.A1:.B2:.C3]", "[.A1] + \"", "[.A1] ]"] {
        assert!(ods_references(value).any(|item| item.is_err()));
    }
    assert_eq!(ods_references("[Other.A1]+[.A2]").count(), 1);
}
