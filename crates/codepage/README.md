# nodalia-codepage

Decodes single-byte legacy code pages (Windows, DOS/OEM, Mac Roman, the Symbol convention) one byte
at a time, and maps RTF charset numbers to code pages. Multibyte pages are only named. No
dependencies; every function is total.

New in 1.0.0: `decode` and `decode_into` decode a whole slice, with the same result as
`code_page_byte` on every byte.

## Performance

`cargo bench` in `rewrites/codepage/`, 1 MiB of random bytes collected into a `String`, one call per
byte. "Before" is the baseline recorded for the previous crate on a shared 4-core Xeon at 2.10 GHz
with rustc 1.97.0; it was not run again beside this one.

| Case | Before | 1.0.0 |
|---|---|---|
| Windows, Mac and OEM pages, ASCII | 356 to 369 MB/s | 560 to 715 MB/s |
| Windows, Mac and OEM pages, mixed | 90 to 103 MB/s | 100 to 130 MB/s |
| `cp1252`, mixed | 114 MB/s | 100 to 130 MB/s |
| indexing a `dos_upper` table | 2928 MB/s | 2300 to 2900 MB/s (same code, machine noise) |

The target of 1 GB/s for mixed text is not met through this benchmark: every page is now one table
lookup, but collecting random ASCII and non-ASCII characters into a `String` costs more than the
lookup (collecting the bytes unchanged runs at about 155 MB/s on the same input). `cp1252` shows no
gain.

`decode`, measured apart from that benchmark: 9 GB/s on ASCII, 1.3 GB/s on Western prose with an
accented letter every few dozen bytes, and 0.12 GB/s on random bytes.

## Data

`python3 -I tools/generate.py`, then `cargo fmt`, writes `src/dos.rs` and `src/windows.rs`. See `NOTICE` and
`LICENSE-UNICODE`.

## Tests

`cargo test` here, and the black-box tests in `rewrites/codepage/`, which compare every table with
`encoding_rs` and `oem_cp`.
