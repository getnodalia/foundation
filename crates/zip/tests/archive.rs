//! Public contract and cross-implementation fixtures for document archives.
use std::borrow::Cow;

use nodalia_zip::{Archive, Compression, Error, Limits, SeekArchive, Writer, check_entry_count};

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
    assert!(matches!(a.read("café.xml", 9), Err(Error::EntryTooLarge { limit: 9, .. })));
    assert!(matches!(a.read("café.xml", u64::MAX), Err(Error::BudgetSpent { remaining: 4, .. })));
    assert!(matches!(a.read_head("café.xml", 5), Err(Error::BudgetSpent { remaining: 4, .. })));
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
    let mut disk = SeekArchive::open(std::io::Cursor::new(&data), 1)?;
    assert_eq!(disk.read("dato.xml", 1040)?, Some(b"<t>abc123</t>".repeat(80)));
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
fn a_short_tail_after_the_archive_is_skipped() -> Result<(), Error> {
    let mut data = pack()?;
    data.push(b'\n');
    assert_eq!(Archive::open(&data, LIMITS)?.read("mimetype", 8)?, pack().and_then(|p| Archive::open(&p, LIMITS)?.read("mimetype", 8))?);
    assert!(SeekArchive::open(std::io::Cursor::new(&data), 8)?.read("mimetype", 8)?.is_some());
    data.resize(data.len() + 4096, 0);
    assert!(Archive::open(&data, LIMITS).is_err());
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
    let mut disk = SeekArchive::open(std::io::Cursor::new(&bytes), 65536)?;
    assert_eq!(disk.read("65535", 1)?.as_deref(), Some(&b"x"[..]));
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

#[test]
fn indexed_entries_and_overlapping_local_spans() -> Result<(), Error> {
    let mut w = Writer::new();
    w.add("a/", b"", Compression::Stored)?;
    w.add("a/b", b"ok", Compression::Stored)?;
    let mut data = w.finish()?;
    let a = Archive::open(&data, LIMITS)?;
    assert_eq!(a.len(), 2);
    assert_eq!(a.entry_name(1)?.as_deref(), Some("a/b"));
    assert_eq!(a.entry_is_dir(0)?, Some(true));
    assert_eq!(a.entry_is_dir(1)?, Some(false));
    assert_eq!(a.entry_is_dir(2)?, None);
    assert!(!a.has_overlapping_files()?);
    assert_eq!(a.budget().used(), 0);
    let central = 32 + 33 + 2;
    for offset in [18, 22, central + 20, central + 24] {
        data[offset] = 1;
    }
    assert!(Archive::open(&data, LIMITS)?.has_overlapping_files()?);
    Ok(())
}

#[test]
fn streaming_is_atomic_and_independent_of_chunking() -> Result<(), Error> {
    let block = 256 << 10;
    let input = b"abcd".repeat(block / 2 + 1);
    for method in [Compression::Stored, Compression::Deflated, Compression::Level(0)] {
        let mut reference = Writer::new();
        let mut streamed = Writer::new();
        for (i, len) in [0, block, input.len()].into_iter().enumerate() {
            let name = i.to_string();
            let bytes = &input[..len];
            reference.add(&name, bytes, method)?;
            let failed = streamed.add_with(&name, method, |out| {
                out.write_all(bytes)?;
                Err(std::io::Error::other("cancelled"))
            });
            assert!(failed.is_err());
            streamed.add_with(&name, method, |out| {
                for part in bytes.chunks(257) {
                    out.write_all(part)?;
                    out.flush()?;
                }
                Ok(())
            })?;
        }
        let bytes = streamed.finish()?;
        assert_eq!(bytes, reference.finish()?);
        assert_eq!(Archive::open(&bytes, LIMITS)?.read("2", u64::MAX)?.as_deref(), Some(input.as_slice()));
    }
    Ok(())
}

#[test]
fn choose_codes_including_dynamic_header_cost() -> Result<(), Error> {
    let mut state = 1u32;
    let noise = (0..8192)
        .map(|_| {
            state = state.wrapping_mul(1664525).wrapping_add(1013904223);
            (state >> 24) as u8
        })
        .collect();
    for (input, kind) in [(noise, 0), (b"abc".to_vec(), 1), (b"slide".repeat(9000), 2)] {
        let mut w = Writer::new();
        w.add("m", &input, Compression::Deflated)?;
        let bytes = w.finish()?;
        assert_eq!((bytes[31] >> 1) & 3, kind);
        assert_eq!(Archive::open(&bytes, LIMITS)?.read("m", u64::MAX)?, Some(input));
    }
    Ok(())
}

#[test]
fn disk_index_and_preview_skip_the_document_body() -> Result<(), Error> {
    use std::io::{Cursor, Read, Seek, SeekFrom};

    struct Counted<'a>(Cursor<Vec<u8>>, &'a std::cell::Cell<usize>);

    impl Read for Counted<'_> {
        fn read(&mut self, to: &mut [u8]) -> std::io::Result<usize> {
            let n = self.0.read(to)?;
            self.1.set(self.1.get() + n);
            Ok(n)
        }
    }

    impl Seek for Counted<'_> {
        fn seek(&mut self, pos: SeekFrom) -> std::io::Result<u64> {
            self.0.seek(pos)
        }
    }

    let mut writer = Writer::new();
    writer.add("document", &vec![23; 2 << 20], Compression::Stored)?;
    writer.add("preview", &b"png".repeat(300), Compression::Deflated)?;
    let mut data = vec![0x31; 17];
    data.extend(writer.finish()?);
    let read = std::cell::Cell::new(0);
    let mut disk = SeekArchive::open(Counted(Cursor::new(data), &read), 2)?;
    assert_eq!(disk.names(), ["document", "preview"]);
    let after_open = read.get();
    assert!(matches!(disk.read("document", 1024), Err(Error::EntryTooLarge { .. })));
    assert_eq!(disk.read("missing", 0)?, None);
    assert_eq!(read.get(), after_open);
    assert_eq!(disk.read("preview", 900)?, Some(b"png".repeat(300)));
    assert!(read.get() < 70_000);
    Ok(())
}

#[test]
fn disk_rejects_bad_counts_headers_and_crc() -> Result<(), Error> {
    use std::io::Cursor;

    let mut bytes = pack()?;
    assert!(matches!(SeekArchive::open(Cursor::new(&bytes), 2), Err(Error::TooManyEntries { .. })));
    bytes[38] ^= 1;
    let mut disk = SeekArchive::open(Cursor::new(&bytes), 3)?;
    assert!(disk.read("mimetype", 8).is_err());
    assert_eq!(disk.read("empty", 0)?, Some(Vec::new()));
    bytes[38] ^= 1;
    bytes[30] ^= 1;
    assert!(SeekArchive::open(Cursor::new(bytes), 3)?.read("mimetype", 8).is_err());
    Ok(())
}

#[test]
fn format_specific_duplicate_rules_keep_one_part_and_count_all_records() -> Result<(), Error> {
    use nodalia_zip::DuplicatePolicy::{Last, Reject};

    let mut w = Writer::new();
    w.add("a", b"first", Compression::Stored)?;
    w.add("b", b"second", Compression::Deflated)?;
    let mut data = w.finish()?;
    // Rename the second local and central records without changing the CRC.
    data[36 + 30] = b'a';
    let index = data.len() - 23;
    data[index] = b'a';
    let limits = Limits { max_entries: 2, max_total_bytes: 6 };
    let mut first = Archive::open(&data, limits)?;
    assert_eq!(first.read("a", 6)?.as_deref(), Some(&b"first"[..]));
    assert!(Archive::open_with_policy(&data, limits, Reject).is_err());
    let mut last = Archive::open_with_policy(&data, limits, Last)?;
    assert!(last.has_duplicate_names());
    assert_eq!(last.len(), 1);
    assert_eq!(last.declared_size("a"), Some(6));
    assert_eq!(last.read("a", 6)?.as_deref(), Some(&b"second"[..]));
    assert_eq!(last.budget().remaining(), 0);
    let tiny = Limits { max_entries: 1, ..limits };
    assert!(matches!(Archive::open_with_policy(&data, tiny, Last), Err(Error::TooManyEntries { .. })));
    Ok(())
}
