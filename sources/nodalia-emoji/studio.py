# SPDX-License-Identifier: OFL-1.1
"""Compact drawing vocabulary on a ten-point grid. Each token is one filled layer.
R starts a rounded rectangle between two corners, O an ellipse (radii in half
units), P a polygon, L a line with circular joins (width in fifths), S a star.
The first character is the ink. Paths stay editable and are never raster assets.
"""

from art import *
import re

O = "FE902D"
G = "329951"
L = "A9D749"
S = "8C9AB3"
N = "354C80"
D = "513740"
T = "D69963"
Y = "FFE5AA"
P = "ED65A5"
B = "9C5333"
V = "A042AF"
A = "91E5F8"
W = "FFF9EC"
C = dict(
    k=ink,
    w=snow,
    m=mist,
    b=blue,
    n=N,
    s=S,
    t=teal,
    c=cyan,
    a=A,
    r=red,
    h=coral,
    y=gold,
    o=O,
    l=L,
    g=G,
    d=D,
    f=B,
    j=T,
    u=Y,
    p=P,
    v=plum,
    q=V,
    z=W,
    i=rose,
    e="0B674F",
)


def seq(d):
    result = []
    for token in d.split():
        c = C[token[0]]
        op = token[1]
        a = [int(t, 16) for t in token[2:]]
        pt = lambda v: 5 + 10 * v
        if op == "L":
            w = 2 * a.pop(0)
        x, y = map(pt, a[:2])
        if op == "O":
            result += dot(c, x, y, 5 * a[2], 5 * a[-1])
        elif op == "R":
            result += box(
                c,
                x - 4,
                y - 4,
                (a[2] - a[0]) * 10 + 8,
                (a[3] - a[1]) * 10 + 8,
                2 * a[4] if len(a) > 4 else 6,
            )
        elif op == "S":
            result += star(c, x, y, a[2] * 5, a[3] if len(a) > 3 else 5, 0.52)
        else:
            assert len(a) % 2 == 0, token
            pts = [(pt(i), pt(j)) for i, j in zip(a[::2], a[1::2])]
            if op == "L":
                result += stroke(c, w, *pts)
            else:
                assert op == "P", token
                # Small tangent arcs keep acute tips but remove stray square corners.
                if pts[-1] == pts[0]:
                    pts.pop()
                d = ""
                for j, (i, k) in enumerate(pts):

                    def tangent(q):
                        dx, dy = q[0] - i, q[1] - k
                        t = min(0.16, 2.1 / max(1, hypot(dx, dy)))
                        return f"{i + t * dx:.3f} {k + t * dy:.3f}"

                    d += (
                        ("L" if j else "M")
                        + tangent(pts[j - 1])
                        + f"Q{i} {k} "
                        + tangent(pts[(j + 1) % len(pts)])
                    )
                result += layer(c, d + "Z")
    return result


def badge(c):
    return (
        dot(shade(c), 50, 52, 45)
        + dot(c, 50, 48, 44)
        + layer(mix(c, snow, 0.52), "M15 36 Q20 10 54 11 Q24 17 15 36Z")
    )


def entries(data):
    for line in data.strip().splitlines():
        if line.strip():
            k, s = line.strip().split(" ", 1)
            assert k not in direct, k
            direct[k] = seq(s)


direct = {}


def select(p, options):
    for k, s in options.items():
        if p in k:
            return seq(s)
    return []


def add(k, a):
    assert k not in direct, k
    direct[k] = a


def draw_new(k, sub):
    return direct.get(k, [])


def fit(a):
    from fontTools.pens.boundsPen import ControlBoundsPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.svgLib.path import parse_path

    p = ControlBoundsPen(None)
    for _, d, m in a:
        parse_path(d, TransformPen(p, m))
    x, y, u, v = p.bounds
    if x >= 1 and y >= 1 and u <= 99 and v <= 99:
        return a
    s = min(1.0, 96 / (u - x), 96 / (v - y))
    return put(a, 50 + (50 - (x + u) / 2) * s, 50 + (50 - (y + v) / 2) * s, s)
