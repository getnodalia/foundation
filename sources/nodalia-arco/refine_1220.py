# SPDX-License-Identifier: OFL-1.1
"""Optical pass from 1.210 to 1.220. Keep the 1.210 build as the reproducible input."""

from pathlib import Path
import json, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs
from fontTools.ttLib.tables.otBase import ValueRecord


def adjust(f):
    # Only a small portion is tracking. Leave the established rs, rr, ro fit
    # almost unchanged and apply the rest specifically before a capital S.
    table = f["GPOS"].table
    pairs = {}
    for name in ["r", "racute", "rcaron", "rcommaaccent"]:
        if name not in f["hmtx"].metrics:
            continue
        aw, lsb = f["hmtx"][name]
        f["hmtx"][name] = (aw + 12, lsb)
        for right in [
            "S",
            "Sacute",
            "Scaron",
            "Scedilla",
            "Scommaaccent",
            "Scircumflex",
        ]:
            if right not in f["hmtx"].metrics:
                continue
            v = ValueRecord()
            v.XAdvance = 58 if "Tecnica" not in f["name"].getDebugName(6) else 51
            pairs[name, right] = (v, None)
    index = len(table.LookupList.Lookup)
    table.LookupList.Lookup.append(
        buildLookup(buildPairPosGlyphs(pairs, f.getReverseGlyphMap()))
    )
    table.LookupList.LookupCount = index + 1
    for rec in table.FeatureList.FeatureRecord:
        if rec.FeatureTag == "kern":
            rec.Feature.LookupListIndex.append(index)
            rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)


def terminal(f):
    # 640 unit cell, 535 x-height, 715 caps, 760 ascender. Draw in upright
    # space, then shear about the optical middle and constrain the ink bounds.
    weight = f["OS/2"].usWeightClass
    stem = {300: 62, 400: 84, 500: 103, 600: 118, 700: 132, 800: 148}[weight]
    b = round(stem * 0.90)
    slant = 0.17 if f["head"].macStyle & 2 else 0

    # Reuse the new first contour in precomposed forms with independent
    # accents. Do not touch the additional contours or multi-letter forms.
    import unicodedata

    accents = {}
    for cp, n in f.getBestCmap().items():
        v = unicodedata.normalize("NFD", chr(cp))
        if (
            v[0] in "ilrjItwW"
            and len(v) > 1
            and all(unicodedata.combining(c) for c in v[1:])
        ):
            accents[n] = v[0]
    accents["dotlessi"] = "i"

    def draw(n, d):
        p = TTGlyphPen(None)
        parse_path(d, p)
        g = p.glyph()
        a = g.coordinates
        for k, (x, y) in enumerate(a):
            a[k] = (x + slant * (y - 330), y)
        lo = min(x for x, y in a)
        hi = max(x for x, y in a)
        sx = min(1, 564 / (hi - lo))
        a.scale((sx, 1))
        a.translate((max(38 - lo * sx, min(0, 602 - hi * sx)), 0))
        a.toInt()
        g.recalcBounds(f["glyf"])
        assert g.xMin >= 38 and g.xMax <= 602
        for name, base in accents.items():
            if base != n:
                continue
            old = f["glyf"][name]
            if not old.endPtsOfContours:
                continue
            stop = old.endPtsOfContours[0] + 1
            if max(y for x, y in old.coordinates[:stop]) != max(
                y for x, y in g.coordinates[: g.endPtsOfContours[0] + 1]
            ) or min(y for x, y in old.coordinates[:stop]) != min(
                y for x, y in g.coordinates[: g.endPtsOfContours[0] + 1]
            ):
                continue
            new = g.endPtsOfContours[0] + 1
            from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

            old.coordinates = GlyphCoordinates(
                list(g.coordinates[:new]) + list(old.coordinates[stop:])
            )
            old.flags = bytearray(g.flags[:new]) + old.flags[stop:]
            old.endPtsOfContours = [e + new - stop for e in old.endPtsOfContours]
            old.program.fromBytecode([])
            old.recalcBounds(f["glyf"])
            f["hmtx"][name] = (640, old.xMin)
        f["glyf"][n] = g
        f["hmtx"][n] = (640, g.xMin)

    def dot(x, y, r):
        a = round(r * 0.48)
        return f"M{x - a} {y + r} H{x + a} Q{x + r} {y + r} {x + r} {y + a} V{y - a} Q{x + r} {y - r} {x + a} {y - r} H{x - a} Q{x - r} {y - r} {x - r} {y - a} V{y + a} Q{x - r} {y + r} {x - a} {y + r}Z"

    l = 320 - stem // 2
    r = l + stem
    draw(
        "I",
        f"M102 715 H538 V{715 - b} H{r} V{b} H538 V0 H102 V{b} H{l} V{715 - b} H102Z",
    )
    draw(
        "one",
        f"M87 555 L303 715 H{r + 37} V{b} H550 V0 H104 V{b} H{l + 37} V{715 - b - 25} L{87 + b // 2} {555 - b + 5}Z",
    )
    radius = round(23 + stem * 0.36)
    draw(
        "i",
        f"M115 535 H{r + 13} V{b} H539 V0 H95 V{b} H{l + 13} V{535 - b} H115Z"
        + dot(333, 710, radius),
    )
    draw(
        "j",
        f"M112 535 H{r + 88} V8 Q{r + 88} -212 229 -212 H88 V{b - 212} H224 Q{l + 88} {b - 212} {l + 88} 6 V{535 - b} H112Z"
        + dot(408, 710, radius),
    )
    draw(
        "l",
        f"M89 760 H{r - 32} V207 Q{r - 32} {b} 435 {b} H555 V0 H430 Q{l - 32} 0 {l - 32} 202 V{760 - b} H89Z",
    )
    x = 264 - stem // 2
    draw(
        "t",
        f"M{x} 680 H{x + stem} V535 H545 V{535 - b} H{x + stem} V210 Q{x + stem} {b} 441 {b} H552 V0 H438 Q{x} 0 {x} 205 V{535 - b} H62 V535 H{x}Z",
    )
    x = 299 - stem // 2
    draw(
        "f",
        f"M{x} 0 V{535 - b} H75 V535 H{x} V546 Q{x} 760 483 760 H562 V{760 - b} H490 Q{x + stem} {760 - b} {x + stem} 549 V535 H545 V{535 - b} H{x + stem} V0Z",
    )
    x = 107 + stem
    draw(
        "r",
        f"M107 0 V535 H{x - 8} L{x} 440 Q{x + 47} 546 432 546 H533 V{546 - b - 4} H443 Q{x} {546 - b - 4} {x} 245 V0Z",
    )
    # The slashed alternative remains accessible through ss01.
    x = 72 + stem
    draw(
        "zero",
        f"M72 411 Q72 726 320 726 Q568 726 568 411 V304 Q568 -11 320 -11 Q72 -11 72 304Z M{x} 304 Q{x} {b - 11} 320 {b - 11} Q{640 - x} {b - 11} {640 - x} 304 V411 Q{640 - x} {726 - b} 320 {726 - b} Q{x} {726 - b} {x} 411Z"
        + dot(320, 358, min(61, radius)),
    )
    k = round(0.59 * stem + 22)
    a = 43 + k
    l = 320 - k // 2
    r = l + k
    draw(
        "m",
        f"M43 0 V535 H{a - 5} L{a} 490 Q{a + 30} 546 205 546 Q292 546 327 474 Q367 546 458 546 Q597 546 597 369 V0 H{597 - k} V354 Q{597 - k} {546 - k} 449 {546 - k} Q{r} {546 - k} {r} 338 V0 H{l} V354 Q{l} {546 - k} 205 {546 - k} Q{a} {546 - k} {a} 338 V0Z",
    )
    # Wide letters need their own stroke model to avoid a thin W beside M.
    k = round(0.67 * stem + 14)
    draw(
        "M",
        f"M38 0 V715 H{54 + k} L320 {295 + k // 3} L{586 - k} 715 H602 V0 H{602 - k} V{610 - k} L{320 + k // 2} 186 H{320 - k // 2} L{38 + k} {610 - k} V0Z",
    )
    for n, h in [("w", 535), ("W", 715)]:
        k = round(0.56 * stem + 21)
        draw(
            n,
            f"M38 {h} H{38 + k} L186 {k * 2} L{320 - k // 2} {h - 53} H{320 + k // 2} L454 {k * 2} L{602 - k} {h} H602 L{454 + k // 2} 0 H{454 - k // 2} L320 {h - 2 * k - 35} L{186 + k // 2} 0 H{186 - k // 2}Z",
        )


def shape(p, s, kern=True):
    return json.loads(
        subprocess.check_output(
            [
                "hb-shape",
                "--output-format=json",
                "--features=" + ("kern" if kern else "-kern"),
                str(p),
                s,
            ]
        )
    )


def build(src, dest):
    f = TTFont(src, recalcTimestamp=False)
    assert round(f["head"].fontRevision * 1000) == 1210
    mono = "Mono" in src.name
    if mono:
        terminal(f)
    else:
        adjust(f)
    f["head"].fontRevision = 1.220
    for rec in f["name"].names:
        if rec.nameID in (3, 5):
            rec.string = (
                rec.toUnicode().replace("1.210", "1.220").encode(rec.getEncoding())
            )
    p = dest / src.name
    f.save(p)
    g = TTFont(p, checkChecksums=2)
    assert "1.220" in g["name"].getDebugName(5)
    if mono:
        assert all(v["ax"] == 640 for v in shape(p, "".join(map(chr, range(32, 127)))))
        assert g["glyf"]["zero"].coordinates != g["glyf"]["zero.zero"].coordinates
    else:
        for kern in (True, False):

            def distance(file):
                a, z = shape(file, "rS", kern)
                return a["ax"] + z["dx"] - a["dx"]

            delta = distance(p) - distance(src)
            assert delta == (63 if "Tecnica" in p.name else 70) if kern else delta == 12
        print(p.name, distance(p))


if __name__ == "__main__":
    source, dest = map(Path, sys.argv[1:])
    dest.mkdir(exist_ok=True, parents=True)
    inputs = sorted(source.glob("NodaliaArco*.ttf"))
    assert len(inputs) == 36
    for path in inputs:
        build(path, dest)
