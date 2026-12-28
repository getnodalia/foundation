//! Regression cases at the three document boundaries.
use nodalia_sheet::{CellError, CellRef, MAX_COLS, MAX_ROWS, Value, biff8::*, ods, xlsx::*};

#[test]
fn string_escapes_do_not_recurse_or_drop_malformed_surrogates() {
    assert_eq!(decode_xstring("_xD83D__xDE80_"), "🚀");
    assert_eq!(decode_xstring("_xD83D__x0041_"), "_xD83D_A");
    assert_eq!(decode_xstring("_x005F_x0041_"), "_x0041_");
    for literal in ["_x+041_", "_xDC00_", "_x000A_", "_x😀", " _x12_", "漢字\n\t\r", "\0\u{85}\u{ffff}", "_x005f_x000d_"] {
        assert_eq!(decode_xstring(&encode_xstring(literal)), literal);
    }
}

#[test]
fn scalar_preserves_invalid_text_and_distinguishes_omissions() {
    assert_eq!(scalar(Some("s"), None), Scalar::Empty);
    assert_eq!(scalar(Some("s"), Some("  11 ")), Scalar::Index(11));
    assert_eq!(scalar(Some("s"), Some("4294967296")), Scalar::Invalid("4294967296"));
    assert_eq!(scalar(Some("inlineStr"), Some(" _x0041_ ")), Scalar::Text(" A ".into()));
    assert_eq!(scalar(Some("b"), Some("TRUE")), Scalar::Boolean(true));
    for raw in ["0", " false ", "FALSE"] {
        assert_eq!(scalar(Some("b"), Some(raw)), Scalar::Boolean(false));
    }
    assert_eq!(scalar(Some("b"), Some(" 2 ")), Scalar::Invalid("2"));
    assert_eq!(scalar(Some("b"), None), Scalar::Empty);
    assert_eq!(scalar(Some("e"), Some("#n/a")), Scalar::Error(CellError::NA));
    assert_eq!(scalar(Some("d"), Some(" 2026-01-03 ")), Scalar::Date("2026-01-03"));
    assert_eq!(scalar(None, Some("1e9999")), Scalar::Invalid("1e9999"));
    assert!(matches!(scalar(None,Some("-0")),Scalar::Number(v) if v.to_bits()==0));
}

#[test]
fn record_boundaries_and_string_fragments() {
    let input = [99, 0xfc, 0, 2, 0, 8, 7, 60, 0, 1, 0, 1, 60, 0, 0, 0, 10, 0, 0, 0];
    let mut stream = Stream::new(&input, 1);
    let slices = vec![&input[5..7], &input[11..12], &input[16..16]];
    assert_eq!(stream.read(), Ok(Some(Record { id: 252, parts: slices })));
    assert_eq!(stream.read().ok().flatten().map(|r| r.id), Some(10));
    assert_eq!(stream.read(), Ok(None));
}

#[test]
fn damaged_records_are_atomic_and_bounded() {
    for (bytes, expected) in [(&[0, 1, 0][..], Fault::Header), (&[1, 0, 2, 0, 0], Fault::Payload), (&[1, 0, 0, 0, 60, 0], Fault::Header)] {
        let mut stream = Stream::new(bytes, 0);
        assert_eq!(stream.read(), Err(expected));
        assert_eq!(stream.read(), Err(expected));
    }
    let many = [60, 0, 0, 0].repeat(65537);
    assert_eq!(Stream::new(&many, 0).read(), Err(Fault::Fragments));
    assert_eq!(Stream::new(&many, usize::MAX).read(), Ok(None));
}

#[test]
fn rk_and_formula_caches() {
    assert_eq!(rk((12345 << 2) | 3), Value::Number(123.45));
    assert_eq!(rk(0x80000002), Value::Number(-536870912.0));
    assert_eq!(rk(0x7ffffffe), Value::Number(536870911.0));
    assert_eq!(rk(0x3ff80000), Value::Number(1.5));
    assert_eq!(rk(0x7ff00000), Value::Error(CellError::Num));
    assert_eq!(cached(7.5f64.to_le_bytes()), Some(Value::Number(7.5)));
    let special = |tag| cached([tag, 0, 7, 0, 0, 0, 255, 255]);
    assert_eq!(special(0), None);
    assert_eq!(special(1), Some(Value::Bool(true)));
    assert_eq!(special(2), Some(Value::Error(CellError::Div0)));
    assert_eq!(special(3), Some(Value::text("")));
    assert_eq!(bool_err(255, true), Value::Error(CellError::NA));
    assert_eq!(error_code(255), None);
}

#[test]
fn ods_cached_results() {
    let cell = |kind: &str, raw: Option<&str>, formula: bool| ods::value(ods::ValueType::parse(kind), raw, "", false, formula, |_| None);
    assert_eq!(cell("currency", Some(" 1.25 "), true), Some(Value::Number(1.25)));
    assert_eq!(cell("float", Some("NaN"), false), None);
    assert_eq!(cell("string", Some(""), true), Some(Value::text("")));
    assert_eq!(cell("string", None, true), None);
    assert_eq!(cell("void", None, false), Some(Value::Empty));
    assert_eq!(cell("boolean", Some("0"), false), Some(Value::Bool(false)));
    assert_eq!(cell("time", Some("-P1DT12H"), false), Some(Value::Number(-1.5)));
}

#[test]
fn durations_require_order_and_fixed_units() {
    assert_eq!(ods::duration_days("PT1H2M3.5S"), Some(3723.5 / 86400.0));
    assert_eq!(ods::duration_days("P2958465D"), Some(2958465.0));
    for bad in ["PT", "P1DT", "PT1M2H", "PT2S3S", "P1Y", "PT1.0M", "PT2.S", "P2958465DT1S", "PT1e2S", "PTαH", "P1D1H"] {
        assert_eq!(ods::duration_days(bad), None, "{bad}");
    }
}

#[test]
fn repeats_validate_before_expansion() {
    let start = CellRef::new(MAX_ROWS - 2, MAX_COLS - 2);
    let ranges = ods::placements(start, 2, 1, 1, 2).into_iter().flatten().map(|r| r.a1()).collect::<Vec<_>>();
    assert_eq!(ranges, ["XFC1048575:XFD1048575", "XFC1048576:XFD1048576"]);
    assert_eq!(ods::placements(CellRef::default(), 1, 2, 1, 2).err(), Some(ods::LayoutError::Overlap));
    for n in [0, 3, u32::MAX] {
        assert_eq!(ods::placements(start, n, 1, 1, 1).err(), Some(ods::LayoutError::Bounds));
    }
}
