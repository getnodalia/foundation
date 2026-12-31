//! Public compatibility tests for the Lienzo bundle envelope.
use nodalia_lienzo_format::{
    self as bundle, COMPOSITE, Error, FORMAT_VERSION, Limits, MAX_DEPTH, MAX_GROUP_DEPTH, MAX_MANIFEST_ITEMS, Manifest, Step, THUMB, TileRef,
    check_manifest, manifest_depth, migrate, parse_manifest, read_manifest, read_manifest_with,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

// Produced by nodalia-lienzo-format 0.1.0 at 00d3395e, with a small independent document type.
const SAMPLE: &[u8] = include_bytes!("data/manifest-v1.json");
const NO_STEPS: &[Step] = &[];

#[derive(Debug, PartialEq, Deserialize, Serialize)]
struct Canvas {
    name: String,
    tiles: Vec<TileRef>,
}

fn read(raw: &[u8]) -> Result<Manifest<Value>, Error> {
    read_manifest(raw, &Limits::default(), NO_STEPS, FORMAT_VERSION)
}

#[test]
fn previous_writer_round_trip() -> Result<(), Error> {
    let saved: Manifest<Canvas> = read_manifest(SAMPLE, &Limits::default(), NO_STEPS, 1)?;
    let mut expected = Manifest::new(
        "nodalia-lienzo-format 0.1.0",
        Canvas {
            name: "Viñeta \"[azul, índigo]\" \\ ☀".into(),
            tiles: vec![TileRef::new(-8, 2, "0123456789abcdef".repeat(4)), TileRef::new(0, -1, "b11b".repeat(16))],
        },
    );
    expected.thumbnail = Some(THUMB.into());
    assert_eq!(saved, expected);
    let mut rendered = serde_json::to_vec_pretty(&saved)?;
    rendered.push(b'\n');
    assert_eq!(rendered, include_str!("data/manifest-v1.json").replace("\r\n", "\n").as_bytes());
    Ok(())
}

#[test]
fn layout_and_object_names() {
    assert_eq!((bundle::EXTENSION, bundle::MANIFEST, bundle::SAVE_LOCK), ("pcraft", "manifest.json", "save.lock"));
    assert_eq!((bundle::COMPOSITE_DIR, COMPOSITE, THUMB), ("composite", "composite/preview.png", "thumb.png"));
    assert_eq!((bundle::TILES_DIR, bundle::BLOBS_DIR, bundle::OBJECT_SUFFIX), ("tiles", "blobs", ".zst"));
    let hash: bundle::Hash = "ad8f".repeat(16);
    assert_eq!(TileRef::new(1, -22, hash.clone()).path(), Some(format!("tiles/{hash}.zst")));
    assert_eq!(bundle::blob_path(&hash), Some(format!("blobs/{hash}.zst")));
}

#[test]
fn only_canonical_hashes_reach_the_storage_layer() -> Result<(), Error> {
    for s in ["a".repeat(63), "1".repeat(65), "c".repeat(62) + "á", "../".to_owned() + &"d".repeat(61)] {
        assert!(!bundle::is_valid_hash(&s));
        assert_eq!(bundle::tile_path(&s), None);
        assert_eq!(bundle::blob_path(&s), None);
    }
    for ch in 0u8..=127 {
        let candidate = format!("{}{}{}", "0".repeat(27), char::from(ch), "a".repeat(36));
        let tile: TileRef = serde_json::from_value(json!({"tx": i32::MIN, "ty": i32::MAX, "hash": candidate}))?;
        let valid = b"0123456789abcdef".contains(&ch);
        assert_eq!(tile.hash, candidate);
        assert_eq!(tile.path().is_some(), valid);
        assert_eq!(bundle::blob_path(&candidate).is_some(), valid);
    }
    Ok(())
}

#[test]
fn optional_previews_and_required_nullable_document() -> Result<(), Error> {
    let raw = br#"{"generator":"g","format_version":1,"extra":[{}],"document":null}"#;
    let decoded = read(raw)?;
    assert_eq!(decoded, Manifest::new("g", Value::Null));
    assert_eq!(serde_json::to_string(&decoded)?, r#"{"format_version":1,"generator":"g","document":null,"thumbnail":null,"composite":null}"#);
    assert!(matches!(read(br#"{"generator":"g","format_version":1}"#), Err(Error::Json(_))));
    Ok(())
}

#[test]
fn previews_must_name_the_exact_entry() -> Result<(), Error> {
    let mut input = json!({"generator":"g", "format_version":1, "document":{}, "thumbnail": THUMB, "composite": COMPOSITE});
    assert_eq!(read(&serde_json::to_vec(&input)?)?.composite.as_deref(), Some(COMPOSITE));
    for (field, allowed, other) in [("composite", COMPOSITE, THUMB), ("thumbnail", THUMB, COMPOSITE)] {
        for name in [other, "../thumb.png", "/thumb.png", "./thumb.png", "composite\\preview.png", "thumb.png\0", ""] {
            input[field] = json!(name);
            assert!(matches!(read(&serde_json::to_vec(&input)?), Err(Error::Corrupt(_))));
        }
        input[field] = json!(false);
        assert!(matches!(read(&serde_json::to_vec(&input)?), Err(Error::Json(_))));
        input[field] = json!(allowed);
    }
    Ok(())
}

#[test]
fn repeated_members_resolve_to_the_last_value_before_callbacks() -> Result<(), Error> {
    let raw = br#"{"format_version":9,"generator":false,"document":1,"format_version":1,"generator":"ok","document":2}"#;
    let mut calls = Vec::new();
    let m = read_manifest_with(raw, &Limits::default(), NO_STEPS, 1, |v| {
        calls.push(v);
        Ok(42)
    })?;
    assert_eq!(m, Manifest::new("ok", 42));
    assert_eq!(calls, [json!(2)]);
    Ok(())
}

#[test]
fn defaults_cover_the_layer_tree() {
    let l = Limits::default();
    assert_eq!(l.max_manifest_bytes, 256 << 20);
    assert_eq!(l.max_blob_bytes, 1 << 30);
    assert_eq!(l.max_total_bytes, 16 << 30);
    assert_eq!((MAX_MANIFEST_ITEMS, l.max_items), (4_194_304, 4_194_304));
    assert_eq!((MAX_GROUP_DEPTH, MAX_DEPTH), (100, 400));
    assert_eq!(l.max_depth, manifest_depth(MAX_GROUP_DEPTH));
    assert_eq!((manifest_depth(0), l.max_depth, manifest_depth(usize::MAX)), (67, 367, usize::MAX));
}

#[test]
fn bytes_count_utf8_and_take_priority() -> Result<(), Error> {
    let mut l = Limits::default();
    l.max_manifest_bytes = SAMPLE.len();
    l.max_blob_bytes = 0;
    l.max_total_bytes = 0;
    assert!(parse_manifest(SAMPLE, &l)?.is_object());
    l.max_manifest_bytes -= 1;
    l.max_depth = 0;
    l.max_items = 0;
    let error = read_manifest::<Value, Error>(SAMPLE, &l, NO_STEPS, 1);
    assert!(matches!(error, Err(Error::LimitExceeded(s)) if s == format!("`manifest.json` exceeds {} bytes", SAMPLE.len() - 1)));
    Ok(())
}

#[test]
fn quotes_and_backslashes_do_not_spend_the_budget() -> Result<(), Error> {
    let mut l = Limits::default();
    l.max_depth = 3;
    l.max_items = 5;
    for count in 0..=17 {
        let text = format!("{}\"[{{,,}}]{}", "\\".repeat(count), "\\".repeat(count + 1));
        let source = json!([{"label":text, "list":[0]}, text]);
        let raw = serde_json::to_vec(&source)?;
        assert_eq!(parse_manifest(&raw, &l)?, source);
        let mut lower = l;
        lower.max_items -= 1;
        assert!(matches!(check_manifest(&raw, &lower), Err(Error::LimitExceeded(s)) if s.contains("4 values")));
    }
    Ok(())
}

#[test]
fn nesting_above_128_still_has_an_absolute_ceiling() -> Result<(), Error> {
    let mut l = Limits::default();
    l.max_depth = usize::MAX;
    let nested = |n| format!("{}null{}", "[".repeat(n), "]".repeat(n));
    assert!(parse_manifest(nested(400).as_bytes(), &l)?.is_array());
    l.max_items = 400;
    assert!(matches!(parse_manifest(nested(401).as_bytes(), &l), Err(Error::LimitExceeded(s)) if s.contains("400 levels")));
    assert!(matches!(parse_manifest(&vec![b'['; 50_000], &l), Err(Error::LimitExceeded(_))));
    Ok(())
}

#[test]
fn budget_checks_and_json_syntax_are_independent() -> Result<(), Error> {
    for raw in [b"".as_slice(), b"}", b"{}\0", b"[] true", b"\"unfinished", b"[\xff]"] {
        check_manifest(raw, &Limits::default())?;
        assert!(matches!(parse_manifest(raw, &Limits::default()), Err(Error::Json(_))));
    }
    assert_eq!(parse_manifest(b"\n 0 \r\n", &Limits::default())?, json!(0));
    Ok(())
}

#[test]
fn reject_versions_before_reading_any_document() -> Result<(), Error> {
    for invalid in [json!({}), json!([1]), Value::Null, json!(false), json!("1"), json!(-1), json!(1.0), json!(0), json!(4_294_967_296u64)] {
        let raw = serde_json::to_vec(&json!({"format_version": invalid, "document": 0}))?;
        assert!(matches!(read(&raw), Err(Error::Corrupt(_))));
    }
    for writer in [json!(4), json!("future")] {
        let raw = serde_json::to_vec(&json!({"generator": writer, "format_version": u32::MAX, "document": 0}))?;
        let mut called = false;
        let result = read_manifest_with(&raw, &Limits::default(), NO_STEPS, 1, |_| {
            called = true;
            Ok(())
        });
        assert!(!called);
        assert!(matches!(result, Err(Error::TooNew { found: u32::MAX, supported: 1, generator, .. }) if generator.as_deref() == writer.as_str()));
    }
    Ok(())
}

fn record(v: &mut Value) -> Result<(), Error> {
    let previous = v["format_version"].take();
    let history = v["document"].as_array_mut().ok_or_else(|| Error::Corrupt("expected history".into()))?;
    history.push(previous);
    Ok(())
}

#[test]
fn upgrades_start_at_the_stored_version_and_restore_the_version_after_each_step() -> Result<(), Error> {
    let steps: &[Step] = &[|_| Err(Error::Corrupt("wrong step".into())), record, record];
    let raw = br#"{"generator":"a","format_version":2,"document":[]}"#;
    let upgraded = read_manifest::<Vec<u32>, Error>(raw, &Limits::default(), steps, 4)?;
    assert_eq!((upgraded.format_version, upgraded.document), (4, vec![2, 3]));
    let mut store = parse_manifest(raw, &Limits::default())?;
    assert!(matches!(migrate(&mut store, steps, 5), Err(Error::Unsupported(m)) if m == "no migration from format 4"));
    assert_eq!(store["format_version"], 4);
    assert_eq!(migrate(&mut store, NO_STEPS, 4)?, 4);
    let mut original = parse_manifest(raw, &Limits::default())?;
    assert_eq!(migrate(&mut original, steps, 4)?, 2);
    assert_eq!(original, store);
    Ok(())
}

#[test]
fn migrations_cannot_return_a_non_object() {
    let mut v = json!({"format_version":1});
    let steps: &[Step] = &[|v| {
        *v = Value::Null;
        Ok(())
    }];
    assert!(matches!(migrate(&mut v, steps, 2), Err(Error::Corrupt(_))));
}

#[derive(Debug)]
struct Refusal(String);

impl From<Error> for Refusal {
    fn from(error: Error) -> Self {
        Self(error.to_string())
    }
}

#[test]
fn preserve_caller_errors_and_successful_steps() {
    let steps: &[Step<Refusal>] = &[|v| record(v).map_err(Into::into), |_| Err(Refusal("paused".into()))];
    let mut v = json!({"format_version":1, "document":[]});
    assert!(matches!(migrate(&mut v, steps, 3), Err(Refusal(m)) if m == "paused"));
    assert_eq!(v, json!({"format_version":2, "document":[1]}));
    let err = read_manifest_with(SAMPLE, &Limits::default(), steps, 1, |_| Err::<(), _>(Refusal("layers".into())));
    assert!(matches!(err, Err(Refusal(m)) if m == "layers"));
}

#[test]
fn envelope_faults_follow_serde_order_before_path_checks() -> Result<(), Error> {
    #[derive(Deserialize)]
    #[allow(dead_code)]
    struct Expected {
        format_version: u32,
        generator: String,
        document: u8,
        thumbnail: Option<String>,
        composite: Option<String>,
    }
    for raw in [
        br#"{"format_version":1}"#.as_slice(),
        br#"{"format_version":1,"thumbnail":"bad","document":"1"}"#,
        br#"{"format_version":1,"composite":false,"generator":[],"document":"1"}"#,
        br#"{"format_version":1,"generator":false,"document":"1"}"#,
    ] {
        let value = parse_manifest(raw, &Limits::default())?;
        let expected = serde_json::from_value::<Expected>(value).err().map(Error::from);
        let observed = read_manifest::<u8, Error>(raw, &Limits::default(), NO_STEPS, 1).err();
        assert!(matches!(observed, Some(Error::Json(_))));
        assert_eq!(observed.map(|e| e.to_string()), expected.map(|e| e.to_string()));
    }
    Ok(())
}

#[test]
fn read_a_two_layer_file_saved_by_lienzo() -> Result<(), Error> {
    let source = include_bytes!("data/layers.json");
    let mut envelope = parse_manifest(source, &Limits::default())?;
    let input = read(source)?;
    assert_eq!(input.generator, "lienzo-format 0.11.0");
    assert_eq!(input.document["layers"][1]["name"], "Azul [ñ]");
    let tile: TileRef = serde_json::from_value(input.document["layers"][0]["content"]["surface"]["tiles"][0].clone())?;
    assert_eq!(tile.path().as_deref(), Some("tiles/368a5bd4c1e39abe293d4706aa6507a48f214c4d8bfb905065431de0926a3de5.zst"));
    // The application handles this optional third preview separately.
    let extra = envelope.as_object_mut().and_then(|object| object.remove("full_composite"));
    assert_eq!(extra, Some(json!("composite/full.png")));
    assert_eq!(serde_json::to_value(input)?, envelope);
    Ok(())
}

#[test]
fn string_boundaries_cannot_hide_a_container_from_preflight() -> Result<(), Error> {
    let mut limits = Limits::default();
    limits.max_depth = 1;
    for offset in 0..32 {
        // Exercise every word alignment with escaped quotes, a trailing
        // backslash, non-ASCII bytes and JSON punctuation inside the name.
        let name = format!("{0}\\\"ñ{0}[,,,]\\", "x".repeat(256 + offset));
        let input = serde_json::to_vec(&json!([name, []]))?;
        assert!(matches!(check_manifest(&input, &limits), Err(Error::LimitExceeded(s)) if s.contains("1 levels")));
        let valid = serde_json::to_vec(&json!([name, 0]))?;
        check_manifest(&valid, &limits)?;
    }
    Ok(())
}
