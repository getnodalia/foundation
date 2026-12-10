# Enterprise shared infrastructure

Status: revision 1, 2026-12-10. An architecture investigation for Ágora, Hito and whatever joins them in the Enterprise suite. It is a design, not a record of what exists: every "today" cell comes from the code, tests and parity matrices of [getnodalia/agora](https://github.com/getnodalia/agora/blob/main/docs/parity.md) and [getnodalia/hito](https://github.com/getnodalia/hito/blob/main/docs/parity.md), and each "proposed" cell is a proposal. Nothing here has been built unless the Today column says so. The reference products below were **not** re-read against current vendor documentation, except where a source is linked.

Related: [enterprise-integration.md](enterprise-integration.md) (the Ágora ↔ Hito matrix), [ecosystem-map.md](ecosystem-map.md) (suites and boundaries), [shared-libraries.md](../standards/shared-libraries.md) (when shared code gets a home), [oss-reuse.md](../standards/oss-reuse.md).

## Constraints

These come from the owner's brief and from how the two apps already work. A design that breaks one is rejected, not traded off.

1. **No central server is mandatory.** A desktop app connects to the server its organisation runs, chosen by address at sign-in. Nodalia hosts nothing that an organisation must use.
2. **Organisations deploy on their own servers**, one process per app (today `agora-server` and `hito-server`, SQLite, a systemd unit or a tarball). A deployment with only one of the two apps must keep working, and so must two servers from different vendors' networks.
3. **Content is sealed end to end** (MLS, RFC 9420). A server sees metadata: who, where, when, sizes, statuses, dates. Whatever needs content on a server (full-text search, content rules, retention or data-loss rules by content, server-side AI) runs on a device that holds the keys or does not exist in the default mode. A server-readable mode would be a separate, visible mode; none is designed and none may weaken the sealed one.
4. **No ERP.** No ledgers, stock, payroll or procurement inside Enterprise. Connectors to Odoo, SAP or similar are built on public contracts and run outside the core.
5. **No invented cryptography.** Primitives and protocols come from audited libraries and standards; this document introduces none.
6. **No claim without evidence.** Levels follow the scale of the two matrices (0 to 6, never percentages), and no certification or compliance state is claimed anywhere.

## What exists today, by domain

Levels are those of the app matrices at the time of writing (Ágora 0.13.0, Hito 0.11.0). "Shared" says whether the two apps use one piece of code or two copies.

| Domain | Ágora | Hito | Shared | Gap that matters |
|---|---|---|---|---|
| Identity: accounts, passwords, sessions | Argon2id, sessions, revocation (3-4) | same model (3-4) | two copies | no SSO, no SCIM, two sign-ins per person |
| Second factor, recovery | TOTP with recovery codes (3); recovery key | TOTP ported from Ágora (3); no recovery | two copies, already drifting | no passkeys, no server-wide MFA requirement |
| Organisations and workspaces | workspaces with fixed roles (3); organisations experimental (1) | workspaces with fixed roles and guests (3) | two copies of the role model | no teams, departments or custom roles |
| Permissions | role per workspace, channel membership | role per workspace, guest per project | two models | no single place to answer "who can read this" |
| Documents and wikis | none (0) | none (0) | n/a | no collaborative documents; Letra and Celdas exist as separate apps |
| Files and storage | sealed files stored in the database, 100 MB (3) | sealed attachments in the database, 50 MB (3) | two copies | no object storage, no resumable upload, no quotas |
| Versions | none for messages or files | optimistic revision on tasks only | n/a | no history of edits or file versions |
| Audit | none (0) | per-project activity metadata (1) | n/a | no workspace audit log, no export |
| Notifications | generic desktop notice, opt-in (2) | desktop notices (2) | two copies | no preferences, no push, no do-not-disturb |
| Automation | none (0) | outbound signed webhooks with a persistent outbox and retries, no rules (3) | n/a | no rules; the delivery log has no desktop view |
| Integrations | inbound signed webhooks, GitHub events, Hito notices (3) | outbound webhooks, API tokens without scopes (3) | one signed-webhook contract | no scoped tokens, no documented public API |
| Encryption and its upgrade path | MLS, hybrid post-quantum for new conversations, downgrade detection (3) | same (3) | two copies of the MLS wrapper | classical signatures and TLS, no migration of old groups |

Two facts shape the rest. First, several rows are **two copies of the same code**, and the copies have already diverged once (Hito's recovery is missing). Second, no row is a shared service, which is correct under constraint 1 but means "shared" has to mean shared libraries and shared contracts.

## What the references teach

None of these is a dependency, and none is a target to copy.

- **Nextcloud** ([AGPL-3.0](https://github.com/nextcloud/server)): one self-hosted server with apps on top, a common user and group directory, sharing and file versions, activity log and notifications as shared services, federation between servers. We take: one directory per organisation, a shared audit and notification model, and server-to-server federation as a *later* option. We refuse: a single monolith that every app must live in, and server-side reading of files (it offers server-side encryption modes; here the sealed mode is the default).
- **SharePoint** (Microsoft 365): permissions inheritance from site to library to item, versioning and retention labels, an audit store. We take: inheritance as the permission shape (organisation → workspace → project or channel → item) and the idea that versions and audit are platform features, not app features. We refuse: a tenant-wide central service run by the vendor.
- **Confluence** (Atlassian): spaces with their own permissions, page history, templates, a marketplace. We take: space-like containers with their own permissions and page history as the model for documents, with Letra as the editor. We refuse: server-readable pages in the default mode.
- **n8n**: a workflow automation tool whose licence is the [Sustainable Use License](https://docs.n8n.io/n8n-community-license/sustainable-use-license), a source-available licence that is not OSI open source, so it is **not** a dependency or something Nodalia may embed (see [oss-reuse.md](../standards/oss-reuse.md)). We take: the shape of triggers, conditions and actions, and the discipline of retries, idempotency and delivery logs. Interoperating with it as a separate program through webhooks and an API is fine; vendoring it is not.

## Proposed architecture

### Topologies

| | Description | Needs |
|---|---|---|
| A. Standalone | One app, one server, its own accounts (today) | nothing new |
| B. Co-hosted | Ágora and Hito servers beside each other behind one reverse proxy, one sign-in through an external identity provider, one audit sink | OIDC in both servers; the shared libraries below |
| C. Several organisations | Each organisation runs its own A or B. Nothing is shared between organisations unless a later federation design adds it | nothing; federation is **not** planned in this revision |

There is no topology D "Nodalia runs it for you". Constraint 1 rules out a mandatory one, and an optional hosted service is a business decision that this document does not make.

### Layers

1. **Clients**: desktop apps (egui), later web. Each holds the keys for its sealed content and talks to one server per profile, so a person can be signed in to several organisations.
2. **App servers**: `agora-server`, `hito-server`, each owning its data and its sealed content. They stay separate processes with separate databases.
3. **Shared libraries, not services**: Rust crates both servers link, so that "shared" never means "a third server to run". Each is extracted from a duplicate that exists today.
4. **Adapters outside the core**: connectors to Odoo, SAP, GitHub, GitLab, n8n and others run as separate processes that use the public contract below. A connector that needs content is a device holding keys (a "bot device") and is visible in the device list like any other.

### Decisions by domain

| Domain | Decision | Home | Sealed-mode constraint | First slice |
|---|---|---|---|---|
| Identity | Both servers consume an external OIDC provider (Keycloak, Authentik, Entra and others) and keep local accounts as the default. A built-in provider is optional and later. SCIM provisioning after OIDC | `nodalia-identity` library | SSO proves who a person is; it does not give them keys. A new device still has to join the MLS groups | extract the duplicated account, session and TOTP code into one crate; add recovery to Hito from it |
| Organisations and teams | An organisation owns workspaces; a team is a **server-visible** group of people (metadata) used for permissions and mentions | `nodalia-org` library | team names and membership are visible to the server by design and must be labelled so | teams as metadata in one app, behind the shared types |
| Permissions | One question, "may this person read or change this item", answered by roles inherited down organisation → workspace → container → item, with a small set of custom roles later | `nodalia-org` library | removing someone's access must also remove their devices from the MLS groups; the server cannot commit that itself, so a remaining device does it (the mechanism exists: devices outside the audience are removed by a commit from a member) | per-workspace audit of role changes first, custom roles later |
| Documents and wikis | Documents are sealed blobs with a manifest, edited in Letra and Celdas, referenced from Ágora and Hito by id. Collaborative editing (CRDT) is a separate evaluation, not part of this slice | blob store trait in a shared library | the server stores ciphertext and a version chain; search is on the device | design only: manifest, version chain and key derivation from the workspace group |
| Storage | One `BlobStore` trait with a local-filesystem backend and an S3-compatible backend, so files leave the database | shared library | ciphertext only | move attachments out of SQLite behind the trait |
| Versions | Immutable sealed blobs plus a manifest listing the chain; restore is "make an older version current" | same | ciphertext and sizes visible | after storage |
| Audit | An append-only, per-workspace log of **metadata** events (who, what kind, which object id, when, from which session), hash-chained so tampering is detectable, exportable as JSON Lines. The chain uses SHA-256 from an audited crate; no new construction | `nodalia-audit` library | never content, never message or task text | Hito administrative actions first (roles, invites, tokens, MFA, project deletion), then Ágora |
| Notifications | Content-free events, delivered to the desktop by the app's own connection; per-user preferences in a shared model; mobile push only through a design that leaks no content | `nodalia-org` or its own crate | the notice says "something happened here", never what | preferences model, then do-not-disturb |
| Automation | Metadata-only rules in Hito first (trigger, condition, action, idempotent, loop-safe), executed on the server; rules that need content are executed by a bot device | Hito server | a rule cannot read a title unless a device does | persistent outbox with retries and a delivery log, which every later automation and connector needs |
| Integrations | A documented, versioned public contract: signed webhooks out, scoped API tokens in, idempotency keys, a schema version on every event, an OpenAPI description | both servers, one shared event-schema crate | metadata only by default; a connector with keys is a visible device | scoped tokens and the outbox |

### The public contract for ERP and automation tools

What a connector to Odoo, SAP, n8n or a script can count on, and what it cannot:

- **In:** a scoped, expiring token calls the public API (create a task, post a notice, read metadata). Writes accept an idempotency key.
- **Out:** every event carries a schema version, a stable id, a timestamp and an HMAC signature; delivery is retried from a persistent outbox and logged.
- **Not provided:** content. A connector that must read a task title or a message is a bot device that joined the group, is listed with a fingerprint, and can be removed.
- **Not built:** accounting, stock, payroll or procurement logic. An ERP stays the system of record for its own data and links to Nodalia objects by id.

## Where the shared code lives

[shared-libraries.md](../standards/shared-libraries.md) creates a shared repository only when two apps need the same code and it has no better home. The duplicated account, TOTP and MLS-wrapper code meets that test. **Decision (owner, 2026-12-10): everything shared for the enterprise apps lives in this repository, Foundation; no new repository is created.**

- Home: a branch of this repository, `nodalia/enterprise`, next to `nodalia/libs`, `nodalia/i18n` and `nodalia/fonts`. Unlike those it is not generated from an upstream mirror: it is hand-written, starts as an orphan branch with its own Cargo workspace, its own CI gate, tests and release notes, and changes only by pull request. Mixing it into `nodalia/libs` is ruled out because that branch is regenerated from the mirror and would overwrite it.
- Contents: `nodalia-identity`, `nodalia-org`, `nodalia-audit`, the event-schema crate and the blob-store trait. Apps consume them by git revision, like the other shared crates.
- Rules for every such crate: it never depends on an app, no two shared crates depend on each other in a cycle, and it carries its own tests and release notes. Cryptography uses maintained libraries, never primitives of our own.
- Created 2026-12-10 with its first crate, `nodalia-audit` (hash-chained audit log, 13 tests; no app uses it yet).
- Order: extract inside Hito and Ágora behind module boundaries that match the future crates, then move each module to the branch when both apps compile against it. `standards/shared-libraries.md` gets a row for the branch in the same pull request that creates it.

## Ranked next slices

Each slice moves one matrix row and says what evidence would move it.

1. **Persistent outbox with retries and a delivery log** (Hito done in 0.11.0, `tests/outbox.rs`; Ágora's own outbound needs remain). Unblocks reliable integrations. Evidence: a test that kills the receiver, restarts it and sees exactly one delivery.
2. **Workspace audit log** (Hito first). Hash-chained, exportable, metadata only. Evidence: tamper test (change a row, verification fails), export round trip, an admin-only read.
3. **Extract identity and TOTP into one crate**, give Hito recovery from it. Evidence: both servers pass the same test suite against the crate, and the drift row in [enterprise-integration.md](enterprise-integration.md) closes.
4. **Scoped, expiring API tokens** with an OpenAPI description. Evidence: a test per scope, and a connector example that uses only the contract.
5. **OIDC consumer** in both servers, then SCIM. Evidence: a run against an open-source identity provider in CI-free local testing, offboarding removes the person's devices from the groups.
6. **Blob store trait and files out of the database**, then versions. Evidence: upload, resume, restore a version, ciphertext-only on disk.
7. **Message to task and task to channel**, designed so the Ágora client creates the task and Hito never reads the message.

## Not planned

- An ERP, or any module that duplicates one.
- A mandatory or default-on central service.
- Federation between organisations' servers in this revision.
- A server-readable mode, retention or data-loss rules by content, server-side AI over sealed content.
- Embedding n8n or any source-available product.
- Claims of certification, compliance or post-quantum completeness. The post-quantum state is described in each app's `docs/security.md`: key agreement for new groups only, classical signatures and TLS, no independent audit.

## Open questions

- Whether a built-in identity provider is worth its maintenance cost, or "bring your own OIDC provider" is enough for every organisation size Nodalia targets.
- How a person's several devices are verified when SSO, not a password, proves them: this ties to the planned verified device lists and safety numbers.
- Whether documents are a feature of Ágora and Hito (a "space") or only references to Letra and Celdas files. This changes where the blob store is first used.

## Revision history

- Revision 3 (2026-12-10): the owner decided that the shared crates live in Foundation (branch `nodalia/enterprise`), not in a new repository.
- Revision 2 (2026-12-10): slice 1 (Hito webhook outbox) landed in Hito 0.11.0.
- Revision 1 (2026-12-10): first version, written with the second post-quantum slice (Ágora 0.13.0, Hito 0.10.0) as the starting point.
