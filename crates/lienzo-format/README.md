# Lienzo manifest compatibility contract

Reference is `nodalia-lienzo-format` 0.1.0 at Foundation
`00d3395e4a43dc1545938e9da9ea4a032bc9a158`. Only the JSON envelope and entry
names are in scope. Lienzo owns the document model, storage, compression and
per-object byte budgets. The format is independent of filesystems and usable on WebAssembly.

## Public types and names

All names below are exported at crate root. All listed struct fields are public.
`Value` means `serde_json::Value`.

- `FORMAT_VERSION: u32 = 1`. String constants of type `&str` are
  `EXTENSION="pcraft"`, `MANIFEST="manifest.json"`, `SAVE_LOCK="save.lock"`,
  `THUMB="thumb.png"`, `COMPOSITE="composite/preview.png"`, `TILES_DIR="tiles"`,
  `BLOBS_DIR="blobs"`, `COMPOSITE_DIR="composite"` and `OBJECT_SUFFIX=".zst"`.
- `Hash` aliases `String`. `is_valid_hash(&str) -> bool` accepts exactly 64 ASCII
  characters from 0–9 and a–f. `tile_path(&str)` and `blob_path(&str)` return
  `Option<String>` containing `tiles/{hash}.zst` or `blobs/{hash}.zst` only for valid
  hashes. No other input can form a path.
- `TileRef` is non-exhaustive with Debug, Clone, PartialEq, Eq, Hash, Serialize and
  Deserialize. Fields in JSON order are `tx: i32`, `ty: i32`, `hash: Hash`.
  `TileRef::new(i32, i32, Hash) -> Self` takes these values verbatim, as does Serde.
  Only `path(&self) -> Option<String>` checks the hash and returns the tile path.
- `Manifest<D>` is non-exhaustive with Debug, Clone, PartialEq and Serialize.
  It cannot be deserialized directly. Its ordered fields are `format_version: u32`,
  `generator: String`, `document: D`, `thumbnail: Option<String>` and
  `composite: Option<String>`. Neither optional field is omitted on output.
  `Manifest::new(impl Into<String>, D) -> Self` sets the writer and document,
  uses the current format version and starts both previews at None.
- `Limits` is non-exhaustive with Debug, Clone, Copy, PartialEq, Eq and Default.
  Defaults are `max_manifest_bytes: usize` 256 MiB, `max_blob_bytes: usize` 1 GiB,
  `max_total_bytes: u64` 16 GiB, `max_depth: usize` 367, `max_items: usize` 4,194,304.
  Public usize constants are `MAX_GROUP_DEPTH = 100`, `MAX_DEPTH = 400` and
  `MAX_MANIFEST_ITEMS = 4_194_304`. The const function `manifest_depth(usize) -> usize`
  gives 67 + 3 per layer group, saturating at usize::MAX.
- `Error` is a non-exhaustive Debug + Display + std::error::Error enum.
  `Corrupt(String)`, `Unsupported(String)`, `LimitExceeded(String)` and
  `Json(serde_json::Error)` display the payload with prefixes
  `corrupt .pcraft bundle: `, `unsupported .pcraft feature: `, `limit exceeded: `
  and `manifest JSON: ` respectively. JSON errors convert via From and keep their source.
  Non-exhaustive variant `TooNew { found: u32, supported: u32, generator: Option<String> }`
  displays `bundle written by a newer version (format {found}, this build reads up to {supported})`.

## Reading and upgrading

```text
check_manifest(&[u8], &Limits) -> Result<(), Error>
parse_manifest(&[u8], &Limits) -> Result<Value, Error>
type Step<E = Error> = fn(&mut Value) -> Result<(), E>
migrate<E: From<Error>>(&mut Value, &[Step<E>], u32) -> Result<u32, E>
read_manifest<D: DeserializeOwned, E: From<Error>>(
    &[u8], &Limits, &[Step<E>], u32
) -> Result<Manifest<D>, E>
read_manifest_with<D, E: From<Error>>(
    &[u8], &Limits, &[Step<E>], u32, impl FnOnce(Value) -> Result<D, E>
) -> Result<Manifest<D>, E>
```

1. Check byte size before any other limit. Check depth and item budgets even for
   malformed JSON, without recursion. Outside strings an opening bracket or brace
   raises depth and consumes one item, a comma consumes one item, and a closing
   bracket or brace reduces depth to a minimum of zero. Escaped quotes and slashes
   inside strings obey JSON escaping. Depth cannot exceed 400 even on request.
   Exact limits are inclusive. Report the first excess, depth before items on a tie.
   The three LimitExceeded payloads are `` `manifest.json` exceeds {n} bytes ``,
   `manifest JSON nested deeper than {n} levels` and
   `manifest JSON holds more than {n} values`. Blob and total budgets are for the caller.
2. Parsing applies these checks, then requires exactly one JSON value with optional
   whitespace. Deep values in budget must work beyond 128 levels. Invalid syntax
   or trailing data produces Json. As in serde_json::Value, duplicate keys keep
   their last value.
3. Migration requires a positive unsigned integer version fitting u32. Malformed
   versions are Corrupt. Payloads are `manifest has no format_version` for missing
   or non-u64 values, `format_version out of range` for u64 above u32::MAX and
   `format_version 0 is invalid` for zero. Future versions produce TooNew with the
   generator only if a string. Equal versions require no steps. For a version n
   below target, step index n−1 receives the entire mutable manifest. After success
   require an object (otherwise Corrupt, `a migration step left the manifest without an object`)
   and set the version to n+1 even if the step changed or removed that field.
   Missing steps give Unsupported with `no migration from format {n}`.
   Preserve partial updates and propagate application errors unchanged.
   Return the original version on success.
4. Both readers parse and migrate before validating other members. Decode present
   members in the parsed JSON map's iteration order, ignoring unrecognized keys.
   The typed reader takes a document via serde_json::from_value, and the callback
   reader transfers ownership of the document value once, preserving its errors.
   A null document counts as present. JSON type failures take priority over missing
   members. Missing generator precedes missing document. Match the messages of a
   derived Serde struct with the same fields. Missing or null previews mean None.
   Last, check thumbnail before composite. Each must equal its exact canonical
   path when present. Any other path is Corrupt, with diagnostic
   `` `{member}` names {actual:?}, not {expected:?} `` using Rust string debug formatting.

## Compatibility samples

- `manifest-v1.json` is the output of the reference 0.1.0 writer using a small
  typed canvas, two tile references and one preview. Its pretty JSON, including
  field order, is compared byte for byte with the final line feed added by the fixture generator.
- `layers.json` is the original manifest extracted from a two-layer image saved
  by Lienzo CLI 0.11.0. The optional third preview (`full_composite`) belongs to
  the application. The generic envelope must accept it as an unknown field.
  The test compares the remaining JSON values after a read and write.

Reproduce the second sample with the following command and extract `manifest.json`
from the resulting archive.

```sh
lienzo-cli run --new '{"width":24,"height":18,"name":"Lienzo 0.11.0"}' \
  --cmd layer.new.layer --params '{"name":"Azul [ñ]"}' \
  --out layers.lie --pcraft-full-composite
```
