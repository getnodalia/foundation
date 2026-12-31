//! The adapter must work for nested Serde shapes without changing valid values.

use std::collections::BTreeMap;

use nodalia_lamina_format::{Finite, MANIFEST_ENTRY, Package, write};
use serde::Serialize;

#[derive(Serialize)]
struct Position(f32, f64);

#[derive(Serialize)]
struct Measure(f64);

#[derive(Serialize)]
enum Sample {
    Unit,
    Single(Measure),
    Pair(Option<f32>, f64),
    Object { size: Position, weights: [f32; 2] },
}

#[test]
fn all_compound_shapes_preserve_valid_data() {
    let data = BTreeMap::from([(
        "slides",
        vec![
            Sample::Unit,
            Sample::Single(Measure(f64::INFINITY)),
            Sample::Pair(Some(f32::NAN), f64::NEG_INFINITY),
            Sample::Pair(None, -0.0),
            Sample::Object { size: Position(f32::NEG_INFINITY, -2.5), weights: [f32::INFINITY, 0.25] },
        ],
    )]);
    let encoded = serde_json::to_string(&Finite(&data)).unwrap();
    assert_eq!(
        encoded,
        r#"{"slides":["Unit",{"Single":0.0},{"Pair":[0.0,0.0]},{"Pair":[null,-0.0]},{"Object":{"size":[0.0,-2.5],"weights":[0.0,0.25]}}]}"#
    );
}

#[test]
fn streaming_write_handles_many_buffers_without_losing_nulls() {
    let model = ("a".repeat(90_000), f64::NAN, None::<f64>, Some(f32::INFINITY), 12345678901234567890u64);
    let bytes = write(&model, "test", &[]).unwrap();
    let mut package = Package::open(&bytes).unwrap();
    let raw = package.read(MANIFEST_ENTRY).unwrap();
    let expected =
        format!(r#"{{"format":"deckcraft","version":1,"generator":"test","presentation":["{}",0.0,null,0.0,12345678901234567890]}}"#, model.0);
    assert_eq!(String::from_utf8(raw).unwrap(), expected);
}
