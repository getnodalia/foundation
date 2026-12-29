# Streaming gzip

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

## Reading

Use `GzDecoder::new` with a reader positioned at the gzip header. It handles
one member and ignores any subsequent members. Limit expanded input at the
document boundary with `Read::take`. Read to EOF to validate the CRC and
size. A prefix cannot establish integrity. The reader keeps a 32 KiB history
window plus a 32 KiB batch and at most 257 pending match bytes. Optional
metadata is consumed incrementally. No allocation uses ISIZE.

For framed records such as an image tile, read the expected bytes and call
`finish_exact` on a decoder whose source is bounded to that record. This
checks for excess output, verifies the trailer and rejects any extra bytes,
including a second gzip member. For SVGZ, `nodalia_inflate::read_gzip_members`
accepts concatenated members with one cumulative size limit. Do not pass an
open-ended connection to a check that requires end of input.
