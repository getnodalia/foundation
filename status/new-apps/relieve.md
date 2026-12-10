# Relieve: 3D artistic creation

Status: P (planned). Repository `getnodalia/relieve`, empty on 2026-12-10, reused. Suite: Creator.
Proposed portrait: Albrecht Dürer (perspective, *Underweysung der Messung*); alternative Filippo
Brunelleschi. Accent colour: not chosen.

## Strategic case and the boundary with Torno and Orbe

Torno owns exact geometry (B-rep, constraints, manufacturing); Relieve owns visual meshes,
materials, animation and rendering for art and production; Orbe owns the game runtime. Different
data (polygon meshes against trimmed surfaces), different audience, different file formats. It is
an app only if it does **not** become a second engine, so the foundations are shared with Orbe.

## What already exists (read 2026-12-10)

- Orbe: `orbe-scene` (node tree, `.orbe`), `orbe-render3d` (about 1,700 lines, CPU raster, orbit
  camera, picking), `orbe-gpu` (wgpu for 2D), `orbe-anim` (keyframe tracks), `orbe-import`,
  `orbe-physics3d`. R3 (3D PBR on wgpu) is still open in its ADR.
- Torno: `torno-io` reads OBJ, PLY and glTF; STL exists separately in `forja-mesh` and `vortia-mesh`.
- Pulso has 3D model layers; Toma has a wgpu compositor and colour pipeline; Lienzo and Luz hold the
  image and colour stack (OpenEXR, ICC).
- No shared mesh data structure or editing kernel exists.

Therefore the first deliverable is infrastructure with two consumers, not the app:

| Shared crate (proposed) | Consumers | Job |
|---|---|---|
| `nodalia-mesh` | Relieve, Orbe, Torno (tessellation out), Pulso | indexed and half-edge polygon mesh, attributes, normals, validity checks, bounded operations |
| `nodalia-mesh-io` | all of the above, Forja, Vortia | STL, OBJ, PLY, glTF/GLB read and write, replacing the duplicated STL and OBJ code |
| `nodalia-material` | Relieve, Orbe, Pulso | PBR parameters, texture slots, glTF material mapping |
| scene/render contract | Orbe R3 and Relieve | one wgpu 3D renderer; decide with Orbe's thread whether `orbe-render3d` grows into it |

A crate is created only when a second app deletes code for it.

## First milestone

Import or create a mesh, edit it, assign materials, set lights and a camera, and export or render:

- create primitives; import glTF/OBJ/PLY/STL; edit vertices/edges/faces, extrude, inset, bevel,
  loop cut, merge, subdivision surface; modifiers as non-destructive stack; UV unwrap (basic);
- PBR materials with texture slots; lights (point, sun, spot) and cameras;
- viewport on wgpu (Orbe's renderer if it exists by then, otherwise its CPU path for tests);
- export glTF/GLB, OBJ, STL; render a still PNG/EXR through a reference path tracer or rasteriser
  chosen with Orbe;
- CLI `relieve`: `info`, `convert`, `validate`, `render`, `run`.

Deferred, each its own gate: sculpting, retopology, rigging/skinning/animation, procedural nodes,
simulations (cloth, hair, particles), photogrammetry, USD and Alembic, FBX (only with a legitimate
implementation; the format is closed), compositing.

## References

Blender, Maya, Cinema 4D, 3ds Max, ZBrush, Substance 3D, Houdini. Workflow comparison only.
Blender is GPL: its code is never read or copied; behaviour comes from public documentation and
tests.

## Reuse (licences in [oss-reuse.md](../../standards/oss-reuse.md))

Rust crates: `gltf` (already in Torno), `wgpu`, `exr`, `meshopt`, `tobj`, `ply-rs`. OpenUSD has a
modified-Apache licence and a large C++ build: a Rust USD reader/writer would be a separate,
later decision. OpenColorIO (BSD-3) only as an optional oracle.

## Integration plan

Orbe: glTF and `.orbe` assets. Torno: tessellated STEP result in, STL/glTF out; no round trip
back to B-rep is promised. Pulso: scenes as layers. Toma: rendered sequences. Lienzo, Luz: textures
and HDRIs in OpenEXR/PNG. Pluma: vector shapes as extruded meshes (SVG path to mesh).
Onda: none at first.

## First functional workflow and acceptance

Import a glTF model, edit its mesh, replace a material, add a sun light and a camera, render a PNG
and export GLB. Accepted when:

- glTF/OBJ/PLY/STL files round-trip the corpus without vertex, attribute or material loss (fixed and
  exploratory sets reported separately), and the Khronos sample models load;
- mesh operations keep the mesh valid (manifold checks) on randomised sequences, no panic on
  hostile files;
- a rendered fixture matches a stored reference within a stated per-pixel tolerance;
- GLB files written by Relieve open in a third-party viewer used as an oracle in the harness;
- the CLI and the app give the same result.

## Maintenance estimate

Heavy and open-ended: rendering and sculpting are bottomless. The first milestone is deliberately
small; each deferred item needs its own dossier. Risk: duplicate engines with Orbe; mitigated by the
shared-crate rule and by a decision recorded with Orbe's thread before writing a renderer.

## Maturity matrix at creation

A, B, C all P.
