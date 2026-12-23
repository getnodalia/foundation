# Real-file results

Latest result per app of the [real-file pass](../../standards/maintenance.md#real-files). Sources, commits
and licences: [`real-files.toml`](real-files.toml). A number here was printed by `scripts/real_files.py`;
what nobody ran says so.

## 2026-12-22, first pass

**What it was.** 2,525 real files and 823 damaged copies through the command line of 17 published apps on Linux
x86-64 (4 cores, 15 GB): open, save, reopen, compare. Sizes: small under 100 KB, medium under 10 MB, large above.

**What it was not.** No app's window was opened, nothing was edited beyond a rotation or an exposure change, and
nothing was compared with the original program (Word, AutoCAD and so on). Reading back our own copy does not prove
that another program reads it. Very heavy files (77 to 254 MB) are measured by separate work on speed.

| App | Version | Files (small / medium / large) | Same after saving | Changed | Refused | Failed | Damaged copies | Largest | Slowest step | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|
| Letra | 0.16.0 | 467 (405 / 62 / 0) docx, doc, odt, rtf | 411 | 24 | 32 | 0 | 225, no crash | 6.2 MB | 1.6 s | 226 MB |
| Celdas | 0.23.0 | 260 (235 / 25 / 0) xlsx, xlsm, csv | 195 | 51 | 13 | **1 crash** | 40, no crash | 2.9 MB | 5.8 s | 4,114 MB (the crash) |
| Lámina | 0.18.0 | 173 (121 / 52 / 0) pptx, pptm | 158 | 4 | 11 | 0 | 120, no crash | 2.3 MB | 0.4 s | 171 MB |
| Lienzo | 0.7.2 | 305 psd, psb, jpg, tiff | 296 | 9 | 0 | 0 | 80, no crash | 10.5 MB | 1.9 s | 423 MB |
| Pluma | 0.6.0 | 200 (200 / 0 / 0) svg | 197 | 0 | 3 | 0 | 50, no crash | 22 KB | 0.2 s | 65 MB |
| Pliego | 0.3.5 | 33 (18 / 15 / 0) idml | 33 | 0 | 0 | 0 | 21, no crash | 282 KB | 0.1 s | 30 MB |
| Trama | 0.7.3 | 157 (8 / 100 / 49) penpot | 95 | 0 | 62 | 0 | 10, no crash | 82 MB | 8.0 s | 916 MB |
| Papel | 0.5.0 | 100 (66 / 34 / 0) pdf, read and drawn | 185 of 200 runs | 2 | 13 | 0 | 40, no crash | 8.1 MB | 1.1 s | 149 MB |
| Toma | 0.8.0 | 33 (24 / 9 / 0) video and sound | 33 opened again, not compared | - | 0 | 0 | 15, no crash | 4.7 MB | 0.02 s | 21 MB |
| Luz | 0.4.1 | 50 (21 / 28 / 1) jpg, tiff, heic | 50 developed, nothing saved to compare | - | 0 | 0 | 15, no crash | 10.5 MB | 3.6 s | 749 MB |
| Pulso | 0.4.4 | 60 (40 / 20 / 0) lottie | 60 opened again, not compared | - | 0 | 0 | 20, no crash | 2.0 MB | 1.2 s | 520 MB |
| Ánima | 0.3.2 | 160 (112 / 47 / 1) svg, png, jpg | 159 opened again, not compared | - | 1 | 0 | 40, no crash | 10.5 MB | 5.2 s | 292 MB |
| Torno | 0.6.1 | 33 (1 / 32 / 0) step | 25 | 7 | 1 | 0 | 10, no crash | 6.1 MB | 9.2 s | 241 MB |
| Forja | 0.17.0 | 108 (69 / 39 / 0) dxf, dwg, saved as both | 190 of 216 runs | 26 | 0 | 0 | 30, no crash | 1.8 MB | 0.2 s | 52 MB |
| Vortia | 0.36.1 | 53 (1 / 40 / 12) su2 meshes | 41 opened again, not compared | - | 12 | 0 | 5, no crash | 46 MB | 15 s | 1,052 MB |
| Circuito | 0.17.0 | 222 (115 / 105 / 2) kicad, spice | 121 opened or simulated | - | 101 | 0 (Q-019 is about manufacturing files) | 62, no crash | 85 MB | 3.0 s | 1,007 MB |
| Ábaco | 0.35.0 | 111 (111 / 0 / 0) mat | 96 | 1 | 14 | 0 | 40, no crash | 20 KB | 0.02 s | 14 MB |

**What the differences were.** Every `changed`, `Failed` and undamaged `refused` line was read, and the ones that
looked like loss were checked in the files. Real problems are Q-016 to Q-022 in [`audits.md`](audits.md). The rest
is not loss: rounding (Lienzo, Torno areas to 1 part in 10⁶, Celdas column sizes), renumbered or reordered parts,
names taken from the file name, macros dropped because the check saved an `.xlsm` as `.xlsx`, and the order of text
after rotating a page (Papel).

**What was refused.** Files that are damaged on purpose in their own collection, or protected with a password;
features the app says it lacks (Vortia: periodic and multi-zone meshes; Circuito: ngspice scripts and
other transistor models, `.include` outside the folder; Ábaco: function handles and objects; Letra: Word 6 and 95 in
East Asian code pages; Torno: a STEP file with triangles only); and Trama's limits (Q-020).

## Not tried yet

| What | Why, and what it needs |
|---|---|
| Every app's window with these files | this pass used command lines only; next level 2 audit of each app |
| Large files in Letra, Celdas, Lámina, Pluma, Pliego, Papel, Toma, Pulso, Torno, Forja, Ábaco | the open collections hold few; the heavy-file work covers part of them |
| Luz with camera RAW, Pluma with PDF, Vortia with STL and OpenFOAM cases, Forja with IFC and LandXML, Ábaco with `.m` and `.slx`, Circuito with Gerber | not in this plan yet; some app threads tried them on their own |
| Trama with Figma and Sketch files | no openly licensed set found |
| Código | macOS and Windows; language servers and the terminal on a large repository (Linux results in [`audits.md`](audits.md)) |
| Ágora, Hito, Buzón | need a test server: attachments, tracker imports, public mail archives |
| Brújula, Lumbre, Vinilo, Studium, Orbe | not planned in detail; see `real_files` in the registry |
