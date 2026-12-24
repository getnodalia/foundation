# nodalia-xml

XML for hostile input: an owned element tree, streaming of repeated elements, a pull reader,
escaping, two writers and a small DTD checker. No DTD is processed and no entity is expanded while
reading. The reader never recurses and every dimension of a document is limited. It has its own
tokenizer; the dependencies are `memchr` and `serde`. Native and wasm.

## Performance

`cargo bench` in `rewrites/xml/`. "Before" is the baseline recorded for the previous crate on a
shared 4-core Xeon at 2.10 GHz with rustc 1.97.0; it was not run again beside this one. The new
figures are from the same kind of machine with other builds running, so read differences under
about 20% as noise.

| Benchmark | Before | 1.0.0 |
|---|---|---|
| parse, spreadsheet-like (4.5 MB) | 118 ms | 78 ms |
| parse, document body | 18.1 ms | 8.5 ms |
| parse, SVG-like | 2.83 ms | 1.0 ms |
| parse sheet, `Local` names | 116 ms | 80 ms |
| parse sheet, strict | 154 ms | 82 ms |
| parse sheet, canonical names | 156 ms | 83 ms |
| streaming rows of the sheet | 74.6 ms | 38 ms |
| pull events of the sheet | 57.9 ms (78 MB/s) | 33 ms (138 MB/s) |
| `first_start`, sheet | 371 ns | 270 ns |
| `to_utf8`, UTF-16 body | 2.78 ms | 0.69 ms |
| write sheet / pretty | 22.9 ms / 35.1 ms | 12 to 16 ms / 18 ms |
| walk, deep text | 3.6 ms | 3.0 ms |
| `esc` / `esc_attr` | 392 / 474 MB/s | 1.13 GB/s / 784 MB/s |

Targets that are not met:

- **Sheet parse under 60 ms.** It takes about 78 ms. Cloning and dropping the finished tree alone
  takes about as long on the same machine: the cost is the one allocation per name, value and list
  that `El` requires, which no parser can avoid without changing `El`.
- **Events at 150 MB/s.** About 120 to 140, again mostly the `String`s every `Event` owns.
- **Escaping at 1 GB/s** holds for `esc`, not for `esc_attr` on text dense in quotes and line ends.

Strict and canonical reads are within 7% of the plain one (target 15%).

## Differences from the previous crate

Deliberate:

- `Doctype::RejectInternalSubset` accepts a `[` inside a quoted identifier; it was refused.
- `dtd::validate` stops listing after 1000 problems (or 4 MiB of them), and content too costly to
  match is reported once as "`X` is too large to check against the DTD".

Choices where the behaviour was not specified, so they may differ:

- A tag without a name (`<>`, `< a>`) is skipped by a lenient read and refused by a strict one.
- A `<!` that starts no comment, CDATA section or DOCTYPE is a syntax error.
- Nothing inside an element handed out by `parse_streaming` is split off again.
- The pull reader reads to the end of the input even when lenient, reports text outside the root,
  and counts `max_attrs_total`.
- A `Tag` dropped without `open`, `empty` or `text` writes nothing.
- `Writer::pi` writes nothing if the data holds `?>`.
- The method of `Pat` is `matches`.

## Known weakness

Dropping, cloning, comparing and `Debug` of `El` recurse, so a tree built in code some hundred
thousand levels deep overflows the stack there. Parsed trees are bounded by `Limits::max_depth`,
unless the caller raises it far. A `Drop` without recursion would stop callers moving fields out of
an `El`, which changes the API, so it has not been done.

## Tests

`cargo test` here and in `rewrites/xml/`.
