# AGENTS.md — rules for every agent and contributor

Engineering rules for every Nodalia repository: [getnodalia/foundation](https://github.com/getnodalia/foundation)
([engineering](https://github.com/getnodalia/foundation/blob/main/standards/engineering.md),
[CI](https://github.com/getnodalia/foundation/blob/main/standards/ci.md),
[security](https://github.com/getnodalia/foundation/blob/main/standards/security.md),
[dependencies and licences](https://github.com/getnodalia/foundation/blob/main/standards/dependencies.md),
[release](https://github.com/getnodalia/foundation/blob/main/standards/release.md),
[NDL](https://github.com/getnodalia/foundation/blob/main/standards/ndl.md)).

## What this is

The `nodalia/enterprise` branch of getnodalia/foundation: hand-written Rust crates shared by
Ágora, Hito and the other enterprise apps. See `README.md` for the crates and `status/enterprise-infrastructure.md` on `main` for the design.

## Rules

- Never crash: no `unwrap`, `expect`, `panic!`, `todo!`, `unimplemented!`, `unreachable!` or `unsafe` outside tests (workspace lints, `-D warnings`). Input from outside is hostile: bound sizes, return errors.
- A crate never depends on an app, and no two crates here depend on each other in a cycle.
- Cryptography comes from maintained libraries; never write a primitive here.
- Every behaviour has a test that fails without it. Say in `README.md` what has not been verified.
- Dependencies stay inside Foundation's licence allowlist.
- Pin every GitHub Action and reusable workflow to a full commit SHA, with the least permissions.
- Changes go through a pull request into `nodalia/enterprise`.

## Build and test

```bash
cargo fmt --all -- --check && cargo clippy --workspace --all-targets --locked -- -D warnings && cargo test --workspace --locked
```
