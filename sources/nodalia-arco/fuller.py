# SPDX-License-Identifier: OFL-1.1
"""Wider strokes for letters that were narrowed to fit the monospaced cell, without redrawing them.

Narrowing a drawing thins its stems and leaves its bars alone, so Ш, Ю or @ read lighter than the text
around them. Here every contour is swept sideways, which widens each stroke by the same amount and
keeps bars, heights and curves, and the letter is brought back to the width it had."""

import unicodedata as ud
from array import array

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from pathops import Path

import build as B

# letter: height at which its thinnest stroke is measured, and that stroke as a share of the m's
LEAN = {
    "@": (350, 0.7),
    "Ш": (400, 0.96), "ш": (300, 1.0), "Щ": (400, 0.87), "щ": (300, 0.88), "Ы": (640, 0.95), "ы": (470, 1.0),
    "Ю": (640, 0.92), "ю": (470, 0.96), "Ж": (40, 0.87), "ж": (40, 0.9), "Җ": (40, 0.87), "җ": (40, 0.9),
    "Љ": (380, 0.9), "љ": (300, 0.9), "Њ": (650, 0.9), "њ": (480, 0.9), "Ф": (350, 0.92), "ф": (270, 0.92),
    "Ҵ": (350, 0.9), "ҵ": (250, 0.9), "Ԝ": (350, 0.92), "Ɯ": (350, 0.92), "Œ": (350, 0.85), "œ": (250, 0.82),
    "æ": (120, 0.85), "ש": (350, 0.92),
}


def edges(g, t):
    """The contours as straight pieces and quadratic curves, cut where they turn from rising to falling."""
    pen = DecomposingRecordingPen(None)
    g.draw(pen, t)
    out, cur, start = [], None, None
    for op, a in pen.value:
        if op == "moveTo":
            cur = start = a[0]
            out.append([])
        elif op == "lineTo":
            out[-1].append((cur, a[0]))
            cur = a[0]
        elif op == "qCurveTo":
            if a[-1] is None:       # a contour with no point on the curve
                a = [*a[:-1], ((a[-2][0] + a[0][0]) / 2, (a[-2][1] + a[0][1]) / 2)]
                cur = start = a[-1]
                out.append([])
            off = a[:-1]
            for i, q in enumerate(off):
                end = a[-1] if i == len(off) - 1 else ((q[0] + off[i + 1][0]) / 2, (q[1] + off[i + 1][1]) / 2)
                bend = cur[1] - 2 * q[1] + end[1]
                k = (cur[1] - q[1]) / bend if bend else 0
                if 0.001 < k < 0.999:
                    mix = lambda u, v: (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k)
                    u, v = mix(cur, q), mix(q, end)
                    m = mix(u, v)
                    out[-1] += [(cur, (u[0], m[1]), m), (m, (v[0], m[1]), end)]
                else:
                    out[-1].append((cur, q, end))
                cur = end
        elif op == "closePath" and cur != start:
            out[-1].append((cur, start))
    return [c for c in out if c]


def sweep(contours, d):
    """The shape drawn by the letter as it slides d units sideways. Ink lies to the right of a rising edge."""
    p = Path()
    pen = p.getPen()
    for c in contours:
        # a nearly level cut is stretched whole, so the end of a stroke keeps one edge
        flat = [len(e) == 2 and abs(e[1][1] - e[0][1]) < 0.25 * abs(e[1][0] - e[0][0]) for e in c]
        way = [0 if z else (e[-1][1] > e[0][1]) - (e[-1][1] < e[0][1]) for e, z in zip(c, flat)]
        if not any(way):
            continue
        k = next(i for i, w in enumerate(way) if w)
        side, first = 0, True
        turned = way[k:] + way[:k]
        for e, w, after in zip(c[k:] + c[:k], turned, turned[1:] + turned[:1]):
            side = w or side
            at = [(x - side * d / 2, y) for x, y in e]
            (pen.moveTo if first else pen.lineTo)(at[0])
            first = False
            if len(at) == 3:
                pen.qCurveTo(*at[1:])
            elif w or not after:
                pen.lineTo(at[1])
        pen.closePath()
    p.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
    return p


def strokes(contours, y):
    """Width of each stroke crossed at a height, overlapping parts counted once."""
    cross = []
    for c in contours:
        for e in c:
            pts = e if len(e) == 2 else [tuple((1 - k) ** 2 * a + 2 * k * (1 - k) * b + k * k * z for a, b, z in zip(*e)) for k in [i / 16 for i in range(17)]]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if (y0 <= y) != (y1 <= y):
                    cross.append((x0 + (y - y0) * (x1 - x0) / (y1 - y0), 1 if y1 > y0 else -1))
    depth, out = 0, []
    for x, w in sorted(cross):
        if depth == 0:
            left = x
        depth += w
        if depth == 0:
            out.append(x - left)
    return out


def fuller(f):
    """Widen the strokes of the letters in LEAN, accented ones too. Returns the glyphs that changed."""
    t, cmap = f["glyf"], f.getBestCmap()
    slant = 0.17 if f["head"].macStyle & 2 else 0
    stem = min(strokes(edges(t[cmap[ord("m")]], t), 150.3))
    done = set()
    for ch, (y, share) in LEAN.items():
        for code, n in cmap.items():
            s = ud.normalize("NFD", chr(code))
            if s[0] != ch or not all(ud.combining(c) for c in s[1:]) or n in done:
                continue
            g = t[n]
            # marks above the letter stay as they are
            top = 1000 if len(s) == 1 else 700 if ch.isupper() else 530
            ends = [-1, *g.endPtsOfContours]
            marks = [(a + 1, b + 1) for a, b in zip(ends, ends[1:]) if min(v for _, v in g.coordinates[a + 1:b + 1]) > top]
            c = [k for k, (a, b) in zip(edges(g, t), zip(ends, ends[1:])) if (a + 1, b + 1) not in marks]
            now, want = min(strokes(c, y + 0.3)), stem * share
            if now > want - 3:
                continue
            lo, hi = min(p[0] for k in c for e in k for p in e), max(p[0] for k in c for e in k for p in e)
            ink = hi - lo
            d = ink * (want - now) / (ink - want)
            sx = ink / (ink + d)
            new = Path()
            pen = new.getPen()
            for k in sweep(c, d).segments:
                op, a = k
                getattr(pen, op)(*[(lo + (px - lo + d / 2) * sx, py) for px, py in a])
            made = B.tt(new, 0, 0.0)
            pts, flags, last = list(made.coordinates), list(made.flags), list(made.endPtsOfContours)
            for a, b in marks:
                pts += g.coordinates[a:b]
                flags += [q & 1 for q in g.flags[a:b]]
                last.append(len(pts) - 1)
            g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), array("B", flags), last
            g.numberOfContours = len(last)
            g.recalcBounds(t)
            f["hmtx"][n] = (f["hmtx"][n][0], g.xMin)
            done.add(n)
    return done
