# SPDX-License-Identifier: OFL-1.1
"""Arco 1.210. Apply after building the 1.200 proportional and 1.201 Mono masters."""

import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

from fontTools.otlLib.optimize.gpos import compact
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from fit import apply, fit

SYMBOLS = "⎋⌕⏏⌤⟳⟲⏱⤒⤓⎇⏯⏷⏶⭘❯⎵"


def add_symbol(f, c, mono):
    # The NDL 24-unit icon grid, optical centre on the maths axis.
    p = TTGlyphPen(None)
    weight = f["OS/2"].usWeightClass
    width = 1.85 + (weight - 400) * 0.00225
    advance = f["hmtx"]["space"][0] if mono else 768
    scale = advance * 0.04375 if mono else 33

    def point(x, y):
        return advance / 2 + (x - 12) * scale, 342 + (12 - y) * scale

    def shape(pts):
        if sum(x * b - a * y for (x, y), (a, b) in zip(pts, pts[1:] + pts[:1])) < 0:
            pts = pts[::-1]
        p.moveTo(point(*pts[0]))
        for pt in pts[1:]:
            p.lineTo(point(*pt))
        p.closePath()

    def disk(x, y, r):
        p.moveTo(point(x - r, y))
        for dx, dy, ex, ey in [
            (-r, -r, 0, -r),
            (r, -r, r, 0),
            (r, r, 0, r),
            (-r, r, -r, 0),
        ]:
            p.qCurveTo(point(x + dx, y + dy), point(x + ex, y + ey))
        p.closePath()

    def line(*points, w=width):
        r = w / 2
        for (x, y), (u, v) in itertools.pairwise(points):
            norm = math.hypot(u - x, v - y)
            a, b = (v - y) * r / norm, (x - u) * r / norm
            shape([(x - a, y - b), (u - a, v - b), (u + a, v + b), (x + a, y + b)])
        for x, y in points:
            disk(x, y, r)

    def arc(x, y, r, start=0, end=360, w=width):
        # Quadratic arcs, eight per circle, traversed in opposite directions.
        n = math.ceil((end - start) / 45)
        step = math.radians((end - start) / n)
        angle = math.radians(start)

        def pos(a, rad):
            return point(x + rad * math.cos(a), y + rad * math.sin(a))

        for sign in [1, -1]:
            radius = r + sign * w / 2
            start_at = angle if sign == 1 else angle + n * step
            if sign == 1:
                p.moveTo(pos(start_at, radius))
            else:
                p.lineTo(pos(start_at, radius))
            for i in range(n):
                t = start_at + sign * step * i
                p.qCurveTo(
                    pos(t + sign * step / 2, radius / math.cos(step / 2)),
                    pos(t + sign * step, radius),
                )
        p.closePath()

    if c == "⌕":
        arc(10.5, 10.5, 6.45)
        line((15.2, 15.2), (20.5, 20.5))
    elif c == "⎋":
        arc(12, 12, 8.5, -18, 288)
        line((11.8, 12.2), (3.8, 4.2))
        line((3.8, 10), (3.8, 4.2), (9.6, 4.2))
    elif c == "⏏":
        shape([(3.2, 14), (12, 4), (20.8, 14)])
        line((4, 18.3), (20, 18.3), w=width + 1)
    elif c == "⌤":
        line((4, 19), (20, 19))
        line((4, 5), (20, 5))
        line((12, 5), (12, 15))
        line((7.5, 10.5), (12, 15), (16.5, 10.5))
    elif c in "⟳⟲":
        if c == "⟳":
            arc(12, 12, 8.4, 0, 320)
            line((13, 7.2), (18.7, 7.2), (18.7, 1.8))
        else:
            arc(12, 12, 8.4, 220, 540)
            line((11, 7.2), (5.3, 7.2), (5.3, 1.8))
    elif c == "⏱":
        arc(12, 13.8, 7.4)
        line((12, 13.8), (15, 10.8))
        line((10, 2.7), (14, 2.7))
        line((18, 8), (20, 6))
    elif c in "⤒⤓":

        def tip(x, y):
            return (x, y if c == "⤒" else 24 - y)

        line(tip(4, 3), tip(20, 3))
        line(tip(12, 7), tip(12, 21))
        line(tip(6.5, 12.5), tip(12, 7), tip(17.5, 12.5))
    elif c == "⎇":
        line((3.5, 5), (8, 5), (15.5, 19), (20.5, 19))
        line((14, 5), (20.5, 5))
    elif c == "⏯":
        shape([(3, 4), (12, 12), (3, 20)])
        for x in (15, 20):
            line((x, 5), (x, 19), w=width + 0.65)
    elif c in "⏶⏷":
        shape([(3, 17), (12, 6), (21, 17)] if c == "⏶" else [(3, 7), (12, 18), (21, 7)])
    elif c == "⭘":
        arc(12, 12, 8.6)
    elif c == "❯":
        line((8.5, 4), (16.5, 12), (8.5, 20), w=width + 1.6)
    elif c == "⎵":
        line((3.5, 16), (3.5, 20), (20.5, 20), (20.5, 16))
    else:
        raise ValueError(c)
    n = f"uni{ord(c):04X}"
    assert ord(c) not in f.getBestCmap() and n not in f["glyf"]
    glyph = p.glyph()
    if glyph.numberOfContours > 1:
        glyph.flags[0] |= 0x40
    f["glyf"][n] = glyph
    glyph.recalcBounds(f["glyf"])
    assert 0 <= glyph.xMin < glyph.xMax <= advance
    f["hmtx"][n] = (advance, glyph.xMin)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[ord(c)] = n


SAMPLE = "Nodalia  Álvaro  Título  Perfil  Configuración  Importar  Il1 0O  23,99  π μ Δ  Άέ  Файл  f̈  Σω  ê  Wa  Av"


def shaped(path):
    return json.loads(
        subprocess.check_output(["hb-shape", "--output-format=json", str(path), SAMPLE])
    )


def build(path, out):
    f = TTFont(path, recalcTimestamp=False)
    mono = "Mono" in path.name
    assert len(f.getBestCmap()) == (2595 if mono else 2179)
    pads = {}
    before = after = 0
    if not mono:
        pads, before, after = fit(f)
        apply(f, pads)
        assert fit(f)[1] >= 36
        compact(f, 5)
    for c in SYMBOLS:
        add_symbol(f, c, mono)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[0xAD] = t.cmap[45]
    f["OS/2"].recalcUnicodeRanges(f)
    f["head"].fontRevision = 1.210
    for rec in f["name"].names:
        if rec.nameID in (3, 5):
            rec.string = (
                rec.toUnicode()
                .replace("1.200", "1.210")
                .replace("1.201", "1.210")
                .encode(rec.getEncoding())
            )
    dest = out / path.name
    f.save(dest)
    assert dest.stat().st_size <= 512 * 1024
    old, new = shaped(path), shaped(dest)
    assert len(old) == len(new)
    for a, b in zip(old, new):
        b["dx"] += pads.get(b["g"], (0, 0))[0]
        assert a == b, (a, b)
    print(path.name, len(pads), before, after, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    out = Path("release")
    out.mkdir(exist_ok=True)
    for path in map(Path, sys.argv[1:]):
        build(path, out)
