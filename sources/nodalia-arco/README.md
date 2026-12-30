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
| `mono.py` | Nodalia Arco Mono from the technical face, on a 640-unit cell |
| `bold_wide.py`, `cells.py` | Mono 1.320: m, w, M and W as heavy as the rest in the bold weights, and the frames, blocks and prompt signs of a terminal |
| `fuller.py` | Wider strokes for the letters the Mono had narrowed to fit its cell: @, wide Cyrillic, æ, œ, ש |
| `jamo.py`, `korean.py` | Nodalia Arco KR and Mono KR: the letters of Hangul drawn for the box each one gets in a syllable, and the 11,172 syllables made of them |
| `korean_check.py` | A heavier Korean must keep every stroke apart and every eye open, as in the light one |
| `arabic.py`, `arabic_font.py` | Nodalia Arco Arabic and Mono Arabic: the bodies of the letters in their four forms, then dots, marks, figures, joining and mark placement |
| `armenian.py`, `armenian_font.py` | Nodalia Arco Armenian and Mono Armenian, made of Arco's own stems, arches and bowls |
| `arabic_check.py` | A heavier Arabic or Armenian must keep every stroke, dot and eye of the light one, and every Arabic join must reach its neighbour |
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
# For exact reproduction of the post-processing step start with the published
# 1.200 TTF files from Foundation a1dfea878bae8ed98d43e7171fac5ad5cf41c6b0.
# Use fontTools 4.66.1, numpy 2.5.3, hb-shape and Brotli for the steps below.
mkdir -p source
cp out/NodaliaArco*.ttf source/
python mono.py source/NodaliaArcoTecnica-*.ttf -o dist
python polish.py source/*.ttf dist/*.ttf
python hangul.py
python verify.py && python all.py
python refine_1220.py release rev
python release_1230.py rev final230
python formats.py web final230/*.ttf
python install.py final230
```

## Mono 1.320

Mono is 1.250's: its drawings, its 640-unit cell and its hints. 1.300, which drew the letters
anew on a narrower cell, is withdrawn. Two things change. From Medium up, m, w, M and W (with their
accented forms and the Greek and Cyrillic M) have wider strokes. 1.250 thinned them to fit the cell,
so a bold m was barely heavier than a regular one. And 1.320 widens, in every
weight, the strokes of the letters 1.250 had narrowed to fit: @, Ш Щ Ж Ю Ы Љ Њ Ф and their lower
case, Җ, Ҵ, Ԝ, Ɯ, æ, œ and ש. The drawings are the same; only their upright strokes grow
(`fuller.py`), inside the width they had. The sextants (U+1FB00 to U+1FB3B) and the prompt
separators (U+E0A0, U+E0A2, U+E0B0 to U+E0B7) that 1.300 brought stay, drawn for this cell: 2,953
code points.

```sh
mkdir mono1250 && git -C ../.. archive 25874e8326 fonts/nodalia-arco-mono | tar -x -C mono1250
python bold_wide.py mono1250/fonts/nodalia-arco-mono desktop web   # a few seconds; checks that nothing else moved
```

## Korean 1.000, Mono KR 1.100

```sh
python korean.py kr                          # 12 files, about half a minute
python korean_check.py 1 kr/NodaliaArcoKR-*.ttf       # every syllable, against the light one
python korean_check.py 1 kr/NodaliaArcoMonoKR-*.ttf
python install.py kr korean
```

A syllable is a composite of the letters it holds. Each letter is drawn for its box, with the pen of
the weight thinned where the syllable is crowded, and a drawing used twice is kept once: 787 drawings
make the 11,172 syllables. A syllable is 920 units wide, or 1,280 in the Mono, which is two cells.
`hangul.py` makes the older one-weight proof in `fonts/nodalia-arco-east`.

## Arabic 1.000, Mono Arabic 1.100

```sh
python arabic_font.py ar                     # 12 files, a few seconds
python arabic_check.py ar/*.ttf              # every form, against the light one
python install.py ar arabic
```

One low, flat line of joining with Arco's pen, straight stems and square dots. A letter is a body (`arabic.py`)
plus its dots, so letters that share a body share its drawing. In the Mono a form takes one cell: a wide one is
drawn with the stem it will lose when it is narrowed, and a narrow one gets a longer join. Arabic, Persian and
Kurdish are covered; Urdu, Pashto and Sindhi are not.

## Armenian 1.000, Mono Armenian 1.100

```sh
python armenian_font.py hy                   # 12 files, about 20 seconds
python arabic_check.py hy/*.ttf              # every letter, against the light one
python install.py hy armenian
```

Most small letters are an n, an h or a u of Arco with a longer stem or a foot; the capitals are its U and the same
shape turned over. In the Mono a letter wider than its cell is drawn with the stem it will lose, then narrowed.

## 1.230

Use the 36 fonts from 1.220 (9cff599cca6d651f887ccf12a868be13191ba19b)
as the input to release_1230.py. Arco and Técnica now map 2,401 code points
each, Mono 2,817. Advances for existing glyphs are unchanged. The new open
6 and 9 include the proportional, fraction, superscript, subscript and
circled forms. Letters complete Latin Extended-B and Latin Extended
Additional. The other additions include selected Cyrillic and IPA letters,
Hebrew base letters, punctuation and 20 marks with base anchors. Native
review is still needed, particularly for mark placement and rare letters.
Bidirectional layout depends on the application.

screen.py adds vertical TrueType instructions at 9–20 ppem. The interpreter
can ignore these hints. Horizontal advances stay unchanged. With FreeType
and libpng installed, check the instructions with the following commands.

```sh
cc -O2 raster.c $(pkg-config --cflags --libs freetype2 libpng) -o raster
./raster final230/*.ttf
./raster proof grid.png rev/NodaliaArco-Regular.ttf final230/NodaliaArco-Regular.ttf
```

The left and right columns show the two files at 10, 12, 14 and 16 ppem.
The optional proof takes up to four pairs. The pedantic load test covers
9 through 20 ppem and 24 ppem with the FreeType autohinter disabled.

## 1.220

Keep the intermediate 1.210 directory for comparison. The optical pass
adds 12 units after r even without shaping. With kerning the total change
before S is +70 for Arco and +63 for Técnica. Mono has new cell drawings
for I i j l f t r m w M W 1 0, including a dotted zero with the previous
slashed form under ss01. Tests compare shaped rS distances in both modes
and ensure fixed advances across printable ASCII.

## 1.210

All 36 faces include 16 new keyboard and navigation signs and a mapping for
the discretionary hyphen. Arco and Técnica cover 2,196 code points each.
Técnica has squarer bowls, a slashed zero and distinct I, l and 1.

`fit.py` projects letter contours onto four-unit horizontal slices and estimates
the minimum space between a right edge and a left edge. It adds side bearings
where Latin, Greek and Cyrillic letters can collide on unshaped text. The kern
feature compensates for that extra space on shaping engines. `verify.py`
compares the advances and effective positions of samples against the masters.
The screen measurements are approximations, not a proof for all strings.

Mono starts with the matching Técnica master. It has a 640-unit cell, zero-width
marks and controls, repositioned anchors and no kerning. It adds box drawing,
blocks and Braille patterns (2,612 code points). Keep it out of the
proportional checks. The converter reads back WOFF and WOFF2 and checks the
mapping, family style and advances.

`hangul.py` builds an experimental separate face. It composes 11,172 modern
Hangul syllables and draws 51 compatibility jamo. The preview needs native
reader review. It is not in the manifest or the OS package. Use system fallback in production.

## Japanese and Chinese study

Run `python cjk.py` from the sibling `../CJK` directory. The dedicated generator owns the regional masters and vocabulary. The text module keeps only its stroke pen. The CJK proof remains separate from the desktop manifest and requires native-reader review.
