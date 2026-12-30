"""Nodalia Arco Arabic and Nodalia Arco Mono Arabic: Arabic, Persian and Kurdish, to stand behind Arco and Arco Mono.

In the Mono each form takes one cell of 640 and lam with alef two. A form that has to be narrower is first drawn
with the stem it will lose, and one that is too narrow gets a longer join, so the pen stays the same.

    python3 arabic_font.py out [Regular Bold ...]"""
import os
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.ttGlyphPen import TTGlyphPen
from pathops import Path

import build as arco
from arabic import DEEP, LAP, STEM, Arabic
from face import WEIGHTS, Face
from geom import affine, clip, minus, poly, rect, shift, union

# letter: (body, forms, dots above, dots below, rider)     forms: d = joins on both sides, r = only on the right, u = none
L = {
    "ا": ("alef", "r"), "ب": ("beh", "d", 0, 1), "ت": ("beh", "d", 2), "ث": ("beh", "d", 3), "پ": ("beh", "d", 0, 3), "ج": ("hah", "d", 0, 1), "چ": ("hah", "d", 0, 3),
    "ح": ("hah", "d"), "خ": ("hah", "d", 1), "د": ("dal", "r"), "ذ": ("dal", "r", 1), "ر": ("reh", "r"), "ز": ("reh", "r", 1), "ژ": ("reh", "r", 3),
    "س": ("seen", "d"), "ش": ("seen", "d", 3), "ص": ("sad", "d"), "ض": ("sad", "d", 1), "ط": ("tah", "d"), "ظ": ("tah", "d", 1), "ع": ("ain", "d"), "غ": ("ain", "d", 1),
    "ف": ("feh", "d", 1), "ڤ": ("feh", "d", 3), "ق": ("qaf", "d", 2), "ك": ("kaf", "d"), "ک": ("keheh", "d"), "گ": ("gaf", "d"), "ل": ("lam", "d"), "م": ("meem", "d"),
    "ن": ("noon", "d", 1), "ں": ("noon", "d"), "ه": ("heh", "d"), "ة": ("heh", "r", 2), "ە": ("heh", "r"), "و": ("waw", "r"), "ي": ("yeh", "d", 0, 2), "ی": ("yeh", "d"),
    "ى": ("yeh", "d"), "ء": ("hamza", "u"), "أ": ("alef", "r", 0, 0, "hamza"), "إ": ("alef", "r", 0, 0, "hamzalow"), "آ": ("alef", "r", 0, 0, "madda"), "ٱ": ("alef", "r", 0, 0, "wasla"),
    "ؤ": ("waw", "r", 0, 0, "hamza"), "ئ": ("yeh", "d", 0, 0, "hamza"), "ۀ": ("heh", "r", 0, 0, "hamza"), "ۆ": ("waw", "r", 0, 0, "vee"), "ێ": ("yeh", "d", 0, 0, "vee"),
    "ڵ": ("lam", "d", 0, 0, "vee"), "ڕ": ("reh", "r", 0, 0, "veelow"),
}
TEETH = {"noon": "beh", "yeh": "beh", "qaf": "feh", "kaf": "keheh"}       # bodies that are another's inside a word
MARKS = {"ً": "fathatan", "ٌ": "dammatan", "ٍ": "kasratan", "َ": "fatha", "ُ": "damma", "ِ": "kasra", "ّ": "shadda", "ْ": "sukun", "ٓ": "madda", "ٔ": "hamza", "ٕ": "hamzalow", "ٰ": "dagger"}


def whole(p):
    """Without the crumbs a tight bend leaves where the pen is wider than it."""
    out = Path()
    for c in p.contours:
        if abs(c.area) > 900:
            c.draw(out.getPen())
    return out


class Letters(Arabic):
    def __init__(self, f):
        super().__init__(f)
        self.lsb = {}
        for k in ("", ".fina", ".init", ".medi"):
            p, w, a = self.G["keheh" + k]
            s = self.s
            x = a["top"][0]
            up = self.t * 0.8 + 62 + max(s - 84, 0) * 0.56
            line = self.f.dg(x - 84 - s * 0.2, 560 + up * 0.62, x + 138 + s * 0.35, STEM - 36 + up * 0.92, s * 0.80)
            self.G["gaf" + k] = (union(p, line), w, {"top": (x, STEM + 60), "low": a["low"]})

    def dots(self, n, x, y, up):
        """n dots whose nearest edge to the letter is y."""
        d = self.nd
        g = 20 + d * 0.06
        sgn = 1 if up else -1
        y0 = y + sgn * d / 2
        q = (d + g) / 2 * self.f.wide
        node = self.f.node
        if n == 1:
            return node(x, y0, d), y + sgn * d
        if n == 2:
            return union(node(x - q, y0, d), node(x + q, y0, d)), y + sgn * d
        e = d * 0.94 + g * 0.5
        rows = [node(x - q, y0, d), node(x + q, y0, d), node(x, y0 + sgn * e, d)]
        return union(*rows), y + sgn * (d + e)

    def rider(self, kind):
        """What rides on a letter or stands as a mark: (shape about x = 0 sitting on y = 0, height)."""
        k = 0.66 - max(self.f.g, 0) * 0.0019
        s, t = self.s * k, self.t * k
        st = lambda sk, a=s, b=t: self.st(sk, a, b)
        S = self.S
        if kind in ("hamza", "hamzalow"):
            return shift(self.small, -self.smallw / 2, 0), 238
        if kind == "madda":
            w = 150 + s * 0.4
            return whole(st(S(-w, t / 2 + 6).C(-w * 0.62, 104 + t * 0.5, -w * 0.30, 78 + t * 0.3, 0, 52 + t * 0.2).C(w * 0.30, 26 + t * 0.1, w * 0.66, 4 + t / 2, w, 92 + t * 0.4))), 120 + t
        if kind == "wasla":
            return union(st(S(-150, t / 2).L(20, t / 2)), self.f.ring(-20, 0, 130 + s * 0.4, 150 + t * 0.4, s, t)), 150 + t * 0.4
        if kind in ("vee", "veelow"):
            d = self.f.dg
            return union(d(-116 - s * 0.3, 128, -s * 0.5 + 4, 0, s), d(116 + s * 0.3 - s, 128, s * 0.5 - 4 - s, 0, s) if False else affine(d(-116 - s * 0.3, 128, -s * 0.5 + 4, 0, s), a=-1)), 128
        if kind in ("fatha", "kasra"):
            return poly((-112, 0), (112, 62), (112, 62 + t), (-112, t)), 62 + t
        if kind in ("fathatan", "kasratan"):
            a, h = self.rider("fatha")
            g = t + 50
            return union(a, shift(a, 0, g)), h + g
        if kind == "damma":
            return union(self.f.ring(-42 - s * 0.3, 92, 84 + s * 0.4, 92 + 128 + t * 0.4, s, t), st(S(84 + s * 0.4 - s / 2, 156).L(84 + s * 0.4 - s / 2, 128).V(-90, t / 2))), 220 + t * 0.4
        if kind == "dammatan":
            a, h = self.rider("damma")
            b, _ = self.rider("damma")
            w = 190 + s * 0.8
            return union(shift(a, w / 2, 0), shift(b, -w / 2, 0)), h
        if kind == "shadda":
            w, h = 112 + s * 0.95, 116 + t * 0.3
            k = 58
            y = t / 2
            left = S(-w, h).L(-w, y + k).V(-w + k, y).L(0, y)
            right = S(w, h).L(w, y + k).V(w - k, y).L(0, y)
            return union(st(left), st(right), rect(-s / 2, 0, s / 2, h * 0.94)), h
        if kind == "sukun":
            q = 82 + s * 0.35
            return self.f.ring(-q, 0, q, 2 * q, s, t), 2 * q
        if kind == "dagger":
            return rect(-s / 2, 0, s / 2, 190), 190
        raise KeyError(kind)


def digits(a):
    """Arabic-Indic and Persian figures, all of one width."""
    s, t, st, S, f = a.s, a.t, a.st, a.S, a.f
    H, w = 600, 520 + max(f.g, 0) * 0.35
    m, h, c = w / 2, s / 2, t / 2
    G = {}
    l, r = 62 + h, w - 62 - h
    G["0"] = f.node(m, H * 0.42, a.nd * 1.25)
    G["1"] = rect(m - h, 0, m + h, H)
    x = m - 96
    hook = S(x, H).L(x, H - 100).V(x + 108, H - 215).L(r - 100, H - 215).H(r, H - 110).L(r, H)
    G["2"] = union(rect(x - h, 0, x + h, H), st(hook))
    x = l + 6
    p = (r - x) / 2
    G["3"] = union(rect(x - h, 0, x + h, H), st(S(x, H).L(x, H - 100).V(x + 90, H - 200).L(x + p - 86, H - 200).H(x + p, H - 110).L(x + p, H - 16)),
                   st(S(x + p, H - 16).L(x + p, H - 110).V(x + p + 86, H - 200).L(r - 86, H - 200).H(r, H - 110).L(r, H)))
    q = H * 0.53
    G["4"] = st(S(r - 10, H - c).L(m + 40, H - c).H(l + 40, (H - c + q) / 2).V(m + 40, q).L(r - 40, q).L(m + 30, q).H(l, (q + c) / 2).V(m + 20, c).L(r, c))
    G["5"] = f.ring(l - h, 40, r + h, H - 40, s, t, 0.60)
    G["6"] = union(rect(l - h, H - t, r, H), rect(r - h, 0, r + h, H), rect(l - h, H - 150, l + h, H))
    d = f.dg
    G["7"] = union(d(l - h, H, m - h, 0, s), affine(d(l - h, H, m - h, 0, s), a=-1, e=2 * m))
    G["8"] = affine(G["7"], d=-1, f=H)
    G["9"] = union(f.ring(l - h + 24, H * 0.40, r + h, H, s, t), rect(r - h, 0, r + h, H * 0.72))
    # Persian
    G["4p"] = union(rect(l - h + 16, 0, l + h + 16, H), st(S(l + 16, H * 0.40 + c).L(r, H * 0.40 + c)), st(S(r, H - c).L(m + 60, H - c).H(l + 150, H * 0.62).V(m + 70, H * 0.40 + c)))
    G["5p"] = st(S(m, H - 30).C(l + 40, H - 150, l, H * 0.5, l, H * 0.26).V(l + (m - l) * 0.56, c).H(m, H * 0.26).V(r - (r - m) * 0.56, c).H(r, H * 0.26).C(r, H * 0.5, r - 40, H - 150, m, H - 30))
    G["6p"] = union(st(S(r, H - c).L(m + 40, H - c).H(l + 30, H * 0.72).V(m + 40, H * 0.46).L(r - 10, H * 0.46)), st(S(r - 40, H * 0.46).L(m, H * 0.46).C(l + 70, H * 0.46, l + 30, H * 0.26, l + 10, 0)))
    return {k: (v, round(w)) for k, v in G.items()}


CELL = 640
WIDES = (1.0, 1.08, 1.17, 1.28, 1.40, 1.55, 1.72, 1.95)


def widened(stem, k):
    """The face for letters that will be narrowed k times: stems and dots that much wider."""
    f = Face(stem)
    k = k or 1.0
    f.s *= k; f.sc *= k; f.wide = k
    return Letters(f)


def build(out, wname, mono=False):
    arco.VERSION = "1.100" if mono else "1.000"
    stem = WEIGHTS[wname][1]
    if mono:
        stem = {"Light": 62, "Regular": 82, "Medium": 100, "SemiBold": 116, "Bold": 131, "ExtraBold": 145}[wname]
    sets = [(k, widened(stem, k if mono else None)) for k in (WIDES if mono else (1.0,))]
    a = sets[0][1]
    f = a.f
    order, glyphs, metrics, cmap, anchors = [".notdef", "space"], {}, {}, {}, {}
    pen = TTGlyphPen(None)
    for q in (((60, 0), (60, 700), (440, 700), (440, 0)), ((130, 70), (370, 70), (370, 630), (130, 630))):
        pen.moveTo(q[0]); [pen.lineTo(z) for z in q[1:]]; pen.closePath()
    glyphs[".notdef"], glyphs["space"] = pen.glyph(), TTGlyphPen(None).glyph()
    metrics[".notdef"], metrics["space"] = (CELL if mono else 500, 60), (CELL if mono else 240, 0)
    cmap[0x20] = cmap[0xA0] = "space"

    def add(n, shape, adv, u=None):
        order.append(n); glyphs[n] = arco.tt(shape, 0, 0) if shape is not None else TTGlyphPen(None).glyph(); metrics[n] = (round(adv), 0)
        if u:
            cmap[u] = n

    fina, init, medi = [], [], []
    AIR = 50 - max(f.g, 0) * 0.10

    def dress(a, body, up=0, down=0, rider=None):
        """A body with its dots or its rider, and where a mark goes on it."""
        shape, adv, an = a.G[body]
        x, top = an["top"]
        lx, low = an["low"]
        if rider in ("hamza", "madda", "wasla") and body.startswith("alef"):
            r, h = a.rider(rider)
            keep = 560 if rider == "hamza" else 600
            shape = clip(shape, rect(-99, -999, 9999, keep))
            shape = union(shape, shift(r, x, keep + AIR * 0.9))
            if rider != "hamza":
                extra = 0
            top = keep + AIR + h
        elif rider in ("hamza", "vee"):
            r, h = a.rider(rider)
            shape = union(shape, shift(r, x, top + AIR)); top += AIR + h
        elif rider in ("hamzalow", "veelow"):
            r, h = a.rider(rider)
            shape = union(shape, shift(r, lx, low - AIR - h)); low -= AIR + h
        if up:
            d, top = a.dots(up, x, top + AIR, True); shape = union(shape, d)
        if down:
            if "in" in an and not body.endswith(".fina"):
                # inside the bowl, as large as the white there allows
                x0 = an["in"][0]
                col = clip(shape, rect(x0 - a.nd * 0.55, DEEP + a.t * 0.5, x0 + a.nd * 0.55, a.G[body][2]["top"][1] - a.t * 0.5))
                ys = sorted(y for c in col.contours for y in (c.bounds[1], c.bounds[3]))
                lo, hi = ys[1], ys[2]
                room = hi - lo - 52
                keep = a.nd
                if down == 1:
                    a.nd = min(keep, room)
                    shape = union(shape, a.f.node(x0, (lo + hi) / 2, a.nd))
                else:
                    a.nd = min(keep * 0.8, (room - 10) / 1.98)
                    d, end = a.dots(3, x0 + 6, hi - 26, False)
                    shape = union(shape, d)
                a.nd = keep
            else:
                d, low = a.dots(down, lx, low - AIR * (0.8 if low > -100 else 0.66), False); shape = union(shape, d)
        b = shape.bounds
        # a rider or a row of dots wider than its letter gives it the room
        need = 24
        l = need - b[0] if (b[0] < need and not body.endswith((".init", ".medi"))) else 0
        rr = need - (adv - b[2]) if (adv - b[2] < need and not body.endswith((".fina", ".medi"))) else 0
        if l:
            shape = shift(shape, l, 0)
        return shape, adv + l + max(rr, 0), (x + l, top), (lx + l, low)

    def fit(draw, form="", cell=CELL):
        """In the Mono, the same drawing on its cell: (shape, advance, upper anchor, lower anchor)."""
        got = draw(a)
        if not mono:
            return got
        for k, other in sets[1:]:
            if got[1] / cell <= k - 0.05:
                break
            got = draw(other)
        shape, adv, top, low = got
        if adv > cell:
            q = cell / adv
            shape, adv, top, low = affine(shape, a=q), cell, (top[0] * q, top[1]), (low[0] * q, low[1])
        pad = cell - adv
        x = pad / 2
        shape = shift(shape, x, 0)
        if pad > 1:
            if form in (".fina", ".medi"):
                shape = union(shape, rect(x + adv - 4, 0, cell + LAP, a.t))
            if form in (".init", ".medi"):
                shape = union(shape, rect(-LAP, 0, x + 4, a.t))
        return shape, cell, (top[0] + x, top[1]), (low[0] + x, low[1])

    for ch, spec in L.items():
        body, kind, up, down, rider = (spec + (0, 0, None))[:5] if len(spec) < 5 else spec
        n = "uni%04X" % ord(ch)
        for form in {"d": ("", ".fina", ".init", ".medi"), "r": ("", ".fina"), "u": ("",)}[kind]:
            bd = TEETH.get(body, body) if form in (".init", ".medi") else body
            dn = 2 if (ch == "ی" and form in (".init", ".medi")) or (ch == "ى" and form in (".init", ".medi")) else down
            shape, adv, top, low = fit(lambda a: dress(a, bd + form, up, dn, rider), form)
            add(n + form, shape, adv, None if form else ord(ch))
            anchors[n + form] = (top, low)
            if form:
                {".fina": fina, ".init": init, ".medi": medi}[form].append(n)
    ligs = []
    for ch, rider in (("ا", None), ("أ", "hamza"), ("إ", "hamzalow"), ("آ", "madda"), ("ٱ", "wasla")):
        for form in ("", ".fina"):
            n = "lam_uni%04X%s" % (ord(ch), form)

            def pair(a, rider=rider, form=form):
                shape, adv, an = a.G["lamalef" + form]
                x, top = an["top"]
                low = 0
                if rider in ("hamza", "madda", "wasla"):
                    r, h = a.rider(rider)
                    keep = 560 if rider == "hamza" else 600
                    shape = union(minus(shape, rect(-999, keep, adv / 2, 9999)), shift(r, x + 26, keep + AIR * 0.9))
                    top = keep + AIR + h
                elif rider:
                    r, h = a.rider(rider)
                    shape = union(shape, shift(r, adv * 0.42, -AIR - h)); low = -AIR - h
                l = max(24 - shape.bounds[0], 0)
                return shift(shape, l, 0), adv + l, (x + l, top), (adv * 0.42 + l, low)
            shape, adv, top, low = fit(pair, form, 2 * CELL)
            add(n, shape, adv)
            anchors[n] = (top, low)
            ligs.append((form, "uni%04X" % ord(ch), n))

    tw = CELL if mono else 200
    add("uni0640", rect(-LAP, 0, tw + LAP, a.t), tw, 0x640)
    anchors["uni0640"] = ((tw / 2, a.t + 150), (tw / 2, 0))
    for u in (0x200C, 0x200D, 0x200E, 0x200F, 0x61C):
        add("uni%04X" % u, None, 0, u)
    marks = {}
    for ch, kind in MARKS.items():
        r, h = a.rider(kind)
        n = "uni%04X" % ord(ch)
        lowm = kind in ("kasra", "kasratan", "hamzalow")
        add(n, r if not lowm else shift(r, 0, -h - 40), 0, ord(ch))
        marks[n] = (lowm, h)
    for (lab, sh) in (("shadda_fatha", ("shadda", "fatha")), ("shadda_damma", ("shadda", "damma")), ("shadda_fathatan", ("shadda", "fathatan")), ("shadda_dammatan", ("shadda", "dammatan")), ("shadda_dagger", ("shadda", "dagger"))):
        p, h = a.rider(sh[0]); q, h2 = a.rider(sh[1])
        add(lab, union(p, shift(q, 0, h + 40)), 0)
        marks[lab] = (False, h + 40 + h2)

    plain = add

    def add(n, shape, adv, u=None):
        """Figures and signs: in the Mono, on the middle of the cell."""
        if mono:
            shape, adv = shift(shape, (CELL - adv) / 2, 0), CELL
        plain(n, shape, adv, u)

    G = digits(a)
    for i in range(10):
        add("uni%04X" % (0x660 + i), *G[str(i)], 0x660 + i)
        k = str(i) + "p"
        if k in G:
            add("uni%04X" % (0x6F0 + i), *G[k], 0x6F0 + i)
        else:
            cmap[0x6F0 + i] = "uni%04X" % (0x660 + i)
    # punctuation: Arco's own, turned
    d = a.nd * 1.02
    comma = union(*[f.comma(130, d / 2, d)])
    b = comma.bounds
    turn = affine(comma, a=-1, d=-1, e=b[0] + b[2], f=0)
    turn = shift(turn, 60 - turn.bounds[0], -turn.bounds[1])
    wd = turn.bounds[2] + 60
    add("uni060C", turn, wd, 0x60C)
    add("uni061B", union(f.node(wd / 2 , d / 2, d), shift(turn, 0, d + 90)), wd, 0x61B)
    c0 = 62 + a.s / 2
    y = 700 - a.t / 2
    qm = a.st(a.S(c0 + 330, 520).L(c0 + 330, 540).V(c0 + 170, y).H(c0, 540).C(c0, 400, c0 + 175, 390, c0 + 175, 210))
    add("uni061F", union(qm, f.node(c0 + 175, d / 2, d)), c0 + 330 + a.s / 2 + 62, 0x61F)
    add("uni066A", union(f.dg(60, 0, 420, 640, a.s * 0.9), f.node(110 + d * .1, 560, d), f.node(400, 80, d)), 510, 0x66A)
    add("uni066B", affine(f.dg(0, -150, 120, 120, a.s * 0.9), e=60), 270, 0x66B)
    add("uni066C", shift(turn, 0, 430), wd, 0x66C)
    add("uni066D", f.node(200, 400, d * 1.4), 400, 0x66D)
    # the old code points for each form, which some terminals ask for
    for u in range(0xFE80, 0xFEFD):
        kind, *of = unicodedata.decomposition(chr(u)).split()
        n = ("lam_uni" + of[1] if len(of) == 2 else "uni" + of[0]) + {"<isolated>": "", "<final>": ".fina", "<initial>": ".init", "<medial>": ".medi"}[kind]
        if n in glyphs:
            cmap[u] = n

    cls = lambda x: "[" + " ".join(x) + "]"
    alefs = {}
    fea = ["languagesystem DFLT dflt; languagesystem arab dflt; languagesystem arab FAR; languagesystem arab KUR; languagesystem arab URD;"]
    for tag, names in (("init", init), ("medi", medi), ("fina", fina)):
        fea.append("feature %s { sub %s by %s; } %s;" % (tag, cls(names), cls(n + "." + tag for n in names), tag))
    lam = []
    for form, al, n in ligs:
        lam.append("sub uni0644%s %s.fina by %s;" % (".medi" if form else ".init", al, n))
    fea.append("feature rlig { lookupflag IgnoreMarks; %s } rlig;" % " ".join(lam))
    fea.append("feature ccmp { sub uni0651 uni064E by shadda_fatha; sub uni0651 uni064F by shadda_damma; sub uni0651 uni064B by shadda_fathatan; sub uni0651 uni064C by shadda_dammatan; sub uni0651 uni0670 by shadda_dagger; "
               "sub uni064E uni0651 by shadda_fatha; sub uni064F uni0651 by shadda_damma; } ccmp;")
    hi = [n for n, (lowm, _) in marks.items() if not lowm]
    lo = [n for n, (lowm, _) in marks.items() if lowm]
    pos = ["markClass %s <anchor 0 0> @HI;" % cls(hi), "markClass %s <anchor 0 0> @LO;" % cls(lo)]
    pos.append("feature mark {")
    for n, ((x, top), (lx, low)) in anchors.items():
        pos.append("pos base %s <anchor %d %d> mark @HI <anchor %d %d> mark @LO;" % (n, x, top + AIR, lx, low))
    pos.append("} mark;")
    pos.append("feature mkmk {")
    for n in hi:
        pos.append("pos mark %s <anchor 0 %d> mark @HI;" % (n, marks[n][1] + 40))
    pos.append("} mkmk;")
    fea += pos
    fea.append("table GDEF { GlyphClassDef %s, , %s, ; } GDEF;" % (cls(anchors), cls(marks)))
    return arco.finish(out, "Nodalia Arco Mono Arabic" if mono else "Nodalia Arco Arabic", "NodaliaArcoMonoArabic" if mono else "NodaliaArcoArabic", wname, False, f, order, glyphs, metrics, cmap,
                       "\n".join(fea), CELL if mono else 0)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    jobs = [(out, w, m) for w in sys.argv[2:] or list(WEIGHTS) for m in (False, True)]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(build, *zip(*jobs)):
            print("%-60s %5d glyphs %5d KB" % (r[0], r[1], r[2] // 1024))
