//! Regression tests for reading historical numeric nulls.

use nodalia_lamina_format::{FormatError, parse_manifest};
use serde::Deserialize;

fn envelope(body: &str) -> String {
    format!(r#"{{"format":"deckcraft","version":1,"generator":"test","presentation":{body}}}"#)
}

#[derive(Debug, Deserialize, PartialEq)]
#[serde(tag = "kind")]
enum Item {
    Shape { x: f32, y: Option<f64>, label: String },
}

#[test]
fn tagged_enum_preserves_optional_values_and_escaped_strings() {
    // The error points to '}', after a valid optional null and a string
    // containing enough decoys to exhaust the per-fix limit.
    let label = format!(r#"a\"b"{}[null,null]"#, ":null,".repeat(40));
    let quoted = serde_json::to_string(&label).unwrap();
    let source = envelope(&format!(r#"{{"kind":"Shape","x":null,"y":null,"label":{quoted}}}"#));
    let manifest = parse_manifest::<Item>(source.as_bytes()).unwrap();
    assert_eq!(manifest.presentation, Item::Shape { x: 0.0, y: None, label });
}

#[test]
fn byte_columns_handle_unicode_crlf_and_multiple_lines() {
    let source = envelope("[\"ñ🌿\",null,\r\n\t null, null,\n  -2.25]");
    let manifest = parse_manifest::<(String, f64, f32, Option<f64>, f64)>(source.as_bytes()).unwrap();
    assert_eq!(manifest.presentation, ("ñ🌿".into(), 0.0, 0.0, None, -2.25));
}

#[test]
fn required_number_and_already_valid_option() {
    let raw = envelope("null");
    let number = parse_manifest::<serde_json::Number>(raw.as_bytes()).unwrap();
    assert_eq!(number.presentation.as_f64(), Some(0.0));
    let optional = parse_manifest::<Option<f64>>(raw.as_bytes()).unwrap();
    assert_eq!(optional.presentation, None);
}

#[test]
fn unrelated_errors_are_damaged() {
    let raw = envelope("null");
    assert!(matches!(parse_manifest::<u64>(raw.as_bytes()), Err(FormatError::Damaged(_))));
    assert!(parse_manifest::<String>(raw.as_bytes()).is_err());
    for invalid in [r#""null""#, r#""0""#, "false", "nul", "null invalid", "1e1000"] {
        assert!(matches!(parse_manifest::<f64>(envelope(invalid).as_bytes()), Err(FormatError::Damaged(_))));
    }
    assert!(parse_manifest::<(f32, bool)>(envelope("[null,null]").as_bytes()).is_err());
    assert!(parse_manifest::<f64>(&[0xff]).is_err());
}

#[test]
fn bounded_candidate_search_counts_unquoted_tokens() {
    for count in [31, 32] {
        let trailing = vec!["null"; count].join(",");
        let raw = envelope(&format!(r#"{{"kind":"Shape","label":"ok","x":null,"ignored":[{trailing}]}}"#));
        assert_eq!(parse_manifest::<Item>(raw.as_bytes()).is_ok(), count == 31);
    }
}

#[test]
fn bounded_fixes() {
    for count in [256, 257] {
        let raw = envelope(&format!("[{}]", vec!["null"; count].join(",")));
        assert_eq!(parse_manifest::<Vec<f64>>(raw.as_bytes()).is_ok(), count == 256);
    }
}
