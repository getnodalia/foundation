# DEFLATE encoder

The encoder emits raw RFC 1951 blocks into an append-only byte buffer. ZIP
and gzip supply their own headers, trailers and checksums. Drain complete
bytes after each push when writing to a file. The encoder retains partial
bits and one block of input. Finish once to emit the final flag and pad the
last byte.

Effort zero stores bytes. Efforts one through nine use a bounded 32 KiB match
search and select between stored, fixed and dynamic coding. Calling set_level
may close the previous block but keeps the bit stream continuous. Calling
sync also closes a partial byte at a valid block boundary. Neither starts a
new member.
