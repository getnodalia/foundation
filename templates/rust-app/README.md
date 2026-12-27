# Start a Rust app

Run the generator from the parent directory of your Foundation checkout with Python 3.11+ and use Rust 1.95+ to build the result.
Choose a single name in the current directory. Paths are rejected. Generation writes only there, works offline and
refuses an existing file or directory. The folder name becomes the binary name.

```sh
python3 foundation/scripts/new_app.py mapa
cd mapa
cargo test --workspace
printf 'uno\n\ndos\n' | cargo run --locked --quiet
```

This prints `2`. The example counts non-blank UTF-8 lines and has no external dependencies.

## Documents example

From the same parent directory, create a second app that combines two independent libraries.

```sh
python3 foundation/scripts/new_app.py mapa-local --documents
cd mapa-local
cargo test --workspace
printf 'caf\351.jpg\nhttps://example.org/a\n' | cargo run --locked --quiet
```

This prints `1`. The first build fetches Foundation at a fixed revision. The core decodes a
Windows-1252 list with `nodalia-codepage` and counts local references with `nodalia-docpath`.
It never opens the referenced files. Classification is lexical. Opening a file also requires an
explicit document location, a host access policy and checks appropriate to the file system.

## Extend the workspace

- Put domain logic and tests in `crates/core`. Both examples enforce a 1 MiB input budget.
- Keep I/O in `apps/cli`. To add a desktop front end, register a new member under `apps/` and
  inherit `app-core.workspace = true`. The core stays independent of the interface.
- Register a new [shared library](../../standards/shared-libraries.md) once in
  `[workspace.dependencies]` and enable it only in the members using it.
- Run `cargo fmt --all --check`, `cargo clippy --workspace --all-targets --locked -- -D warnings`
  and `cargo test --workspace --locked` after the initial build. Commit the generated lockfile.

The starter leaves the repository, license, CI and release configuration to the project owner.
It creates no remote resources. Run `python3 -m unittest scripts.test_new_app` from Foundation
to check the generator, then run both examples above when changing templates.
