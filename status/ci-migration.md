# CI migration status

Rollout of the CI and release overhaul, repository by repository. Update the row in the change that moves it.

## Step 1: redundant per-PR jobs

`request-maintainer-review.yml` goes (CODEOWNERS already requests both maintainers) and
`maintainer-triage.yml` stops running on every push. A pull request opening queues one maintainer job
instead of two, and each later push queues none. Check the repository has a CODEOWNERS before removing
the workflow.

| Repository | Status |
|---|---|
| abaco | nothing to remove |
| agora | nothing to remove |
| anima | pending |
| balance | nothing to remove |
| bitacora | nothing to remove |
| brujula | pending |
| buzon | pending |
| celdas | in `next` (getnodalia/celdas#130), lands with that release |
| circuito | nothing to remove |
| codigo | nothing to remove |
| empuje | nothing to remove |
| ensamble | nothing to remove |
| forja | pending |
| foundation | done |
| guardian | nothing to remove |
| hito | nothing to remove |
| lamina | pending |
| lazo | nothing to remove |
| letra | pending |
| lienzo | pending |
| lumbre | pending |
| luz | pending |
| malla | nothing to remove |
| mecanismo | nothing to remove |
| nodalia-design | pending |
| nodalia-launcher | nothing to remove |
| nodalia-web | pending |
| nodalix-os | pending |
| orbe | nothing to remove |
| orbita | nothing to remove |
| papel | pending |
| perfil | nothing to remove |
| pliego | pending |
| pluma | in `next` (getnodalia/pluma#106), lands with that release |
| pulso | pending |
| rumbo | nothing to remove |
| tienda | pending |
| toma | pending |
| torno | in `next` (getnodalia/torno#143), lands with that release |
| trama | pending |
| vinilo | pending |
| vortia | in `next` (getnodalia/vortia#410), lands with that release |

## Baseline (before)

Sample of runs since 2026-12-15: jobs waited about 2.6 hours in queue on average and ran for about 3 minutes.
Request maintainer review had 104 runs and Label and assign 259. Measure again once the pilot releases.
