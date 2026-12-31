//! Package layout, identification, resource limits and failure behavior.

use std::borrow::Cow;
use std::collections::BTreeMap;

use nodalia_lamina_format::*;
use nodalia_zip::{Archive, Compression, Limits, Writer};

fn stored(entries: &[(&str, &[u8])]) -> std::result::Result<Vec<u8>, nodalia_zip::Error> {
    let mut zip = Writer::new();
    for &(name, data) in entries {
        zip.add(name, data, Compression::Stored)?;
    }
    zip.finish()
}

#[test]
fn deterministic_layout_and_compression() {
    let members = [
        Member { name: "media/14", content_type: "image/png", bytes: b"PNG" },
        Member { name: "chart-parts/0", content_type: "application/xml", bytes: b"<chart/>" },
    ];
    let bytes = write(&[1, 2], "author", &members).unwrap();
    assert_eq!(bytes, write(&[1, 2], "author", &members).unwrap());
    assert!(sniff(&bytes));
    let mut archive = Archive::open(&bytes, Limits { max_entries: 4, max_total_bytes: 4096 }).unwrap();
    assert_eq!(archive.names().collect::<Vec<_>>(), ["mimetype", "presentation.json", "media/14", "chart-parts/0"]);
    assert_eq!(archive.read_cow(MIMETYPE_ENTRY, 128).unwrap(), Some(Cow::Borrowed(MIMETYPE.as_bytes())));
    for (name, stored) in [(MIMETYPE_ENTRY, true), (MANIFEST_ENTRY, false), ("media/14", true), ("chart-parts/0", false)] {
        assert_eq!(matches!(archive.read_cow(name, 512).unwrap(), Some(Cow::Borrowed(_))), stored);
    }
    let (manifest, mut package) = Package::open_manifest::<Vec<i32>>(&bytes, MAX_MANIFEST).unwrap();
    assert_eq!(manifest, Manifest { format: "deckcraft".into(), version: 1, generator: "author".into(), presentation: vec![1, 2] });
    assert!(package.contains("chart-parts/0"));
    assert_eq!(package.read("chart-parts/0").unwrap(), b"<chart/>");
}

#[test]
fn write_failures_include_reserved_names_and_invalid_json_keys() {
    let member = Member { name: "media/1", content_type: "", bytes: b"" };
    assert!(matches!(write(&(), "", &[member, member]), Err(FormatError::Write(_))));
    for name in [MIMETYPE_ENTRY, MANIFEST_ENTRY, "", "invalid\0name"] {
        assert!(matches!(write(&(), "", &[Member { name, ..member }]), Err(FormatError::Write(_))));
    }
    let invalid = BTreeMap::from([((3, 5), "key")]);
    let failure = write(&invalid, "test", &[]).unwrap_err();
    assert!(matches!(failure, FormatError::Write(_)));
    assert!(failure.to_string().starts_with("write failed: "));
}

#[test]
fn trust_manifest_format_without_requiring_mimetype_or_known_version() {
    let envelope = br#"{"format":"deckcraft","version":27,"generator":"test","presentation":null}"#;
    let bytes = stored(&[(MANIFEST_ENTRY, envelope)]).unwrap();
    let max = envelope.len() as u64;
    assert!(!sniff(&bytes));
    assert_eq!(Package::open_manifest::<()>(&bytes, max).unwrap().0.version, 27);
    let oversize = Package::open_manifest::<()>(&bytes, max - 1).unwrap_err();
    assert_eq!(oversize.to_string(), "damaged file: presentation.json is too large");
    let other = stored(&[(MANIFEST_ENTRY, br#"{"format":"other","version":1,"generator":"","presentation":null}"#)]).unwrap();
    assert_eq!(Package::open_manifest::<()>(&other, max).unwrap_err(), FormatError::NotOurs("other".into()));
    assert_eq!(Package::open_manifest::<()>(&stored(&[]).unwrap(), max).unwrap_err().to_string(), "not a Lámina file: no presentation.json");
    assert!(matches!(Package::open(b"PK"), Err(FormatError::NotOurs(_))));
    assert!(matches!(Package::open_manifest::<()>(&stored(&[(MANIFEST_ENTRY, b"{")]).unwrap(), max), Err(FormatError::Damaged(_))));
}

#[test]
fn last_duplicate_record_supplies_size_and_data() {
    let mut bytes = stored(&[("media/a", b"first"), ("media/b", b"last")]).unwrap();
    // Replace both local and central names, keeping their lengths.
    for i in 0..bytes.len() {
        if bytes[i..].starts_with(b"media/b") {
            bytes[i + 6] = b'a';
        }
    }
    let mut package = Package::open(&bytes).unwrap();
    assert_eq!(package.declared_size("media/a"), Some(4));
    assert_eq!(package.declared_size("media/b"), None);
    assert_eq!(package.read("media/a").unwrap(), b"last");
}

#[test]
fn charge_accepted_sizes_even_on_corrupt_payload() {
    let mut bytes = stored(&[("bad", b"broken"), ("ok", b"good"), ("empty", b"")]).unwrap();
    let offset = bytes.windows(6).position(|v| v == b"broken").unwrap();
    bytes[offset] ^= 1;
    let mut package = Package::open(&bytes).unwrap();
    let mut left = 10;
    assert_eq!(package.read_charged("absent", &mut left).unwrap_err(), FormatError::Damaged("absent: specified file not found in archive".into()));
    assert_eq!(left, 10);
    let damaged = package.read_charged("bad", &mut left).unwrap_err();
    assert!(damaged.to_string().starts_with("damaged file: bad: "));
    assert_eq!(left, 4);
    assert_eq!(package.read_charged("bad", &mut left).unwrap_err(), FormatError::Damaged("bad is too large".into()));
    assert_eq!(left, 4);
    assert_eq!(package.read_charged("ok", &mut left).unwrap(), b"good");
    assert_eq!(left, 0);
    assert_eq!(package.read_charged("empty", &mut left).unwrap(), b"");
}

#[test]
fn oversize_directory_claim_is_rejected_before_decode() {
    let mut bytes = stored(&[("big", b"x")]).unwrap();
    let central = bytes.windows(4).position(|v| v == b"PK\x01\x02").unwrap();
    bytes[central + 24..central + 28].copy_from_slice(&((MAX_ENTRY + 1) as u32).to_le_bytes());
    let mut package = Package::open(&bytes).unwrap();
    let mut left = MAX_TOTAL_MEDIA;
    assert_eq!(package.read("big").unwrap_err(), FormatError::Damaged("big is too large".into()));
    assert_eq!(package.read_charged("big", &mut left).unwrap_err(), FormatError::Damaged("big is too large".into()));
    assert_eq!(left, MAX_TOTAL_MEDIA);
}

#[test]
fn signatures_are_bounded_by_start_offset() {
    for signature in [MIMETYPE, LEGACY_MIMETYPE] {
        let start = format!("PK{}{}", ".".repeat(197), signature);
        assert!(sniff(start.as_bytes()));
        assert!(!sniff(format!("PK.{}", &start[2..]).as_bytes()));
        assert!(!sniff(signature.as_bytes()));
        assert!(!sniff(&start.as_bytes()[..start.len() - 1]));
    }
    assert!(!sniff(b""));
}

#[test]
fn names_mime_and_budgets() {
    assert_eq!(media_entry(u32::MAX), "media/4294967295");
    for index in [0, 9, 10, usize::MAX] {
        assert!(is_chart_part_entry(&chart_part_entry(index)));
    }
    for suffix in ["", "+1", "-0", "00", "01", " 2", "1/2", "1.0", "３", "18446744073709551616"] {
        assert!(!is_chart_part_entry(&format!("chart-parts/{suffix}")));
    }
    assert!(!is_chart_part_entry("charts/1"));
    for ty in ["image/jpeg", "image/png; a", "video/avi", "audio/mpeg3", "audio/mp4", "application/gzip"] {
        assert!(is_compressed(ty));
    }
    for ty in ["", "Image/JPEG", "image/svg+xml", "audio/ogg", "x-ZIP"] {
        assert!(!is_compressed(ty));
    }
    const SMALL: Budget = Budget::media(1, 2);
    assert_eq!(SMALL, Budget { total: 1, items: 2, manifest: 256 << 20 });
    assert_eq!(Budget::default(), Budget::media(4 << 30, 100_000));
}
