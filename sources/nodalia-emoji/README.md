# Nodalia Emoji Preview 0.100

Horizontal, full-em color outlines for a COLR v0 + CPAL renderer with OpenType shaping.
This is development artwork. It is not part of the production font manifest.
Never use the single-colour backing outlines as an emoji font.

## First-party build

- Use Python 3.11+, fontTools (tested with 4.66.1), Brotli and hb-shape on PATH.
- Use the official Unicode Emoji 18.0 test file as test18.txt. See UNICODE-LICENSE.txt.
  https://www.unicode.org/Public/18.0.0/emoji/emoji-test.txt
  SHA-256 8f3735cda1f92a779d78af67cf86066bb1f07143dc22f2ac29394d9bc57ab21a
- Run python3 build.py. It writes TTF, WOFF, WOFF2 and coverage.json under out/.
  Each JSON record holds the exact text, group, subgroup, qualification, English name and a boolean.
  True selects the first-party face. False requires a fallback.
- The 2,723 first-party designs cover all of Smileys & Emotion, People & Body and Component,
  plus some symbols, clocks, objects and other entries. They include all additions in 18.0.
  Faces, poses and families are built from reusable geometry. These sources use no Apple artwork.
  Do not count unqualified spellings as extra designs.

## Routing

Compile the matching out/selector.rs with out/sequences.in alongside it. Pass one extended
grapheme cluster at a time. Respect explicit text presentation and do not route ordinary text or
digits through either face. For text-default characters use the caller's emoji presentation
preference before looking up an unqualified form. Shape the complete matched cluster at once with
required ligatures enabled. An unknown sequence needs the platform fallback. The Bridge result
is optional and may always be handled by the platform if the companion font is absent.
The Rust lookup and the current data can be checked without a workspace build.

    rustc --edition 2021 --test out/selector.rs -o selector-test
    ./selector-test

## Separate compatibility build

The optional development bundle carries the CC BY 4.0 companion subset, its SVG inputs, credits,
licence and separate build script. They are intentionally outside the original font. After both
faces have been built, verify.py regenerates the selector table and tests the decoded files
against every Unicode test row. Check both the standard inventory and rendered samples.
The compatibility artwork is temporary and should be replaced as original outlines are added.

## Limits

Shaping and table checks do not certify every illustration, OS, third-party renderer or complex
text run. This preview needs review at small sizes, particularly multi-person groups, gestures,
skin tones, emblems and detailed objects. No automatic font installation, default changes or
release. This folder does not depend on system emoji art.
