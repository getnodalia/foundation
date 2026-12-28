//! Public contract and cross-implementation fixtures for document archives.
use std::borrow::Cow;

use nodalia_zip::{Archive, Compression, Error, Limits, Writer, check_entry_count};

const LIMITS: Limits = Limits { max_entries: 100, max_total_bytes: 8 << 20 };

fn pack() -> Result<Vec<u8>, Error> {
    let mut w = Writer::new();
    w.add("mimetype", b"text/foo", Compression::Stored)?;
    w.add("café.xml", &b"x<a/>".repeat(9000), Compression::Deflated)?;
    w.add("empty", b"", Compression::Deflated)?;
    w.finish()
}

#[test]
fn borrow_stored_parts_and_charge_only_completed_reads() -> Result<(), Error> {
    let bytes = pack()?;
    assert_eq!(pack()?, bytes);
    let mut a = Archive::open(&bytes, Limits { max_entries: 3, max_total_bytes: 12 })?;
    assert_eq!(a.names().collect::<Vec<_>>(), ["mimetype", "café.xml", "empty"]);
    assert!(!a.has_duplicate_names());
    assert_eq!(a.read("other", 0)?, None);
    assert_eq!(a.declared_size("café.xml"), Some(45000));
    assert!(a.compressed_size("café.xml").is_some_and(|s| s < 600));
    assert!(matches!(a.read_cow("mimetype", 8)?, Some(Cow::Borrowed(v)) if v == b"text/foo"));
    let mut clone = a.clone();
    assert!(matches!(a.read("café.xml", u64::MAX), Err(Error::Limit)));
    assert_eq!(a.read_head("café.xml", 4)?.as_deref(), Some(&b"x<a/"[..]));
    assert_eq!(a.budget().remaining(), 0);
    assert_eq!(clone.budget().used(), 8);
    assert!(clone.budget_mut().charge(u64::MAX).is_err());
    assert_eq!(clone.budget().remaining(), 4);
    assert_eq!(a.read("empty", 0)?, Some(Vec::new()));
    Ok(())
}

#[test]
fn independent_streaming_writer_with_zip64_local_header() -> Result<(), Box<dyn std::error::Error>> {
    // Python zipfile, non-seekable BytesIO, force_zip64=True. The sizes are in
    // the directory and a trailing descriptor, not in the local header.
    let hex = concat!(
        "504b03042d00080008000000210000000000ffffffffffffffff080014006461746f2e786d6c0100100000000000000000000000000000000000",
        "b329b14b4c4a363432b6d12fb1b319e58c72463923990300504b070877206f4a18000000000000001004000000000000",
        "504b01022d032d00080008000000210077206f4a18000000100400000800000000000000000000008001000000006461746f2e786d6c",
        "504b05060000000001000100360000006a0000000300656e64"
    );
    let data: Vec<u8> = (0..hex.len()).step_by(2).map(|i| u8::from_str_radix(&hex[i..i + 2], 16)).collect::<Result<_, _>>()?;
    let mut a = Archive::open(&data, LIMITS)?;
    assert_eq!(a.read("dato.xml", 1040)?, Some(b"<t>abc123</t>".repeat(80)));
    Ok(())
}

#[test]
fn bounded_counts_and_unambiguous_end() -> Result<(), Error> {
    let mut data = pack()?;
    assert!(matches!(check_entry_count(&data, 2), Err(Error::TooManyEntries { declared: 3, limit: 2 })));
    for end in 0..data.len() {
        assert!(Archive::open(&data[..end], LIMITS).is_err());
    }
    let footer = data.len() - 22;
    data[footer + 20] = 22;
    data.extend_from_slice(&Writer::new().finish()?);
    assert!(matches!(Archive::open(&data, LIMITS), Err(Error::TooManyEndRecords(2))));
    Ok(())
}

#[test]
fn a_bad_member_does_not_spend_the_allowance_or_hide_the_rest() -> Result<(), Error> {
    let mut data = pack()?;
    data[38] ^= 1;
    let mut a = Archive::open(&data, LIMITS)?;
    assert!(a.read("mimetype", 8).is_err());
    assert_eq!(a.budget().used(), 0);
    assert_eq!(a.read("café.xml", 45000)?, Some(b"x<a/>".repeat(9000)));
    data[30] ^= 4;
    assert!(Archive::open(&data, LIMITS)?.read_head("mimetype", 1).is_err());
    Ok(())
}

#[test]
fn reject_duplicate_writes_and_report_repeated_names_on_read() -> Result<(), Error> {
    let mut w = Writer::new();
    w.add("a", b"first", Compression::Stored)?;
    assert!(w.add("a", b"second", Compression::Deflated).is_err());
    assert!(w.add("b", b"bad", Compression::Level(10)).is_err());
    w.add("b", b"second", Compression::Stored)?;
    let mut data = w.finish()?;
    let second = data.len() - 23;
    data[second] = b'a';
    let a = Archive::open(&data, LIMITS)?;
    assert!(a.has_duplicate_names());
    assert_eq!(a.names().count(), 1);
    Ok(())
}

#[test]
fn effort_levels_window_rollover_and_incompressible_blocks() -> Result<(), Error> {
    let mut state = 17u32;
    let noise: Vec<u8> = (0..131073)
        .map(|_| {
            state = state.wrapping_mul(1664525).wrapping_add(1013904223);
            (state >> 24) as u8
        })
        .collect();
    let mut mixed = noise[..32768].to_vec();
    mixed.extend_from_within(..);
    for n in 3..=258 {
        mixed.extend_from_slice(&noise[..n]);
        mixed.push(n as u8);
    }
    for source in [noise, mixed, vec![7; 70000], (0..=255).collect(), vec![0], vec![]] {
        for level in 0..=9 {
            let mut w = Writer::new();
            w.add("m", &source, Compression::Level(level))?;
            let data = w.finish()?;
            let mut zip = Archive::open(&data, LIMITS)?;
            assert_eq!(zip.read("m", source.len() as u64)?.as_deref(), Some(source.as_slice()));
        }
    }
    Ok(())
}

#[test]
fn zip64_threshold_and_count_checks() -> Result<(), Error> {
    let mut w = Writer::new();
    for n in 0..=u16::MAX {
        w.add(&n.to_string(), b"x", Compression::Stored)?;
    }
    let bytes = w.finish()?;
    assert!(matches!(check_entry_count(&bytes, 65535), Err(Error::TooManyEntries { declared: 65536, .. })));
    let mut a = Archive::open(&bytes, Limits { max_entries: 65536, max_total_bytes: 1 })?;
    assert_eq!(a.read("65535", 1)?.as_deref(), Some(&b"x"[..]));
    Ok(())
}

#[test]
fn format_probe_is_distinct_from_package_validation() -> Result<(), Error> {
    use nodalia_zip::{matches_mimetype, probe_entry_count};

    for input in [b"".as_slice(), b"plain text", b"PK\x05\x06"] {
        probe_entry_count(input, 0)?;
        assert!(Archive::open(input, LIMITS).is_err());
    }
    let bytes = pack()?;
    assert!(matches_mimetype(&bytes, b"text/foo", 3));
    assert!(!matches_mimetype(&bytes, b"text/fo", 3));
    assert!(!matches_mimetype(&bytes, b"text/foo", 2));
    assert!(matches!(probe_entry_count(&bytes, 2), Err(Error::TooManyEntries { declared: 3, .. })));
    let zip = Archive::open(&bytes, LIMITS)?;
    assert!(zip.contains("café.xml"));
    assert!(!zip.contains("other"));
    assert_eq!(zip.budget().used(), 0);
    Ok(())
}

#[cfg(feature = "test-support")]
#[test]
fn probe_handles_displaced_and_partially_marked_zip64() -> Result<(), Error> {
    use nodalia_zip::{probe_entry_count, zip64_entry_count_sample};

    let mut data = vec![0x31; 51];
    data.extend_from_slice(&zip64_entry_count_sample(17));
    let end = data.len() - 22;
    data[end + 8..end + 12].copy_from_slice(&[1, 0, 1, 0]);
    data[end + 12..end + 16].fill(0xff);
    probe_entry_count(&data, 17)?;
    assert!(matches!(probe_entry_count(&data, 16), Err(Error::TooManyEntries { declared: 17, .. })));
    Ok(())
}
