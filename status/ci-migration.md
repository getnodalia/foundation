# CI migration status

Rollout of the CI and release overhaul, repository by repository. Update the row in the change that moves it.

## Step 1: redundant per-PR jobs

`request-maintainer-review.yml` goes (CODEOWNERS already requests both maintainers) and
`maintainer-triage.yml` stops running on every push. A pull request opening queues one maintainer job
instead of two, and each later push queues none. A repository without an open `next` pull request
stays pending until it has one. Check the repository has a CODEOWNERS before removing
the workflow.

| Repository | Status |
|---|---|
| abaco | nothing to remove |
| agora | nothing to remove |
| anima | done |
| balance | nothing to remove |
| bitacora | nothing to remove |
| brujula | in `next` (getnodalia/brujula#99), lands with that release |
| buzon | in `next` (getnodalia/buzon#53), lands with that release |
| celdas | done |
| circuito | nothing to remove |
| codigo | nothing to remove |
| empuje | nothing to remove |
| ensamble | nothing to remove |
| forja | done |
| foundation | done |
| guardian | nothing to remove |
| hito | nothing to remove |
| lamina | done |
| lazo | nothing to remove |
| letra | done |
| lienzo | done |
| lumbre | in `next` (getnodalia/lumbre#48), lands with that release |
| luz | done |
| malla | nothing to remove |
| mecanismo | nothing to remove |
| nodalia-design | pending |
| nodalia-launcher | nothing to remove |
| nodalia-web | pending |
| nodalix-os | pending |
| orbe | nothing to remove |
| orbita | nothing to remove |
| papel | done |
| perfil | nothing to remove |
| pliego | done |
| pluma | done |
| pulso | done |
| rumbo | nothing to remove |
| tienda | in `next` (getnodalia/tienda#27), lands with that release |
| toma | done |
| torno | done |
| trama | in `next` (getnodalia/trama#63), lands with that release |
| vinilo | in `next` (getnodalia/vinilo#106), lands with that release |
| vortia | done |

## Baseline (before)

Sample of runs since 2026-12-15: jobs waited about 2.6 hours in queue on average and ran for about 3 minutes.
Request maintainer review had 104 runs and Label and assign 259. Measure again once the pilot releases.
