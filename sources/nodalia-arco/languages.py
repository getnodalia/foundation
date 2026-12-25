"""Cyrillic beyond Russian: the letters of the Turkic, Caucasian, Uralic and Siberian languages, and the old Russian ones."""
import unicodedata

from face import A, C, D, OV, X, Face, Glyph
from geom import affine, clip, mirror, poly, rect, shift, union
from marks import BELOW, NAME


def cyrillic(f):
    G = f.G
    for cap in (False, True):
        s, t, H = (f.sc, f.tc, C) if cap else (f.s, f.t, X)
        n = (lambda c: c.upper()) if cap else (lambda c: c)
        z = "C" if cap else "x"
        M = f.marks_cap if cap else f.marks_low
        bold = max(f.g, 0)
        ft = -150 if cap else -132
        S, st = f.S, f.st
        k = 1.14 if cap else 1
        sh = lambda c: G[n(c)].shape
        end = lambda c: sh(c).bounds[2]
        def p(c, *q):
            f.put(n(c), *q, zone=z)
        def foot(x, w=52):
            return f.hb(x - s, x + w, t / 2, t), f.vb(x + w - s * .86, ft, t, s * .86)
        def tail(x):
            """A stem that goes on below the line and turns to the left."""
            return st(S(x - s / 2, t).L(x - s / 2, -60).C(x - s / 2, -176, x - s / 2 - 60, -186 if not cap else -196, x - s / 2 - 150, -178 if not cap else -188), s, t * .92)
        p("җ", sh("ж"), foot(end("ж"), 24)); p("ӽ", sh("х"), tail(end("х") - 6)); p("ӿ", sh("х"), f.hb(end("х") / 2 - 150 * k - bold * .5, end("х") / 2 + 150 * k + bold * .5, H / 2, t * .84))
        for c, b in (("ҙ", "з"), ("ҫ", "с")):
            x = sh(b).bounds
            p(c, sh(b), shift(M["cedilla"], (x[0] + x[2]) / 2 + (0 if b == "з" else 10), 0))
        kx = end("к")
        v = s * (.62 - bold * .0014)
        d = v + 56
        p("ҝ", clip(sh("к"), rect(0, 0, s, H)), shift(clip(sh("к"), rect(s + 1, 0, 9999, H)), d), f.hb(s * .5, s + d + 20, H * .5, t * .9), f.vb(s + 28, H * .5 - (130 + bold * .3) * k, H * .5 + (130 + bold * .3) * k, v))
        top = A if not cap else C
        p("ҟ", sh("к"), f.vb(0, 0, top, s), f.hb(-74, s + 100, (X + A) / 2 + 26 if not cap else C * .82, t * .86))
        p("ҡ", shift(sh("к"), 110 * k), f.hb(0, 110 * k + s, H - t / 2, t))
        p("ҥ", sh("н"), f.hb(end("н") - s, end("н") + 190 * k, H - t / 2, t)); p("ԥ", sh("п"), tail(end("п")))
        x = end("п")
        p("ҧ", sh("п"), st(S(x - s / 2, H * .56).H(x + 190 * k - s / 2, H * .24).C(x + 190 * k - s / 2, 0, x + 130 * k, -110, x + 40, -130), s, t * .94))
        w = (590 if not cap else 760) + f.g * .8
        r = w * .60
        p("ҩ", f.ring(0, H * .26, r, H * .86, min(s * .92, 96), min(t * .86, 84)), st(S(r * .5, H * .86 - t * .43).C(w * .5, H + OV, w - s / 2, H * 1.0, w - s / 2, H * .52).C(w - s / 2, H * .10, w * .62, -OV + t * .4, 40, -OV + t * .42), s, t * .92))
        p("ҵ", shift(union(sh("ц")), 150 * k), f.hb(0, 150 * k + s, H - t / 2, t))
        c = sh("ч").bounds
        x = (c[0] + c[2]) / 2
        p("ҹ", sh("ч"), f.vb(x - v / 2, H * .42 - 140 * k, H * .42 + 140 * k, v))
        if cap:
            import latin
            h = Face(86 + (f.g + 6) * .74 - 18, f.tech, f.slant); latin.lower(h)
        e = G["e"].shape if not cap else affine(h.G["e"].shape, a=C / X * .92, d=C / X)
        q = 128 * k
        hook = st(S(0, H * .80).C(10, H * .56, 60, H * .50, q + s * .7, H * .50), s * .86, t * .86)
        p("ҽ", shift(e, q), hook); b = e.bounds
        p("ҿ", shift(e, q), hook, f.vb(q + b[2] * .52 - s * .4, ft, t, s * .8))
        f.put("Ӏ" if cap else "ӏ", f.vb(0, 0, C if cap else A), zone=z)
        p("ӄ", sh("к"), tail(kx - 8)); p("ӈ", sh("н"), tail(end("н"))); p("ԓ", sh("л"), tail(end("л")))
        for c, b in (("ӆ", "л"), ("ӊ", "н"), ("ӎ", "м")):
            x = end(b)
            p(c, sh(b), f.hb(x - s, x + 34, t / 2, t), f.dg(x - 30 - s * .4, ft, x + 34 - s * .43, t, s * .8))
        x = end("ч")
        p("ӌ", sh("ч"), f.hb(x - s - 56, x, t / 2, t), f.vb(x - s - 56, ft, t, s * .86))
        p("ӕ", G["Æ" if cap else "æ"].shape); p("ӷ", sh("г"), f.hb(0, s + 56, t / 2, t), f.vb(s + 56 - s * .86, ft, t, s * .86))
        q = sh("з")
        w = q.bounds[2]
        m = H * .5 + t * .42
        p("ӡ", clip(q, rect(-99, -99, 9999, m)), f.hb(16 * k, w - 16 * k, H - t / 2, t), clip(f.dg(w * .40, m - t * .9, w - 16 * k - s * .62, H, s * 1.24), rect(-99, m - t * .9, w - 16 * k, H)))
        soft = sh("ь")
        p("ѣ", shift(soft, 90 * k), f.vb(90 * k, 0, A if not cap else C + 50, s), f.hb(0, 90 * k + s + 150 * k, X - t / 2 if not cap else C - 60, t * .9))
        p("ѳ", sh("ө")); vv = G["V" if cap else "v"].shape.bounds[2]
        p("ѵ", G["V" if cap else "v"].shape, rect(vv - s * .9, H - t * .96, vv + 70, H))
    for ch in map(chr, range(0x400, 0x530)):
        d = unicodedata.normalize("NFD", ch)
        if len(d) == 2 and ch not in G and d[0] in G and ord(d[1]) in NAME:
            up = d[0].isupper()
            b = G[d[0]].shape.bounds
            m = NAME[ord(d[1])]
            G[ch] = Glyph(union(G[d[0]].shape, shift((f.marks_cap if up else f.marks_low)[m], (b[0] + b[2]) / 2, C + 46 if up else X + 62)), G[d[0]].zone, like=d[0])


def old_latin(f):
    G, s, t = f.G, f.s, f.t
    G["ſ"] = Glyph(f.st(f.S(s / 2, 0).L(s / 2, X).V(s / 2 + 168, A - t / 2).L(s / 2 + 190, A - t / 2), s, t), "x")
    up = f.marks_low["dot"]
    G["ẛ"] = Glyph(union(G["ſ"].shape, shift(up, s / 2 + 90, A + 40)), "x", like="ſ")
    for ch, a, b, e in (("ĳ", "i", "j", 74), ("Ĳ", "I", "J", 84), ("ŉ", "ʼ", "n", 74)):
        q = G[a].shape
        f.put(ch, q, shift(G[b].shape, q.bounds[2] - G[b].shape.bounds[0] + e * (1 - f.g * .004)), zone="C" if a == "I" else "x")


def add(f):
    old_latin(f); cyrillic(f)
