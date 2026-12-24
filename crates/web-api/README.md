# nodalia-web-api

Gives a web build of an app a JavaScript object, `window.<app>`, through which an agent or a host
page calls the same commands the desktop control channel offers. `methods` and `reply` build
everywhere; `page` only on `wasm32`. It does not use `web-sys` and works under Node too.

Behaviour that is stricter than it has to be: a method or command name that is not a string rejects
the call.

## Performance

`cargo bench` and `cargo test --release --target wasm32-unknown-unknown --test timing --
--nocapture` in `rewrites/web-api/`. "Before" is the baseline recorded for the previous crate on a
shared 4-core Xeon at 2.10 GHz with rustc 1.97.0; it was not run again beside this one.

| Benchmark | Before | 1.0.0 |
|---|---|---|
| clone a 4 MiB reply (the floor) | 320 us | 332 us |
| `screenshot_data` on a 4 MiB reply | 1.34 ms | 1.37 ms |
| round trip, small parameters (Node) | 22.4 us | 18.4 us |
| round trip, 1 MiB of parameters (Node) | 4240 us | 2120 us |

Two targets are not met. `screenshot_data` is no faster: the image stays under its original name as
well as under `data`, so one copy of it is needed, and the time above the clone is mostly the
allocator returning and faulting in two large blocks. The 1 MiB round trip is just over the 2 ms
aimed for.

## Tests

`cargo test` here and in `rewrites/web-api/`; the browser half with
`cargo test --target wasm32-unknown-unknown` (Node, and `wasm-bindgen-cli` at the version of
`wasm-bindgen` in `Cargo.lock`).
