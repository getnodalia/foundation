# Streaming gzip output

The writer emits one RFC 1952 member with a fixed header, CRC-32 and ISIZE.
The DEFLATE encoder is shared with the document ZIP writer. Input may arrive
in any number of writes. A 256 KiB block limits how much input is held back.

Use `Gz::new` with a file or another writer. Switch to `packed(true)` before
a range that already contains compressed data such as a JPEG. Switch back
with `packed(false)` for JSON or other compressible data. A switch may write
a block. It preserves the running checksum and the count returned by `written`.

`flush` makes the prefix decodable and flushes the sink. It can change the
compressed representation. `finish` is required even for empty input. It
writes the final block and trailer, then flushes the sink. Discard a failed
stream. Dropping the writer does not attempt to repair or finalize it.

The crate only encodes. Readers retain their own decompressed size budgets.
