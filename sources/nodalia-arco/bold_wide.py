# SPDX-License-Identifier: OFL-1.1
"""Mono 1.320: 1.250's drawings, with m, w, M and W as heavy as the rest from Medium up.

    python bold_wide.py MONO_1250_DIR DESKTOP_DIR WEB_DIR

1.250 thinned these four until their strokes fitted the cell, so a bold m was barely heavier than a
regular one. They keep 1.250's construction (refine_1220.py) with wider strokes; the arch of m keeps
its height, so its counters stay open. Accented and Greek or Cyrillic twins follow. fuller.py then
widens the strokes of @, the wide Cyrillic letters and a few more, in every weight. Everything else
keeps its outline, advance and hints. It also gains the sextants and prompt separators, which 1.300
had and terminals draw on the cell."""

import copy
import multiprocessing as mp
import sys
import unicodedata as ud
from array import array
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

import build as B
import cells
from arco_compact import compress
from face import WEIGHTS, Face
from fuller import fuller
from screen import hint

VERSION = "1.320"
CELL = 640
STEM = {500: 103, 600: 118, 700: 132, 800: 148}     # 1.250's own table
WIDE = {500: (94, 94, 88, 88), 600: (108, 108, 98, 100), 700: (122, 122, 106, 112), 800: (132, 134, 114, 122)}   # m, M, w, W
TWINS = {"M": "МΜ"}


def paths(weight, slant):
    # a slanted letter is narrowed to fit the cell: give it part of what that takes
    grow = lambda k, ink, h, part: round(k * ((ink + slant * h) / 564) ** part) if slant else k
    m, M, w, W = WIDE[weight]
    m, M, w, W = grow(m, 554, 546, 0.6), grow(M, 564, 715, 0.6), grow(w, 564, 535, 0.2), grow(W, 564, 715, 0.4)
    bar = round(0.59 * STEM[weight] + 22)       # the arch keeps the height it had
    a, l, r, z = 43 + m, 320 - m // 2, 320 - m // 2 + m, 546 - bar
    left, right = max(205, (a + l) // 2), min(449, (r + 597 - m) // 2)
    out = {"m": f"M43 0 V535 H{a - 5} L{a} 490 Q{min(a + 30, left - 6)} 546 {left} 546 Q292 546 327 474 Q367 546 458 546 Q597 546 597 369 V0 H{597 - m} V354 Q{597 - m} {z} {right} {z} Q{r} {z} {r} 338 V0 H{l} V354 Q{l} {z} {left} {z} Q{a} {z} {a} 338 V0Z",
           "M": f"M38 0 V715 H{54 + M} L320 {295 + M // 3} L{586 - M} 715 H602 V0 H{602 - M} V{610 - M} L{320 + M // 2} 186 H{320 - M // 2} L{38 + M} {610 - M} V0Z"}
    for ch, h, w in (("w", 535, w), ("W", 715, W)):
        out[ch] = f"M38 {h} H{38 + w} L186 {w * 2} L{320 - w // 2} {h - 53} H{320 + w // 2} L454 {w * 2} L{602 - w} {h} H602 L{454 + w // 2} 0 H{454 - w // 2} L320 {h - 2 * w - 35} L{186 + w // 2} 0 H{186 - w // 2}Z"
    return out


def outline(d, slant):
    p = TTGlyphPen(None)
    parse_path(d, p)
    g = p.glyph()
    a = g.coordinates
    for i, (x, y) in enumerate(a):
        a[i] = (x + slant * (y - 330), y)
    lo, hi = min(x for x, _ in a), max(x for x, _ in a)
    sx = min(1, 564 / (hi - lo))
    a.scale((sx, 1))
    a.translate((max(38 - lo * sx, min(0, 602 - hi * sx)), 0))
    a.toInt()
    return g


def flat(f):
    """Undo the shared contours, so a glyph can change alone."""
    t = f["glyf"]
    for n in f.getGlyphOrder():
        g = t[n]
        if g.isComposite():
            c, e, fl = g.getCoordinates(t)
            v = Glyph()
            v.numberOfContours, v.coordinates, v.endPtsOfContours, v.flags = len(e), GlyphCoordinates(c), list(e), array("B", [q & 0x41 for q in fl])
            if g.components[0].flags & 0x400:
                v.flags[0] |= 0x40
            v.program = g.program
            v.recalcBounds(t)
            t[n] = v
    keep = [n for n in f.getGlyphOrder() if not n.startswith("arco.part")]
    for n in f.getGlyphOrder():
        if n not in keep:
            del t.glyphs[n], f["hmtx"].metrics[n]
    f.setGlyphOrder(keep)
    t.setGlyphOrder(keep)


def heavier(f):
    weight, t, cmap = f["OS/2"].usWeightClass, f["glyf"], f.getBestCmap()
    if weight not in WIDE:
        return set()
    slant = 0.17 if f["head"].macStyle & 2 else 0
    done = set()
    for ch, d in paths(weight, slant).items():
        new = outline(d, slant)
        pts = new.endPtsOfContours[0] + 1
        for code, n in cmap.items():
            s = ud.normalize("NFD", chr(code))
            if s[0] not in ch + TWINS.get(ch, "") or not all(ud.combining(c) for c in s[1:]) or n in done:
                continue
            g = t[n]
            # the letter is the contour with the most points at its height; the rest are its marks
            start, spans = 0, []
            for e in g.endPtsOfContours:
                ys = [y for _, y in g.coordinates[start:e + 1]]
                spans.append((max(ys) - min(ys), start, e + 1))
                start = e + 1
            h, i, j = max(spans)
            assert h == (715 if ch in "MW" else 546 if ch == "m" else 535), (n, h)
            g.coordinates = GlyphCoordinates(list(g.coordinates[:i]) + list(new.coordinates) + list(g.coordinates[j:]))
            g.flags = array("B", list(g.flags[:i]) + list(new.flags) + list(g.flags[j:]))
            g.endPtsOfContours = [e if e < i else e + pts - (j - i) for e in g.endPtsOfContours]
            g.endPtsOfContours[spans.index((h, i, j))] = i + pts - 1
            g.recalcBounds(t)
            f["hmtx"][n] = (CELL, g.xMin)
            done.add(n)
    return done


def terminal(f):
    """The cell signs 1.250 did not have."""
    weight = {v[0]: v[1] for v in WEIGHTS.values()}[f["OS/2"].usWeightClass]
    cmap, new = f.getBestCmap(), set()
    for ch, sh in cells.draw(Face(weight, True, 0.0), CELL, B.ASC, -B.DESC).items():
        if ord(ch) in cmap or not (0xE0A0 <= ord(ch) < 0xE0C0 or 0x1FB00 <= ord(ch) < 0x1FB3C):
            continue
        n = B.name_of(ch)
        assert n not in f["glyf"].glyphs, n
        g = B.tt(sh, 0, 0.0)
        f["glyf"][n] = g
        g.recalcBounds(f["glyf"])
        f["hmtx"][n] = (CELL, g.xMin)
        for t in f["cmap"].tables:
            if t.isUnicode() and (t.format == 12 or ord(ch) < 0x10000):
                t.cmap[ord(ch)] = n
        new.add(n)
    return new


def run(job):
    path, out, web = job
    f = TTFont(path, recalcTimestamp=False)
    assert round(f["head"].fontRevision * 1000) == 1250
    old = TTFont(path)
    flat(f)
    t = f["glyf"]
    was = {n: t[n].program.getBytecode() for n in f.getGlyphOrder() if t[n].numberOfContours > 0}
    changed = heavier(f)
    changed |= fuller(f)
    extra = terminal(f)
    # hint() writes every program anew; only the changed letters keep the new one
    for n in f.getGlyphOrder():
        if t[n].numberOfContours > 0:
            t[n].program = Program()
            t[n].program.fromBytecode(b"")
    asm = f["prep"].program.getAssembly()
    cut = max(i for i, x in enumerate(asm) if x.startswith("SVTCA[0]"))
    f["prep"].program.fromAssembly(asm[:cut])
    prep = old["prep"].program.getBytecode()
    hint(f)
    assert f["prep"].program.getBytecode() == prep
    kept = [n for n in was if n not in changed]
    again = sum(t[n].program.getBytecode() == was[n] for n in kept)
    assert again > 0.97 * len(kept), (path.name, again, len(kept))     # the same hinting as 1.250's
    for n in kept:
        t[n].program.fromBytecode(was[n])
    f["OS/2"].recalcUnicodeRanges(f)
    f["head"].fontRevision = float(VERSION)
    for rec in f["name"].names:
        if rec.nameID in (3, 5):
            rec.string = rec.toUnicode().replace("1.250", VERSION).encode(rec.getEncoding())
    compress(f)
    dest = out / path.name
    f.save(dest)
    f = TTFont(dest, checkChecksums=2)
    a, b = old.getBestCmap(), f.getBestCmap()
    assert set(b) - set(a) == {ord(c) for c in map(chr, b) if ord(c) not in a} and set(a) <= set(b)
    for u, n in a.items():
        x, y = old["glyf"][n].getCoordinates(old["glyf"]), f["glyf"][b[u]].getCoordinates(f["glyf"])
        assert old["hmtx"][n][0] == f["hmtx"][b[u]][0]
        same = list(x[0]) == list(y[0]) and list(x[1]) == list(y[1])
        assert same != (b[u] in changed or n in changed or chr(u) in letters(changed, a)), (path.name, hex(u))
    assert dest.stat().st_size <= 512 * 1024
    for ext in ("woff", "woff2"):
        f.flavor = ext
        f.save(web / (dest.stem + "." + ext))
    return "%s %d %d changed: %s" % (path.name, len(b), dest.stat().st_size, "".join(sorted(letters(changed, a))))


def letters(names, cmap):
    return {chr(u) for u, n in cmap.items() if n in names}


if __name__ == "__main__":
    source, out, web = map(Path, sys.argv[1:4])
    out.mkdir(exist_ok=True, parents=True)
    web.mkdir(exist_ok=True, parents=True)
    with mp.Pool() as pool:
        for line in pool.imap(run, [(p, out, web) for p in sorted(source.glob("NodaliaArcoMono-*.ttf"))]):
            print(line, flush=True)
