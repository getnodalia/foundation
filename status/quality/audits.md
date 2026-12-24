# Audit log and findings register

Policy: [maintenance.md](../../standards/maintenance.md). Severity P0-P3 is by impact and evidence. A
finding is **fixed** only after the fix is merged and its test or check was run; until then it is
**open**. "Measured" means a command produced it; everything else is stated as not evaluated.

## Findings register

| ID | App | Sev | Finding and evidence | Status | Regression check |
|---|---|---|---|---|---|
| Q-001 | brujula, luz, pliego, pluma, pulso, studium, toma, trama, vortia | P2 | `.github/workflows/deterministic-quality.yml` uses `actions/checkout@v4` and `dtolnay/rust-toolchain@stable` by tag/branch, not by commit SHA, against [ci.md](../../standards/ci.md) and each repo's AGENTS.md ("pin every action to a full commit SHA"). A moved tag runs new third-party code in a job that can read the repository. Seen in the checkouts on 2026-12-10 (`quality_scan.py`). | fixed: merged 2026-12-10 to 12-22 in every listed repo (last ones trama#44 and brujula#89); measured on each default branch on 2026-12-22, no unpinned `uses:` left | `scripts/check_pins.py .github/workflows` in each repo |
| Q-002 | torno (25 uses), vortia (11), nodalia-design (4), brujula (3), buzon (2), studium (2), tienda (1) | P2 | Other unpinned `uses:` references in workflows (list: `quality_scan.py --json`, `workflows.unpinned_actions`). | fixed: merged by 2026-12-22 in every listed repo (last ones torno#95, buzon#44 and brujula#89); same measurement | `check_pins.py` |
| Q-003 | studium | P2 | `ci.yml` has no `permissions:` block, so the job runs with the repository's default token permissions. | fixed: studium#97; `permissions: contents: read` is on `main` (checked 2026-12-22) | `quality_scan.py` field `without_permissions` |
| Q-004 | brujula, buzon, nodalix-os, vinilo, vortia (`vortia-core`, `vortia-lang`), nodalia-design shared crates (`egui`, `gtk`, `secrets`, `update`), torno tool crates | P3 | Crate roots carry neither the panic-shortcut `deny` attribute nor `[lints] workspace = true`, while the repositories' rules forbid `unwrap`/`expect`/`panic!` outside tests. Checked in `nodalia-design`'s four shared crates: 0 such calls in production code today, so the gap is missing enforcement, not a live panic. Not checked in the other repos. | open | `quality_scan.py` field `crate_roots_without_panic_lints`; clippy on the crate |
| Q-005 | anima, buzon, nodalia-launcher, orbe, studium | P3 | No `SECURITY.md` in the repository ([security.md](../../standards/security.md) requires the template). An organisation-level fallback was not checked. | open | file exists |
| Q-006 | 21 Rust repos (abaco, agora, brujula, buzon, celdas, circuito, codigo, forja, hito, lamina, letra, lienzo, luz, nodalia-launcher, orbe, pliego, pluma, pulso, toma, vinilo, bitacora) | P3 | No `deny.toml`. Licence and advisory checks may run elsewhere (Foundation's reusable workflows, Renovate, Guardian); not verified in this pass. | open, needs a decision on which tool is the standard (see below) | `cargo deny check` |
| Q-007 | agora, hito | P1 at filing; not affected | `libcrux-kem 0.0.9`: RUSTSEC-2026-0330 (panic on a short hybrid seed) and RUSTSEC-2026-0331 (panic on decoding short hybrid keys). Found by `cargo audit` on both lockfiles, 2026-12-10, and taken then to be the post-quantum hybrid MLS suite's KEM. It is not: `Cargo.lock` names it only because `hpke-rs 0.7.0` lists its `libcrux` backend as an optional dependency, which neither app turns on. The hybrid suite runs on RustCrypto's `x-wing 0.1.1`. | closed 2026-12-23, not affected. In both apps, the unit graph for five targets (Linux x86_64 and aarch64, Windows x86_64, both macOS) with all features holds no `libcrux-kem`. A wrong-length key, KEM output or private key is an error in both (tests on `next`: agora#83, hito#37, not merged or released yet). `cargo audit` still lists both advisories. The 0.13.1 and 0.11.1 notes, which say the apps could panic, were wrong; the correction is in each `next.md`. | `cargo tree -i libcrux-kem --target all` finds nothing to print; `a_hybrid_key_of_the_wrong_length_is_refused_without_panicking` |
| Q-008 | brujula | P1 | `snow 0.10.0`: RUSTSEC-2026-0626, a failed Noise handshake does not roll back the cipher state (unauthenticated DoS, possible leak of an encrypted public key). Patched in 0.10.2, but 0.10.2 moves the RustCrypto stack (aes-gcm 0.11, curve25519-dalek 5.1, p256 0.14...): a 344-line lockfile change tried and reverted here, so it needs its own tested upgrade. Reachability not traced. | fixed 2026-12-24 (brujula#94, afa9785): `snow` 0.10.3 on `main`; clippy and the tests of the crates without GTK pass on Linux and `cargo audit` no longer lists it. Not released yet, and no sign-in with a real phone was tried. | `cargo audit` plus the handshake tests |
| Q-009 | luz, pulso, toma, pliego | P2 | `zip` 7.2.0/7.4.0 (luz, pulso, toma) and 3.0.0 (pliego): nine advisories (RUSTSEC-2026-0367, -0368, -0369, -0429, -0545, -0546, -0547, -0548) on extraction through symlinks, SUID bits, AES-entry authentication and size preallocation. Patched in 9.0.x (major). No direct `ZipArchive::extract` call was found in the sources of luz, pulso or toma, so reachability is not shown; archives are read, which is where the preallocation and AES issues apply. | open | `cargo audit` |
| Q-010 | luz, toma, lienzo, celdas | P2 | TLS trust: `rustls-webpki 0.102.8` (luz, toma; RUSTSEC-2026-0049, -0098, -0099, -0104, -0382), `rustls-webpki 0.103.15` (lienzo, toma; -0382) and `webpki-root-certs 1.0.9` (celdas, lienzo, toma; -0383). Patches at 0.103.16 and 1.0.10. | open | `cargo audit` |
| Q-011 | lienzo, toma | P2 | `rmcp 3.6.0`: RUSTSEC-2026-0457 (OAuth client SSRF filter checks host strings, not resolved addresses) and -0462 (unbounded response buffering). Patched in 3.7.0 and 3.9.0. Applies to the MCP clients. | open | `cargo audit` |
| Q-012 | 24 repos with these versions in the lockfile | P2 | `serde_json 1.0.154` (RUSTSEC-2026-0649, -0650 stack overflow parsing untrusted `Value`, -0659) and `url 2.5.8` (RUSTSEC-2026-0592 stack overflow in `Url::origin()`). Lockfile-only fixes (1.0.157, 2.5.9). Merged: buzon #38, brujula #76, vinilo #101, lumbre #40 (lumbre also replaced yanked serde 1.0.229 and pin-project-lite 0.2.17). codigo #78 also carries the fix for Q-015, which was what kept killing its CI runner. | partly fixed: the five lockfile PRs are merged (codigo#78 on 2026-12-22); the other repos await their app threads | `cargo audit` |
| Q-013 | buzon | P1 | `lettre 0.11.24`: RUSTSEC-2026-0665 to -0669 (SMTP command injection through line breaks, header injection, `FileTransport` path traversal, quadratic DoS, predictable MIME boundaries on wasm). Buzón sends mail through `lettre`'s SMTP transport. Fixed by 0.11.26 in buzon#38, merged 2026-12-10. Reachability from user input not traced. | fixed (merged; `cargo audit` on the PR lockfile no longer lists RUSTSEC-2026-0665 to -0669) | `cargo audit` |
| Q-014 | agora, hito, luz, toma, torno, vinilo, papel, brujula, pluma | P2 | Other crypto and runtime advisories: `rsa 0.9.10` Marvin timing attack RUSTSEC-2023-0071 (no fixed 0.9 release; papel uses 0.10.0-rc.18); `crypto-bigint 0.5.5` timing (RUSTSEC-2026-0387); `curve25519-dalek 4.1.3` AVX-512 scalar-multiplication bug (RUSTSEC-2026-0620, fixed in 5.1.0); `p521 0.14.0` private-key leak with prehash signing (papel, RUSTSEC-2026-0662); `tokio 1.54.0` interval race (pluma, RUSTSEC-2026-0384, patch 1.54.1); `libsqlite3-sys 0.30.1` (agora, hito, RUSTSEC-2026-0459). Whether each code path is used was not traced. | open | `cargo audit` |
| Q-015 | codigo | P0 | Stopping an AI agent command (by hand or on timeout) ran `kill -KILL -<group>`. procps 4.0.4 (Ubuntu 24.04) reads a group whose number starts with 1 as `-1` and kills every process the person owns, with possible loss of unsaved work; with any other group nothing is killed and the command's children keep running. Reproduced in an isolated pid namespace on 2026-12-21, and it took down the CI runner of codigo#78 four times. Introduced in codigo#54 (0.14.0); 0.21.0, the latest release on 2026-12-21, has it. No other app checked out here signals a group through the `kill` program (searched 2026-12-21). | fixed on `main` (codigo#78, merged 2026-12-22, gate green): the signal goes through `rustix::process::kill_process_group`. Published in 0.22.0 on 2026-12-23 (its tag was checked for the call). macOS and FreeBSD were not run | `stopping_ends_the_whole_group_and_nothing_else` in `codigo-ai` |
| Q-016 | torno | P1 | A saved STEP file comes back broken. `nist_ctc_02_asme1_ap203.stp` (NIST, 3.4 MB) opens as a closed solid of 487 faces and 47,101,545 mm³; saved with `torno-cli run --in X --out Y.step` and reopened it is an open surface of 486 faces with no volume or mass ("face #12185 ... a NURBS form that is not its analytic surface"). The copy still holds 487 `ADVANCED_FACE`, so the face is written in a form that Torno itself then rejects; whether other programs read it was not checked. Nothing warns when saving. The other 31 files keep their solids. Measured on 0.6.1 and on `main` at c2a1bc3, 2026-12-22. | closed 2026-12-24 (torno#143, 0.7.0): the published `torno-cli` 0.7.0 saves the file and reopens it as a closed solid of 487 faces and the same volume, on Linux. Other programs were not tried | the NIST file through `scripts/real_files.py`; a reduced face in Torno's tests |
| Q-017 | celdas | P1 | Saving an `.xlsx` flattens what a drawing holds: the text of a text box keeps only the first colour and the first alignment (POI `WithTextBox.xlsx`: red left, green centred and blue right become red left three times), its inner margins and bold runs go (`simple-monthly-budget.xlsx`), theme colours of shapes and charts become fixed colours, and the number format of chart axes goes when it holds text (`DataTableCities.xlsx`: `0"°"` becomes `0`). Checked in the XML of the files, 0.23.0; the text box and the axis also on `main` at 5153572, 2026-12-22. | closed 2026-12-24 (celdas#132, `main` 9c275e8): the four named files keep what was counted, text properties, shape properties and theme colours of charts included, on Linux. Not opened in another program; 0.32.0 not published when checked | the named files |
| Q-018 | celdas | P2 | Converting to JSON aborts the program ("memory allocation of 8592023552 bytes failed") on a 103 KB workbook whose cells all repeat a string of a million letters (POI `poc-shared-strings.xlsx`, made to attack). Opening it, saving it as `.xlsx` and exporting CSV (which stops at a limit with a message) are fine. 0.23.0 and `main` at 5153572, 2026-12-22. | fixed 2026-12-24 (`main` 9253878, 0.31.0): the conversion ends in an error that says to save as `.xlsx`. The release was still a draft when checked | the same file to `.json` ends in an error |
| Q-019 | circuito | P1 | Two imported KiCad demo boards cannot be manufactured from Circuito: the bill of materials refuses the whole board when footprints share a reference (`microwave.kicad_pcb`, four parts named POLY) or have none (`One-Air-Max.kicad_pcb`, six drawings without pads); the app's thread reports the same for the pick-and-place file and the package. The boards themselves open and `circuito drc` checks them. Measured on 0.17.0 and on `main` at edd6621, 2026-12-22. | fixed on `main` (circuito#81, c47c65f, merged 2026-12-23): checked there with both files. `microwave` gives the bill and four positions with a warning about POLY; `One-Air-Max` gives 202 parts and 187 positions (the 15 missing are through-hole or excluded in the KiCad file) and names the six drawings left out. 0.24.0 is not published yet | both boards give a bill of materials with a warning |
| Q-020 | trama | P2 | 9 of 157 real Penpot files (design systems of up to 82 MB) are refused by a limit of the importer ("JSON structure exceeds import value budget"), and 51 in Penpot's older binary format are refused as "invalid ZIP", which does not tell the person what is wrong. 0.7.3, 2026-12-22. | fixed on `main` (trama#58), checked at 220cdc6 on 2026-12-23: 104 of the 157 open, save and reopen with the same content, the 51 old ones say how to convert them and 2 are not Penpot exports; 9 damaged copies, no crash. Not in a published release yet | the same files |
| Q-021 | forja | P3 | One entity of ezdxf's `uncommon.dxf` is not read and is missing from the saved copy. Forja says so when it opens the file, so the loss is announced. 0.17.0, 2026-12-22. | open | the same file |
| Q-022 | lamina | P3 | Saving renumbers the build groups of an animated slide: a slide with 7 text animations in the XML still has 7, but Lámina counts 2 when it reopens the copy (POI `...HowWeRefactor.pptx`, slide 27). Whether it plays differently was not checked. 0.18.0, 2026-12-22. | open | the count is the same after saving |
| Q-023 | codigo | P2 | After opening a small file from *Go to file…*, the keyboard reaches nothing until a click: the editor asks for the focus in the frame after the dialog closes, when egui still refuses it. Seen in the window on `main` at c218d5a, 2026-12-22. | fixed on `main` (codigo#87, 9765bc8; tests run again there on 2026-12-23). Not in a published release yet | `focus_tests` fails without the fix |
| Q-024 | codigo | P2 | Project search skips matches past byte 400 of a line, which *Replace all* does change, and files over 2 MB, without saying so. `interface` in the TypeScript repository: 125,971 matches, `git grep` finds 163,664. `main` at c218d5a, 2026-12-22. | fixed on `main` (codigo#87, 9765bc8; tests run again there on 2026-12-23). Not in a published release yet. 163,664 now; the limit is 16 MB and files over it are still skipped without a word | search tests; the count against `git grep` |
| Q-025 | codigo | P2 | Files that mix line endings: with more CRLF than LF, saving rewrites the untouched LF lines (10,107 files of TypeScript and Rust); with more LF, `End` puts the caret inside a `\r\n` and converting to CRLF writes `\r\r\n` (these two read in the code and covered by tests). `main` at c218d5a, 2026-12-22. | fixed on `main` (codigo#87, 9765bc8; tests run again there on 2026-12-23). Not in a published release yet. No file of the TypeScript and Rust repositories changes | `mixed_line_endings_survive_editing_and_saving` |
| Q-026 | codigo | P3 | Enter in *Go to file…* with no match leaves the field without the keyboard. `main` at c218d5a, 2026-12-22. | fixed on `main` (codigo#87, 9765bc8; tests run again there on 2026-12-23). Not in a published release yet | `picker_tests` |
| Q-027 | foundation | P2 | A release stops for good when GitHub fails between the tag and its draft: the next run finds the tag, says "nothing to release" and ends green. It happened: brujula v0.12.0 and buzon v0.2.0 (2026-12-17, HTTP 500 in the brujula log) have a tag and never had a release. | fixed on `main` (foundation#86, merged 2026-12-23; its eight tests pass there). Not yet seen on a real failed release. Apps get it when they move their Foundation pin; brujula v0.12.0 and buzon v0.2.0 still have no release | `scripts/test_release_tag.py` (five of its eight tests fail without the fix) |
| Q-028 | codigo, nodalia-launcher | P2 | The default branch on GitHub is an old working branch (`claude/project-thread-ma6s06`, 51 commits behind `main`; `claude/project-thread-klml6q`, 53 behind). Visitors read and clone old code, scheduled workflows run on it, and the first scan of codigo (dc7145e) measured it instead of `main`. Read from the API on 2026-12-23. | open: the owner agreed on 2026-12-23, but this is a repository setting that only they can change; still the old branches that day | `default_branch` is `main` |
| Q-029 | foundation | P3 | Reusable workflows: `rust-gate.yml` pasted an input into a shell script; `git-sources.yml` accepted packages from any registry, not only crates.io; actionlint was downloaded without a checksum; `test_parity_audit.py` ran nowhere. No app has a package from another registry (checked in the lockfiles checked out here). | fixed on `main` (foundation#86, merged 2026-12-23; the self-check passed on the pull request) | actionlint; the self-check |
| Q-030 | nodalia-design (`nodalia-cloud`) | P2 | With two apps open on one cloud account, each rewrote the whole index from what it read at start: a file saved offline in one left the upload queue, and opening it later downloaded over it. Reproduced with two `Mirror`s on b31650f, 2026-12-23. It would be P1 in a published app, but no app uses `Mirror` yet. | fixed on `main` (nodalia-design#193, 09f486e, merged 2026-12-23; the 47 cloud tests pass there on Linux) | `mirror::tests::two_apps_on_one_account_keep_each_others_queue` and three more |
| Q-031 | nodalia-design (`nodalia-assistant`) | P2 | The assistant followed redirects with the `x-api-key` header, so an address that redirects sent the person's key to another server (received by a second local server in the test). It takes a custom address or a provider that redirects. b31650f, 2026-12-23. | fixed on `main` (nodalia-design#193, 09f486e, merged 2026-12-23; the 72 assistant tests pass there on Linux). Apps get it when they move their pin | `a_redirect_never_takes_the_key_to_another_server` |
| Q-032 | nodalia-design (`nodalia-update`) | P3 | On Linux the AppImage installed was not hashed again against the verified digest, as macOS and Windows do. Read in the code, b31650f, 2026-12-23. | fixed on `main` (nodalia-design#193, 09f486e, merged 2026-12-23; the 67 update tests pass there on Linux). Apps get it when they move their pin | `a_package_that_changed_since_it_was_verified_is_not_installed` |
| Q-033 | nodalia-design (`nodalia-cloud`) | P3 | A transfer with a server that stops answering halfway has no time limit, so that upload or download never ends. Read in the code, not reproduced; ureq offers only a limit for the whole body, which a large file would hit. | open | none yet |
| Q-034 | circuito | P1 | The "do not populate" mark of a KiCad board is dropped without a word: `One-Air-Max.kicad_pcb` marks 11 parts `dnp` (R8, R23, R25, R73 to R78, C71, C72) and all 11 are in the bill of materials and, where they have a position, in the pick-and-place file, so an assembler would buy and fit them. The importer of boards (`circuito-kicad/src/pcb.rs`) reads `exclude_from_bom` and `exclude_from_pos_files` but not `dnp`; the one of schematics does read it. Measured on `main` at c47c65f, 2026-12-23. | fixed on `main` (circuito#84, ad902b8, merged 2026-12-23): with the same board the 11 parts are out of the bill and the positions, a warning names them, and `export-kicad` writes the mark back. Solder paste was not checked here. Boards imported before 0.24.1 have to be imported again; 0.24.1 is not published yet | the 11 parts are left out or marked, and `export-kicad` keeps the mark |

Checked and **not** findings (kept so the next pass does not repeat them):

- Secret-shaped strings in `codigo` (`crates/codigo-quality/src/lines.rs`), `papel`
  (`crates/sign/tests/it/crypto.rs`) and `guardian` tests are fixtures for secret detectors; no live
  credential pattern was found in any of the 37 checkouts.
- `torno` runs `pull_request_target` in `claim.yml` and `triage.yml`; `claim.yml` checks out only
  `scripts/claim` from the base branch and never PR code.
- `continue-on-error: true` in `torno` (sccache download) and `nodalia-design` (an informational Keychain
  control step) is commented with its reason and is not on a gate.
- The raw count of `unwrap`/`expect`/`panic!` in non-test code is too noisy to use: parser helpers named
  `expect(...)` and test-only files outside `tests/` inflate it. Real enforcement is clippy with the
  panic lints denied (Q-004).

## Audit entries

### 2026-12-10: first cross-app pass (level 3, static only)

- **Scope.** 37 local checkouts of active repositories at their default branch (commits in
  `registry.toml`). Method: `scripts/quality_scan.py` over files, then re-reading every candidate in the
  code. Nothing was built, run or fuzzed; no network tool was used.
- **Found.** Q-001 to Q-014 above: no P0; four P1 (Q-007, Q-008, Q-013, all open) and the rest P2/P3. Q-001 to Q-006 come from the static scan; Q-007 to Q-014 from `cargo audit` 0.23.0 against the RustSec database fetched on 2026-12-10, run on the `Cargo.lock` of 26 repos (guardian is Python, nodalia-design and nodalix-os have no root lockfile and were not audited).
- **Fixed.** Nothing is recorded as fixed: five lockfile PRs are open (buzon#38, brujula#76, vinilo#101, lumbre#40, codigo#78; they clear the `cargo audit` result for serde_json, url, lettre and cookie on those lockfiles, checked locally). Their build and tests have not been run here; CI will.
- **Dependencies.** Known-vulnerability check only (RustSec). Licences, abandoned crates, duplicate versions and enabled features were not reviewed. Advisory counts per repo are in `registry.toml` (`security`).
- **Performance.** Not evaluated. No benchmark was run; budgets are not defined by this entry.
- **Not evaluated.** Runtime behaviour, clippy, tests, fuzzing, reachability of the advisories above, licences,
  real-file interoperability, installers, platform runs, UI, accessibility, scientific accuracy, the
  repos with no local checkout (`nexo`, `nodalia-corpus`, `atlas`, `onda`, `relieve`).
- **Reuse.** The 2026-12-03 gap audit (`audit/brechas-apps-2026-12-03.md`, functional gaps) and the app
  threads' own parity matrices were not repeated; this pass is about internal quality.
- **Limits.** An internal, automated first pass by an AI agent. It is not an independent audit and
  proves nothing about the absence of bugs.
- **Next.** Level 2 audits follow `next_review` in the registry, security-sensitive and infrastructure
  repos first; level 3 again by 2027-01-10.

### 2026-12-22: follow-up of the first pass

- **Merged.** Q-001, Q-002 and Q-003 closed; the five lockfile PRs of Q-012 are in.
- **New.** Q-015 (P0, codigo), found while looking for the cause of codigo#78's dead CI runners: a runner that
  "lost communication with the server" on every attempt was the symptom of a product bug, not of the
  infrastructure. The first pass was static and did not find it.
- **Pending.** A Código release with the Q-015 fix (0.22.0, codigo#79). Q-004 to Q-011 and Q-014 stay open.

### 2026-12-22: first real-file pass (17 apps, published versions)

- **Scope.** 2,525 real files and 823 damaged copies, command line only; table, sources and limits in
  [`real-files.md`](real-files.md). It is one step of a level 2 audit, not an audit of those apps.
- **Found.** Q-016 to Q-022: three P1 (Torno, Celdas, Circuito), two P2, two P3. One abort (Q-018) and no hang.
- **Fixed.** Nothing yet; each finding goes to its app.
- **Changed here.** The pass is now a rule of the policy, `scripts/real_files.py` repeats it, and the weekly
  reminder lists every app that has not been tried in 92 days.

### 2026-12-22: Código with whole repositories (part of its level 2 audit)

- **Scope.** `main` at c218d5a: every file of Linux (204d9a6), Rust (7e1da70), TypeScript (fa38120) and CPython
  (083a1bf) opened, parsed, edited, undone, saved and compared through the engine (239,508 files), and the window
  on Linux with the first and part of the third. `cargo audit`: no vulnerability, only unmaintained and yanked crates.
- **Found.** Q-023 to Q-026: three P2 and one P3. No crash and no hang. 242 binary files refused, as intended.
- **Measured** (4 cores): listing Linux 0.3 s, git status 0.7 s, searching it 4.7 s (5.3 s with codigo#87); a header
  of 152,000 lines opens, scrolls and edits with the program under 290 MB.
- **Unexplained.** One `Ctrl+S` did nothing while the machine was compiling; seven later tries saved.
- **Not done.** Architecture and security review, macOS, Windows, language servers, terminal and AI. The level 2
  audit stays due.

### 2026-12-23: Foundation (level 2) and verification of merged fixes

- **Scope.** `main` at 9ce4a77: the 17 workflows and the Python scripts read in full except `nodalia_libs.py`, all script tests run,
  actionlint, pins, and the tags and releases of 29 repositories compared through the API.
- **Found.** Q-027 (P2), Q-029 (P3) and, in passing, Q-028 (P2). No secret or write token reaches code from a pull request.
- **Verified.** Q-015, Q-020 and Q-023 to Q-026, each as its row says.
- **Not done.** `nodalia_libs.py` beyond its tests, the `vendor/*` and `nodalia/*` branches (the shared crates), Windows, FreeBSD
  and Nix workflows were read, not run.

### 2026-12-23: nodalia-design shared crates (level 2, partial)

- **Scope.** b31650f: `cloud`, `assistant` (network and keys), `update` and `open` read; `secrets` only by its
  tests. `cargo audit` on all eleven lockfiles; `cargo test` on Linux for the five crates.
- **Found.** Q-030, Q-031 (P2), Q-032, Q-033 (P3). `serde_json` 1.0.154 in three lockfiles (Q-012) and
  `quick-xml` 0.38 in one, updated in nodalia-design#193; the parts of `quick-xml` its advisories name are not called.
- **Sound.** Downloads are refused without a SHA-256, key and password only travel encrypted or on the
  local network, cloud paths cannot leave the cache, the hand-over between launches checks a token.
- **Not evaluated.** `egui`, `gtk`, `caption`, `splash`, `global-menu`, `typography`, the web packages, macOS
  and Windows, a real WebDAV server, performance.

### 2026-12-23: verification of merged fixes

- **Verified on `main`.** Q-019 (circuito c47c65f, both boards), Q-027 and Q-029 (foundation 96f91f3), Q-030 to
  Q-032 (nodalia-design 09f486e), each as its row says. Linux only.
- **Found.** Q-034 (P1), by comparing the parts list Circuito makes of a real board with the marks in the KiCad file.
- **Still open.** Q-016 (torno) had no pull request; Q-017 and Q-018 (celdas) are not merged.
- **Later the same day.** Q-034 (circuito ad902b8), with the same board; Linux only.

### 2026-12-24: Brújula Q-008

- **Verified on `main`.** `snow` 0.10.3 at afa9785. `cargo audit` on that lockfile still lists RUSTSEC-2026-0387
  (`crypto-bigint`) and RUSTSEC-2026-0620 (`curve25519-dalek`), which were there before this change.
- **Not done.** The GTK application, a real phone, and whether either remaining advisory is reachable.

### 2026-12-24: Celdas Q-017 and Q-018

- **Checked.** `celdas-cli` built from `main` 9253878 on Linux, run on the same files; the XML of the originals and the saved copies compared.
- **Result.** Q-018 fixed. Q-017 narrowed to what charts lose.
- **Not done.** No window was opened, and the saved files were not opened in another program.

### 2026-12-24: Torno Q-016 and Celdas Q-017

- **Torno.** Published `torno-cli` 0.7.0 for Linux x86_64, checksum verified. `nist_ctc_02_asme1_ap203.stp` saved to STEP
  and reopened: closed solid, 487 faces before and after, volume 47,101,545.6 mm³ before and after, area within 7 mm²
  of 2.48 million.
- **Celdas.** `celdas-cli` built from `main` 9c275e8. `DataTableCities.xlsx` keeps `txPr` 5, `spPr` 16 and 20 theme
  colours, `simple-monthly-budget.xlsx` 4, 8 and 15, and `WithTextBox.xlsx` its colours and alignments.
- **Not done.** No window was opened, the saved files were not opened in another program, and the other 31 STEP files
  were not rerun.
