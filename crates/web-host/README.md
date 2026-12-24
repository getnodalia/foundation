# nodalia-web-host

The message bridge between a web build of an app and the page that embeds it. The host gives the
app a file; the app reports unsaved changes and hands saved bytes back. This is a wire contract:
host pages depend on the exact names. Native builds have the pure parts; `web` is for `wasm32`.

Fields of a received message are read as properties, and a message with a missing or wrong field is
ignored. A handler is never re-entered.

## Performance

`cargo bench` and `cargo test --release --target wasm32-unknown-unknown --test timing --
--nocapture` in `rewrites/web-host/`. "Before" is the baseline recorded for the previous crate on a
shared 4-core Xeon at 2.10 GHz with rustc 1.97.0; it was not run again beside this one. The browser
timings (Node) were taken with other builds running and vary a lot with load.

| Benchmark | Before | 1.0.0 |
|---|---|---|
| parse an `open` type | 4.8 ns | 4.9 ns |
| parse another app's type | 4.4 ns | 4.9 ns |
| `Mode::detect`, long query | 35.6 ns | 35 ns |
| `file_name`, plain | 178 ns | 100 ns |
| `file_name`, 128 KiB hostile name | 125 us | 36 us |
| deliver `open` with a 1 MiB view | 5.05 us | 5.0 to 6.3 us |
| `post_dirty`, toggling | 1.55 us | 1.6 to 2.9 us |
| `post_save`, 8 MiB | 1633 us | 1600 to 2300 us |

The three browser timings are not shown to be as fast as before: their best runs are at the old
figure and the others are above it.

## Tests

`cargo test` here and in `rewrites/web-host/`; the browser half with
`cargo test --target wasm32-unknown-unknown` there (Node, and `wasm-bindgen-cli` at the version of
`wasm-bindgen` in `Cargo.lock`).
