//! Public contracts of the native container, independent of Pluma's scene model.
use doc::{BLOB_MAGIC, Contents, Entries, Error, File, Head, INLINE_MAX, Image, Tail, stream::*};
use nodalia_gzip::Gz;
use nodalia_pluma_format as doc;
use std::collections::BTreeMap;
use std::io::{self, Write};
use std::sync::Arc;
type Result = std::result::Result<(), Box<dyn std::error::Error>>;

#[test]
fn identify_partial_files_without_accepting_nested_signatures() -> Result {
    let prefix = br#"{"meta":[{"format":"svg"}],"\u0066ormat":"vector\u0063raft""#;
    assert!(doc::sniff(prefix));
    assert!(!doc::sniff(&prefix[..prefix.len() - 1]));
    assert!(!doc::sniff(br#"{"a":{"format":"drawcraft"},"format":"svg"}"#));
    assert!(!doc::sniff(br#"{"format":false,"format":"vectorcraft"}"#));
    for n in [256 - prefix.len(), 257 - prefix.len()] {
        let mut bytes = vec![b' '; n];
        bytes.extend_from_slice(prefix);
        assert_eq!(doc::sniff(&bytes), bytes.len() == 256);
    }
    for stored in [true, false] {
        let mut bytes = Vec::new();
        let mut writer = Gz::new(&mut bytes)?;
        writer.packed(stored)?;
        writer.write_all(prefix)?;
        writer.write_all(&[b' '; 4000])?;
        writer.finish()?;
        assert!(doc::sniff(&bytes[..bytes.len() - 8]));
        assert!(!doc::sniff(&bytes[..10]));
        if stored {
            assert!(doc::sniff(&bytes[..15 + prefix.len()]));
            assert!(!doc::sniff(&bytes[..14 + prefix.len()]));
        }
    }
    Ok(())
}

#[test]
fn all_writer_revisions_match_typed_serialization() -> Result {
    let model = serde_json::json!({"layers":[{"key":"with \"quotes\" and \n"}],"data":[true,null]});
    let pixels = vec![9; INLINE_MAX];
    for version in 1..=4 {
        for pretty in [false, true] {
            let mut file = File::new(&model);
            file.version = version;
            if version < 3 {
                file.format = doc::LEGACY_EXTENSION.into();
            }
            file.generator = Some("test".into());
            let mut plan = file.tail();
            let picture = plan.image("image/png", &pixels, true);
            file.images.insert("a".into(), picture.clone());
            file.preview = Some(Image::inline("image/png", b"x"));
            file.pdf = Some(Image::inline("application/pdf", b"pdf"));
            let colour = Image::inline(doc::ICC_MIME, b"icc");
            file.profiles.insert("rgb".into(), colour.clone());
            let profiles = BTreeMap::from([("rgb", colour)]);
            let header = FileHeader {
                version,
                generator: "test",
                pdf_compatible: None,
                preview: file.preview.as_ref(),
                profiles: &profiles,
                pdf: file.pdf.as_ref(),
            };
            let mut bytes = vec![];
            write_file_json(&mut bytes, &header, pretty, |out| {
                if pretty {
                    serde_json::to_writer_pretty(out, &model)?;
                } else {
                    serde_json::to_writer(out, &model)?;
                }
                Ok(BTreeMap::from([("a", picture)]))
            })?;
            let reference = if pretty { serde_json::to_vec_pretty(&file)? } else { serde_json::to_vec(&file)? };
            assert_eq!(bytes, reference);
            plan.write_to(&mut bytes)?;
            assert_eq!(plan.is_empty(), version < 4);
            let (json, tail) = doc::split_tail(&bytes);
            assert_eq!(json, reference);
            assert!(doc::sniff(json));
            let (parsed, pdf) = Contents::<serde_json::Value>::read_with_pdf_preference(json)?;
            assert!(pdf);
            assert_eq!(parsed.document, model);
            assert_eq!(parsed.images["a"].bytes(tail), Some(pixels.clone()));
            assert_eq!(File::<serde_json::Value>::read(json)?.images, file.images);
            assert_eq!(serde_json::from_slice::<Head>(json)?.preview, file.preview);
        }
    }
    Ok(())
}

#[test]
fn duplicate_rules_preferences_and_deferred_validation() -> Result {
    let input=br#"{"format":"vectorcraft","version":4,"document":"a","pdf":{},"pdfCompatible":true,"pdfCompatible":false,"preview":4,"generator":"first","generator":1}"#;
    let (body, pdf) = Contents::<&str>::read_with_pdf_preference(input)?;
    assert!(!pdf);
    assert_eq!(body.document, "a");
    let file = File::<&str>::read(input)?;
    assert!(file.preview.is_none() && file.generator.is_none() && file.pdf.is_none());
    let opt = br#"{"format":"vectorcraft","version":4,"document":1,"pdfCompatible":3}"#;
    assert!(Contents::<u8>::read(opt).is_ok());
    assert!(Contents::<u8>::read_with_pdf_preference(opt).is_err());
    let duplicate = br#"{"format":"vectorcraft","version":4,"document":1,"document":2}"#;
    assert!(Contents::<u8>::read(duplicate).is_err());
    let bad = br#"{"format":"vectorcraft","version":5,"document":false}"#;
    assert!(matches!(Contents::<u8>::read(bad), Err(doc::ReadError::Json(_))));
    assert!(matches!(Contents::<bool>::read(bad), Err(doc::ReadError::Envelope(Error::TooNew(5)))));
    assert_eq!(
        Contents::<u8>::read(br#""x""#).err().map(|e| e.to_string()).as_deref(),
        Some("invalid type: string \"x\", expected struct File at line 1 column 3")
    );
    for tuple in [r#"["drawcraft",0,3]"#, r#"["drawcraft",1,3,{}]"#, r#"["drawcraft",2,3,{},{}]"#] {
        let (body, flag) = Contents::<u8>::read_with_pdf_preference(tuple.as_bytes())?;
        assert!(body.is_legacy() && !flag);
    }
    assert!(Contents::<u8>::read(br#"["vectorcraft",3,1,{},{},0]"#).is_err());
    Ok(())
}

#[test]
fn overlap_budget_counts_unique_copies_and_never_wraps() -> Result {
    let mut access = Entries::new(b"123456");
    let a = access.blob([0, 4])?.ok_or("missing")?;
    let b = access.blob([0, 4])?.ok_or("missing")?;
    assert!(Arc::ptr_eq(&a, &b));
    assert_eq!(access.blob([1, 4]), Err(Error::TooBig));
    for location in [[0, u64::MAX], [u64::MAX, 1], [6, 1]] {
        assert_eq!(access.blob(location)?, None);
    }
    assert_eq!(access.copied(), 4);
    assert!(access.blob([4, 2])?.is_some());
    assert_eq!(access.copied(), 6);
    Ok(())
}

#[test]
fn payload_boundaries_and_interruptions() -> Result {
    let bytes = vec![0; 131073];
    let mut plan = Tail::new(4);
    assert!(plan.image("x", &bytes[..INLINE_MAX - 1], false).blob.is_none());
    let large = plan.image("y", &bytes, false);
    assert_eq!(large.bytes_at_most(&bytes, 131072), None);
    let mut left = 2;
    assert_eq!(
        large.bytes_at_most_with_check(&bytes, u64::MAX, || {
            left -= 1;
            if left == 0 { Err("stop") } else { Ok(()) }
        }),
        Err("stop")
    );
    let mut out = Vec::new();
    assert!(plan.write_to_with(&mut out, |_, _| Err(io::Error::other("stop"))).is_err());
    assert_eq!(out, BLOB_MAGIC);
    assert_eq!(doc::split_tail(b"{}\n\0VCBLOBS"), (b"{}\n\0VCBLOBS".as_slice(), &[][..]));
    assert_eq!(doc::split_tail(b"null\n\0VCBLOBS\0ok"), (b"null".as_slice(), b"ok".as_slice()));
    Ok(())
}

#[test]
fn image_keys_across_write_boundaries_and_escaped_strings() -> Result {
    let json = br#"[{"key" : "a\"b"}, {"text":"\"key\":\"ignore\""}, {"\u006Bey":"\u0063"}, {"key": {"key":"z"}}, {"key":null}]"#;
    for width in 1..=json.len() {
        let mut scan = KeyScan::new(Vec::new());
        for part in json.chunks(width) {
            scan.write_all(part)?;
        }
        assert_eq!(scan.inner, json);
        assert_eq!(scan.keys, ["a\"b", "c", "z"].into_iter().map(String::from).collect());
    }
    Ok(())
}
