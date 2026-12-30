"""Nodalia Arco Mono: the technical face on one width, for code and terminals.

    python mono.py OUT_DIR [Regular Bold ...]

Nothing is squeezed after the fact. A letter that has to be narrower is first drawn wider in the stem
by the amount it will lose, so it lands with the stem it should have; the few letters that are too
narrow for the cell (i, l, j, r, f, t, 1, I) have drawings of their own.
"""
import math
import os
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen

import build as B
import cells
import greek_more
import languages
import latin
import letterforms
import marks
import more
import operators
import pictorial
import scripts
import symbols
from face import A, C, D, OV, WEIGHTS, X, Face, Glyph
from geom import affine, clip, edges, mirror, poly, rect, segments, shift, turn, union

CELL = 600
AX = C * 0.478          # the height operators are centred on
WIDES = (1.0, 1.07, 1.15, 1.25, 1.38, 1.55, 1.78, 2.05, 2.4)

# ink width of each letter in the regular; heavier weights spread a little
INK = dict(zip("abcdefghijklmnopqrstuvwxyz", (430, 444, 428, 444, 454, 0, 444, 434, 0, 0, 454, 0, 520, 434, 460, 444, 444, 0, 418, 0, 434, 476, 566, 474, 476, 416)))
INK.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (522, 448, 462, 454, 414, 408, 474, 446, 0, 404, 474, 406, 484, 456, 484, 440, 488, 464, 458, 490, 450, 520, 576, 506, 512, 454)))
INK.update(zip("0123456789", (458, 0, 446, 446, 466, 446, 454, 440, 456, 454)))
LOOK = {"0.zero": "0", **dict(zip("асеорхуѕһԁԛԝАВЕКМНОРСТХЅԚԜ", "aceopxyshdqwABEKMHOPCTXSQW")), **dict(zip("οΑΒΕΖΗΚΜΝΟΡΤΥΧ", "oABEZHKMNOPTYX"))}
FULL = set("—―‾")       # these fill the cell, so they join
NARROW = set("ⅧⅷⅦⅶⅫⅻ‱⟷⟺⟼⟶⟵⟹⟸")   # wider than a cell can hold: drawn to its full width


def letters(f):
    """The letters a cell is too wide for, drawn to fill it."""
    s, t, g, S, st, p = f.s, f.t, f.g, f.S, f.st, f.put
    n = f.wide
    w = (428 + g * 0.30)
    cx = w * 0.53
    body = [f.vb(cx - s / 2, 0, X), f.hb(48, cx, X - t / 2), f.hb(0, w, t / 2)]
    p("i", body, f.node(cx - 6, f.doty)); p("ı", body)
    f.mids["ı"] = cx - 6
    f.feet["i"] = cx + 40
    lx = 168 + g * 0.20
    p("l", f.hb(0, lx, A - t / 2), st(S(lx, A).L(lx, 150).V(lx + 142, t / 2, k=0.66).L(w, t / 2)))
    f.mids["l"], f.unders["l"], f.beside["ľ"] = lx, 250, lx + s / 2 + 92
    jx = 262 + g * 0.24
    body = st(S(jx, X).L(jx, D + 152).V(jx - 142, D + t / 2, k=0.64).L(0, D + t / 2))
    head = f.hb(jx - 196, jx, X - t / 2)
    p("j", body, head, f.node(jx - 6, f.doty)); p("ȷ", body, head)
    f.mids["ȷ"] = jx - 6
    rw, yc = 376 + g * 0.42, X + OV - t / 2
    m = s + (rw - s) * 0.56
    p("r", f.vb(0, 0, X), f.spring(s, X, m, yc, ahead=(rw - m, 170))[0], st(S(m, yc).end(rw - s * 0.5, yc - 118 + g * 0.1), s * 0.98))
    f.mids["r"] = rw * 0.52
    fw = 424 + g * 0.26
    fx = 176 + g * 0.06
    p("f", st(S(fx, 0).L(fx, A - 158).V(fx + 142, A - t / 2, k=0.64).L(fw, A - t / 2)), f.hb(0, fw - 18, X - t / 2))
    tx = 158 + g * 0.06
    p("t", st(S(tx, X + 138).L(tx, 158).V(tx + 142, t / 2, k=0.64).L(fw, t / 2)), f.hb(0, fw - 14, X - t / 2))
    f.mids["t"], f.mids["f"], f.beside["ť"] = tx, fx + 90, tx + s / 2 + 78
    f.unders["t"] = 250
    # capitals and figures
    sc, tc = f.sc, f.tc
    iw = 396 + g * 0.34
    f.put("I", f.vb(iw / 2 - sc / 2, 0, C, sc), f.hb(0, iw, tc / 2, tc), f.hb(0, iw, C - tc / 2, tc), zone="C")
    f.feet["I"] = iw / 2 + 30
    s1, t1 = s * 1.02, t * 1.01
    # the zero is slashed; ss01 has the dotted one
    zw = f.figw
    f.put("0.zero", f.ring(4, -OV, zw - 4, C + OV, s1, t1, k=0.76), rect(zw / 2 - s * 0.5, C / 2 - s * 0.62, zw / 2 + s * 0.5, C / 2 + s * 0.62), zone="C", adv=f.tab)
    ox, k = 218 + g * 0.10, 0.62
    xl = ox - s1 / 2
    fl = xl - 158 - g * 0.05
    drop = t1 * math.hypot(1, k)
    f.put("1", f.vb(xl, 0, C, s1), poly((xl + s1 * 0.3, C), (xl, C), (fl, C - (xl - fl) * k), (fl, C - (xl - fl) * k - drop), (xl, C - drop), (xl + s1 * 0.3, C - drop)),
          f.hb(ox - 206 - g * 0.13, ox + 206 + g * 0.13, t1 / 2, t1), zone="C", adv=f.tab)


def signs(f):
    """Signs that stand beside operators in code sit on the operators' axis, and are easier to see."""
    s, t, g, S = f.s, f.t, f.g, f.S
    p = lambda ch, *sh: f.put(ch, *sh, zone="s", lsb=0, rsb=0)
    for ch in "-\u2010\u2011":
        p(ch, f.hb(0, 372 + g * 0.1, AX))
    p("‒", f.hb(0, 424, AX)); p("–", f.hb(0, 500, AX))
    for ch in "—―":
        p(ch, f.hb(-4, CELL + 4, AX))
    p("‾", rect(-4, A + 20, CELL + 4, A + 20 + t))
    p("_", rect(0, -150, 540, -150 + t))
    r = 206 + g * 0.12
    p("*", [symbols.limb(0, AX, r * math.cos(a), AX + r * math.sin(a), s * (0.78 - max(g, 0) * 0.0012)) for a in (math.radians(90 + 72 * k) for k in range(5))])
    # the at sign shares its right stroke with the bowl: three stems instead of four, so a bold one is bold
    aw, lo, up = 540 + g * 0.16, -132, C - 8
    ss, tt = s * (0.90 - max(g, 0) * 0.0016), t * (0.88 - max(g, 0) * 0.0010)
    m, inside = aw * 0.52, aw * 0.36 + max(g, 0) * 0.30
    p("@", f.st(S(aw - 34, lo + tt / 2).L(m + 40, lo + tt / 2).H(ss / 2, (lo + up) / 2).V(m, up - tt / 2).H(aw - ss / 2, C * 0.56).L(aw - ss / 2, 92), ss, tt), f.ring(inside, 92, aw, 476, ss, tt))
    p("·", f.node(0, AX)); p("•", f.node(0, AX, f.nd * 1.6)); p("∙", f.node(0, AX)); p("‧", f.node(0, AX)); p("⋅", f.node(0, AX))
    lo, hi = D - 6, A + 40
    p("|", f.vb(0, lo, hi, s * 0.86)); p("¦", f.vb(0, 340, hi, s * 0.86), f.vb(0, lo, 220, s * 0.86))
    e = 200
    p("/", f.dg(-e, lo + 40, e, hi, s * 0.92)); p("\\", f.dg(e, lo + 40, -e, hi, s * 0.92))
    q = min(f.nd * 0.9, 116)
    gap = (556 - q) / 2
    p("…", [f.node(i * gap, q / 2, q) for i in (-1, 0, 1)]); p("⋯", [f.node(i * gap, AX, q) for i in (-1, 0, 1)])
    # stops are what a line of code turns on: larger than in text
    n = f.nd * (1.17 - max(g, 0) * 0.0010)
    hi = X - n / 2 - 6
    p(".", f.node(0, n / 2, n)); p(",", f.comma(0, n / 2, n)); p(":", f.node(0, n / 2, n), f.node(0, hi, n)); p(";", f.comma(0, n / 2, n), f.node(0, hi, n))
    # double chevrons keep a clear gap at every weight
    c = s * (0.90 - max(g, 0) * 0.0022)
    two = 196 + g * 0.42
    twin = lambda: union(f.chev(0, 96, 456, 150, c), f.chev(two, 96, 456, 150, c))
    p("«", twin()); p("»", mirror(symbols.chev_m(f, twin), 0))
    # brackets reach as far as the letters do, and open wider than in text
    top, bot = A + 50, D + 0
    mid, d = (top + bot) / 2, 196 + g * 0.2
    paren = lambda: f.st(f.S(d, top).C(d * 0.44, top - 165, s / 2, mid + 170, s / 2, mid).C(s / 2, mid - 170, d * 0.44, bot + 165, d, bot))
    p("(", clip(paren(), rect(-99, bot, 999, top)))
    p(")", mirror(symbols.chev_m(f, lambda: clip(paren(), rect(-99, bot, 999, top))), d))
    bw = 206 + g * 0.25
    p("[", f.vb(0, bot, top), f.hb(0, bw, top - t / 2), f.hb(0, bw, bot + t / 2))
    p("]", f.vb(bw - s, bot, top), f.hb(0, bw, top - t / 2), f.hb(0, bw, bot + t / 2))


def draw(stem, slant, wide=1.0, ease=0.85):
    f = Face(stem, True, slant * wide)
    f.s *= wide ** ease; f.sc *= wide ** ease
    f.nd *= 1.08
    f.wide = wide
    latin.lower(f); latin.upper(f); latin.figures(f)
    letters(f)
    scripts.latin_more(f); scripts.cyrillic(f); scripts.greek(f)
    marks.place(f)
    symbols.all_symbols(f, stem)
    more.add(f, stem)
    operators.add(f); letterforms.add(f, stem); greek_more.add(f); pictorial.add(f, stem); languages.add(f)
    signs(f)
    return f


def crossings(shape):
    """How many strokes stand side by side, at the busiest of a few heights."""
    x0, y0, x1, y1 = segments(shape).T
    b = shape.bounds
    n = 0
    for q in (0.22, 0.36, 0.5, 0.64, 0.78):
        y = b[1] + (b[3] - b[1]) * q + 0.37
        n = max(n, int(((y0 <= y) != (y1 <= y)).sum()) // 2)
    return n


def target(ch, w, g):
    k = LOOK.get(ch, ch)
    more_ = max(g, 0) * 0.30 + min(g, 0) * 0.5
    if INK.get(k):
        return min(INK[k] + more_ * (1 if INK[k] < 540 else 0.25), 582)
    if ch in FULL:
        return w
    if ch in NARROW:
        return min(w, 588)
    if ch.isalpha():
        return w if w <= 424 else min(424 + (w - 424) * 0.27, 560)
    return w if w <= 440 else min(440 + (w - 440) * 0.33, 572)


class Cells:
    """Every glyph on the cell: its outline, already in place."""

    def __init__(self, stem, slant):
        self.stem, self.slant, self.faces = stem, slant, {}
        self.f = f = self.face(1.0, 0.85)
        self.G, self.mark = {}, {}
        ys = np.arange(8, C, 14.0)
        fits = {}
        for ch, gl in f.G.items():
            if gl.zone != "m" and not self.kept(ch):
                continue
            if gl.zone == "m":
                self.G[ch] = gl.shape
                continue
            root = ch
            while f.G[root].like and root not in marks.ALT_CARON:
                root = f.G[root].like
            if root not in fits:
                fits[root] = self.fit(root)
            face, a, e = fits[root]
            sh = affine(face.G[ch].shape, a=a, e=e)
            b = sh.bounds
            if b[0] < -6 or b[2] > CELL + 6:
                if ch not in FULL:
                    face, a, e = self.fit(ch, 578)
                    sh = affine(face.G[ch].shape, a=a, e=e)
            self.G[ch] = sh
            if ch in f.anchor:
                self.mark[ch] = face.anchor[ch] * a + e

    @staticmethod
    def kept(ch):
        return len(ch) == 1 or ch == "0.zero"

    def face(self, wide, ease):
        if (wide, ease) not in self.faces:
            self.faces[wide, ease] = draw(self.stem, self.slant, wide, ease)
        return self.faces[wide, ease]

    def fit(self, ch, most=None):
        shape = self.f.G[ch].shape
        b = shape.bounds
        w = b[2] - b[0]
        want = min(target(ch, w, self.f.g), most or 9999)
        n = crossings(shape)
        ease = 0.85 if n < 3 else 0.52 if n == 3 else 0.36
        face = self.f
        if w / want > 1.035:
            wide = min(WIDES, key=lambda k: abs(math.log(k * want / w)))
            for _ in range(2):      # a heavier stem makes the letter a little wider too
                face = self.face(wide, ease if wide > 1 else 0.85)
                b = face.G[ch].shape.bounds
                w = b[2] - b[0]
                wide = min(WIDES, key=lambda k: abs(math.log(k * want / w)))
            face = self.face(wide, ease if wide > 1 else 0.85)
            b = face.G[ch].shape.bounds
            w = b[2] - b[0]
        a = want / w if w > want or INK.get(LOOK.get(ch, ch)) else 1.0
        # centred by the white it holds on each side, not by its box
        off = 0.0
        if ch.isalnum() and w * a < 540:
            lo, hi = edges(face.G[ch].shape, np.arange(8, (C if self.f.G[ch].zone == "C" else X) - 8, 14.0))
            cap = 120
            L = np.where(np.isnan(lo), cap, np.minimum(lo - b[0], cap)).mean()
            R = np.where(np.isnan(hi), cap, np.minimum(b[2] - hi, cap)).mean()
            off = float(np.clip((R - L) * 0.30 * a, -26, 26))
        return face, a, (CELL - w * a) / 2 - b[0] * a + off


def features(c, names):
    n = lambda ch: names[ch]
    G = c.G
    lst = lambda cs: "[" + " ".join(cs) + "]"
    o = ["languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn ROM; languagesystem latn MOL; languagesystem cyrl dflt; languagesystem grek dflt;"]
    top = {k: v for k, v in marks.COMB.items() if k not in marks.BELOW and k != "horn"}
    low = {k: v for k, v in marks.COMB.items() if k in marks.BELOW}
    soft = [("i", "ı"), ("j", "ȷ"), ("і", "ı"), ("ј", "ȷ")]
    o.append("@TOP=%s; feature ccmp { sub %s' @TOP by %s; } ccmp;" % (lst(n(chr(v)) for v in top.values()), lst(n(a) for a, b in soft), lst(n(b) for a, b in soft)))
    ced = "".join("sub %s by %s; " % (n(a), n(b)) for a, b in zip("ŞşŢţ", "ȘșȚț"))
    o.append("feature locl { script latn; language ROM; %s language MOL; %s } locl;" % (ced, ced))
    for tag in ("zero", "ss01"):
        o.append("feature %s { sub %s by %s; } %s;" % (tag, n("0"), n("0.zero"), tag))
    figs = "0123456789"
    o.append("feature sups { %s } sups;" % "".join("sub %s by %s; " % (n(a), n(b)) for a, b in zip(figs, "⁰¹²³⁴⁵⁶⁷⁸⁹")))
    o.append("feature subs { %s } subs;" % "".join("sub %s by %s; " % (n(a), n(b)) for a, b in zip(figs, "₀₁₂₃₄₅₆₇₈₉")))
    sl = c.slant
    for k, v in {**top, **low}.items():
        y = 0 if k in low else X + 62
        o.append("markClass %s <anchor %d %d> @%s;" % (n(chr(v)), round(sl * y), y, "BOT" if k in low else "ABOVE"))
    mk = []
    for ch, cx in c.mark.items():
        up = ch.isupper()
        y = (C + 46) if up else (A + 40 if ch in "bdfhklþđħłß" else X + 62)
        if c.f.G[ch].like:
            y = max(y, G[ch].bounds[3] + 24)
        x = cx - round(sl * X / 2)
        mk.append("pos base %s <anchor %d %d> mark @ABOVE <anchor %d 0> mark @BOT;" % (n(ch), round(x + sl * y), round(y), round(x)))
    o.append("feature mark { %s } mark;" % "\n".join(mk))
    y2 = X + 62 + 176
    o.append("feature mkmk { %s } mkmk;" % "".join("pos mark %s <anchor %d %d> mark @ABOVE;" % (n(chr(v)), round(sl * y2), y2) for v in top.values()))
    return "\n".join(o)


def build(out, wname, italic):
    stem = WEIGHTS[wname][1] + (4 if wname in ("Light", "Regular", "Medium") else 0)     # code is read small, often light on dark
    slant = B.SLANT if italic else 0.0
    lean = round(slant * X / 2)
    c = Cells(stem, slant)
    order, glyphs, metrics, cmap, names = [".notdef", "space"], {}, {}, {}, {}
    p = TTGlyphPen(None)
    for q in (((80, 0), (80, C), (520, C), (520, 0)), ((150, 70), (450, 70), (450, C - 70), (150, C - 70))):
        p.moveTo(q[0]); [p.lineTo(z) for z in q[1:]]; p.closePath()
    glyphs[".notdef"], glyphs["space"] = p.glyph(), TTGlyphPen(None).glyph()
    metrics[".notdef"] = metrics["space"] = (CELL, 0)
    cmap.update({0x20: "space", 0xA0: "space"})
    for u in [*range(0x2002, 0x2010), 0x202A, 0x202B, 0x202C, 0x202F, 0x205F, 0x2060, 0x2066, 0x2067, 0x2068, 0x2069, 0xFEFF]:
        n = "uni%04X" % u
        blank = unicodedata.category(chr(u)) == "Zs"
        order.append(n); glyphs[n] = TTGlyphPen(None).glyph(); metrics[n] = (CELL if blank else 0, 0); cmap[u] = n
    def add(ch, glyph, adv):
        n = names[ch] = B.name_of(ch)
        if n in glyphs:
            raise SystemExit("two drawings are called " + n)
        order.append(n); glyphs[n] = glyph; metrics[n] = (adv, 0)
        if len(ch) == 1:
            cmap[ord(ch)] = n
    for ch, sh in c.G.items():
        zero = c.f.G[ch].zone == "m"
        add(ch, B.tt(sh, 0 if zero else -lean, slant), 0 if zero else CELL)
    for ch, sh in cells.draw(c.f, CELL, B.ASC, -B.DESC).items():      # frames and blocks stay upright: they have to join
        if ch not in c.G:
            add(ch, B.tt(sh, 0, 0.0) if len(list(sh.segments)) else TTGlyphPen(None).glyph(), CELL)
    for code, ch in B.ALIAS.items():
        if ch in names:
            cmap[code] = names[ch]
    fea = features(c, names)
    return B.finish(out, "Nodalia Arco Mono", "NodaliaArcoMono", wname, italic, c.f, order, glyphs, metrics, cmap, fea, mono=CELL)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    want = sys.argv[2:] or list(WEIGHTS)
    jobs = [(out, w, i) for w in want for i in (False, True) if not (os.environ.get("ONLY") == "r" and i)]
    with ProcessPoolExecutor() as ex:
        for r in ex.map(build, *zip(*jobs)):
            print("%-70s %5d glyphs %4d KB" % (r[0], r[1], r[2] // 1024))
