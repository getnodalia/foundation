# Atlas: geographic information

Status: P (planned). Repository `getnodalia/atlas`, public, empty (no commit) on 2026-12-10.
Suite: Engineering. Proposed portrait: Gerardus Mercator (cartographer, public-domain engravings);
alternatives Abraham Ortelius or Alexander von Humboldt. Name "Atlas" is a common noun in Spanish
and English; it collides with unrelated products (databases, research software), so the display
name keeps the Nodalia suffix in store metadata. Accent colour: not chosen, comes from
`nodalia-design` first.

## Strategic case

Territory data is the missing input of three apps already running: Forja reads GeoJSON and
Shapefile but applies no projection and does no coordinate transformation (`forja-io::gis`,
`forja/docs/parity-matrix.md`: "No coordinate-system transformations"); Vortia needs terrain and
catchments for hydraulics and flood work; Ábaco's aerospace frames hold WGS 84 geodetic ↔ ECEF
(`nodalia-aerospace::frames`) but no map projections. No Nodalia app opens a GeoTIFF, a
GeoPackage or a point cloud. Nothing else in the suite fits the documents or the canvas, so this
is an app, not a module (test in [ecosystem-map.md](../ecosystem-map.md)).

## Scope of the first milestone

Open vector and raster layers, draw them correctly under a chosen coordinate system, run basic
spatial operations, export results that other tools verify. Concretely:

- Layers: GeoJSON, GeoPackage (read and write, SQLite-based), Shapefile (read), GeoTIFF (read of
  single and multi-band, tiled and striped), CSV points, GPX.
- Coordinate systems: EPSG definitions for WGS 84, ETRS89, UTM zones, Web Mercator, national grids
  for Spain, with datum shifts that state their accuracy; a transform that cannot be done
  exactly returns an error with the numbers, never a silent approximation.
- Operations: buffer, intersect, union, difference, clip, centroid, area/length on the ellipsoid,
  spatial join, nearest, raster sample at points, raster statistics, contour lines, slope.
- Map canvas: pan/zoom, layer order, styling by attribute, labels, scale bar, graticule; an export
  to PNG/PDF/SVG with legend.
- CLI `atlas`: `info`, `reproject`, `convert`, `query`, `buffer`, `export`.

Deferred (each its own gate): LiDAR/LAS/LAZ, NetCDF, PostGIS, WMS/WMTS/WFS clients, remote
sensing, 3D view, time series, print composer layouts.

## Architecture

| Crate | Layer | Job |
|---|---|---|
| `nodalia-geo-crs` | engine | ellipsoids, datums, projections, EPSG registry, transform pipeline with stated accuracy |
| `atlas-core` | engine | layers, features, attributes, spatial index, operations |
| `atlas-formats` | engine | GeoJSON, GeoPackage, Shapefile, GeoTIFF, GPX readers/writers |
| `atlas-render` | engine | map drawing to a display list (CPU oracle first) |
| `atlas-cli`, `atlas-app` | apps | headless command, egui app |

`nodalia-geo-crs` lives with the shared engineering crates so `forja-io::gis` and
`nodalia-aerospace::frames` can consume it later (they delete code, which is the test for a shared
crate). Depend downward only; no app depends on Atlas, only on its crates or files.

## References

QGIS, ArcGIS Pro, GRASS GIS, Global Mapper, Google Earth Pro, SNAP. Comparison is for workflow and
file behaviour only; nothing is read or copied from them. Parity is **not** a target of the first
milestone.

## Reuse (licences in [oss-reuse.md](../../standards/oss-reuse.md))

Decision to be taken with Daniel, because two standing rules pull in opposite directions
("everything own, Rust only, no wrappers" vs the directive's "do not reinvent decades of geospatial
infrastructure"):

- Preferred path: permissive pure-Rust crates (`geo`, `geo-types`, `proj4rs`, `geozero`,
  `shapefile`, `las`, `tiff`) behind Atlas's own traits, with the EPSG registry and datum grids as
  data; cross-checked against PROJ and GDAL **as external test oracles only**, never linked or
  shipped (the pattern Toma uses for ffmpeg, Forja for ezdxf and IfcOpenShell).
- Linking GDAL/PROJ/GEOS: allowed only as an optional, off-by-default build feature if the
  pure-Rust path proves unable to read a format real users have (GEOS is LGPL; static linking
  needs a licence review; GDAL and PROJ are MIT-style). Not the default and not the first milestone.

## Integration plan

Forja: LandXML surfaces, survey points, parcels in and out; shared CRS crate. Vortia: terrain as a
DEM → surface mesh; flood extents back as layers. Ábaco: layers as tables in the notebook with units;
zonal statistics. Torno: terrain solids through `nodalia-mesh-io`. Nexo: a geographic asset is a
reference with a CRS and a bounding box. All through files and the reference contract; no app
imports Atlas.

## First functional workflow and acceptance

Open a municipal boundary GeoPackage and a DEM GeoTIFF, reproject to the local UTM zone, buffer a
road layer by 50 m, clip to the boundary, compute zonal statistics of elevation, export a
GeoPackage and a PNG map. Accepted when:

- reproject agrees with PROJ on a fixed grid of points to a stated tolerance (the tolerance and the
  grid are in the repo; PROJ runs only in the test harness);
- ellipsoidal area/length agree with Karney's geodesic reference values;
- GeoJSON, GeoPackage and Shapefile round-trip a corpus of real files without attribute or geometry
  loss, reported separately for the fixed and the exploratory set;
- GDAL (`ogrinfo`/`gdalinfo`) opens every file Atlas writes;
- hostile inputs (truncated, huge counts, self-intersecting rings) return errors, no panic;
- the CLI and the app give the same result for the same command.

## Maintenance estimate

One maintainer-equivalent for the engine after the milestone; the EPSG registry and datum grids
need a yearly refresh. Risk: scope creep toward a GIS clone; mitigated by the gate.

## Maturity matrix at creation

A coverage P, B real work P, C evidence P. First promotion to E needs the CRS crate with tests.
