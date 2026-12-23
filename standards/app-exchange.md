# Exchange between Nodalia apps

Status: **proposal, 2026-12-23.** Every flow below is **P** (planned) until a file or call carries
data between two real apps and a test shows it. Origin: Daniel's request that Nodalia apps connect
where it makes sense, starting with a model made in Relieve used directly in Orbe.

## Principles

1. **Files first, open formats first.** Apps exchange standard files (glTF 2.0/GLB, PNG, EXR, SVG,
   PDF, WAV/FLAC, GeoPackage, STEP, LandXML, DXF). Nobody needs a Nodalia app to read them.
2. **No app depends on another app's crates.** Sharing goes through files, the `nodalia://`
   scheme, or a library in the shared engine home (`nodalia-mesh-io`, `nodalia-units`, ...).
3. **Nothing is lost silently.** A carrier that cannot hold something (a skin, a modifier) says so
   in the importer's report, never drops it quietly.
4. **No accounts, no network, no daemon** for local exchange. Cloud sharing is `nodalia-cloud`.

## Three tiers

| Tier | What it gives | Needs |
|---|---|---|
| 1. Carrier file | Save in A, open in B. Works today for any pair that shares a format. | An importer and an exporter that agree on units, axes and materials (below). |
| 2. Linked asset | B *references* A's output; when A re-exports, B re-imports and keeps its own settings. | A shared project folder and a small provenance sidecar. |
| 3. Hand-off | "Edit in Relieve" / "Send to Orbe" from a menu; the other app opens on the right object and returns the file. | The `nodalia://` scheme (also used for Studium links, `engineering-contracts.md` section 6). |

Tier 1 is the first deliverable. Tier 2 and 3 are only worth building after Tier 1 round-trips in
a test.

## Tier 1: the carrier conventions

- **3D (Relieve, Torno tessellation, Orbe, Pulso, Toma):** glTF 2.0 / GLB. Units metres, +Y up,
  right-handed, as glTF requires. PBR metallic-roughness materials, with emissive, normal,
  occlusion and the common KHR extensions (`KHR_materials_emissive_strength`, `KHR_texture_transform`,
  `KHR_materials_transmission`, `KHR_lights_punctual`). Textures embedded in GLB or sibling files.
- **Our extras:** anything glTF cannot say goes in `extras.nodalia` on the node or material, keyed
  by app (`extras.nodalia.relieve`, `extras.nodalia.orbe`). Other apps ignore keys they do not know and preserve
  them on re-export. Shared keys: `source` (project file, relative), `source_app`, `source_version`,
  `generator`.
- **Images (Lienzo, Luz, Pluma, Pliego, Pulso, Relieve textures):** PNG (8/16 bit, embedded sRGB or
  ICC), EXR for linear HDR, SVG from Pluma. Colour spaces are always declared, never guessed.
- **Audio (Onda, Toma, Pulso, Vinilo):** WAV/BWF and FLAC; sample rate and channel layout in the file.
- **Engineering chain:** the persistent-reference contract in `engineering-contracts.md`.

## Tier 2: linked assets

A project that links to another app's output keeps files in a shared folder (`assets/` next to the
project) and, beside each exported file, `<name>.nodalia.toml`:

```toml
source_app = "relieve"
source_version = "0.1.0"
source = "../models/vase.relieve"   # relative; optional
format = "glb"
sha256 = "..."
units = "m"
up = "+y"
```

The consuming app compares `sha256` (not only the modification time) and offers "Reload", or
reloads silently when the user chose so. Its own per-asset settings (import scale, collision, LOD)
live in the consumer's project, not in the file. If the source disappears, the copy still works.

## Tier 3: hand-off

`nodalia://open?app=<app>&file=<path>&object=<id>&return=<path>`. The target app opens the file
(or the object), and on save writes to `return`; the sender watches for it. Unknown parameters are
ignored. Apps register the scheme through the Launcher. A refusal (app not installed) shows a
plain message, never a crash.

## The first flow: Relieve to Orbe (P)

1. Relieve exports GLB (it already writes glTF/GLB/OBJ/STL/PLY, 0.1.0).
2. Orbe loads glTF/GLB into its scene tree: meshes, node hierarchy, PBR materials, textures
   (Orbe thread started this on `next`, 2026-12-23).
3. Test that gates the **E** state: a GLB written by Relieve from a fixed scene opens in Orbe with
   the same mesh count, vertex count, material count and node transforms, checked in Orbe's tests
   against a small file in `nodalia-corpus` (not committed in either app).
4. Then Tier 2: an Orbe project references the GLB, and re-exporting in Relieve reloads it.
5. Then Tier 3: "Open in Relieve" from an Orbe mesh node.

Not in scope now: USD, FBX, animation/skin round-trip, live link, shared scene graph. A shared
scene or material crate is decided only if two apps would otherwise write the same code twice.

## Other flows worth the same treatment (all P)

| Flow | Carrier | Note |
|---|---|---|
| Relieve / Torno / Atlas terrain to Orbe | GLB | Torno exports tessellation; units and tolerance stated in extras |
| Relieve / Orbe to Pulso, Toma (3D layers) | GLB | Pulso already has 3D model layers with its own loader: use the shared loader when it exists |
| Lienzo / Luz / Pluma to Relieve, Orbe, Pliego | PNG, EXR, SVG | colour space declared |
| Orbe, Toma, Pulso audio to/from Onda | WAV | Onda is only a dossier today |
| Atlas to Forja, Vortia, Ábaco, Torno | GeoPackage, GeoJSON, LandXML | CRS in every file |
| Ábaco to Letra, Celdas, Lámina | values + trace | reports (`engineering-contracts.md` section 5) |
| Any app to Letra, Lámina, Pliego, Papel | images, PDF, SVG | Office/Creator layout |

## Shared code this needs

- `nodalia-mesh-io`: one glTF/GLB/OBJ/STL/PLY reader and writer into an indexed mesh. Today STL is
  written three times and glTF/OBJ/PLY exist in Torno, Relieve (`crates/io`) and now Orbe. The
  *first* step is to agree whether Relieve's `crates/io` or Torno's `torno-io` is the base, **not**
  to write a fourth. Needs a licence/provenance check of each before extraction.
- A `nodalia://` handler in `nodalia-update` or a small `nodalia-link` crate (Tier 3 only).

## Rules for any exchange feature

A feature that sends or receives between apps lands with a round-trip test (counts, bounds,
materials), says what the carrier lost, and updates the flow row in `status/ecosystem-map.md`.
Never call a flow **F** before two real apps pass the test.
