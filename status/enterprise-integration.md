# Ágora and Hito: integration matrix

Status: revision 3, 2026-12-10. Self-audit from the code and tests of getnodalia/agora (main after #68) and getnodalia/hito (main after #23); revision 2 re-reads both after Ágora 0.13; revision 3 adds Hito 0.11.0's webhook outbox.0 and Hito 0.10.0. Per-app matrices: [agora docs/parity.md](https://github.com/getnodalia/agora/blob/main/docs/parity.md), [hito docs/parity.md](https://github.com/getnodalia/hito/blob/main/docs/parity.md).

Levels, never percentages: 0 does not exist, 1 prototype, 2 basic, 3 usable and tested, 4 professional, 5 demonstrable parity for the defined scope, 6 demonstrable superiority. "Reference" rows name a capability of products people compare against; this revision has **not** re-checked them against current vendor documentation, so do not quote a row as a comparison before doing that.

## Roles

- Hito is the source of truth for projects, tasks, dependencies and planning.
- Ágora is the source of truth for messages, conversations and presence.
- Both seal their content end to end (MLS). Each server sees metadata only, so anything that needs text on a server (search, text rules, bots, AI) is either impossible in the default mode or runs on a device holding the keys.

## Matrix

| Capability | Reference | Level | Today | Evidence | Limits | Next |
|---|---|---|---|---|---|---|
| Task events as chat notices | Jira/Linear/Asana Slack apps | 3 | Hito signs a webhook (`X-Hito-Signature: sha256=<HMAC of the body>`); Ágora verifies it per channel and shows Hito's `text` line as a server-readable notice | agora `tests/integrations.rs` (signed notice arrives once, unsigned and wrongly signed refused, admin-only management); hito `tests/mvp.rs` (delivery), `tests/outbox.rs` (retries, restart, refusal, manual retry) | Metadata-only text (no task title, by design). Hito stores each delivery before sending it, retries for about 21 hours, keeps a log (API only, no desktop view) and sends a stable `X-Hito-Delivery` id; delivery is at-least-once and Ágora drops a repeated identical body. Hito refuses private destinations unless `allow_private_webhooks` is on | Delivery log in the Hito desktop app; event schema version (P2) |
| Webhook destination safety | any | 3 | Hito resolves the host, checks every address, pins the connection, no redirects; link-local always refused | hito `net_guard` tests, `mvp.rs` SSRF tests | Allow flag is server-wide, not per hook | Per-destination allow list |
| Hito panel inside Ágora | Slack Jira Cloud app, Teams Planner tab | 2 | Ágora desktop lists projects and my tasks through a `hito_pat_` token and `hito-client`; read only | agora desktop `integrations.rs` | Metadata only; no actions; token is pasted by hand; no link from a message to a task | Open task in Hito from a message; assign from the panel |
| Message to task | Slack "create issue", Teams message action | 0 | none | | Needs a device that holds the keys to read the message, then a Hito write with the user's own token | Design with both threads: the Ágora client creates the task, Hito never reads the message |
| Task to conversation | Linear/Jira thread per issue | 0 | none | | | A channel or thread per project, created on request |
| Presence and notifications across apps | Teams/Slack | 0 | each app has its own, content-free notifications | agora `apps/agora-desktop/src/notify.rs` | No shared "do not disturb" | Shared workspace state (see below) |
| Shared identity and sessions | Atlassian/Slack accounts | 0 | separate accounts, passwords and sessions per app | | Two sign-ins, two 2FA enrolments | Shared identity crate first, then OIDC and SCIM: design in [enterprise-infrastructure.md](enterprise-infrastructure.md) |
| Shared 2FA code | n/a | 1 | Hito's TOTP is a copy of Ágora's | hito PR for two-step verification | Two copies drift | Extract one crate used by both |
| Audit log across apps | Enterprise audit APIs | 0 | each app keeps activity metadata only | | No unified or exportable log | Hash-chained, metadata-only workspace audit log, Hito first (design in [enterprise-infrastructure.md](enterprise-infrastructure.md)) |
| Hybrid post-quantum key agreement in both apps | Signal PQXDH, iMessage PQ3 | 3 | Both apps create new groups with ML-KEM-768 + X25519 when every device can, show the suite, flag a server that stops accepting hybrid keys and can require it (`require_post_quantum`) | agora `tests/post_quantum.rs` (6), hito `tests/post_quantum.rs` (6), each app's `e2e` tests | Same limits in both: existing groups stay classical, signatures and client TLS are classical, the MLS suite is an Internet-Draft, no independent audit, two copies of the wrapper | Migrate old groups; verified device lists; extract the shared wrapper |

## Rules for new integration work

- Never send content to a server that the app seals. Metadata and a short content-free `text` are the contract.
- Any inbound call is signed and checked in constant time; any outbound call goes through the destination checks above.
- A feature counts only when a test drives both ends. Two apps' unit tests do not make an integration.
- No production data is read or migrated to build or test these.

## Revision history

- Revision 1 (2026-12-09): first matrix.
- Revision 2 (2026-12-10): added the post-quantum row (both apps), pointed the identity and audit rows at the new design in [enterprise-infrastructure.md](enterprise-infrastructure.md).
