# Parity audit: real state of every repository

Status: revision 1, 2026-12-17. Read on 2026-12-17 from the GitHub API with
[`scripts/parity_audit.py`](../scripts/parity_audit.py) (default branch, matrix files and their
review date, latest **published** release, open PRs). The table is a snapshot of facts; the
judgement below it is this audit's. This file never holds a parity percentage: each repository's
matrix is the source of truth ([parity-matrix-schema.md](../standards/parity-matrix-schema.md)).
Refresh the table by running the script; edit only the judgement sections by hand.

Not read in this audit: Nexo, Atlas, Onda, Relieve and nodalia-corpus (the session has no access
to them; see [dependencies.md](dependencies.md)), local uncommitted work of any thread (nothing here
speaks for it), issues and maintenance reports (not yet swept), and behaviour of the apps
themselves (no app was run for this audit).

## Snapshot

| Repo | Branch | Matrix files (review date) | Latest release | Open PRs |
|---|---|---|---|---|
| letra | main | `target-app-parity.md` 2026-10-10 | v0.11.0 (2026-12-17) | 2 |
| celdas | main | `target-app-parity.md` 2026-10-11 | v0.15.0 (2026-12-17) | 1 |
| lamina | main | `target-app-parity.md` 2026-10-14 | v0.10.0 (2026-12-17) | 2 |
| papel | main | `target-app-parity.md` 2026-10-28 | v0.2.6 (2026-12-03) | 4 |
| lienzo | nodalia | `target-app-parity.md` 2026-10-12 | v0.6.0 (2026-12-09) | 4 |
| pluma | master | `target-app-parity.md` 2026-10-10 | v0.4.1 (2026-12-17) | 3 |
| luz | main | `target-app-parity.md` 2026-10-10 | v0.4.0 (2026-12-09) | 0 |
| toma | main | `target-app-parity.md` 2026-10-10 | v0.7.0 (2026-12-09) | 0 |
| pulso | main | `target-app-parity.md` 2026-10-12 | v0.4.1 (2026-12-03) | 0 |
| pliego | main | `target-app-parity.md` 2026-10-10 | v0.3.2 (2026-12-03) | 0 |
| anima | main | none found | v0.3.1 (2026-12-03) | 3 |
| trama | main | `target-app-parity.md` 2026-11-15 | v0.7.0 (2026-12-09) | 1 |
| vortia | main | `PARITY.md` 2026-12-10 | v0.31.0 (2026-12-17) | 6 |
| torno | main | `industrial-parity.md` 2026-12-11 | v0.6.1 (2026-12-11) | 1 |
| forja | main | `target-app-parity.md` 2026-10-24; `parity-matrix.md` 2026-12-11 | v0.15.0 (2026-12-11) | 0 |
| abaco | main | `parity.md` 2026-12-11 | v0.30.0 (2026-12-11) | 0 |
| circuito | main | `parity.md` 2026-12-11 | v0.16.0 (2026-12-11) | 0 |
| agora | main | `parity.md` 2026-12-10 | v0.13.1 (2026-12-10) | 3 |
| hito | main | `parity.md` 2026-12-10 | v0.11.1 (2026-12-10) | 0 |
| codigo | claude/project-thread-ma6s06 | none found | v0.21.0 (2026-12-10) | 3 |
| orbe | main | `parity.md` 2026-12-03 | v0.3.1 (2026-11-27) | 0 |
| lumbre | main | none found | none | 8 |
| guardian | main | none found | none | 0 |

## Findings

1. **Every Office and Creator matrix is stale.** Letra, Celdas, Lámina, Papel, Lienzo, Pluma, Luz,
   Toma, Pulso, Pliego, Trama and the older Forja matrix were last reviewed between 2026-10-10 and
   2026-11-15, before at least one release published in December (Letra 0.11.0, Celdas 0.15.0,
   Lámina 0.10.0 and Pluma 0.4.1 were published on 2026-12-17). Their absences are leads, not
   facts. Their percentages and hours are inherited from the upstream projects the code began from
   and have not been re-evaluated independently; they carry `legacy (not re-evaluated)` status
   until each app re-scores under the common method. `status/apps.md` rows repeat those estimates
   and must be treated the same way.
2. **Matrices with a December review**: Vortia (revision 13, 2026-12-10, but 0.31.0 is out), Torno
   (version 13, 2026-12-11), Forja `parity-matrix.md` (2026-12-11), Ábaco (revision 20, 2026-12-11,
   0.30.0), Circuito (revision 29, 2026-12-11, 0.16.0), Ágora (revision 3) and Hito (revision 4)
   (2026-12-10). These follow a per-row evidence style already; they still need the three
   dimensions, measured/estimated tags and a differentiation section.
3. **No matrix found** in Ánima, Código, Lumbre, Guardian. Orbe has `docs/parity.md` dated
   2026-12-03.
4. **Código's default branch is a thread branch** (`claude/project-thread-ma6s06`), `main` carries
   0.19.0-dev while 0.21.0 is published, and PR #71 (AI agent execution, multilingual UI, code
   folding) targets that thread branch, not `main`. A release came from a line `main` does not
   contain. Needs a decision from the Código thread and Daniel: reconcile `main`, reset the default
   branch.
5. **Four "Link the Nodalia Development Fund" PRs** (lienzo#111, vortia#328, agora#73 as drafts;
   foundation#65 ready) were opened by an outside tool on 2026-12-10. Funding links in the apps are
   a maintainer decision and this audit does not act on them; Daniel decides.
6. **Release versus integration**: Lienzo's default branch is `nodalia` and has 0.6.0 published
   2026-12-09; Pluma's `master` carries 0.5.0 work in open PRs (#86, #87, #88) while 0.4.1 is the
   published release. Lámina has two open feature PRs (0.11.0 and 0.12.0 both numbered), Letra and
   Celdas likewise: version numbers collide until the assistant and chrome PRs are sequenced.
7. **Dependency-bot PRs waiting**: Papel 4 (oldest 2026-12-07), Lienzo 2, Ánima 3, Vortia 2,
   Lumbre 8. The standing rule is to merge them, porting code when a major bump needs it. Majors
   (wgpu 31, naga 31, zbus 6, ubuntu 26) need a build, not a click.
8. **Unmerged CI pin PRs**: trama#44, torno#95 (open since 2026-12-10).
9. **Guardian and Lumbre publish no releases.** Guardian is Python, last pushed 2026-11-27.
10. **Obsolete references**: the matrices mention model names, upstream capability counts and agent
    hours (Pluma's matrix has hundreds of such lines; Lienzo, Trama, Pulso dozens). A sweep that
    moves them to a History section belongs to each app's next matrix PR under the schema.

## What this audit does not support

It does not show any feature is absent or present. It shows which documents cannot be trusted
without re-checking and where integration is blocked. Behavioural and test-level verification is
per app and is the content of each matrix rewrite.
