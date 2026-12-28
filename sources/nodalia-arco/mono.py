# SPDX-License-Identifier: OFL-1.1
"""Build Arco Mono from the matching Nodalia Arco Técnica 1.200 outline masters.
Usage: python mono.py source/*.ttf -o dist (Python 3.11+, fonttools[woff]).
"""

import argparse
import unicodedata as ud
from pathlib import Path

import fontTools.subset  # register OpenType subsetting methods
from fontTools.pens.ttGlyphPen import TTGlyphPen

W, TOP, BOT = 640, 970, -260
X, Y = W // 2, (TOP + BOT) // 2


def polygon(p, pts):
    p.moveTo(pts[0])
    for pt in pts[1:]:
        p.lineTo(pt)
    p.closePath()


def rect(p, x0, y0, x1, y1):
    polygon(p, [(x0, y0), (x0, y1), (x1, y1), (x1, y0)])


def box(p, cp, s):
    name = ud.name(chr(cp)).removeprefix("BOX DRAWINGS ")
    if "DIAGONAL" in name:
        for i in [1, -1]:
            if "CROSS" in name or (i == 1) == ("UPPER RIGHT" in name):
                polygon(
                    p,
                    [
                        (0, BOT if i > 0 else TOP),
                        (0, (BOT + 2 * s) if i > 0 else TOP - 2 * s),
                        (W - s, TOP if i > 0 else BOT),
                        (W, TOP if i > 0 else BOT),
                        (W, (TOP - 2 * s) if i > 0 else BOT + 2 * s),
                        (s, BOT if i > 0 else TOP),
                    ][::i],
                )
        return
    if "DASH" in name:
        n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[1]]
        t = s if "LIGHT" in name else s * 2
        for k in range(n):
            a, b = (k + 0.13) / n, (k + 0.87) / n
            if "VERTICAL" in name:
                rect(p, X - t, BOT + a * (TOP - BOT), X + t, BOT + b * (TOP - BOT))
            else:
                rect(p, W * a, Y - t, W * b, Y + t)
        return
    if "ARC" in name:
        dx, dy = (1 if "RIGHT" in name else -1), (1 if "UP" in name else -1)

        def xy(x, y):
            return X + dx * x, Y + dy * y

        r = 196
        end = (TOP - BOT) // 2
        p.moveTo(xy(-s, end))
        p.lineTo(xy(-s, r))
        p.qCurveTo(xy(-s, -s), xy(r, -s))
        p.lineTo(xy(X, -s))
        p.lineTo(xy(X, s))
        p.lineTo(xy(r, s))
        p.qCurveTo(xy(s, s), xy(s, r))
        p.lineTo(xy(s, end))
        p.closePath()
        return
    arms = {}
    weights = {"SINGLE": 1, "LIGHT": 1, "HEAVY": 2, "DOUBLE": 3}
    for piece in (
        name.replace("HORIZONTAL", "LEFT RIGHT")
        .replace("VERTICAL", "UP DOWN")
        .split(" AND ")
    ):
        kind = next(
            (weights[v] for v in piece.split() if v in weights),
            weights.get(name.split()[0]),
        )
        for side in piece.split():
            if side not in weights:
                arms[side] = kind
    # Draw each half up to its neighbour. For two double lines, join corresponding
    # rails around each quadrant, keeping the channel through elbows and crossings.
    for side, kind in arms.items():
        vert = side in ("UP", "DOWN")
        sign = 1 if side in ("RIGHT", "UP") else -1
        for rail in [-1, 1] if kind == 3 else [0]:
            near = ("LEFT", "RIGHT") if vert else ("DOWN", "UP")
            t = s * 2 if kind == 2 else s
            off = 2 * s * rail
            start = 0
            if kind == 3 and 3 in (arms.get(near[0]), arms.get(near[1])):
                start = s if arms.get(near[int(rail > 0)]) == 3 else -3 * s
            elif any(d in arms for d in near):
                start = -s if kind != 2 else -2 * s
            a, b = sorted((sign * start, sign * ((TOP - BOT) // 2 if vert else X)))
            if vert:
                rect(p, X + off - t, Y + a, X + off + t, Y + b)
            else:
                rect(p, X + a, Y + off - t, X + b, Y + off + t)


def block(p, c):
    def solid(x0, y0, x1, y1):
        rect(
            p,
            x0 * W / 8,
            BOT + y0 * (TOP - BOT) / 8,
            x1 * W / 8,
            BOT + y1 * (TOP - BOT) / 8,
        )

    if c == 0:
        solid(0, 4, 8, 8)
    elif c <= 8:
        solid(0, 0, 8, c)
    elif c <= 15:
        solid(0, 0, 16 - c, 8)
    elif c == 16:
        solid(4, 0, 8, 8)
    elif c <= 19:
        for j in range(16):
            for i in range(8):
                if (i % 2) * 2 + (j % 2) in ({0}, {0, 3}, {0, 1, 3})[c - 17]:
                    solid(i, j / 2, i + 1, (j + 1) / 2)
    elif c == 20:
        solid(0, 7, 8, 8)
    elif c == 21:
        solid(7, 0, 8, 8)
    else:
        for q in ud.name(chr(c + 0x2580)).removeprefix("QUADRANT ").split(" AND "):
            x, y = (4 if "RIGHT" in q else 0), (4 if "UPPER" in q else 0)
            solid(x, y, x + 4, y + 4)


def terminal(font):
    s = round(24 + (font["OS/2"].usWeightClass - 300) * 0.034)
    for cp in [*range(0x2500, 0x25A0), *range(0x2800, 0x2900)]:
        p = TTGlyphPen(None)
        if cp < 0x2580:
            box(p, cp, s)
        elif cp < 0x25A0:
            block(p, cp - 0x2580)
        else:
            for bit in range(8):
                if (cp - 0x2800) & (1 << bit):
                    x = 160 if bit in (0, 1, 2, 6) else 480
                    y = Y + 420 - (bit % 3 if bit < 6 else 3) * 280
                    h = 50 + s
                    rect(p, x - h, y - h, x + h, y + h)
        name = f"uni{cp:04X}"
        g = p.glyph()
        if g.numberOfContours > 1:
            g.flags[0] |= 0x40
        font["glyf"][name] = g
        g.recalcBounds(font["glyf"])
        font["hmtx"][name] = (W, g.xMin)
        for t in font["cmap"].tables:
            if t.isUnicode():
                t.cmap[cp] = name


def mono(source, out):
    font = fontTools.ttLib.TTFont(source, recalcTimestamp=False)
    assert (
        font["head"].unitsPerEm == 1000 and round(font["head"].fontRevision * 1000) == 1200
    )
    # Keep positional marks and language forms. Never kern or substitute a fraction.
    for tag, features in [
        ("GSUB", ["ccmp", "locl", "case", "ss01"]),
        ("GPOS", ["mark", "mkmk"]),
    ]:
        font[tag].subset_feature_tags(features)
        font[tag].prune_lookups()
    transforms = {}
    glyf = font["glyf"]
    for n in font.getGlyphOrder():
        g = glyf[n]
        aw, lsb = font["hmtx"][n]
        if aw == 0:
            continue
        sx, dx = 1, (W - aw) / 2
        if g.numberOfContours:
            assert not g.isComposite()
            width = max(1, g.xMax - g.xMin)
            # Keep vertical stems at their native weight where possible. Retain
            # some optical offset on open shapes, commas, asymmetric accents etc.
            sx = min(
                564 / width, 1.12 if n in ("I", "i", "l", "f", "j", "r", "one") else 1
            )
            dx = min(W - 30 - sx * g.xMax, max(30 - sx * g.xMin, (W - aw * sx) / 2))
            g.coordinates.scale((sx, 1))
            g.coordinates.translate((dx, 0))
            g.coordinates.toInt()
            g.recalcBounds(glyf)
            lsb = g.xMin
        transforms[n] = sx, dx
        font["hmtx"][n] = (W, lsb)
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for table in lookup.SubTable:
                for glyph, record in zip(
                    table.BaseCoverage.glyphs, table.BaseArray.BaseRecord
                ):
                    sx, dx = transforms.get(glyph, (1, 0))
                    for anchor in record.BaseAnchor:
                        if anchor:
                            anchor.XCoordinate = round(sx * anchor.XCoordinate + dx)
    terminal(font)
    os = font["OS/2"]
    os.panose.bProportion = 9
    os.xAvgCharWidth = W
    os.recalcUnicodeRanges(font)
    font["post"].isFixedPitch = 1
    font["head"].fontRevision = 1.201
    for rec in font["name"].names:
        if rec.nameID in (1, 3, 4, 5, 6, 16):
            value = (
                rec.toUnicode()
                .replace("Técnica", "Mono")
                .replace("Tecnica", "Mono")
                .replace("1.200", "1.201")
            )
            rec.string = value.encode(rec.getEncoding())
    font.save(out / source.name.replace("Tecnica", "Mono"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", type=Path, nargs="+")
    ap.add_argument("-o", choices=["dist"], default="dist")
    args = ap.parse_args()
    output = Path("dist")
    if output.is_symlink():
        raise ValueError("dist must be a local directory")
    output.mkdir(exist_ok=True)
    for path in args.inputs:
        if path.name.startswith("NodaliaArcoTecnica-"):
            mono(path, output)
