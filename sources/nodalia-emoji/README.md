# Nodalia Emoji Preview 0.210

Development source for one full-em COLR v0 + CPAL font. All illustrations are
Nodalia outlines. The Unicode 18.0 test inventory has 3,963 fully qualified
emoji and 9 components. The 1,272 other spellings are aliases. There are
3,964 different layer stacks as six groups of flags share their artwork.
Each base sequence retains its own glyph ID. See verify.py for the exact groups.

## Build and validate

Use Python 3.11+, FontTools, Brotli and hb-shape on PATH. Use the official
Unicode Emoji 18.0 test file as test18.txt. See UNICODE-LICENSE.txt.
https://www.unicode.org/Public/18.0.0/emoji/emoji-test.txt

SHA-256 8f3735cda1f92a779d78af67cf86066bb1f07143dc22f2ac29394d9bc57ab21a

    python3 build.py
    python3 verify.py
    node test_select.mjs
    python3 sheets.py
    python3 audit_rasters.py
    rustc --edition 2021 --test out/selector.rs -o selector-test && ./selector-test
    rustc --edition 2021 --test color.rs -o color-test && ./color-test
    python3 verify_color.py
    cc color_check.c $(pkg-config --cflags --libs freetype2) -o color-check
    ./color-check out/NodaliaEmojiPreview-Regular.ttf

The native colour reader needs Rust 1.88+ for slice::as_chunks. The verifier
compares glyph IDs, order and RGBA bytes with FontTools for every layer.
The FreeType smoke test checks nonempty colour rasterization at 12, 16, 24
and 48 px. It cannot evaluate recognizability or contrast.

Visual QA uses hb-view to draw all 3,972 base entries in 19 sheets under
review/. audit_rasters.py compares the exact FreeType bitmap and bearings at
all four sizes. Only the six shared flag groups may match. Its visibility
ranking counts pixels above a simple per-channel threshold at 24 px over
two backgrounds. It is a heuristic for review, not a contrast certification.

## Routing

Outputs include TTF, WOFF, WOFF2 and coverage.json. Each record contains
the exact spelling, group, subgroup, qualification, English name and coverage
boolean. All flags are true for this inventory. Keep out/selector.rs with
out/sequences.in. Feed one complete grapheme cluster at a time. Use explicit
emoji presentation for unqualified text-default symbols. Respect text
presentation, ordinary digits and unknown clusters. Shape the complete
sequence with required ligatures enabled. Let the host handle unknown text.

Call Colors::from_ttf once with palette 0 or use Colors::from_tables with decoded
tables. Iterate layers for the shaped glyph ID. Paint outlines at a shared
origin, then advance once. This library supplies layer data only. It does
not shape or rasterize glyphs. The monochrome backing glyphs are incomplete
silhouettes. Use a colour renderer. The production manifest is unchanged.

## Drawing sources

art.py, details.py, studio.py, scene.py, scene_symbols.py flags.py and polish.py contain
editable shapes on a 100-unit square. Lettering is from Nodalia Arco 1.230
and Nodalia Arco CJK Preview 0.120. The exported label paths are included.
Regenerate them only when updating the lettering.

    python3 labels.py NodaliaArco-SemiBold.ttf NodaliaArcoCJKPreview-Regular.ttf > labels.json

The preview uses simplified pictograms, especially for small flag emblems,
inscriptions, buildings, animals and tools. These motifs need visual review
before shipping. Regional variants and heraldry are not reference artwork.
Font source and outputs are covered by OFL.txt. See source headers for tools.
