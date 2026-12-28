//! Calendar round trips and ODS value boundaries.
use nodalia_sheet::calendar::{civil_from_days, ods_date, unix_day};

#[test]
fn round_trip_across_year_zero() {
    for day in -900_000..=-550_000 {
        let (y, m, d) = civil_from_days(day);
        assert_eq!(unix_day(y, m, d), Some(day));
    }
    assert_eq!(civil_from_days(0), (1970, 1, 1));
    assert_eq!(unix_day(2000, 2, 29), Some(11_016));
    assert_eq!(unix_day(2100, 2, 29), None);
    assert_eq!(unix_day(2000, u32::MAX, 0), None);
    for y in [i32::MIN, i32::MAX] {
        assert_eq!(unix_day(y, 12, 31).map(civil_from_days), Some((y, 12, 31)));
    }
    assert_eq!(civil_from_days(i64::MIN).0, i32::MIN);
    assert_eq!(civil_from_days(i64::MAX).0, i32::MAX);
}

#[test]
fn date_and_time_have_distinct_formats() {
    assert_eq!(ods_date("1900-01-01"), Some((1.0, false)));
    assert_eq!(ods_date("1900-02-28"), Some((59.0, false)));
    assert_eq!(ods_date("1900-03-01T00:00:00"), Some((61.0, true)));
    assert_eq!(ods_date("1970-01-01T12:00:00.500"), Some((25569.5 + 0.5 / 86400.0, true)));
    assert_eq!(ods_date("9999-12-31"), Some((2958465.0, false)));
    for bad in [
        "1900-02-29",
        "1899-12-31",
        "2024-02-29T24:00:00",
        "2024-10-10T00:00:60",
        "2024-10-10T12:00:00Z",
        "2024-10-10T00:00:00.",
        "2024-10-10T00:00:0e2",
        "2024-10-10T00:00:00+01:00",
        "2024-1-2",
        "🍏-01-01",
    ] {
        assert_eq!(ods_date(bad), None, "{bad}");
    }
}

#[test]
fn ods_cached_formats_and_missing_values() {
    use nodalia_sheet::{Value, ods::cached_cell};
    let read = |kind, raw| cached_cell(Some(kind), raw, "", false, true);
    assert_eq!(read("date", Some("1900-03-01")), Some((Value::Number(61.0), Some("yyyy-mm-dd"))));
    assert_eq!(read("date", Some("1900-03-01T00:00:00")), Some((Value::Number(61.0), Some("yyyy-mm-dd hh:mm:ss.000"))));
    assert_eq!(read("time", Some("PT36H")), Some((Value::Number(1.5), Some("[h]:mm:ss.000"))));
    assert_eq!(read("percentage", Some("0.42")), Some((Value::Number(0.42), Some("0.00%"))));
    assert_eq!(read("float", Some(" 1")), None);
    assert_eq!(read("float", Some("NaN")), None);
    assert_eq!(read("string", None), None);
    assert_eq!(read("string", Some("")), Some((Value::text(""), None)));
    assert_eq!(read("boolean", Some("1")), Some((Value::Bool(true), None)));
    assert_eq!(cached_cell(Some("unknown"), None, "shown", true, false), None);
    assert_eq!(cached_cell(None, None, "shown", true, false), Some((Value::text("shown"), None)));
}
