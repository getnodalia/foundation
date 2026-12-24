# nodalia-fonts-build

Lets an app's `build.rs` embed or serve fonts from an optional local checkout of the Nodalia font
repository, without that repository being a Cargo dependency. Also holds the two face types the
app uses at run time and `coverage`, a compact "which characters does this font map" set.

```rust,no_run
// build.rs
nodalia_fonts_build::Embed::new().scripts(&["Arab"]).write("fonts.rs")?;
# Ok::<(), nodalia_fonts_build::Error>(())
```

`NODALIA_FONTS_DIR` names the checkout; without it the table is empty and the app still builds.
`NODALIA_FONTS_REQUIRED=1` makes that an error.

| Feature | Adds | Dependencies |
|---|---|---|
| (none) | everything but cutting | none |
| `subset` | `Embed::subset_to` | `skera`, `skrifa`, `sha2` |

## Behaviour worth knowing

- `coverage::encode` puts an index in front of sets of more than 32 ranges, so `contains` reads a
  few ranges instead of all of them. The bytes are only meant for `contains` of the same version.
- A served copy keeps its source's modification time. It is taken as unchanged when its size and
  that time match and (on Unix) the source has not changed since the copy was written; otherwise
  the bytes are compared. Times in 1970, which some stores give every file, are not trusted.
- A catalog or `check_text` file that cannot be read fails the build, required or not.
- A font the subsetter cannot handle, including one that makes it panic, is `Error::Subset`.
- With `subset_to`, interface faces are cut even if the catalogs have no character from U+2E80
  up; they then hold the punctuation, kana and full-width blocks only.

## Performance

`rewrites/fonts-build/benches/fonts.rs`, on a shared 4-core 2.1 GHz Xeon VM, rustc 1.97.0. "Before"
is the old crate's figure recorded in its specification on the same kind of machine; it was not
run again. The new figures were taken with other builds running (load about 6).

| Benchmark | Before | After |
|---|---|---|
| `parse_manifest`, 500 faces | 385 us | 308 us |
| `coverage::of_face`, 12 000 groups | 851 us | 32 us |
| `coverage::contains`, last of 3000 ranges | 5.1 us | 63 ns |
| `Embed::write`, 500 faces over 100 files | 3.07 ms | 1.53 ms |
| `serve`, nothing changed, 100 files of 256 KiB | 34.2 ms | 4.1 ms |
| encoded size of 3000 ranges | 6002 bytes | 6571 bytes |

The one thing that got worse is the encoded size: the index costs about 10 %.
Cutting faces has no benchmark.

## Tests

`cargo test --all-features` here, and the black-box tests in `rewrites/fonts-build`. The crate builds for
`wasm32-unknown-unknown` with and without the feature; the tests run natively.
