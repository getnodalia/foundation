"""Drawing flaws in the finished outlines: python flaws.py FONT…

kink   a curve that bends by a few degrees where two pieces meet: it reads as a dent at large sizes
nub    a crumb of an edge between two long ones: a step where two parts should meet cleanly
notch  a bowl or arch that leaves its stem without a clear corner: the letter looks cut in the heavy weights
slit   a terminal so close to the next stroke that the opening closes up in small text
"""
import math
import sys
import unicodedata

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

KINK = 12, 24           # degrees; a softer bend does not show even at poster size
NUB = 5, 9              # units; less than that is half a pixel at 100 px
NOTCH = 26
# where a terminal faces another stroke, as a share of the glyph's width, and the least opening left there
OPEN = {"a": 0.16, "c": 0.90, "e": 0.88, "s": 0.88, "C": 0.90, "G": 0.90, "S": 0.88, "2": 0.12, "3": 0.10, "5": 0.10, "6": 0.86, "9": 0.12}
SLIT = 34
# two strokes cross here at a shallow angle, as they should: looked at one by one
CROSSINGS = set("∲∳ℳ♪♫♭ℴ℧𝕐ҿҾӡӠ₥⊗⊘‽ϓ𝕊↫↬ᵟ§Œφф¢@∂δð⌘ℓβΩΏ\u2126") | {c for c in map(chr, range(0xC0, 0x250)) if "\u0328" in unicodedata.normalize("NFD", c)}


def contours(glyphs, name):
    """Each contour as edges (start, end, direction leaving the start, direction reaching the end)."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    out, edges, cur, start = [], [], None, None

    def add(points):
        nonlocal cur
        pts = [p for i, p in enumerate((cur, *points)) if i == 0 or p != (cur, *points)[i - 1]]
        if len(pts) > 1:
            edges.append((cur, points[-1], (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]),
                          (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]), len(points) == 1))
        cur = points[-1]

    for op, args in pen.value:
        if op == "moveTo":
            cur = start = args[0]
            edges = []
        elif op == "lineTo":
            add(args)
        elif op == "qCurveTo":
            off = list(args[:-1])
            for a, b in zip(off, off[1:]):
                add((a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)))
            add((off[-1], args[-1]) if off else args)
        elif op == "closePath":
            if cur != start:
                add((start,))
            out.append(edges)
    return out


def turn(u, v):
    return abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])))


def spans(shape, x):
    """Inked intervals on a vertical line."""
    ys = []
    for edges in shape:
        for a, b, *_ in edges:
            if (a[0] <= x) != (b[0] <= x):
                ys.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    ys.sort()
    return list(zip(ys[::2], ys[1::2]))


def flaws(path):
    tt = TTFont(path)
    glyphs, cmap, bad = tt.getGlyphSet(), tt.getBestCmap(), []
    italic = tt["post"].italicAngle != 0
    done = {}
    # small figures and the ogonek's edge, where a step this size is a fraction of a pixel
    small = {n for c, n in cmap.items() if unicodedata.decomposition(chr(c)).startswith(("<super>", "<sub>", "<fraction>")) or "\u0328" in unicodedata.normalize("NFD", chr(c))}
    for code, name in cmap.items():
        if name in done:
            continue
        shape = done[name] = contours(glyphs, name)
        for edges in shape:
            for i, e in enumerate(edges):
                prev, after = edges[i - 1], edges[(i + 1) % len(edges)]
                size, before = math.dist(e[0], e[1]), math.dist(prev[0], prev[1])
                angle = turn(prev[3], e[2])
                # rounding to whole units bends short edges a little: allow for it
                slack = math.degrees(1.0 / max(min(math.hypot(*prev[3]), math.hypot(*e[2])), 1))
                if unicodedata.normalize("NFD", chr(code))[0] not in CROSSINGS and chr(code) not in CROSSINGS and KINK[0] + slack < angle < KINK[1] and min(size, before) > 20 and not (prev[4] and e[4]):
                    bad.append((chr(code), "kink", "%.0f° at %d,%d" % (angle, *e[0])))
                if name not in small and chr(code) not in CROSSINGS and NUB[0] <= size < NUB[1] and turn(prev[3], e[2]) > 30 and turn(e[3], after[2]) > 30:
                    bad.append((chr(code), "nub", "%.0f units at %d,%d" % (size, *e[0])))
    if not italic:
        top, stem = tt["OS/2"].sxHeight, None
        for ch in "nmrpuhbdq":
            shape = done[cmap[ord(ch)]]
            left = min(e[0][0] for c in shape for e in c)
            right = max(e[0][0] for c in shape for e in c)
            stem = stem or width(shape)
            x = left + stem + 2 if ch in "nmrphb" else right - stem - 2
            s = spans(shape, x)
            depth = (top - s[-1][1]) if ch in "nmrpq" else s[0][0]
            if ch != "h" and depth < NOTCH:
                bad.append((ch, "notch", "%d units" % depth))
        for ch, at in OPEN.items():
            shape = done[cmap[ord(ch)]]
            xs = [e[0][0] for c in shape for e in c]
            s = spans(shape, min(xs) + (max(xs) - min(xs)) * at + 0.3)
            gap = min((b[0] - a[1] for a, b in zip(s, s[1:])), default=999)
            if stem > 80 and gap < SLIT:    # thin strokes leave room, and near a bowl's edge its own arms are this close
                bad.append((ch, "slit", "%d units" % gap))
    return bad


def width(shape, y=250):
    """Thickness of the first stroke on a horizontal line."""
    xs = sorted(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for c in shape for a, b, *_ in c if (a[1] <= y) != (b[1] <= y))
    return xs[1] - xs[0]


if __name__ == "__main__":
    total = 0
    for p in sys.argv[1:]:
        found = flaws(p)
        total += len(found)
        print(p.rsplit("/")[-1], len(found), *("%s:%s %s;" % f for f in found[:40]))
    sys.exit(bool(total))
