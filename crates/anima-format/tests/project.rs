//! Public envelope and path resolution contract.
use nodalia_anima_format::{FORMAT_NAME, FORMAT_VERSION, MAX_FILE_BYTES, PRETTY_LIMIT, PayloadDecoder, read, write, write_version};
use serde::{Deserialize, Deserializer, Serialize, Serializer};
use serde_json::{Value, json};
use std::cell::Cell;

#[derive(Default)]
struct Capture(Vec<Option<Vec<String>>>);

impl PayloadDecoder<String> for Capture {
    type Document = Value;

    fn decode<'de, D: Deserializer<'de>>(&mut self, stream: D, paths: Option<Vec<String>>) -> Result<Value, D::Error> {
        self.0.push(paths);
        Value::deserialize(stream)
    }
}

#[test]
fn each_document_sees_the_table_at_its_position() -> serde_json::Result<()> {
    let source = r#"{
        "document":null, "paths":[], "document":1,
        "paths":["M"], "document":2, "document":3,
        "paths":["L"], "paths":["Z"], "doc\u0075ment":4,
        "paths":["unseen"], "generator":{}, "extra":[{"document":5}],
        "format":"legacy", "version":1, "version":0, "format":"custom"
    }"#;
    let mut trace = Capture::default();
    let result = read(source, &mut trace)?;
    assert_eq!(trace.0, [None, Some(vec![]), Some(vec!["M".into()]), Some(vec!["M".into()]), Some(vec!["Z".into()])]);
    assert_eq!(result.format, "custom");
    assert_eq!(result.version, 0);
    assert_eq!(result.document, Some(json!(4)));
    Ok(())
}

#[test]
fn distinguish_missing_and_null_and_leave_revision_policy_to_the_editor() -> serde_json::Result<()> {
    let mut trace = Capture::default();
    let absent = read(r#"{"format":"anicraft","version":4}"#, &mut trace)?;
    assert_eq!(absent.version, 4);
    assert_eq!(absent.document, None);
    let explicit = read(r#"{"format":"anicraft","version":4,"document":null}"#, &mut trace)?;
    assert_eq!(explicit.document, Some(Value::Null));
    assert_eq!(trace.0, [None]);
    Ok(())
}

#[test]
fn reject_invalid_fields_before_any_replacement() -> Result<(), &'static str> {
    for source in [
        r#"{"version":-1,"format":"a","version":3}"#,
        r#"{"version":4294967296,"format":"a","version":3}"#,
        r#"{"format":null,"format":"a","version":3}"#,
        r#"{"paths":[9],"paths":[],"format":"a","version":3}"#,
        r#"{"format":"a","version":3} []"#,
        r#"{"format":"a"}"#,
    ] {
        assert!(read(source, &mut Capture::default()).is_err());
    }
    let mut trace = Capture::default();
    let err = read(r#"{"document":2}"#, &mut trace).err().ok_or("accepted missing format")?;
    assert!(err.to_string().contains("missing field `format`"));
    assert_eq!(trace.0, [None]);
    Ok(())
}

struct Count(usize);

impl PayloadDecoder<String> for Count {
    type Document = u32;

    fn decode<'de, D: Deserializer<'de>>(&mut self, stream: D, _: Option<Vec<String>>) -> Result<u32, D::Error> {
        self.0 += 1;
        u32::deserialize(stream)
    }
}

#[test]
fn nested_errors_keep_their_project_location() -> Result<(), &'static str> {
    let source = "{\n  \"format\":\"anicraft\",\n  \"version\":3,\n  \"document\":\"oops\",\n  \"document\":1\n}";
    let mut count = Count(0);
    let error = read(source, &mut count).err().ok_or("accepted invalid document")?;
    assert_eq!(count.0, 1);
    assert_eq!(error.line(), 4);
    #[derive(Debug, Deserialize)]
    struct Probe {
        #[serde(rename = "document")]
        _document: u32,
    }
    let reference = serde_json::from_str::<Probe>(source).err().ok_or("accepted invalid document")?;
    assert_eq!(error.column(), reference.column());
    Ok(())
}

#[derive(Serialize)]
struct Expected<'a> {
    format: &'static str,
    version: u32,
    generator: &'a str,
    paths: &'a [String],
    document: &'a Value,
}

#[test]
fn indentation_matches_serde_for_nested_values_and_escaped_strings() -> serde_json::Result<()> {
    assert_eq!((FORMAT_NAME, FORMAT_VERSION, MAX_FILE_BYTES), ("anicraft", 3, 1 << 30));
    let paths = ["M-40.5 -27L40.5 -27L40.5 27L-40.5 27Z".to_string()];
    let generator = "Ánima 0.9.0";
    for document in [
        json!({"a":[],"b":{},"c":[{},["ñ",null,"🖌",[],{"x":0.001}]]}),
        json!({"paths":[{"shape":0}],"name":"Río \"\\\n[{}],:","key ,:{}":true}),
        json!([true, -1.25, false, 1e-30]),
        json!("\\"),
        Value::Null,
    ] {
        let expected = Expected { format: "anicraft", version: 3, generator, paths: &paths, document: &document };
        let wire = write(generator, &paths, &document)?;
        assert_eq!(wire, serde_json::to_string_pretty(&expected)?);
        let mut trace = Capture::default();
        // Compare decoders on the same bytes, including values that round
        // differently when serde_json is built without float_roundtrip.
        let reference: Value = serde_json::from_str(&wire)?;
        assert_eq!(read(&wire, &mut trace)?.document.as_ref(), reference.get("document"));
        assert_eq!(trace.0, [Some(paths.to_vec())]);
    }
    Ok(())
}

#[test]
fn editor_selected_revision_uses_the_same_layout_and_table() -> serde_json::Result<()> {
    let paths = ["M0 0Z".to_owned()];
    let document = json!({"shapes":[0,0]});
    let expected = Expected { format: "anicraft", version: 4, generator: "Ánima", paths: &paths, document: &document };
    let wire = write_version(4, "Ánima", &paths, &document)?;
    assert_eq!(wire, serde_json::to_string_pretty(&expected)?);
    let mut trace = Capture::default();
    let result = read(&wire, &mut trace)?;
    assert_eq!(result.version, 4);
    assert_eq!(result.document, Some(document));
    assert_eq!(trace.0, [Some(paths.to_vec())]);
    Ok(())
}

#[test]
fn compact_cutoff_uses_utf8_bytes_and_includes_the_threshold() -> serde_json::Result<()> {
    assert_eq!(PRETTY_LIMIT, 1_048_576);
    let empty = Expected { format: "anicraft", version: 3, generator: "ñ", paths: &[], document: &json!("") };
    let overhead = serde_json::to_vec(&empty)?.len();
    for size in [PRETTY_LIMIT - 1, PRETTY_LIMIT, PRETTY_LIMIT + 1] {
        let doc = "x".repeat(size - overhead);
        let wire = write::<String, _>("ñ", &[], &doc)?;
        assert_eq!(wire.contains('\n'), size < PRETTY_LIMIT);
        if size >= PRETTY_LIMIT {
            assert_eq!(wire.len(), size);
        }
        assert!(!wire.ends_with('\n'));
    }
    Ok(())
}

struct Once(Cell<bool>);

impl Serialize for Once {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        if self.0.replace(true) {
            return Err(serde::ser::Error::custom("already serialized"));
        }
        serializer.serialize_str("test")
    }
}

#[test]
fn visit_the_payload_once_and_propagate_model_errors() -> serde_json::Result<()> {
    let doc = Once(Cell::new(false));
    let wire = write::<String, _>("test", &[], &doc)?;
    assert!(wire.contains('\n'));
    assert!(write::<String, _>("test", &[], &doc).is_err());
    Ok(())
}
