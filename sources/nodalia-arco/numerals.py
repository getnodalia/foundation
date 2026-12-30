# SPDX-License-Identifier: OFL-1.1
"""Arco 1.230: open-spine figures, with the existing tabular and text metrics."""

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib import TTFont
from pathlib import Path


def six(weight, technical, small):
    # The upper arm ends above the bowl, leaving the right side open.
    t = {300: 61, 400: 87, 500: 105, 600: 120, 700: 137, 800: 154}[weight]
    t = t + 10 if small else t
    # Optical horizontal strokes, open counter and a little more overshoot on curves.
    b = t * 0.885
    v = 245
    k = 0.65 if technical else 0.5523
    r = 244 - t
    h = v - b
    y = 2 * v
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, 0.65)
    a = 244 * k
    d = v * k
    # The shoulder extends past the join. Keep both tangents smooth through the bowl.
    left = 248 - t * 0.46
    end = left + t * 1.10
    join = end - 270 * ((left - 23) / 388)
    data = f"""M244 0
    C{244 - a} 0 0 {v - d} 0 {v}
    C0 284 8 319 23 349 L{left} 737
    H{end}
    L{join} {y - 16}
    Q{(join + 258) / 2} {y} 258 {y}
    C{258 + a * 0.94} {y} 488 {v + d} 488 {v}
    C488 {v - d} {244 + a} 0 244 0Z
    M244 {b}
    C{244 + r * k} {b} {488 - t} {v - h * k} {488 - t} {v}
    C{488 - t} {v + h * k} {244 + r * k} {y - b} 244 {y - b}
    C{244 - r * k} {y - b} {t} {v + h * k} {t} {v}
    C{t} {v - h * k} {244 - r * k} {b} 244 {b}Z"""
    parse_path(data, q)
    return pen.glyph()


def figures(f):
    italic = bool(f["head"].macStyle & 2)
    mono = "Mono" in f["name"].getDebugName(6)
    tech = mono or "Tecnica" in f["name"].getDebugName(6)
    for base, digit in [("six", "6"), ("nine", "9")]:
        for suffix in ("", ".pnum", ".numr", ".dnom", "super", "sub", "circle"):
            n = {
                "super": "uni207" + digit,
                "sub": "uni208" + digit,
                "circle": "uni246" + str(int(digit) - 1),
            }.get(suffix, base + suffix)
            if n not in f["glyf"]:
                continue
            old = f["glyf"][n]
            aw = f["hmtx"][n][0]
            cut = old.endPtsOfContours[-3] + 1 if suffix == "circle" else 0
            points = old.coordinates[cut:]
            ymin = min(y for x, y in points)
            ymax = max(y for x, y in points)

            def upright(x, y):
                return x - (y - 358) * 0.17 if italic else x

            xmin = min(upright(x, y) for x, y in points)
            xmax = max(upright(x, y) for x, y in points)
            g = six(f["OS/2"].usWeightClass, tech, ymax - ymin < 500)
            # Recenter the figures: their weight no longer lies in a vertical spine.
            mid = aw / 2 if suffix in ("", ".pnum") else (xmin + xmax) / 2
            for i, (x, y) in enumerate(g.coordinates):
                if base == "nine":
                    x, y = 488 - x, 737 - y
                y = ymin + y * (ymax - ymin) / 737
                x = (
                    mid
                    + (x - 244) * (xmax - xmin) / 488
                    + (0.17 * (y - 358) if italic else 0)
                )
                g.coordinates[i] = (round(x), round(y))
            if mono and not cut:
                xs = [x for x, y in g.coordinates]
                dx = max(26 - min(xs), min(0, aw - 26 - max(xs)))
                g.coordinates.translate((dx, 0))
            if cut:
                g.coordinates = GlyphCoordinates(
                    list(old.coordinates[:cut]) + list(g.coordinates)
                )
                g.flags = bytearray(old.flags[:cut]) + bytearray(g.flags)
                g.endPtsOfContours = old.endPtsOfContours[:-2] + [
                    e + cut for e in g.endPtsOfContours
                ]
                g.numberOfContours += len(old.endPtsOfContours) - 2
            g.recalcBounds(f["glyf"])
            assert (g.yMin, g.yMax) == (old.yMin, old.yMax)
            f["glyf"][n] = g
            f["hmtx"][n] = (aw, g.xMin)


if __name__ == "__main__":
    Path("study").mkdir(exist_ok=True)
    for family in ("", "Tecnica", "Mono"):
        for weight in ("Regular", "ExtraBold", "Italic"):
            name = f"NodaliaArco{family}-{weight}.ttf"
            f = TTFont("rev/" + name, recalcTimestamp=False)
            figures(f)
            f.save("study/" + name)
