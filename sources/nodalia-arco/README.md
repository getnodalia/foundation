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
| `spacing.py` | Side bearings and kerning, measured from the white between shapes |
| `build.py` | Outlines to TrueType, names, metrics and OpenType features |
| `check.py` | Checks on finished files: specks, direction, heights, figures, features |
| `flaws.py` | Drawing flaws in the finished outlines: dents where curves meet, crumbs of edges, bowls cut at the stem, closed terminals |
| `pairs.py` | Letter pairs that touch once kerned |

```sh
python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt
python build.py out                # all 24 files, about a minute on 4 cores
python build.py out Regular Bold   # only some weights
python check.py out && python flaws.py out/*.ttf && python pairs.py out/*.ttf
python install.py out              # copies them to fonts/ and rewrites fonts/nodalia-manifest.txt
```

A build is the same byte for byte with the same package versions. Técnica differs in its squarer
bowls, the slashed zero (`ss01` has the plain one) and the feet of i, j, l, I, which keep 1, l and I apart.

OpenType features: `kern`, `mark`, `mkmk`, `ccmp`, `locl` (Romanian), `case`, `frac`, `numr`, `dnom`,
`sups`, `subs`, `sinf`, `ordn`, `pnum` (figures are tabular by default), `tnum`, `zero` or `ss01`.
