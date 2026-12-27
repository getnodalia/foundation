# Shared libraries

A new shared repository is created only when at least two apps need the same code and that code
has no better home. Today:

| Need | Where it lives | Notes |
|---|---|---|
| Design tokens, widgets, icons, fonts | `getnodalia/nodalia-design` | packages per toolkit (see [ndl.md](ndl.md)) |
| Update check and update dialog | `nodalia-design/packages/update` (`nodalia-update` crate) | one contract for every app's updater |
| Window, UI helpers, PDF (Rust desktop apps) | `nodalia-*` crates on `nodalia/libs` in `getnodalia/foundation` | generated from the upstream mirror; see [vendor/README.md](../vendor/README.md) |
| Document links and text decoding | [docpath](../crates/docpath) and [codepage](../crates/codepage) | Independent 1.0 implementations. Use the [Rust starter](../templates/rust-app/) for new consumers |
| XML, localization, font builds and web integration | [xml](../crates/xml), [i18n](../crates/i18n), [fonts-build](../crates/fonts-build), [web-api](../crates/web-api), [web-host](../crates/web-host) | Check the target and feature set before migrating existing consumers |
| Fonts build input | `nodalia/fonts` in `getnodalia/foundation` (`NODALIA_FONTS_DIR`) | never committed into app repositories |
| Translations build input | `nodalia/i18n` in `getnodalia/foundation` (`NODALIA_I18N_DIR`) | pinned per app by `nodalia-i18n.rev` |
| Enterprise libraries (audit log now; identity, organizations, event schema, blob store planned) | `nodalia-*` crates on `nodalia/enterprise` in `getnodalia/foundation` | hand-written, not generated; consumed by git rev; design in [status/enterprise-infrastructure.md](../status/enterprise-infrastructure.md) |
| Engineering engines (units, numerics, aerospace, calculation trace, formula library) | `nodalia-*` crates in `getnodalia/abaco`, consumed by git rev | contracts in [engineering-contracts.md](engineering-contracts.md); move to their own repository when a maintainer creates it |
| CI/CD | this repository | reusable workflows |

Not created, and why:

- **Preferences/configuration, logging, error handling**: each app already has a working model
  that fits its toolkit (GTK `KeyFile`, egui serde state, Qt settings). A common crate would wrap
  them without removing any code. Revisit when two apps share the same storage format.
- **Telemetry**: Nodalia apps collect none. Local diagnostics stay in each app's log.
- **Installer/app store integration**: `getnodalia/tienda` is the store; apps expose standard
  AppStream metadata rather than a library.
- **Inter-component messaging**: Vinilo's NDJSON sidecar protocol and the egui apps' control
  channel are app-specific contracts; keep them in their apps.

Shared code never depends on an app, and no two shared repositories depend on each other in a
cycle.

## Moving a consumer

A package name alone cannot identify its implementation. Check the version and Git revision in
`Cargo.lock`. The 0.x packages on `nodalia/libs` and the 1.0 workspace in `crates/` can share a name.
Use the full commit from the reviewed Foundation tree. Keep unrelated pins in place.

Run `cargo tree --workspace --target all -i nodalia-docpath` (or the package being moved).
If multiple versions appear, inspect each with its own package ID. A workspace dependency changes
only consumers inheriting that entry. A library pinned elsewhere may still introduce the old
implementation, and types from the two versions are distinct. Check the graph again after the
change, review the lockfile diff and run the app's gate and the relevant
[contract tests](../rewrites/). Report both versions if both remain.
