"""Greek beyond the modern alphabet: the forms mathematics uses, the old numerals and the polytonic accents."""
import unicodedata

from face import A, C, D, OV, X, Glyph
from marks import dieresis
import numpy as np

from geom import affine, clip, edges, mirror, poly, rect, shift, union
from letterforms import curve
from symbols import limb

SMOOTH, ROUGH, WAVE, IOTA = 0x313, 0x314, 0x342, 0x345


def forms(f):
    G, s, t, g, S, st, p = f.G, f.s, f.t, f.g, f.S, f.st, f.put
    bold = max(g, 0)
    yt, yb = X + OV - t / 2, -OV + t / 2
    a = s / 2
    same = lambda new, old: p(new, G[old].shape, zone=G[old].zone, like=old)
    same("ϕ", "ф"); same("ϵ", "є"); same("ϲ", "c"); same("Ϲ", "C"); same("Ͻ", "Ɔ") if "Ɔ" in G else p("Ͻ", mirror(G["C"].shape, G["C"].shape.bounds[2]), zone="C")
    p("ͻ", mirror(G["c"].shape, G["c"].shape.bounds[2])); p("϶", mirror(G["є"].shape, G["є"].shape.bounds[2]), zone="s", lsb=48, rsb=48)
    same("ϳ", "j"); same("Ϳ", "J")
    # phi in one stroke, so it does not read as the straight one mathematics keeps apart
    w = 640 + g * .95
    m = w / 2 + 6
    p("φ", st(S(m - 118 - g * .1, X - 10).C(a + 30, X - 80, a, 330, a, 236).V(m, yb).H(w - a, 262).V(m + 108, yt).H(m, X - 160).L(m, D)))
    # script theta
    w = 560 + g * .85
    c, l = w * .55, 84 + a
    q = 1 - bold * .0016
    p("ϑ", st(S(l, 330).L(l, 210).V(c, yb).H(w - a - 30, 330).C(w - a - 30, 600, c + 60, A + OV - t / 2, c - 20, A + OV - t / 2).H(110 + a * .6, 590).C(110 + a * .6, 440, 330, 372, w + 26, 398), s * q, t * q), rect(-10, 330 - t * q, l + a * q, 330))
    o = G["ω"].shape
    b = o.bounds
    p("ϖ", clip(affine(o, d=1, f=0), rect(-99, -99, 1999, X - 60)), f.hb(b[0] - 24, b[2] + 24, X - t / 2))
    bw = f.bw
    p("ϱ", f.ring(0, -OV, bw, X + OV), st(S(a, X / 2).L(a, -10).V(a + 150, D + t * .43).L(bw * .84, D + t * .43), s, t * .86))
    q = 520 + g * .8
    v = min(s * .86, 104)
    e = v / 2
    dx, dy = (q - 340) * .16, (260 - X) * .16
    p("ϰ", f.dg(s * .56, 0, q - s * .56, X, s), st(S(0, X - 104).C(22, X - e + 16, 170 - dx, X - 130 - dy, 170, X - 130).L(q - 170, 130).C(q - 170 + dx, 130 + dy, q - 22, e - 16, q, 104), v, v))
    w = 512 + g * .8
    p("ϐ", st(S(w * .5, 392).C(w * .80, 392, w - a, 330, w - a, 200).V(w * .5, yb).H(a, 250).L(a, 470).C(a, 640, 110, A + OV - t / 2, w * .5, A + OV - t / 2).H(w - 80 - a, 590).C(w - 80 - a, 470, w * .70, 392, w * .5, 392).L(w * .34, 392), s, t))
    w = 660 + g * .9
    arm = st(S(w / 2, 300).C(w / 2, 520, w * .40, C + OV - t / 2, w * .17, C + OV - t / 2).C(w * .10, C + OV - t / 2, w * .05, C - 40, 10, C - 90), f.sc, f.tc)
    hooks = union(arm, mirror(arm, w), f.vb(w / 2 - f.sc / 2, 0, 310, f.sc))
    p("ϒ", hooks, zone="C")
    for ch, sh, dx in (("ϓ", f.dg(-14, 0, 26, 172, s * .66, s * .98), None), ("ϔ", f.marks_cap["dier"], 0)):
        p(ch, hooks, shift(sh, -40, C - 172) if dx is None else shift(sh, w / 2, C + 46), zone="C")
    p("ϴ", union(f.Oring(), f.hb(f.sc * .6, f.Ow - f.sc * .6, C / 2, f.tc)), zone="C")
    q = G["κ"].shape
    ys = np.array([12.0, 72.0])
    lo, hi = edges(clip(q, rect(s + 30, 0, 9999, X)), ys)
    run = (hi[0] - hi[1]) / 60
    at = lambda x, y: (x + run * (12 - y), y)
    p("ϗ", q, poly(at(lo[0], 40), at(hi[0], 40), at(hi[0], D * .82), at(lo[0], D * .82)))
    # the numerals: digamma, stigma, qoppa, koppa and sampi
    p("Ϝ", G["F"].shape, zone="C", like="F")
    p("ϝ", f.vb(0, D, X), f.hb(0, 380 + g * .6, X - t / 2), f.hb(0, 330 + g * .5, 236))
    sti = lambda w, h, sc, tc: union(st(S(w * .50, h + OV - tc / 2).H(sc / 2, h * .47).C(sc / 2, h * .09, w * .74, h * .19, w * .74, -h * .04).C(w * .74, -h * .13, w * .66, -h * .157, w * .5, -h * .157), sc, tc), rect(w * .48, h + OV - tc, w * .96, h + OV))
    p("ϛ", sti(f.ow * 1.02, X, s, t))
    p("Ϛ", sti(f.Ow * .96, C, f.sc, f.tc), zone="C")
    p("ϙ", f.ring(0, -OV + 60, f.ow, X + OV), f.vb(f.ow / 2 - a, D, 90)); p("Ϙ", f.ring(0, 150, f.Ow * .94, C + OV, f.sc, f.tc), f.vb(f.Ow * .47 - f.sc / 2, 0, 180, f.sc), zone="C")
    from symbols import line
    z = s * .96
    p("ϟ", clip(line(z, (250, X + 200), (70, 250), (330 + g * .4, 330), (150, D - 200)), rect(-199, D, 999, X))); p("Ϟ", clip(line(f.sc * .96, (300, C + 200), (80, 330), (390 + g * .4, 420), (190, -200)), rect(-199, 0, 999, C)), zone="C")
    y = 560 + g * .8
    sam = lambda h, sc, tc: union(st(S(sc / 2, h * .58).V(y * .5, h + OV - tc / 2).H(y - sc / 2, h * .52).L(y - sc / 2, h * .1).C(y - sc / 2, -60, y - 60, -140, y * .62, D + 30), sc, tc), f.vb(y * .5 - sc / 2, h * .30, h, sc))
    p("ϡ", sam(X, s * .9, t * .9)); p("Ϡ", shift(sam(C, f.sc * .9, f.tc * .9), 0, 0), zone="C")
    n = f.nd / 2
    p("\u0387", f.node(n, X - n - 40), zone="s", lsb=62, rsb=62)
    p("\u02b9", f.dg(-14, C - 172, 26, C, s * .66, s * .98), zone="s", lsb=44, rsb=44)
    p("͵", f.dg(-26, D, 20, -40, s * .66, s * .98), zone="s", lsb=44, rsb=44)


def signs(f, cap):
    """The polytonic signs, on the baseline around x = 0."""
    s, t, bold = f.s, f.t, max(f.g, 0)
    k = 1 - bold * .0016
    h = 158 if not cap else 160
    a, b = s * .66 * k, s * .98 * k
    M = {0x301: f.dg(-14, 0, 26, h, a, b), 0x300: f.dg(14, 0, -26, h, a, b), 0x308: (f.marks_cap if cap else f.marks_low)["dier"],
         0x304: (f.marks_cap if cap else f.marks_low)["macron"], 0x306: (f.marks_cap if cap else f.marks_low)["breve"]}
    q = min(s * .78, 76)
    r = 50 + bold * .10
    e = q * .46
    turned = lambda: f.st(f.S(-r, h - e).L(-r * .3, h - e).H(r, h * .54).C(r, h * .24, r * .1, e, -r, e), q, q * .92)
    M[SMOOTH] = turned()
    f.slant = -f.slant
    m = turned()
    f.slant = -f.slant
    M[ROUGH] = affine(m, a=-1)
    M[WAVE] = f.marks_low["tilde"]
    i = f.st(f.S(-20, 0).L(-20, -62).V(46, -128).L(64, -128), s * .66 * k, t * .66 * k)
    M[IOTA] = shift(i, 0, -44)
    return M


def polytonic(f):
    G, s, g = f.G, f.s, f.g
    bold = max(g, 0)
    low, cap = signs(f, False), signs(f, True)
    mids = {"α": f.bw / 2 - 8, "ε": 220 + g * .35, "η": f.nw / 2 + 4, "ι": s / 2, "ο": f.ow / 2, "υ": f.nw / 2 + 2, "ω": 360 + g * .65, "ρ": f.bw / 2}
    lead = {"Α": 34, "Ο": -20, "Ω": -24, "Υ": -50, "Ρ": -66}

    def pair(M, ms):
        """Breathing, accent and dieresis as one group around x = 0; the second row, if any, goes above."""
        ms = [m for m in ms if m != IOTA]
        if not ms:
            return None
        one = [M[ms[0]]]
        if len(ms) == 2:
            a, b = ms
            if b == WAVE:
                one = [M[a], shift(M[b], 0, 186 + bold * .1 if a != 0x308 else 156 + bold * .2)]
            elif a == 0x308:
                one = dieresis(f, M[b], M[a].bounds[3] / 2) + [shift(M[b], 0, 4)]
            else:
                l, q = M[a].bounds, M[b].bounds
                gap = 30
                wide = l[2] - l[0] + gap + q[2] - q[0]
                one = [shift(M[a], -wide / 2 - l[0], 0), shift(M[b], wide / 2 - q[2], 0)]
        return union(one)

    for cp in range(0x1F00, 0x2000):
        ch = chr(cp)
        if not unicodedata.name(ch, "") or ch in G:
            continue
        d = unicodedata.normalize("NFD", ch)
        base, ms = d[0], [ord(c) for c in d[1:]]
        if base not in G or base in "`´ʹ" or not base.isalpha() or not ms:
            continue
        up = base.isupper()
        g0 = G[base]
        parts = [g0.shape]
        over = pair(cap if up else low, ms)
        if over is not None and up and not (ms[0] in (0x304, 0x306)):
            b = over.bounds
            edge = lead.get(base, -44)
            y = C - 160 if len(ms) < 2 or WAVE not in ms else C - 200
            parts.append(shift(over, edge - b[2], y + 6))
        elif over is not None:
            cx = mids.get(base, (g0.shape.bounds[0] + g0.shape.bounds[2]) / 2)
            parts.append(shift(over, cx, (C + 46) if up else X + 62))
        if IOTA in ms:
            if up:
                b = g0.shape.bounds
                parts.append(shift(affine(G["ι"].shape, a=.80, d=.66), b[2] + 46, 0))
            else:
                parts.append(shift(low[IOTA], mids.get(base, 200) + (6 if base != "α" else -10), 0))
        G[ch] = Glyph(union(parts), g0.zone, like=base if not up else None)
    # on their own
    def alone(ch, *ms, w=60):
        q = pair(low, list(ms))
        f.put(ch, shift(q, 0, X + 62), zone="s", lsb=w, rsb=w)
    alone("᾽", SMOOTH); alone("᾿", SMOOTH); alone("῾", ROUGH); alone("῀", WAVE); alone("῁", 0x308, WAVE)
    alone("῍", SMOOTH, 0x300); alone("῎", SMOOTH, 0x301); alone("῏", SMOOTH, WAVE); alone("῝", ROUGH, 0x300); alone("῞", ROUGH, 0x301); alone("῟", ROUGH, WAVE)
    alone("῭", 0x308, 0x300); alone("΅", 0x308, 0x301)
    f.put("ͺ", low[IOTA], zone="s", lsb=60, rsb=60)


def add(f):
    forms(f); polytonic(f)
