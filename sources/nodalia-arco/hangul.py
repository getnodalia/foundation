# SPDX-License-Identifier: OFL-1.1
"""Arco Hangul development master. Component outlines on a 1000 unit square."""

import math
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

L = [
    "g",
    "gg",
    "n",
    "d",
    "dd",
    "r",
    "m",
    "b",
    "bb",
    "s",
    "ss",
    "ng",
    "j",
    "jj",
    "ch",
    "k",
    "t",
    "p",
    "h",
]
V = [
    "a",
    "ae",
    "ya",
    "yae",
    "eo",
    "e",
    "yeo",
    "ye",
    "o",
    "wa",
    "wae",
    "oe",
    "yo",
    "u",
    "weo",
    "we",
    "wi",
    "yu",
    "eu",
    "ui",
    "i",
]
T = [
    "_",
    "g",
    "gg",
    "gs",
    "n",
    "nj",
    "nh",
    "d",
    "r",
    "rg",
    "rm",
    "rb",
    "rs",
    "rt",
    "rp",
    "rh",
    "m",
    "b",
    "bs",
    "s",
    "ss",
    "ng",
    "j",
    "ch",
    "k",
    "t",
    "p",
    "h",
]
pairs = {
    k: k
    for k in (
        "gg",
        "dd",
        "bb",
        "ss",
        "jj",
        "gs",
        "nj",
        "nh",
        "rg",
        "rm",
        "rb",
        "rs",
        "rt",
        "rp",
        "rh",
        "bs",
    )
}
compounds = {
    "wa": ("o", "a"),
    "wae": ("o", "ae"),
    "oe": ("o", "i"),
    "weo": ("u", "eo"),
    "we": ("u", "e"),
    "wi": ("u", "i"),
    "ui": ("eu", "i"),
}
flat = {"o", "yo", "u", "yu", "eu"}
glyphs = {}


def polygon(p, points):
    area = sum(x * b - a * y for (x, y), (a, b) in zip(points, points[1:] + points[:1]))
    if area > 0:
        points = points[::-1]
    p.moveTo(points[0])
    for xy in points[1:]:
        p.lineTo(xy)
    p.closePath()


def component(name, x, y, w, h):
    key = f"part.{name}.{w}.{h}"
    if key not in glyphs:
        p = TTGlyphPen(None)
        sw = min(70, round(w * 0.28), round(h * 0.25))
        if name in ("r", "h", "ch"):
            sw = min(sw, round(h * 0.15))
        if name in ("b", "p", "m", "ng", "h"):
            sw = min(sw, round(w * 0.22))
        if name in flat or name in V:
            sw = 68
        a = sw / 2

        def stroke(x1, y1, x2, y2):
            length = math.hypot(x2 - x1, y2 - y1)
            dx, dy = (x2 - x1) * a / length, (y2 - y1) * a / length
            polygon(
                p,
                [
                    (x1 - dx - dy, y1 - dy + dx),
                    (x2 + dx - dy, y2 + dy + dx),
                    (x2 + dx + dy, y2 + dy - dx),
                    (x1 - dx + dy, y1 - dy - dx),
                ],
            )

        def bar(y, left=a, right=w - a):
            stroke(left, y, right, y)

        def pole(x, low=a, high=h - a):
            stroke(x, low, x, high)

        def circle(height):
            rx, ry = min(w / 2, height * 0.65), height / 2
            cx, cy = w / 2, height / 2
            for sign in [1, -1]:
                p.moveTo((cx - rx, cy))
                p.qCurveTo(
                    (cx - rx, cy + sign * ry),
                    (cx, cy + sign * ry),
                    (cx + rx, cy + sign * ry),
                    (cx + rx, cy),
                )
                p.qCurveTo(
                    (cx + rx, cy - sign * ry),
                    (cx, cy - sign * ry),
                    (cx - rx, cy - sign * ry),
                    (cx - rx, cy),
                )
                p.closePath()
                rx -= sw
                ry -= sw

        if name in ("g", "k", "d", "t", "n", "r", "m", "b", "p"):
            if name not in ("n", "b"):
                bar(h - a)
            if name not in ("g", "k"):
                bar(a)
            if name in ("n", "d", "t", "m", "b"):
                pole(a)
            if name in ("g", "k", "m", "b"):
                pole(w - a)
            if name in ("r", "t", "k", "b"):
                bar(h / 2)
            if name == "r":
                pole(w - a, h / 2)
                pole(a, a, h / 2)
            if name == "p":
                pole(w * 0.26)
                pole(w * 0.74)
        elif name == "ng":
            circle(h)
        elif name == "h":
            circle(h * 0.54)
            bar(h * 0.66)
            bar(h - a, w * 0.35, w * 0.65)
        elif name in ("s", "j", "ch"):
            top = h - a
            if name == "ch":
                bar(top, w * 0.35, w * 0.65)
                top = h * 0.68
            if name != "s":
                bar(top)
            # A sweeping stroke splits into two legs. The right branch
            # starts at the same tangent instead of a sharp diagonal joint.
            for sign in (-1, 1):

                def pt(x, y, sign=sign):
                    return w / 2 + x * sign, y

                side = w / 2
                if sign < 0:
                    p.moveTo(pt(-a, top + a))
                    p.qCurveTo(pt(-a, top * 0.38), pt(side - a * 0.78, 0))
                    p.lineTo(pt(side, sw * 0.90))
                    p.qCurveTo(pt(a, top * 0.42), pt(a, top + a))
                    p.closePath()
                    continue
                p.moveTo(pt(-a, top + a))
                p.lineTo(pt(a, top + a))
                p.qCurveTo(pt(a, top * 0.42), pt(side, sw * 0.90))
                p.lineTo(pt(side - a * 0.78, 0))
                p.qCurveTo(pt(-a, top * 0.38), pt(-a, top + a))
                p.closePath()
        elif name in flat:
            low = name in ("o", "yo")
            at = a if low else h - a
            bar(at)
            if name != "eu":
                for cx in [0.36, 0.64] if name.startswith("y") else [0.5]:
                    pole(cx * w)
        elif name == "i":
            pole(w / 2)
        elif name in V:
            right = name in ("a", "ae", "ya", "yae")
            extra = name.endswith("e")
            first = a if right else w * (0.45 if extra else 0.85)
            if extra:
                pole(w - a)
            pole(first)
            for cy in [0.35, 0.65] if name.startswith("y") else [0.5]:
                if right:
                    bar(cy * h, first, w * 0.50 if extra else w - a)
                else:
                    bar(cy * h, a, first)
        else:
            raise ValueError(name)
        g = p.glyph()
        if g.numberOfContours > 1:
            g.flags[0] |= 0x40
        glyphs[key] = g
    return key, x, y


def consonant(c, x, y, w, h):
    if c in pairs:
        half = (w - 44) // 2
        return [
            component(c[0], x, y, half, h),
            component(c[1], x + w - half, y, half, h),
        ]
    return [component(c, x, y, w, h)]


def syllable(c, v, t):
    top = 792
    floor = -62 if not t else 276
    units = []
    if t:
        bottom = -116
        units += consonant(t, 165, bottom, 650, 308)
    if v in flat or v in compounds:
        start, end = (80, 920) if v in flat else (54, 634)
        height = 180 if t else 230
        line = floor + height + 54
        units += consonant(c, start + 68, line, end - start - 136, top - line)
        units.append(
            component(
                v if v in flat else compounds[v][0], start, floor, end - start, height
            )
        )
        if v in compounds:
            units.append(
                component(compounds[v][1], 686, floor - 22, 262, top - floor + 68)
            )
    else:
        units += consonant(c, 78, floor + 65, 458, top - floor - 100)
        units.append(component(v, 597, floor - 24, 328, top - floor + 74))
    return units


def build(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    pen = TTGlyphPen(None)
    polygon(pen, [(100, 0), (100, 700), (900, 700), (900, 0)])
    pen.moveTo((170, 70))
    pen.lineTo((830, 70))
    pen.lineTo((830, 630))
    pen.lineTo((170, 630))
    pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    glyphs["space"] = TTGlyphPen(None).glyph()
    cmap = {32: "space"}

    def add(cp, parts):
        pen = TTGlyphPen(glyphs)
        for key, x, y in parts:
            pen.addComponent(key, (1, 0, 0, 1, x, y))
        name = f"uni{cp:04X}"
        glyphs[name] = pen.glyph()
        cmap[cp] = name

    for i, c in enumerate(L):
        for j, v in enumerate(V):
            for k, t in enumerate(T):
                add(0xAC00 + (i * 21 + j) * 28 + k, syllable(c, v, t if k else None))
    for j, c in enumerate(
        [
            "g",
            "gg",
            "gs",
            "n",
            "nj",
            "nh",
            "d",
            "dd",
            "r",
            "rg",
            "rm",
            "rb",
            "rs",
            "rt",
            "rp",
            "rh",
            "m",
            "b",
            "bb",
            "bs",
            "s",
            "ss",
            "ng",
            "j",
            "jj",
            "ch",
            "k",
            "t",
            "p",
            "h",
        ]
    ):
        add(0x3131 + j, consonant(c, 190, 52, 620, 630))
    for j, v in enumerate(V):
        if v in compounds:
            a, b = compounds[v]
            parts = [component(a, 76, 45, 540, 310), component(b, 660, -70, 270, 880)]
        elif v in flat:
            parts = [component(v, 90, 160, 820, 390)]
        else:
            parts = [component(v, 294, -75, 412, 870)]
        add(0x314F + j, parts)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (500 if n == "space" else 1000, g.xMin) for n, g in glyphs.items()}
    )
    fb.setupHorizontalHeader(ascent=970, descent=-260)
    family = "Nodalia Arco Hangul Preview"
    fb.setupNameTable(
        {
            "familyName": family,
            "styleName": "Regular",
            "fullName": family + " Regular",
            "psName": "NodaliaArcoHangulPreview-Regular",
            "uniqueFontIdentifier": "0.100;NODA;NodaliaArcoHangulPreview-Regular",
            "version": "Version 0.100",
            "copyright": "Copyright 2026 The Nodalia Project Authors",
            "licenseDescription": "SIL Open Font License 1.1",
            "licenseInfoURL": "https://openfontlicense.org",
        }
    )
    fb.setupOS2(
        sTypoAscender=970,
        sTypoDescender=-260,
        sTypoLineGap=0,
        usWinAscent=970,
        usWinDescent=260,
        fsSelection=0x40,
        achVendID="NODA",
    )
    fb.setupPost()
    fb.font["head"].created = fb.font["head"].modified = 3881001600
    fb.font["head"].fontRevision = 0.1
    fb.font.recalcTimestamp = False
    out = folder / "NodaliaArcoHangulPreview-Regular.ttf"
    fb.save(out)
    face = TTFont(out)
    assert len(set(face.getBestCmap().values())) == 11224
    for c in range(0xAC00, 0xD7A4):
        name = face.getBestCmap()[c]
        g = face["glyf"][name]
        assert (
            g.isComposite()
            and 0 <= g.xMin < g.xMax <= 1000
            and -260 <= g.yMin < g.yMax <= 970
        )
    print("11172 modern syllables and 51 compatibility jamo")


if __name__ == "__main__":
    build("preview")
