"""Letters and marks the apps' catalogues use beyond the core languages: Central Asian Cyrillic, ordinals, interface signs."""
import math

import pathops

from face import A, C, D, OV, X, Face
from geom import affine, clip, minus, mirror, poly, rect, shift, union
import latin
from symbols import line


def cyrillic_more(f):
    G = f.G
    for cap in (False, True):
        s, t, H = (f.sc, f.tc, C) if cap else (f.s, f.t, X)
        n = (lambda c: c.upper()) if cap else (lambda c: c)
        z = "C" if cap else "x"
        ft = -150 if cap else -132
        def foot(c, base, x=None):
            sh = G[n(base)].shape
            b = sh.bounds
            x1 = b[2] + (52 if x is None else x)
            G[n(c)] = type(G["a"])(union(sh, f.hb(b[2] - s, x1, t / 2, t), f.vb(x1 - s * 0.86, ft, t, s * 0.86)), z)
        foot("ң", "н"); foot("қ", "к", 24); foot("ҳ", "х", 24); foot("ҷ", "ч"); foot("ҭ", "т", -G[n("т")].shape.bounds[2] * 0.5 + s * 0.86)
        G[n("ҭ")] = type(G["a"])(union(G[n("т")].shape, rect(G[n("т")].shape.bounds[2] / 2 - s / 2, ft, G[n("т")].shape.bounds[2] / 2 + s / 2, t)), z)
        gg = G[n("г")].shape
        f.put(n("ғ"), gg, f.hb(-58, gg.bounds[2] * 0.72, H * 0.46, t * 0.9), zone=z)
        ring = G[n("о")].shape
        f.put(n("ө"), ring, f.hb(s * 0.6, ring.bounds[2] - s * 0.6, H * 0.5, t * 0.9), zone=z)
        w = G["Y"].shape.bounds[2] if cap else f.vw
        y = latin.wye(f, w, H, H * 0.36 if cap else X * 0.12, s)
        if not cap:
            y = union(y, f.vb(w / 2 - s / 2, D, X * 0.2))
        f.put(n("ү"), y, zone=z)
        f.put(n("ұ"), y, f.hb(w / 2 - 150, w / 2 + 150, H * 0.2, t * 0.9), zone=z)
        f.put(n("ә"), G["Ə" if cap else "ə"].shape, zone=z)
        f.put(n("һ"), G["h"].shape if not cap else mirror(G["Ч"].shape, 0), zone=z)
        M = f.marks_cap if cap else f.marks_low
        for c, b in (("ӣ", "и"), ("ӯ", "у")):
            q = G[n(b)].shape
            G[n(c)] = type(G["a"])(union(q, shift(M["macron"], (q.bounds[0] + q.bounds[2]) / 2, H + (46 if cap else 62))), z, like=n(b))
    dot = f.nd * 0.94
    f.put("ŀ", G["l"].shape, f.node(G["l"].shape.bounds[2] + 60 + dot / 2, 330, dot))
    f.put("Ŀ", G["L"].shape, f.node(f.sc + 120 + dot / 2, 372, dot), zone="C")


def ordinals(f, stem):
    h = Face(stem * 1.28 + 4, f.tech, f.slant)
    latin.lower(h)
    k = 0.60
    for ch, l in {"ᵉ": "e", "ˢ": "s", "ʳ": "r", "ᵈ": "d", "ˡ": "l", "ᵗ": "t", "ᵐ": "m", "ᵛ": "v", "ᵍ": "g", "ʰ": "h", "ᵃ": "a", "ᵒ": "o"}.items():
        f.put(ch, shift(affine(h.G[l].shape, a=k, d=k), 0, C - X * k), zone="s", lsb=30, rsb=30)


def signs(f):
    s, t, nd = f.s, f.t, f.nd
    n = nd / 2
    def p(ch, *sh, side=56, **kw):
        kw.setdefault("lsb", side); kw.setdefault("rsb", side)
        return f.put(ch, *sh, zone="s", **kw)
    G = f.G
    p("ʻ", G["‘"].shape, side=44); p("ʼ", G["’"].shape, side=44)
    p("∶", shift(G[":"].shape, 0, 70), side=70); p("․", G["."].shape)
    f.put("‒", f.hb(0, f.tab - 130, 276), zone="s", adv=f.tab)
    p("⋯", [f.node(n + i * 262, 312) for i in range(3)])
    keep, f.slant = f.slant, 0
    up = lambda q, x: affine(q, c=-keep, e=keep * 300) if keep else q
    w = t * 1.02
    v = w * (0.94 - max(f.g, 0) * 0.0026)
    def q(ch, *sh):
        p(ch, up(union(*sh), 0))
    tri = line(v, (40, 50), (375, 640), (710, 50), close=True)
    q("⚠", tri, rect(375 - v * .44, 250, 375 + v * .44, 440), rect(375 - v * .46, 126, 375 + v * .46, 126 + v * .92))
    h = pathops.Path()
    h.moveTo(300, 20); h.cubicTo(40, 230, 0, 330, 0, 430); h.cubicTo(0, 530, 72, 600, 160, 600); h.cubicTo(222, 600, 272, 566, 300, 512)
    h.cubicTo(328, 566, 378, 600, 440, 600); h.cubicTo(528, 600, 600, 530, 600, 430); h.cubicTo(600, 330, 560, 230, 300, 20); h.close()
    q("♥", h); q("❤", h)
    box = lambda i=0: minus(rect(0, 50, 540, 590), rect(v, 50 + v, 540 - v, 590 - v))
    q("▣", box(), rect(158, 208, 382, 432)); q("⊞", box(), f.hb(0, 540, 320, v), f.vb(270 - v / 2, 50, 590, v))
    q("☰", [f.hb(0, 560, y, w) for y in (120, 320, 520)]); q("⌄", line(w, (0, 400), (200, 200), (400, 400)))
    q("⏩", poly((0, 60), (0, 580), (330, 320)), poly((330, 60), (330, 580), (660, 320)))
    r, cx, cy = 232, 260, 300
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(125, 398, 6)]
    arc = line(w, *pts)
    a = math.radians(395)
    e, d, m = (cx + r * math.cos(a), cy + r * math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    b = 118 + max(f.g, 0) * .4
    head = poly((e[0] + d[0] * b * 1.45, e[1] + d[1] * b * 1.45), (e[0] + m[0] * b, e[1] + m[1] * b), (e[0] - m[0] * b, e[1] - m[1] * b))
    q("↺", arc, head); q("↻", mirror(union(arc, head), 520))
    f.slant = keep
    top, bot = A + 34, -170
    b = 196 + f.g * .2
    iv = s * (.70 - max(f.g, 0) * .003)
    dbl = [f.vb(0, bot, top, iv), f.vb(iv + 56, bot, top, iv), f.hb(0, b + 60, top - t / 2), f.hb(0, b + 60, bot + t / 2)]
    p("⟦", dbl, lsb=80, rsb=34); p("⟧", mirror(union(*dbl), 0), lsb=34, rsb=80)
    f.put("₸", f.hb(20, f.figw - 20, C - t / 2), f.hb(20, f.figw - 20, C - t * 1.5 - 62), f.vb(f.figw / 2 - s / 2, 0, C - t * 1.5 - 62), zone="C", adv=f.tab)
    f.put("₱", shift(affine(G["P"].shape, a=.94), 60), f.hb(0, f.figw, C - 150, t * .7), f.hb(0, f.figw, C - (246 if f.tech else 256), t * .7), zone="C", adv=f.tab)


def add(f, stem):
    cyrillic_more(f); ordinals(f, stem); signs(f)
