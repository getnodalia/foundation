# nodalia-lamina-format

Read and write Lámina presentations (the `deckcraft` container) with an application-defined Serde model.
`write` stores the MIME signature first, streams compact JSON through DEFLATE, then
appends members in caller order. Non-finite floats become zero and absent options
stay null. Repeated names are rejected on write.

```rust
use nodalia_lamina_format::{Budget, Member, Package, write};

let image = Member { name: "media/7", content_type: "image/png", bytes: b"example" };
let bytes = write(&[7_u32], "demo", &[image])?;
let policy = Budget::default();
let (manifest, mut package) = Package::open_manifest::<Vec<u32>>(&bytes, policy.manifest)?;
assert_eq!(manifest.presentation, [7]);
let mut remaining = policy.total;
assert_eq!(package.read_charged("media/7", &mut remaining)?, image.bytes);
# Ok::<(), nodalia_lamina_format::FormatError>(())
```

Use `sniff` for identification hints. `open_manifest` checks the format and returns
the version to the caller. The application enforces the model's media count.
ZIP indexing accepts up to 200,002 records and resolves duplicate names to the last
record. Charged reads deduct the declared size before validation, up to 2 GiB
per member. Missing and over-budget entries cost nothing.

Clean JSON is deserialized directly. Recovery for historical required numeric
nulls tries at most 32 nearby values per fix, 256 fixes and 256 MiB of replayed
input. A trial must succeed or move the failure forward. Ambiguous cases return
a damaged-file error. Strings and valid optional nulls are preserved.

## ZIP revision

When an application depends on this package via Git, it uses the same
`nodalia-zip` revision as Lámina's OPC, PPTX, RTF and SVG adapters. This keeps
one ZIP, codepage, DEFLATE and inflate implementation in the application.
Foundation's workspace overrides that dependency with its local ZIP for
development. Check both the workspace and the consumer graph when updating
the pin. Run `scripts/provenance.py consumers --fail-on-split` on the app lockfile.
