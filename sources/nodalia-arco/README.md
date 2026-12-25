# Nodalia Arco: sources

Nodalia Arco and Nodalia Arco Técnica are drawn in code. Nothing here comes from another typeface:
every letter is a set of strokes (a centre line and a pen), and one number, the thickness of the
stem, gives each weight. The shapes start from Nodalia's mark: a straight stem, a circular arch that
leaves it with a notch, flat cuts, and a square node for the dots.

| File | What it holds |
|---|---|
| `geom.py` | The pen: strokes, curves, booleans |
| `face.py` | Proportions, weights and the parts letters share |
| `latin.py`, `scripts.py`, `more.py` | Latin, Cyrillic, Greek, interface signs |
| `marks.py` | Accents and every accented letter, Vietnamese included |
| `symbols.py` | Punctuation, currency, mathematics, arrows, geometric tolerancing |
| `operators.py` | The Mathematical Operators block |
| `letterforms.py` | Double-struck, script and Fraktur letters, Hebrew letters used in formulas |
| `greek_more.py` | The Greek forms mathematics uses, the old numerals, polytonic Greek |
| `pictorial.py` | Arrows, mathematical brackets, shapes, superior and inferior letters, fractions, Roman and circled numerals, more currency and punctuation |
| `languages.py` | Cyrillic beyond Russian, old Latin letters |
| `spacing.py` | Side bearings and kerning, measured from the white between shapes |
| `build.py` | Outlines to TrueType, names, metrics and OpenType features |
| `check.py` | Checks on finished files: specks, direction, heights, figures, features |
| `flaws.py` | Drawing flaws in the finished outlines: dents where curves meet, crumbs of edges, bowls cut at the stem, closed terminals |
| `pairs.py` | Letter pairs that touch once kerned |

```sh
python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt
python build.py out                # all 24 files, about two minutes on 4 cores
python build.py out Regular Bold   # only some weights
python check.py out && python flaws.py out/*.ttf && python pairs.py out/*.ttf
python mono.py out/NodaliaArcoTecnica-*.ttf -o out
python formats.py web out/*.ttf    # needs hb-shape and Brotli
python install.py out              # copies them to fonts/ and rewrites fonts/nodalia-manifest.txt
```

Each proportional file has 2,179 characters, the same in both families. Left out on purpose: the phonetic alphabet, the
African extensions of Latin, Coptic, box drawing and block elements (they need a monospaced face), dingbats and emoji.

A build is the same byte for byte with the same package versions. Técnica differs in its squarer
bowls, the slashed zero (`ss01` has the plain one) and the feet of i, j, l, I, which keep 1, l and I apart.

OpenType features: `kern`, `mark`, `mkmk`, `ccmp`, `locl` (Romanian), `case`, `frac`, `numr`, `dnom`,
`sups`, `subs`, `sinf`, `ordn`, `pnum` (figures are tabular by default), `tnum`, `zero` or `ss01`.

## Mono preview

Mono 1.201 derives its contours from Técnica 1.200, with a 640-unit cell, zero-width
marks and controls, repositioned anchors and no kerning. It adds box drawing, blocks
and Braille patterns to the shared repertoire (2,595 code points). Run the proportional
checks before building Mono. The web converter checks both proportional and fixed-width
faces, including the advances after decoding WOFF and WOFF2. For the checked-in Mono
files use fontTools 4.66.1 with the exact Técnica binaries in the manifest.
