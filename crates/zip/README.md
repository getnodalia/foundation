# ZIP for document buffers and seekable files

Independent implementation of the single-disk subset of [APPNOTE](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
and [RFC 1951](https://www.rfc-editor.org/rfc/rfc1951). The public API follows the
documented archive contract and the OPC and Celdas call sites. Uses Foundation's
code pages, CRC and inflater. No platform codecs or external archive libraries.

- Before choosing a format, probe_entry_count can reject oversized directories
  even on a prefixed container. Non-ZIP data may pass that count check. Only
  Archive::open validates a directory. For ODF signatures, matches_mimetype
  verifies exactly one matching member within a signature-sized byte budget.
- Open with explicit entry and cumulative output limits. The footer and ZIP64 count
  are checked before indexing. Clones share an immutable index and carry separate
  allowances. Duplicate names are reported, with the first name used for lookup.
  Use open_with_policy and DuplicatePolicy::Reject for unique names or
  DuplicatePolicy::Last for historical readers such as native Lámina.
  All records count toward the cap in every mode. Names are data, never paths
  for filesystem extraction.
- Store and DEFLATE methods, UTF-8 and CP437 names, Unicode path fields, data
  descriptors via the central directory, ZIP64 sizes and offsets. Full reads check
  the local header, size and CRC. A prefix is for identification only. Stored data
  can be borrowed through read_cow. Each successful read spends its output size.
  Charge failed work explicitly when the calling format has a work limit.
- Deterministic output, fixed timestamps, insertion order, ZIP64 end records and
  a bounded LZ77 search over a 32 KiB window. The encoder compares stored and
  fixed codes, also considering dynamic Huffman trees including their headers
  for blocks of 256 bytes or more. Effort levels are local to this encoder.
- Writer::add_with accepts a producer writing to std::io::Write. It retains
  at most 256 KiB of input between writes plus match and coding workspace.
  The output archive stays in memory. A failed producer can retry the same
  member. Splitting a write does not affect output bytes.
- For dotLottie, check has_duplicate_names and has_overlapping_files before
  enumerating indexed names. The overlap check validates local spans without
  expanding any content. Individual and aggregate read limits are distinct.
- SeekArchive opens a Read + Seek source with a capped tail read, entry
  limit and 128 MiB directory limit. It rejects duplicate names, reads local
  headers on demand and streams compressed bytes through a bounded reader.
  A read limit applies per member. The caller manages cumulative budgets.
- Excludes encryption, split volumes, central directory signatures and codecs
  other than Store and DEFLATE. The separate legacy preflight API is outside
  this document consumer contract. Keep consumers needing it on their old pin.

Run cargo test -p nodalia-zip --all-features in the crates workspace. Tests include
a synthetic non-seekable Python zipfile stream and a 65,536-entry ZIP64 archive.

For the bidirectional Python compatibility test, run these from crates:

```sh
cargo build --locked --release -p nodalia-zip --example repack
python3 zip/tests/interop.py target/release/examples/repack
```

The Python standard library supplies the original archive and verifies each
decoded part, its CRC, name, order and method at all ten levels. The probe
uses synthetic inputs, writes no extracted files and requires no production
dependency. The size report describes only these examples.
