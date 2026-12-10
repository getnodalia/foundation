# Ecosystem status

Every state here is backed by a PR, a CI run or a file in the repository; anything not verified
says **pending**. Updated with each Foundation PR.

Last update: 2026-12-09. App readiness numbers are in [apps.md](apps.md). Engineering strategy and differentiated maturity: [engineering-strategy.md](engineering-strategy.md), [engineering-maturity.md](engineering-maturity.md). Strategic map (suites, boundaries, new apps, shared libraries): [ecosystem-map.md](ecosystem-map.md).

## Definitions

- **Migración completa** (priority apps): development and release depend only on Nodalia; no
  required `storytold/*` dependency; own workflows; CI passing; NDL integrated for the platform;
  releases build on free runners; features preserved; AGENTS.md and docs current; updaters point
  at valid infrastructure; essential tests pass; third-party licences kept; result checked on the
  available platforms.
- **Base Nodalia preparada** (secondary apps): own standards and docs, basic CI working, specific
  AGENTS.md, NDL strategy, detailed `NODALIA_MIGRATION.md`, inherited dependencies identified.

## Priority apps

| Repository | Category | Status | CI | NDL | Independence | Release |
|---|---|---|---|---|---|---|
| [vinilo](https://github.com/getnodalia/vinilo) | Priority | pending | own workflows; actions pinned in [#69](https://github.com/getnodalia/vinilo/pull/69) | GTK client on `nodalia-gtk`; two macOS editions (Nodalia, Native SwiftUI) | no `storytold` reference in the repository | own `release.yml` (Linux, two macOS DMGs) |
| [vortia](https://github.com/getnodalia/vortia) | Priority | pending | own workflows; action pins pending (after the v0.7.0 release run) | Qt Widgets on `@nodalia/qtwidgets`; Rust/egui port in progress | no `storytold` reference | own `release-appimage.yml` |
| [forja](https://github.com/getnodalia/forja) | Priority | pending | own workflows calling Foundation's reusable ones | egui on `nodalia-theme` | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04) | own `release-*.yml` |
| [nodalix-os](https://github.com/getnodalia/nodalix-os) | Operating system | pending | own workflows; actions pinned in [#102](https://github.com/getnodalia/nodalix-os/pull/102) | GNOME/Adwaita by design (exception in [ndl.md](../standards/ndl.md)) | no `storytold` dependency: the launcher downloaded from a `storytold` release was removed in [#103](https://github.com/getnodalia/nodalix-os/pull/103), and its window-frame policy for the old suite is removed in [#144](https://github.com/getnodalia/nodalix-os/pull/144) | own ISO, kernel, NxPM and repository workflows |
| [lienzo](https://github.com/getnodalia/lienzo) | Priority | pending | gate, packaging lint, Nix and FreeBSD call Foundation's reusable workflows | egui NDL (Nodalia design merged) | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04) | own `release-linux/macos/windows.yml` |

## Secondary apps

| Repository | Kind | Status | Independence |
|---|---|---|---|
| [torno](https://github.com/getnodalia/torno) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [celdas](https://github.com/getnodalia/celdas) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [lamina](https://github.com/getnodalia/lamina) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [letra](https://github.com/getnodalia/letra) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [luz](https://github.com/getnodalia/luz) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [papel](https://github.com/getnodalia/papel) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [pliego](https://github.com/getnodalia/pliego) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [pluma](https://github.com/getnodalia/pluma) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [pulso](https://github.com/getnodalia/pulso) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [toma](https://github.com/getnodalia/toma) | Nodalia | pending | no `storytold` reference outside attribution notices (tracked files checked 2026-12-04); own libraries from `nodalia-*` |
| [brujula](https://github.com/getnodalia/brujula) | GNOME Web (Epiphany) | pending | none from `storytold` |
| [tienda](https://github.com/getnodalia/tienda) | Bazaar | pending | none from `storytold` |
| [buzon](https://github.com/getnodalia/buzon) | Hylki | pending | none from `storytold` |
| [lumbre](https://github.com/getnodalia/lumbre) | Nodalia | pending | not audited yet |

## Shared libraries, infrastructure and auxiliary repositories

| Repository | Category | Notes |
|---|---|---|
| [nodalia-design](https://github.com/getnodalia/nodalia-design) | Shared library | NDL tokens, toolkit packages, icons, `nodalia-update`; its `docs/status.md` is the verified state |
| [foundation](https://github.com/getnodalia/foundation) | Infrastructure | this repository |
| [.github](https://github.com/getnodalia/.github) | Infrastructure | organization profile |
| [nodalia-web](https://github.com/getnodalia/nodalia-web) | Website | `getnodalia.com` |
| [nodalix-icon-theme](https://github.com/getnodalia/nodalix-icon-theme) | Assets | icon and cursor theme |
| linux-nodalix (personal account) | Operating system | Nodalix OS kernel packaging |
| demo-repository | Auxiliary (private) | demo only |

## Vendored code

| Code | Status |
|---|---|
| craft-libs, egui, winit, craft-fonts, craft-i18n, winprint.rs, indd-utils, filmcraft | kept in this repository with history and licences ([`vendor/README.md`](../vendor/README.md)); the apps build from the generated `nodalia-*` branches |

## Common and per-product

Common: the standards, the reusable workflows in this repository, `nodalia-design` packages,
`SECURITY.md`, PR template, Renovate config. Per-product exceptions, each with its reason, live in
the product's `AGENTS.md`: Nodalix OS keeps GNOME/Adwaita and its own ISO/kernel pipelines;
Vinilo keeps its sidecar and two macOS editions; Vortia keeps its numerical test suite; Lienzo
keeps its perf nightly.
