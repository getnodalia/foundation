# Release and versioning

## Versions

- SemVer per app. `main` may carry a `-dev` pre-release; the release commit carries the plain version.
- A patch release need not ship on every platform or edition at once: a macOS-only fix can be
  `x.y.z` for macOS alone, and the release notes say so.
- Cut a release when the [batch](#work-in-batches) has enough fixes and features to be worth it,
  then update the website and README to match. Never one release per change.
- Nobody pushes tags by hand. A release starts when a version bump lands on the default branch
  with its hand-written notes, `docs/release-notes/vX.Y.Z.md`: Foundation's `release-tag.yml`
  tags that commit and drafts the release with the notes as its body (see the pipeline below).

## Work in batches

Nodalia is built by one maintainer and their agents, and the whole organization shares about 20
concurrent runners. Every push to a pull request and every release starts a full set of runs, so a
pull request and a version per feature fill the queue and delay everything else.

- Each repository has one `next` branch and one open pull request from it (two only when the pieces
  cannot ship together). Every feature and fix for the next version goes there, also from parallel
  agents: fetch and merge before pushing, never force-push. The maintainer has authorised pushing
  to the shared `next` branch (2026-12-23); it covers no other shared branch.
- Run the gate locally and push finished work together, not one push per commit.
- Do not bump the version or add release notes while the batch is open. Both go in the last commit,
  once the batch is worth releasing.
- Merging that pull request releases the version. Never weaken or skip checks because the batch is
  large.
- An important fix (security, a serious performance problem, a serious bug such as a crash, data
  loss or a broken install or update) does not wait: it goes in its own pull request and ships
  quickly as a patch release (`x.y.Z`). Then merge the default branch into `next`.

## Release pipeline (layer 3 of [ci.md](ci.md))

1. On every push to the default branch, `release-tag.yml` reads the version from the manifest. When
   it is a release version, is not tagged yet and has its notes file, it tags the pushed commit
   and creates a **draft** release whose body is the notes file. Otherwise it does nothing.
2. The same run calls the app's packaging workflows with the tag (`workflow_call`; a tag pushed
   with `GITHUB_TOKEN` starts no other workflow). Each builds from the tagged commit on standard
   runners and fails if the tag and the manifest disagree.
3. Smoke-test each artifact: install or unpack it on a clean runner and launch the binary
   (`--version` or a headless run).
4. SHA-256 checksums for every artifact; attest provenance where supported.
5. Upload to the draft release on the app's own repository.
6. `release-publish.yml` runs after every packaging job and publishes the draft. If any platform
   failed, the release stays a draft for a maintainer to look at.
7. After publishing: download the published assets, verify checksums, and check the website's
   download buttons resolve to them.

The caller, in each app (`.github/workflows/release-auto.yml`):

```yaml
on:
  push:
    branches: [main]
  # A draft whose packaging failed: fix it, then run this by hand with retag-draft.
  workflow_dispatch:
    inputs:
      retag-draft:
        type: boolean
        default: false
permissions:
  contents: read
concurrency:
  group: release-auto
  cancel-in-progress: false
jobs:
  tag:
    permissions:
      contents: write
    uses: getnodalia/foundation/.github/workflows/release-tag.yml@<sha>
    with:
      name: Lienzo
      notes-check: scripts/check-release-notes.sh
      retag-draft: ${{ inputs.retag-draft == true }}
  linux:
    needs: tag
    if: needs.tag.outputs.created == 'true'
    permissions:
      contents: write
    uses: ./.github/workflows/release-linux.yml
    with:
      tag: ${{ needs.tag.outputs.tag }}
  publish:
    needs: [tag, linux]
    permissions:
      contents: write
    uses: getnodalia/foundation/.github/workflows/release-publish.yml@<sha>
    with:
      tag: ${{ needs.tag.outputs.tag }}
```

When a platform fails and the fix lands after the tag, run the caller by hand on the fixed commit
with `retag-draft`: while the release is still a draft, its tag moves to that commit and every
platform builds again. A published release keeps its tag.

A failed platform blocks the draft unless the workflow has an explicit, documented
"draft without platform X" input that a maintainer chose for that run.

### The same files in every app

Every app releases through the same files, copied from [`templates/`](../templates/):

| File | Template | What changes per app |
|---|---|---|
| `.github/workflows/release-auto.yml` | `templates/workflows/release-auto.yml` | product name, default branch, packaging jobs |
| `.github/workflows/release-notes.yml` | `templates/workflows/release-notes.yml` | default branch |
| `scripts/check-release-notes.sh` | `templates/scripts/check-release-notes.sh` | `app=` (package prefix); how the version is read, for a manifest other than `Cargo.toml` |
| `docs/release-notes/README.md` | `templates/release-notes/README.md` | the app's name |
| `.github/workflows/release-{linux,macos,windows}.yml` | the app's own | built with `workflow_call` input `tag`, fail when it disagrees with the manifest |

*Release notes are written* (the `check` job of `release-notes.yml`) is a **required check**: it
fails a pull request that bumps the version without complete notes, or that adds or edits an
incomplete notes file. After a merge, the same workflow copies a changed notes file into the
release of its tag. There is no other way to release: no `release` branch, no workflow started by
pushing a tag.

A release that ships on some platforms or editions only (a macOS-only patch) passes
`latest: false` to `release-publish.yml`, so installed copies on the other platforms keep the
newest release that has their package.

## Platforms

| Platform | Artifacts | Notes |
|---|---|---|
| Linux | AppImage, `.deb`, `.rpm`, tarball; Flatpak where the app has a manifest | built on `ubuntu-24.04`; smoke-tested on clean distro containers |
| macOS | one `.dmg` per edition, Apple Silicon (plus Intel or universal where the app supports it) | built on standard `macos-15` / `macos-26` runners (never `xlarge`); **unsigned and not notarised** (Nodalia has no Apple Developer ID); every DMG opens a designed install window with its own app-coloured background |
| Windows | MSI (and portable zip where useful), x64 and ARM64 | signed only if a free signing route is configured |

Updater endpoints point at `getnodalia/<repo>` GitHub releases or `getnodalia.com`. An app never
checks a third party's release feed.

## Website

App pages live at `getnodalia.com/<app>`. The download button detects the OS and offers the
latest release assets from GitHub. Update the page and the README in the release PR.
