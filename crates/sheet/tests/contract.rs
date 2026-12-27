//! Interchange checks shared by the workbook adapters.
use nodalia_sheet::*;
use std::sync::Arc;

#[test]
fn every_column_round_trips_at_both_row_limits() {
    for col in 0..MAX_COLS {
        let letters = col_letters(col);
        assert_eq!(col_from_letters(&letters.to_ascii_lowercase()), Some(col));
        for row in [0, MAX_ROWS - 1] {
            let at = CellRef::new(row, col);
            let mut formula = String::from("=");
            at.push_a1(&mut formula);
            assert_eq!(formula, format!("={letters}{}", row + 1));
            assert_eq!(CellRef::parse(&at.a1()), Some(at));
        }
    }
}

#[test]
fn prefix_is_bounded_and_keeps_utf8_suffix() {
    assert_eq!(
        CellRef::parse_prefix("$xfD$1048576→A1"),
        Some((CellRef::new(MAX_ROWS - 1, MAX_COLS - 1), "→A1"))
    );
    assert_eq!(CellRef::parse("a0000001"), Some(CellRef::default()));
    for token in [
        "A00000001",
        "A0",
        "XFE1",
        "A1048577",
        "A١",
        "Σ3",
        "AA$$2",
        "AA-1",
        "A+$1",
        "ABCD2",
        "$$C3",
        "B$",
    ] {
        assert_eq!(CellRef::parse_prefix(token), None, "{token}");
    }
    assert_eq!(CellRef::parse("A1:B2"), None);
    assert_eq!(CellRef::parse_prefix(&"A".repeat(1_000_000)), None);
    assert_eq!(
        CellRef::parse_prefix(&format!("A{}", "0".repeat(1_000_000))),
        None
    );
}

#[test]
fn selections_normalize_independent_axes() {
    let area = Range::new(CellRef::new(1, 3), CellRef::new(4, 0));
    assert_eq!(Range::parse(" $D2:A$5 "), Some(area));
    assert_eq!(area.a1(), "A2:D5");
    assert_eq!(area.count(), 16);
    assert!(area.contains(CellRef::new(4, 3)));
    assert!(!area.contains(CellRef::new(5, 3)));
    assert_eq!(
        Range::parse("a1:A1").map(|r| r.to_string()),
        Some("A1".into())
    );
    assert_eq!(Range::parse("$XFD:A").map(|r| r.count()), Some(1u64 << 34));
    assert_eq!(Range::parse("3:$2").map(|r| r.a1()), Some("A2:XFD3".into()));
    for bad in [
        "A1:2",
        "A1:C",
        "A1:A1:B2",
        "A:",
        "0:1",
        "1:1048577",
        "XFE:A",
        " A : B ",
        "A1 :B2",
        ":B2",
        "$1",
    ] {
        assert_eq!(Range::parse(bad), None, "{bad}");
    }
}

#[test]
fn public_fields_cannot_make_area_arithmetic_wrap() {
    let end = CellRef::new(u32::MAX, u32::MAX);
    assert_eq!(end.a1(), "MWLQKWV4294967296");
    let empty = Range {
        first: end,
        last: CellRef::default(),
    };
    assert_eq!(empty.count(), 0);
    assert!(!empty.contains(end));
    assert_eq!(Range::new(empty.last, end).count(), u64::MAX);
}

#[test]
fn names_in_formula_context() {
    for literal in [
        "XFE1", "A1048577", "_x", "α.β", "東京", "Sheet1", "RC1x", "Data_2",
    ] {
        assert_eq!(quote_sheet(literal), literal);
    }
    for ambiguous in [
        "",
        "1st",
        "RC",
        "c",
        "R0C0",
        "r12c",
        "R",
        "RC2",
        "C1048577",
        "True",
        "FALSE",
        "A1",
        "XFD1048576",
        "1.2",
        "a-b",
        "a b",
        "a!b",
        ".x",
    ] {
        assert!(sheet_needs_quotes(ambiguous), "{ambiguous}");
    }
    assert_eq!(quote_sheet("L'été d'Ana"), "'L''été d''Ana'");
}

#[test]
fn values_preserve_text_and_normalize_numbers() {
    let s: Arc<str> = Arc::from("");
    assert!(matches!(Value::text(s.clone()), Value::Text(ref t) if Arc::ptr_eq(t,&s)));
    assert!(Value::default().is_empty());
    assert!(!Value::text("").is_empty());
    assert!(!Value::Bool(false).is_empty());
    assert!(matches!(Value::number(-0.0),Value::Number(n) if n.to_bits()==0));
    assert_eq!(Value::number(f64::MIN), Value::Number(f64::MIN));
    for n in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        assert_eq!(Value::number(n), Value::Error(CellError::Num));
    }
}

#[test]
fn formula_errors_round_trip_without_whitespace_folding() {
    for kind in CellError::ALL {
        let label = kind.to_string();
        assert_eq!(CellError::parse(&label.to_lowercase()), Some(kind));
        assert_eq!(CellError::parse(&format!(" {label}")), None);
    }
    assert_eq!(CellError::parse("#n/a"), Some(CellError::NA));
    assert_eq!(CellError::parse("#DIV/0!"), Some(CellError::Div0));
}

#[test]
fn styles_and_indexed_colors_keep_workbook_order() {
    assert_eq!(VAlign::default(), VAlign::Bottom);
    assert_eq!(HAlign::default(), HAlign::General);
    assert_eq!(BorderStyle::default(), BorderStyle::None);
    assert_eq!(Pattern::default(), Pattern::None);
    assert_eq!(Script::default(), Script::Baseline);
    assert_eq!(Underline::default(), Underline::None);
    assert_eq!(Visibility::default(), Visibility::Visible);
    assert_eq!(&DEFAULT_PALETTE[0..8], &DEFAULT_PALETTE[8..16]);
    assert_eq!(DEFAULT_PALETTE[30], 0x0066cc);
    assert_eq!(DEFAULT_PALETTE[63], 0x333333);
}

#[test]
fn currency_is_explicit_on_export_and_local_formats_are_unknown() {
    for id in 0..=u16::MAX as u32 {
        match builtin_format(id) {
            Some(code) => {
                assert!(matches!(id,0..=22|37..=49));
                let explicit = matches!(id, 5..=8 | 42 | 44);
                assert_eq!(builtin_format_id(code), (!explicit).then_some(id));
            }
            None => assert!(!matches!(id,0..=22|37..=49)),
        }
    }
    assert_eq!(builtin_format(14), Some("m/d/yyyy"));
    assert_eq!(builtin_format_id("[h]:mm:ss"), Some(46));
    assert_eq!(builtin_format_id("general"), None);
    assert_eq!(builtin_format(u32::MAX), None);
}
