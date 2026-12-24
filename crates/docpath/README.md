# nodalia-docpath

Turns a link stored inside a document (a linked image, a data source, a font file) into a local
path, and refuses links that would make the computer talk to another machine or to a device. The
link comes from a stranger's file. No dependencies; the standard library only.

```rust
let path = nodalia_docpath::resolve("img/a.png", Some(document))?;
```

`resolve`, `resolve_absolute`, `classify` and `is_local`; the crate documentation says what each
accepts. Everything is lexical, so this is not a sandbox: mapped drives, symbolic links and
junctions are invisible to it. The rules for colons are the only ones that differ by platform; the
Windows ones have been compiled but not run on Windows.

## Performance

`cargo bench` in `rewrites/docpath/`. "Before" is the baseline recorded for the previous crate on a
shared 4-core Xeon at 2.10 GHz with rustc 1.97.0; it was not run again beside this one.

| Benchmark | Before | 1.0.0 |
|---|---|---|
| resolve, 8 typical links | 5.1 us | 1.65 us |
| resolve_absolute, relative link | 550 to 580 ns | 185 ns |
| classify, drive path | 420 ns | 135 ns |
| resolve, 256 KiB path | 4.2 ms | 0.87 ms |

A link that is not a `file:` URL costs one allocation: the result.

## Tests

`cargo test` here, and the black-box tests in `rewrites/docpath/`.
