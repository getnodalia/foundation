# Dependency register

Status: revision 1, 2026-12-17. What blocks what, across apps and shared pieces, as read on
2026-12-17. A line says who waits for whom. A dependency is closed when the thing is merged and
verified, not when a PR opens. Per-app detail stays in each app's roadmap.

## Shared pieces and their consumers

| Piece | Home | State | Waited on by |
|---|---|---|---|
| nodalia-design egui37 pin | `nodalia-design` branch `egui37`, merge SHA 2693d8f | merged; twin PRs for `main` (#134 and sequels) | Letra, Celdas, Lámina, Pluma, Lienzo pins; main-port PRs #130, #132 open |
| nodalia-assistant | `nodalia-design/packages/assistant` | implemented; consumers in review: letra#93, celdas#99, lamina#90 | Papel, Creator and Engineering assistants; Link/Verify records |
| nodalia-cloud | `nodalia-design/packages/cloud` | crate implemented; browser state #136 open; no real-server test | file browser in Office Home/Open/Save as; Launcher Accounts page (other thread) |
| nodalia-update, nodalia-secrets | `nodalia-design` | implemented | all apps |
| nodalia-trace, nodalia-knowledge | `abaco` | implemented | Vortia, Torno, Forja, Circuito reports; Learn; Verify |
| Fidelity report record | none | specified here | every importer; matrix file-format rows |
| Link, History, Verify record, Flow runner, Search, Project, Compute | none | specified in [cross-cutting-contracts.md](../standards/cross-cutting-contracts.md) | see backlog |
| Fonts, i18n inputs | `foundation` branches `nodalia/fonts`, `nodalia/i18n` | implemented | all apps |
| Nodalia Corpus | `nodalia-corpus` | no access from this session | Fidelity evidence level 3 for every app |
| Lumbre as provider | `lumbre` | 0.1.0 early foundation, no release | Assistant provider option; semantic Search; Compute for inference |

## Cross-app flows and what they wait for

| Flow | Blocked by |
|---|---|
| Celdas range or chart linked in Letra and Lámina | Link contract (this thread), Celdas export of objects by id, consumers' snapshot object; Office assistant PRs merged first to avoid file clashes |
| Ábaco result set into Nexo and Letra | Nexo repository access and state, Link, nodalia-trace Markdown/JSON (done) |
| Torno to Vortia to Nexo to documentation | Link, Project manifest, Torno export of geometry by hash, Vortia import; Nexo |
| Cloud files in Office apps | real-server test, browser UI (#136), Launcher Accounts page (Launcher thread), assistant config contract (done) |
| Vortia Verify | Vortia matrix rewrite to three dimensions; nodalia-knowledge references; tobera case files (project files `Tobera_DNI81_paquete_modificado.zip`, availability and permission to use as a regression to be confirmed by Daniel) |
| Papel to Letra/Celdas reconstruction | Papel matrix review; Fidelity report |

## Blocked on a person

- Código default branch and the 0.21.0 line (Daniel and the Código thread).
- Development Fund PRs (Daniel).
- Access for this thread to nexo, atlas, onda, relieve, nodalia-corpus (needs `add_repo` for each;
  attaching repositories is a maintainer decision).
- Launcher and Nodalix: documented contracts only; implementation belongs to the desktop thread.
