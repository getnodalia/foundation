# Cross-cutting technologies: inventory and contracts

Status: revision 1, 2026-12-17. Names are provisional. These are **shared technologies, modules and
contracts, not apps and not repositories**: none is created by this document. Each section says what
exists today (read from the repositories on 2026-12-17), what the contract is, who owns it, and what
comes first. "Implemented" means code on a default branch; "specified" means this text only. Policy:
[parity-directive.md](parity-directive.md). Engineering-only contracts (trace, knowledge library,
profile, report, manifest) stay in [engineering-contracts.md](engineering-contracts.md) and are not
repeated.

Common rules for all of them: no account or telemetry required; local first; deterministic where the
data is deterministic; every automated or AI-assisted action is inspectable, reversible and bound to
permissions; a failure is reported, never silently dropped; UI lives in NDL and reuses existing
structure ([ndl.md](ndl.md)); Launcher and Nodalix get a documented file contract, not code from
this thread.

## Nodalia Link: linked objects between apps (specified)

Exists: nothing implemented for Celdas to Letra or Lámina. Both can embed or keep OOXML objects
(embedded workbooks, charts) but there is no live reference. [engineering-contracts.md](engineering-contracts.md)
section 4 already fixes ids, revisions and hashes for engineering objects; Link generalises it.

Contract (version 1, JSON, stored inside the consumer document and, when the producer is a file, next to it):

```text
link:     { id: UUIDv7, kind, source: {app, path|uri, object_id, revision, hash},
            snapshot: {hash, media_type, bytes_or_ref, rendered_preview}, policy, checked_at }
kind:     table | chart | range | equation | drawing | geometry | model | result_set | illustration | animation | asset
policy:   manual (default) | notify | auto_cheap   (never auto for approved data or costly runs)
state:    current | stale (source hash differs) | missing | unreadable | frozen
```

Rules: the consumer always holds a **snapshot** and a preview, so the document opens and prints
without the producer. A stale link is shown and offers Update, Compare, Freeze, Unlink; it never
rewrites content on its own. Updating replaces the snapshot as one undo step in the consumer. An
operation that recomputes (a solver run, a render) needs explicit confirmation and states its cost.
The producer publishes objects through its command/CLI/MCP surface; the consumer never parses the
producer's private format. Paths are relative to the project folder when inside one (see Project).

Order: (1) Celdas range, table and chart to Letra and Lámina; (2) Ábaco result set to Nexo and Letra;
(3) Torno to Vortia to Nexo to documentation. Owners: Office threads implement 1, Engineering
threads implement 2 and 3, against this contract.

## Nodalia History: semantic history and versions (specified)

Exists: per-app undo (command-based in the egui apps), `Session::group_begin/end/rollback` in Celdas,
Git for the repositories. Nothing shared.

Contract: History is a **local, per-document store of named versions** with object-level diffs; it
does not replace an app's undo and never imposes a document model. An app supplies three functions:
`snapshot() -> bytes` (its native saved form), `diff(a, b) -> Vec<Change{object_id, kind, summary}>`
and `restore(bytes)`. Foundation specifies the store (append-only, content-addressed, integrity
hash per version, branch pointers, size cap and pruning that never drops a named version) and the
`diff` record. Apps without a semantic `diff` still get versions, hashes and restore. Recovery after a
crash uses the same store. Ramified history is a branch pointer, not a merge engine.

## Nodalia Verify: checks with honest outcomes (specified; pieces exist)

Exists: Letra `review.design`, Celdas `review.workbook`, Lámina `review.design` (office-assistant
work); Guardian (PR review, Python); `nodalia-knowledge` `Library::check`; Vortia and Torno checks
inside their apps.

Contract: a **finding** is `{rule_id, app, severity: error|warning|recommendation|not_evaluated,
object_id, message, evidence, fix?: command}`. A run returns findings and the list of rules that
were **not evaluated** with the reason; "no findings" never means "everything passed" unless every
rule ran. Rules are deterministic code first; a model may only add recommendations and is labelled.
A fix is a command id and params, applied as one undo step. Result files carry the rule-set version.
Transport is each app's existing `review.*` command, CLI and MCP tool; this contract only fixes the
record so Nexo, Guardian and reports can read it.

## Nodalia Flow: reproducible automation (specified)

Exists: every egui app is "everything is a command" with CLI `run --script`, a loopback control
channel and MCP (`*-cli mcp`).

Contract: a **flow** is a JSON/TOML document of steps `{id, app, command, params, when?, on_error:
stop|continue|retry(n)}`, parameters, and triggers (manual, file event, schedule). The runner calls
the existing CLI/MCP surface, records a log with inputs, outputs, hashes and durations, supports
cancellation, and never invents a command. Visual node editing is a view over this document and
comes after the runner. Start with three real flows (batch convert and verify a folder of
documents; export a workbook range to a report; render a Pulso or Toma project headless) before any
editor. Not a second platform: no new IPC, no server.

## Nodalia Assistant (implemented: `nodalia-assistant`)

Exists in `nodalia-design/packages/assistant`: providers (Anthropic, OpenAI, Gemini, Mistral,
OpenRouter, Ollama, OpenAI-compatible), keychain-held keys, a `Host` trait, tool calls with
approval, undo per turn, automatic review of results, config contract `…/nodalia/assistant.json`
with per-app override. Wired in Letra, Celdas, Lámina (PRs open on 2026-12-17: letra#93, celdas#99,
lamina#90).

Gaps to close before the directive's bar: no test against a real provider exists (tests drive
scripted tool calls); Lumbre as a provider is not wired; Papel, Creator, Engineering and Código have
their own or no assistant; prompt-injection handling is a prompt rule plus manual approval, with no
data/instruction separation test suite. Contract additions: deterministic tools for anything
numeric (the assistant calls the engine, it never computes the figure); a tool result declares
`deterministic: bool`; document text is wrapped as data; no network access beyond the configured
provider; budget and token counters per session; a conformance test list every `Host` must pass
(hostile document content, failing tool, cancel, undo).

## Nodalia Search (specified)

Exists: in-app search and command palettes; Código project search; no cross-app index.

Contract: a **local index per project folder** (full text plus structured fields), built by each
app's exporter of searchable text (`search.extract(document) -> Vec<Record{object_id, kind, text,
fields}>`), stored under the project's `.nodalia/` folder, rebuilt incrementally from file hashes.
Permissions follow the filesystem and the organisation's own server rules; semantic search is an
optional add-on that uses a local embedding model via Lumbre and is off by default. No remote
service, no telemetry, nothing the person cannot delete.

## Nodalia Project: portable, reproducible projects (specified)

Exists: the engineering manifest in [engineering-contracts.md](engineering-contracts.md) section 7;
`vortia study`; per-app native files.

Contract: a project folder with `nodalia-project.toml` (name, id, files with SHA-256, tools and
versions used, parameters, produced results with the hash of their inputs, link table, reproduce
instructions as a Flow) and a `.nodalia/` folder for indexes and history. Opening and verifying it
needs no Nodalia service; `verify` recomputes hashes and reports stale results. Generalises the
engineering manifest; Nexo reads it, never requires it.

## Nodalia Compute: user-owned distributed work (specified)

Exists: local parallelism in solvers (rayon), Vortia OpenFOAM driver, Lumbre scheduler for models.

Contract: a queue of **jobs** = `{id, command, inputs (hashes), resources, deadline}` executed by
worker processes the person owns (own machines, a LAN, their server) over mutually authenticated
TLS with pre-shared keys; results return with their hashes and the worker's tool versions, and are
verified (hash match, tool version match, optional redundant run) before being accepted. Supports
cancellation and resume. No commercial cloud, no paid service, no accounts. Pilot: Vortia
parameter sweeps, then Pulso/Toma renders.

## Nodalia Learn (specified)

Exists: engineering profile contract (learning/standard/expert), `nodalia-trace`, `nodalia-knowledge`,
Studium deep-link contract in [engineering-contracts.md](engineering-contracts.md).

Contract: Learn is a **presentation layer** over the same engines: explanations come from the trace
and the knowledge library (never typed text that can drift from the engine), examples are projects in
the manifest format, and the three profiles must yield identical results. Studium links are optional
and one-way. No limited educational editions.

## Nodalia Fidelity: transparent import and export (specified)

Exists: ad-hoc open warnings (Celdas names dropped slicers), per-format gap lists, round-trip tests,
real-file corpora in progress (Office, Pluma, Forja, Ábaco).

Contract: every import and export returns a **fidelity report**: `{format, version, direction,
preserved[], converted[], approximated[], omitted[], unsupported[], warnings[], possible_loss: bool}`,
each entry `{object_id|path, property, note}`, plus a five-level result per file: read ok; visually
preserved; semantically preserved; editable; saved and reopened unchanged. The UI shows a summary
before saving over an original; the CLI prints and can emit JSON; the same record feeds the
matrix's file-format rows. A format is not called supported if it silently drops something the
report could have named. Evidence comes from pinned corpora in nodalia-corpus, with an independent
oracle where one exists.

## Cloud and shared configuration (implemented in part: `nodalia-cloud`)

Exists in `nodalia-design/packages/cloud`: accounts file, WebDAV and synced-folder backends, mirror
with ETag open, upload queue and conflict copy, keychain secrets, path and address safety; a cloud
browser state (PR nodalia-design#136, open). Not done: shared file browser UI, background sync
thread, sharing, lock and presence, S3, **any test against a real Nextcloud, ownCloud or NAS** (all
tests use an in-memory WebDAV server). Design and phases are tracked by the cloud thread; this
thread's contribution is the contract below and the real-server test.

Contract for Launcher and Nodalix (documented only): accounts live in `…/nodalia/cloud.json`
(no secrets), secrets in the keychain service "Nodalia Cloud", per-app override in
`…/nodalia/apps/<app>.json` key `cloud`; the assistant uses `…/nodalia/assistant.json` and service
"Nodalia Assistant". Launcher edits these files; apps read them; there is no protocol between them
and no duplicate provider, account or authentication mechanism.

Real-server test plan: run Nextcloud (and, if possible, ownCloud and a plain WebDAV server such as
rclone serve or Apache mod_dav) in a container in CI or a maintainer machine, run the crate's
conformance suite against it (list, open with ETag, save with If-Match, conflict, offline queue
flush, path hostility, large file), and record the server versions in the matrix. Until that runs,
no document may claim Nextcloud support.
