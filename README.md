# Nodalia enterprise libraries

Shared Rust crates for Nodalia's enterprise apps (Ágora, Hito and the ones that follow). They live
on this branch of getnodalia/foundation, `nodalia/enterprise`, by the owner's decision of
2026-12-10; the design and the order of work are in
[`status/enterprise-infrastructure.md`](https://github.com/getnodalia/foundation/blob/main/status/enterprise-infrastructure.md)
on `main`.

Unlike `nodalia/libs`, this branch is hand-written, not generated from an upstream mirror. It changes
only by pull request.

| Crate | What it is | State |
|---|---|---|
| `nodalia-audit` | Append-only, hash-chained audit log: metadata only, tamper-evident, JSON Lines export | 0.1.0, unit-tested; no app uses it yet |

Planned, not existing: `nodalia-identity`, `nodalia-org`, the event schema and the blob-store trait.

## Rules

- A crate never depends on an app, and no two crates here depend on each other in a cycle.
- Never crash: no `unwrap`, `expect`, `panic!` or `unsafe` outside tests (workspace lints).
- Cryptography comes from maintained libraries; nothing here implements a primitive.
- A crate carries its own tests, and says in this table what has not been verified.
- Licence: MIT OR Apache-2.0.

Apps consume a crate by git revision: `nodalia-audit = { git = "https://github.com/getnodalia/foundation", rev = "<sha>" }`.
Tamper evidence is not tamper proof: see each crate's documentation for what it does not detect.
