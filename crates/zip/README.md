# ZIP for in-memory documents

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
  Formats with unique parts should reject duplicates. Names are data, never paths
  for filesystem extraction.
- Store and DEFLATE methods, UTF-8 and CP437 names, Unicode path fields, data
  descriptors via the central directory, ZIP64 sizes and offsets. Full reads check
  the local header, size and CRC. A prefix is for identification only. Stored data
  can be borrowed through read_cow. Each successful read spends its output size.
  Charge failed work explicitly when the calling format has a work limit.
- Deterministic output, fixed timestamps, insertion order, ZIP64 end records and
  a bounded LZ77 search over a 32 KiB window. Fixed Huffman codes with a raw-block
  fallback for incompressible data. Compression ratio can differ from dynamic
  Huffman encoders. Effort levels are local to this encoder.
- Excludes encryption, split volumes, central directory signatures and codecs
  other than Store and DEFLATE. The separate legacy preflight API is outside
  this document consumer contract. Keep consumers needing it on their old pin.

Run cargo test -p nodalia-zip --all-features in the crates workspace. Tests include
a synthetic non-seekable Python zipfile stream and a 65,536-entry ZIP64 archive.
