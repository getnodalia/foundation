"""The mathematical operators of Unicode, built from a handful of parts so they all share one pen, width and axis."""
import math

from face import A, C, D, OV, X
from geom import affine, clip, minus, mirror, poly, rect, shift, union
from symbols import limb, line

AX = C * .478       # the axis: the middle of + and =
R = 212             # half the width of an operator


class Pen:
    """Parts drawn around the origin, for a pen t thick (s across)."""

    def __init__(self, f, k=1.0):
        self.f, self.k = f, k
        self.t = f.t * k
        self.s = f.s * k

    def bar(self, r=R):
        return rect(-r, -self.t / 2, r, self.t / 2)

    def wave(self, h=48, r=R):
        g = max(self.f.g, 0)
        q = r / R
        sk = self.f.S((8 - R) * q, -h * .8).C((40 - R) * q, h * 1.1, (130 - R) * q, h * 1.2, 0, 0).C((R - 130) * q, -h * 1.2, (R - 40) * q, -h * 1.1, (R - 8) * q, h * .8)
        return self.f.st(sk, self.s * .92 - g * .16, self.t * .96 - g * .16)

    def less(self, h=300, r=R):
        t, h = self.t, h / 2
        return union(poly((-r, -t * .52), (-r, t * .52), (r, h), (r, h - t * 1.08)), poly((-r, -t * .52), (-r, t * .52), (r, -h + t * 1.08), (r, -h)))

    def prec(self, h=330, r=R):
        h = h / 2 - self.t * .3
        arm = lambda d: self.f.st(self.f.S(-r + 8, 0).C(-r * .15, d * h * .04, r * .55, d * h * .40, r - 14, d * h), self.s * .96, self.t)
        return union(arm(1), arm(-1), rect(-r, -self.t / 2, -r + 60, self.t / 2))

    def sub(self, h=330, r=R, side=0):
        o = h / 2 - self.t / 2
        x = min(-r + self.s / 2 + o * 1.02, r - 40)
        return self.f.st(self.f.S(r, o).L(x, o).H(-r + self.s / 2, 0).V(x, -o).L(r, -o), self.s, self.t)

    def sqsub(self, h=330, r=R):
        return minus(rect(-r, -h / 2, r, h / 2), rect(-r + self.s, -h / 2 + self.t, r + 9, h / 2 - self.t))

    def tri(self, h=400, r=R):
        """Open triangle pointing left."""
        w = min(self.t, 92)
        return minus(poly((-r, 0), (r, h / 2), (r, -h / 2)), poly(self.inner(w, r, h / 2)[0], *self.inner(w, r, h / 2)[1:]))

    @staticmethod
    def inner(w, r, h):
        n = math.hypot(2 * r, h)
        x0 = -r + w * n / h
        y = h - w * (n + h) / (2 * r)
        return (x0, 0), (r - w, y), (r - w, -y)

    def dot(self, x=0, a=.80):
        return self.f.node(x, 0, min(self.f.nd * a, 150) * (.55 + .45 * self.k))

    def dots(self, *xs, a=.80):
        return union([self.dot(x, a) for x in xs])


def flip(p):
    return affine(union(p), a=-1)


def upend(p):
    return affine(union(p), d=-1)


def stack(f, parts, top=600, air=.62, least=52, light=1.0):
    """Parts one over another around the axis, with a pen as heavy as the pile and its counters allow."""
    k = min([1.0] + [getattr(p, "most", 999) * light / f.t for p in parts])
    while True:
        pen = Pen(f, k)
        gap = max(least, pen.t * air)
        rows = [part(pen) for part in parts]
        high = [r.bounds[3] - r.bounds[1] for r in rows]
        all_ = sum(high) + gap * (len(rows) - 1)
        if all_ <= top or k < .45:
            break
        k -= .02
    y, out = all_ / 2, []
    for r, h in zip(rows, high):
        out.append(shift(r, 0, y - r.bounds[3]))
        y -= h + gap
    return union(out), k


def bar(p): return p.bar()
def wave(p): return p.wave()
def ewav(p): return flip(p.wave())
def dot(p): return p.dot()
def two(p): return p.dots(-120, 120)



def part(draw, share):
    """A part h high whose pen may take no more than its share of h, or its counters would close."""
    def of(h):
        def fn(p):
            return draw(p, h)
        fn.most = h * share
        return fn
    return of


ls, gr = part(lambda p, h: p.less(h), .29), part(lambda p, h: flip(p.less(h)), .29)
pr, su = part(lambda p, h: p.prec(h), .30), part(lambda p, h: flip(p.prec(h)), .30)
sb, sp = part(lambda p, h: p.sub(h), .28), part(lambda p, h: flip(p.sub(h)), .28)
qb, qp = part(lambda p, h: p.sqsub(h), .29), part(lambda p, h: flip(p.sqsub(h)), .29)


def add(f):
    s, t, g, S, st, G = f.s, f.t, f.g, f.S, f.st, f.G
    bold = max(g, 0)

    def put(ch, shape, tab=True, side=48):
        q = shift(union(shape), R, AX)
        if tab:
            f.put(ch, q, zone="C", adv=f.tab)
        else:
            f.put(ch, q, zone="s", lsb=side, rsb=side)

    def slash(shape, k=1.0, steep=.42, more=58):
        b = union(shape).bounds
        x, c, h = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, (b[3] - b[1]) / 2 + more
        return union(shape, limb(x - steep * h, c - h, x + steep * h, c + h, s * .80 * max(k, .5)))

    def rel(ch, *parts, no=None, tab=True, **kw):
        shape, k = stack(f, parts, **kw)
        if ch:
            put(ch, shape, tab)
        if no:
            struck, q = stack(f, parts, light=.84, **kw) if any(hasattr(p, "most") for p in parts) else (shape, k)
            put(no, slash(struck, q), tab)
        return shape, k

    # equals and its kin
    rel("≡", bar, bar, bar, no="≢"); rel("≣", bar, bar, bar, bar)
    rel("∼", wave, no="≁"); rel("∽", ewav); rel("≃", wave, bar, no="≄"); rel("⋍", ewav, bar); rel("≂", bar, wave)
    rel("≅", wave, bar, bar, no="≇"); rel("≌", ewav, bar, bar)
    rel("≈", wave, wave, no="≉"); rel("≊", wave, wave, bar); rel("≋", wave, wave, wave)
    base, k = rel(None, wave, bar, bar)
    put("≆", union(base, limb(-46, base.bounds[1] - 50, 46, base.bounds[1] + (base.bounds[3] - base.bounds[1]) * .52, s * .7 * k)))
    rel("≐", dot, bar, bar); rel("≑", dot, bar, bar, dot)
    side = lambda q: lambda p: p.dots(q * (R - 60))
    rel("≒", side(-1), bar, bar, side(1)); rel("≓", side(1), bar, bar, side(-1))
    eq = lambda p, r: union(shift(p.bar(r), 0, 92), shift(p.bar(r), 0, -92))
    p1 = Pen(f)
    lim = lambda most: min(1.0, most / t)
    col = union(shift(p1.dot(-290), 0, 120), shift(p1.dot(-290), 0, -120), eq(p1, R))
    put("≔", col, False); put("≕", flip(col), False)
    small = lambda r, w: f.ring(-r, -r, r, r, min(s * .70, w), min(t * .72, w), k=.5523)
    rel("≗", lambda p: small(84, 62), bar, bar)
    ring = small(118, 74)
    put("≖", union(minus(eq(Pen(f, .84), R), union(ring, rect(-60, -60, 60, 60), f.node(0, 0, 190))), ring))
    arc = lambda p: st(S(-150, 0).C(-90, 92, 90, 92, 150, 0), min(s * .8, 88), min(t * .8, 88))
    rel("≘", arc, bar, bar)
    w9 = min(t * .74, 82)
    rel("≙", lambda p: line(w9, (-118, 0), (0, 150), (118, 0)), bar, bar); rel("≚", lambda p: line(w9, (-118, 150), (0, 0), (118, 150)), bar, bar)
    rel("≜", lambda p: line(w9, (-124, 0), (0, 190), (124, 0), close=True), bar, bar)
    star = lambda r: poly_star(r)
    rel("≛", lambda p: star(112), bar, bar)
    from face import Face
    import latin
    small_ = Face(f.s * 1.30 + 4 if not f.tech else f.s / .97 * 1.30 + 4, f.tech, f.slant); latin.lower(small_)
    word = lambda cs, q: lambda p: letters([(small_.G[c].shape) for c in cs], q, 46)
    rel("≝", word("def", .36), bar, bar, top=640); rel("≞", word("m", .46), bar, bar, top=640)
    ask = affine(G["?"].shape, a=.52, d=.52, e=-G["?"].shape.bounds[2] * .26)
    rel("≟", lambda p: ask, bar, bar, top=700)
    hump = lambda p: st(S(-R, 0).L(-96, 0).C(-90, 96, 90, 96, 96, 0).L(R, 0), min(p.s * .86, 84), min(p.t * .86, 80))
    rel("≎", hump, lambda p: upend(hump(p))); rel("≏", hump, bar)
    cup = lambda p: st(S(-R + 10, 120).C(-R * .5, -6, R * .5, -6, R - 10, 120), p.s, p.t)
    q, k = rel("≍", cup, lambda p: upend(cup(p)), air=.35, least=26)
    put("≭", slash(q, k * .7, more=80))
    # order
    for a, b, L in (("<", ">", (ls, gr)), ("≺", "≻", (pr, su))):
        for ch, side_ in ((a, L[0]), (b, L[1])):
            if ch in "≺≻":
                rel(ch, side_(400))
            q, k = stack(f, [side_(400)], light=.84)
            put({"<": "≮", ">": "≯", "≺": "⊀", "≻": "⊁"}[ch], slash(q, k, more=20))
    rel("≤", ls(360), bar, no="≰"); rel("≥", gr(360), bar, no="≱")
    rel("≦", ls(300), bar, bar); rel("≧", gr(300), bar, bar)
    rel("≲", ls(320), wave, no="≴"); rel("≳", gr(320), wave, no="≵")
    rel("≶", ls(270), gr(270), no="≸", air=.2, least=30); rel("≷", gr(270), ls(270), no="≹", air=.2, least=30)
    rel("⋚", ls(230), bar, gr(230), top=680, air=.4, least=36); rel("⋛", gr(230), bar, ls(230), top=680, air=.4, least=36)
    rel("⋜", bar, ls(330)); rel("⋝", bar, gr(330))
    rel("≼", pr(330), bar, no="⋠"); rel("≽", su(330), bar, no="⋡"); rel("⋞", bar, pr(330)); rel("⋟", bar, su(330))
    rel("≾", pr(330), wave); rel("≿", su(330), wave)

    def cut(ch, last, *parts):
        """A relation whose bottom line alone is struck out."""
        q, k = stack(f, parts)
        b = q.bounds
        put(ch, union(q, limb(-52, b[1] - 74, 52, b[1] + last * k, s * .72 * max(k, .7))))
    n = t + 78
    cut("⋦", n + 40, ls(320), wave); cut("⋧", n + 40, gr(320), wave); cut("⋨", n + 40, pr(330), wave); cut("⋩", n + 40, su(330), wave)
    cut("≨", 2 * t + 150, ls(300), bar, bar); cut("≩", 2 * t + 150, gr(300), bar, bar)
    cut("⊊", n, sb(330), bar); cut("⊋", n, sp(330), bar); cut("⋤", n, qb(330), bar); cut("⋥", n, qp(330), bar)
    def par(p):
        return union(p.less(330), shift(poly((-R, 0), (R, -165), (R, -165 - p.t * 1.08), (-R, -p.t * 1.08)), 0, -p.t * .5 - max(56, p.t * .62)))
    par.most = 96
    rel("⩽", par); far = lambda p: flip(par(p))
    far.most = 96
    rel("⩾", far)
    lt = union(Pen(f, lim(92)).less(460), shift(f.node(0, 0, min(f.nd * .72, 104)), 142, 0))
    put("⋖", lt); put("⋗", flip(lt))
    d = 142 + bold * .2
    w = min(t, 96)
    three = union([line(w, (x + 120, 186), (x - 60, 0), (x + 120, -186)) for x in (-d - 30, -30, d - 30)])
    put("⋘", three, False); put("⋙", flip(three), False)
    pb = Pen(f, lim(80))
    put("≬", union(st(S(-190, 300).C(110, 150, 110, -150, -190, -300), pb.s, pb.t), st(S(190, 300).C(-110, 150, -110, -150, 190, -300), pb.s, pb.t)))
    # sets: letters stand on both sides of them, so they are drawn nearer to a letter's size
    big = 1.15
    f.s, f.t = f.s / big, f.t / big
    rel("⊂", sb(420), no="⊄"); rel("⊃", sp(420), no="⊅"); rel("⊆", sb(330), bar, no="⊈"); rel("⊇", sp(330), bar, no="⊉")
    rel("⊏", qb(400)); rel("⊐", qp(400)); rel("⊑", qb(320), bar, no="⋢"); rel("⊒", qp(320), bar, no="⋣")
    dd = min(118 + bold * .3, 150)
    pd = Pen(f, lim(80) * .9)
    dsub = union(pd.sub(500), shift(pd.sub(500 - 2 * dd - pd.t * .2, R - dd / 2), dd / 2, 0))
    put("⋐", dsub); put("⋑", flip(dsub))
    elem = lambda p, h=430, bar_=True: union(p.sub(h), rect(-R + p.s / 2, -p.t / 2, R, p.t / 2))
    e, sm = elem(Pen(f, lim(88)), 450), elem(Pen(f, lim(66)), 330)
    put("∈", e); no = elem(Pen(f, lim(76)), 450)
    put("∉", slash(no, .8)); put("∋", flip(e)); put("∌", slash(flip(no), .8)); put("∊", affine(sm, a=.86)); put("∍", flip(affine(sm, a=.86)))
    f.s, f.t = f.s * big, f.t * big
    for ch in "⊂⊃⊆⊇⊄⊅⊈⊉∈∉∋∌":
        put(ch, affine(shift(f.G[ch].shape, -R, -AX), a=big, d=big))
    pe = Pen(f, lim(80) * .94)
    e = elem(pe)
    b0 = e.bounds
    tick = rect(R - pe.s, -92 - pe.t * .2, R, 92 + pe.t * .2)
    long = union(e, rect(R - 9, -pe.t / 2, R + 150, pe.t / 2))
    over = rect(-R + 40, b0[3] + 54, R, b0[3] + 54 + pe.t)
    pn = Pen(f, lim(62))
    var = {"⋲": long, "⋳": union(e, tick), "⋴": union(affine(sm, a=.86), rect(R * .86 - pe.s, -84, R * .86, 84)),
           "⋵": union(e, shift(p1.dot(0, .72), 20, b0[3] + 110)), "⋶": union(e, over), "⋷": union(affine(sm, a=.86), shift(over, 0, -46)), "⋸": union(e, shift(over, 0, b0[1] * 2 - 108 - pe.t)),
           "⋹": union(pn.sub(430), rect(-R + 20, 56 - pn.t / 2, R, 56 + pn.t / 2), rect(-R + 20, -56 - pn.t / 2, R, -56 + pn.t / 2))}
    for a, sh in var.items():
        put(a, sh, a != "⋲", 48)
    for a, b in zip("⋻⋼⋽⋾", "⋳⋴⋶⋷"):
        put(a, flip(var[b]))
    put("⋺", flip(long), False)
    put("⋿", union(pe.sqsub(430), pe.bar()))
    put("∁", affine(clip(small_.G["c"].shape, rect(-99, -99, 999, 999)), a=.62, d=.98, e=-small_.G["c"].shape.bounds[2] * .31, f=-X * .49), False)
    # cups and caps, wedges
    u, hh = 2 * R + 36, 560
    def cupd(k=1.0, w=u, h=hh):
        a = s * k / 2
        return st(S(-w / 2 + a, h / 2).L(-w / 2 + a, -h / 2 + w * .48).V(0, -h / 2 + t * k / 2).H(w / 2 - a, -h / 2 + w * .48).L(w / 2 - a, h / 2), s * k, t * k)
    def sq(k=1.0, w=u, h=hh):
        return minus(rect(-w / 2, -h / 2, w / 2, h / 2), rect(-w / 2 + s * k, -h / 2 + t * k, w / 2 - s * k, h))
    def vee(k=1.0, w=u, h=hh):
        a = s * k
        m, e, o = w / 2, a * .56, a * .10
        q = union(f.dg(e, 0, m - o, h, a, a * f.v), f.dg(w - e, 0, m + o, h, a, a * f.v))
        return affine(shift(q, -w / 2, -h / 2), d=-1)
    c_ = cupd()
    put("∪", c_, False); put("∩", upend(c_), False); put("⊔", sq(), False); put("⊓", upend(sq()), False)
    put("∨", vee(), False); put("∧", upend(vee()), False)
    c2 = cupd(min(.86, 118 / s))
    ins = lambda x: union(c2, shift(x, 0, 40))
    kk = min(t * .8, 84)
    put("⊍", ins(p1.dot(0, .78)), False)
    put("⊎", union(cupd(min(.80, 112 / s)), shift(union(rect(-88, -kk * .46, 88, kk * .46), rect(-kk * .46, -88, kk * .46, 88)), 0, 44)), False)
    put("⊌", union(cupd(min(.80, 112 / s)), shift(union(rect(-92, -kk * .46, 96, kk * .46), line(kk * .92, (-20, 84), (-104 + kk * .3, 0), (-20, -84))), 0, 44)), False)
    dcup = union(cupd(.72 - bold * .001), shift(cupd(.72 - bold * .001, u - 2 * (dd + 4), hh - dd - 4), 0, (dd + 4) / 2))
    put("⋓", dcup, False); put("⋒", upend(dcup), False)
    v8 = vee(min(.86, 118 / s), u, 470)
    b, t8 = v8.bounds, min(t * .86, 104)
    lineu = rect(-u / 2, b[3] + 62, u / 2, b[3] + 62 + t8)
    put("⊽", shift(union(v8, lineu), 0, -60), False); put("⊼", shift(union(upend(v8), rect(-u / 2, -b[1] + 62, u / 2, -b[1] + 62 + t8)), 0, -60), False)
    put("⊻", shift(union(v8, rect(-u / 2, b[1] - 62 - t8, u / 2, b[1] - 62)), 0, 60), False)
    cv = st(S(-u / 2 + s * .4, 230).C(-60, 190, 0, 60, 0, -60).L(0, -270), s * .92, t * .92)
    put("⋎", union(cv, flip(cv)), False); put("⋏", upend(union(cv, flip(cv))), False)
    pf = union(cupd(min(.80, 100 / s), u + 30, 400), rect(-min(s * .4, 50), -200, min(s * .4, 50), 330))
    put("⋔", upend(pf), False)
    for a, sh in {"⋂": upend(cupd(1.06, 600, 860)), "⋃": cupd(1.06, 600, 860), "⋁": vee(1.02, 680, 860), "⋀": upend(vee(1.02, 680, 860))}.items():
        put(a, sh, False)
    # circles and boxes
    rr = 262
    cw = min(s * .82, 92 + bold * .12)
    ct = min(t * .86, 88 + bold * .12)
    circle = f.ring(-rr, -rr, rr, rr, cw, ct, k=.5523)
    plus = [rect(-rr + 9, -ct / 2, rr - 9, ct / 2), rect(-cw / 2, -rr + 9, cw / 2, rr - 9)]
    q = rr * .70
    cross = [limb(-q, -q, q, q, cw * .94), limb(-q, q, q, -q, cw * .94)]
    inside = min(f.nd * .92, 170)
    for a, sh in {"⊕": plus, "⊖": plus[0], "⊗": cross, "⊘": cross[0], "⊙": f.node(0, 0, inside),
                  "⊚": f.ring(-118, -118, 118, 118, min(cw * .78, 66), min(ct * .78, 66), k=.5523), "⊛": [aster(136, min(cw * .8, 70))],
                  "⊜": [rect(-150, 46, 150, 46 + ct * .8), rect(-150, -46 - ct * .8, 150, -46)], "⊝": rect(-128, -ct / 2, 128, ct / 2)}.items():
        put(a, union(circle, sh), False)
    big = 400
    ring_ = f.ring(-big, -big, big, big, cw * 1.1, ct * 1.1, k=.5523)
    q = big * .70
    put("⨁", union(ring_, rect(-big + 9, -ct * .55, big - 9, ct * .55), rect(-cw * .55, -big + 9, cw * .55, big - 9)), False)
    put("⨂", union(ring_, limb(-q, -q, q, q, cw), limb(-q, q, q, -q, cw)), False); put("⨀", union(ring_, f.node(0, 0, inside * 1.3)), False)
    bb = 250
    sqr = minus(rect(-bb, -bb, bb, bb), rect(-bb + ct, -bb + ct, bb - ct, bb - ct))
    q = bb - ct * .5
    for a, sh in {"⊞": [rect(-bb, -ct / 2, bb, ct / 2), rect(-ct / 2, -bb, ct / 2, bb)], "⊟": rect(-bb, -ct / 2, bb, ct / 2),
                  "⊠": clip([limb(-bb, -bb, bb, bb, cw * .92), limb(-bb, bb, bb, -bb, cw * .92)], rect(-bb, -bb, bb, bb)), "⊡": f.node(0, 0, inside)}.items():
        put(a, union(sqr, sh), False)
    put("∎", rect(-190, -AX, 190, 480 - AX), False)
    # turnstiles
    lo, hi, v0 = -280, 280, -R
    ps = Pen(f, lim(98) * .92)
    a, b = ps.s, ps.t
    stem = lambda x, a_=a: rect(x, lo, x + a_, hi)
    gap = max(66, a * .62)
    one = lambda x: rect(x, -b / 2, R, b / 2)
    dbl = lambda x: union(rect(x, 86 - b * .35, R, 86 + b * .65), rect(x, -86 - b * .65, R, -86 + b * .35))
    pt = Pen(f, .74 - bold * .0014)
    sh = {"⊢": [stem(v0), one(v0)], "⊨": [stem(v0), dbl(v0)], "⊩": [stem(v0), stem(v0 + a + gap), one(v0 + a + gap)],
          "⊫": [stem(v0), stem(v0 + a + gap), dbl(v0 + a + gap)], "⊪": [stem(v0 - 60 + i * (pt.s + 58), pt.s) for i in range(3)] + [rect(v0 - 60 + 2 * (pt.s + 58), -pt.t / 2, R, pt.t / 2)],
          "⊦": [stem(v0 + 90), rect(v0 + 90, -b / 2, R - 50, b / 2)], "⊧": [stem(v0 + 90), clip(dbl(v0 + 90), rect(-999, -999, R - 50, 999))]}
    for c, q in sh.items():
        put(c, union(q), False)
    for c, o in zip("⊬⊭⊮⊯", "⊢⊨⊩⊫"):
        put(c, slash(union(sh[o]), min(.9, 84 / s), more=20, steep=.36), False)
    put("⊣", flip(union(sh["⊢"])), False)
    put("⊤", shift(union(rect(-230, 560 - t, 230, 560), rect(-s / 2, 0, s / 2, 560)), 0, -AX), False)
    put("⊥", shift(union(rect(-230, 0, 230, t), rect(-s / 2, 0, s / 2, 560)), 0, -AX), False); G["⟂"] = G["⊥"]
    put("⊺", shift(union(rect(-170, 440 - b, 170, 440), rect(-a / 2, 0, a / 2, 440)), 0, -AX - 60), False)
    put("∣", rect(-s * .42, -340, s * .42, 340), False, 80)
    two_ = [rect(-59 - s * .92, -340, -59, 340), rect(59, -340, 59 + s * .92, 340)]
    put("∥", union(two_), False, 70)
    cutl = limb(-170, -150, 170, 150, s * .78)
    put("∤", union(rect(-s * .42, -340, s * .42, 340), cutl), False); put("∦", union(two_, limb(-230, -160, 230, 160, s * .78)), False)
    # triangles and joins
    tr = p1.tri(440)
    low = union(shift(Pen(f, .94).tri(360), 0, 70), rect(-R, -190 - t * .5, R, -190 + t * .44))
    for c, d_, q in (("⊲", "⊳", tr), ("⊴", "⊵", low)):
        put(c, q); put(d_, flip(q))
    for c, d_, q in (("⋪", "⋫", tr), ("⋬", "⋭", low)):
        put(c, slash(q, min(.86, 84 / s), more=40)); put(d_, slash(flip(q), min(.86, 84 / s), more=40))
    w = min(t * .84, 96)
    e = 172
    bow = line(w, (-R, -e), (R, e), (R, -e), (-R, e), close=True)
    put("⋈", bow)
    xx = [limb(-R, -e, R, e, w), limb(-R, e, R, -e, w)]
    tie = lambda sd: union(xx, clip(bow, rect(-999, -999, 0, 999) if sd < 0 else rect(0, -999, 999, 999)))
    put("⋉", tie(-1)); put("⋊", tie(1))
    leg = [limb(-R + 20, 250, R - 20, -250, s * .84), limb(0, 0, -R + 20, -250, s * .84)]
    leg = clip(leg, rect(-999, -235, 999, 235))
    put("⋋", leg); put("⋌", flip(leg))
    put("⋇", union(line(w, (-R, 0), (R, 0)), [limb(-150, -150, 150, 150, w), limb(-150, 150, 150, -150, w)]))
    # dots, rings, stars
    dn = min(f.nd, 150 + bold * .1)
    nd = lambda x, y, a=dn: f.node(x, y, a)
    put("⋅", nd(0, -30, f.nd * .96), False, 56); put("∷", union(nd(-118, 128), nd(118, 128), nd(-118, -128), nd(118, -128)), False); put("∶", union(nd(0, 128), nd(0, -128)), False, 60)
    vd = 226 + bold * .2
    put("⋮", union([nd(0, y) for y in (-vd, 0, vd)]), False, 90); put("⋱", union(nd(-vd, vd), nd(0, 0), nd(vd, -vd)), False); put("⋰", union(nd(vd, vd), nd(0, 0), nd(-vd, -vd)), False)
    put("∴", union(nd(0, 130), nd(-150, -110), nd(150, -110)), False); put("∵", union(nd(0, -110), nd(-150, 130), nd(150, 130)), False)
    put("∸", union(p1.bar(), shift(p1.dot(), 0, 150 + t * .3))); put("∹", union(shift(p1.bar(R - 80), -80, 0), shift(p1.dot(R - 50), 0, 128), shift(p1.dot(R - 50), 0, -128)))
    rel("∺", two, bar, two); rel("∻", dot, wave, dot)
    put("∔", shift(union(p1.bar(R - 14), rect(-s / 2, -R + 14, s / 2, R - 14), shift(p1.dot(), 0, R + 86)), 0, -40))
    put("∘", f.ring(-120, -120, 120, 120, min(s * .84, 100), min(t * .88, 96), k=.5523), False); put("∗", aster(176, min(s * .84, 112)), False)
    put("⋆", poly_star(200), False); q = 190
    put("⋄", minus(poly((-q, 0), (0, q), (q, 0), (0, -q)), poly(*[(x * (q - ct * 1.42) / q, y * (q - ct * 1.42) / q) for x, y in ((-q, 0), (0, q), (q, 0), (0, -q))])), False)
    put("∖", limb(-150, 330, 150, -330, s * .86), False, 30)
    hr = 84
    oring = small(hr, 60)
    ln = lambda x0, x1: rect(x0, -min(t * .42, 38), x1, min(t * .42, 38))
    put("⊸", union(ln(-R - 40, R - 2 * hr + 40 + 12), shift(oring, R + 40 - hr, 0)), False)
    put("⊶", union(shift(oring, -R - 60 + hr, 0), ln(-R - 60 + 2 * hr - 12, R - 60), shift(solid(f, hr), R + 60 - hr, 0)), False)
    put("⊷", flip(G_c(f, "⊶")), False)
    put("⊹", union([rect(-t * .4 + x, y0, t * .4 + x, y1) for x, y0, y1 in ((0, 84, R), (0, -R, -84))] + [rect(x0, -t * .4, x1, t * .4) for x0, x1 in ((84, R), (-R, -84))]))
    put("⋕", union(limb(-90, -270, -90, 270, w), limb(90, -270, 90, 270, w), rect(-R, 90 - w / 2, R, 90 + w / 2), rect(-R, -90 - w / 2, R, -90 + w / 2)))
    # waves
    put("∿", st(S(-250, 0).C(-250 + 70, 230, -70, 230, 0, 0).C(70, -230, 180, -230, 250, 0), s * .92, t * .92), False)
    put("∾", affine(st(S(-190, -70).C(-250, 120, -60, 160, 0, 0).C(60, -160, 250, -120, 190, 70), s * .84, t * .84), a=1.05), False)
    wr = st(S(-46, 250).C(110, 110, 80, 60, 0, 0).C(-80, -60, -110, -110, 46, -250), s * .92, t * .92)
    put("≀", wr, False, 60)
    # angles
    wa = min(t, 104)
    put("∠", shift(line(wa, (190, 250), (-230, -200), (240, -200)), 0, -AX + 200 + wa / 2), False)
    ang = [line(wa, (200, 270), (-230, -200), (250, -200))]
    ark = lambda r, a0, a1, cx=-230, cy=-200: line(wa * .84, *[(cx + r * math.cos(math.radians(x)), cy + r * math.sin(math.radians(x))) for x in seq(a0, a1)])
    put("∡", shift(union(ang, ark(300, -14, 62)), 0, -AX + 200 + wa / 2 + 40), False)
    put("∢", union(line(wa, (230, 220), (-250, 0), (230, -220)), ark(300, -40, 40, -250, 0)), False)
    put("∟", shift(union(rect(-250, 0, -250 + wa, 500), rect(-250, 0, 250, wa)), 0, -AX), False)
    put("⊾", shift(union(rect(-250, 0, -250 + wa, 500), rect(-250, 0, 250, wa), ark(260, -8, 98, -250 + wa / 2, wa / 2)), 0, -AX), False)
    put("⊿", shift(line(min(wa, 96), (-240, 48), (240, 48), (240, 520), close=True), 0, -AX), False)
    # n-ary and roots
    prod = G["∏"].shape
    b = prod.bounds
    f.put("∐", affine(prod, d=-1, f=b[1] + b[3]), zone="s", lsb=60, rsb=60)
    root = G["√"].shape
    for c, l in (("∛", "³"), ("∜", "⁴")):
        i = f.G[l].shape
        i = affine(i, a=.86, d=.86)
        ib = i.bounds
        f.put(c, root, shift(i, 353 - s * .37 - 34 - max(g, 0) * .2 - ib[2], 490 - ib[1]), zone="s", lsb=30, rsb=0)
    iw = 360
    si, ti = s * .94, t * .94
    def sign(si, ti):
        return st(S(iw + 6, A + 40 - ti / 2).L(iw - 20, A + 40 - ti / 2).C(iw - 120, A + 40 - ti / 2, iw * .56, A - 40, iw * .5, 300).C(iw * .44, -80, 120, -200 + ti / 2, 20, -200 + ti / 2).L(-6, -200 + ti / 2), si, ti)
    one_i = sign(si, ti)
    step = 212 + bold * .35
    many = lambda n: union([shift(sign(min(si, 142 - 14 * n), min(ti, 134 - 14 * n)), i * step) for i in range(n)])
    P = lambda ch, *sh: f.put(ch, *sh, zone="s", lsb=30, rsb=30)
    ws, wt = s * (.66 - bold * .003), t * (.66 - bold * .003)
    P("∬", many(2)); P("∭", many(3))
    rl = 150 + bold * .6
    loop = lambda n: oval(f, iw / 2 + (n - 1) * step / 2, 300, rl + (n - 1) * step / 2, rl if n == 1 else 130, ws, wt)
    P("∮", one_i, loop(1)); P("∯", many(2), loop(2)); P("∰", many(3), loop(3))
    cx = iw / 2
    r = 176 + bold * .5
    w_ = min(wt * 1.05, 70)
    P("∱", one_i, line(w_, *[(cx + r * math.cos(math.radians(x)), 300 + r * math.sin(math.radians(x))) for x in seq(165, 12)]), arrowhead(cx + r - 4, 306, -84, 78 + bold * .1))
    at = cx + rl - ws / 2
    for ch, an in (("∲", -90), ("∳", 90)):
        P(ch, one_i, loop(1), arrowhead(at, 300 + (14 if an < 0 else -14), an, 84 + bold * .15))
    P("∄", slash(shift(G["∃"].shape, 0, 0)))


def solid(f, r):
    return union(f.ring(-r, -r, r, r, r, r, k=.5523), rect(-r * .4, -r * .4, r * .4, r * .4))


def oval(f, cx, cy, rx, ry, s, t):
    """A loop round one or more integral signs: straight sides when it is long."""
    if rx <= ry * 1.05:
        return f.ring(cx - rx, cy - ry, cx + rx, cy + ry, s, t, k=.5523)
    a, h = rx - ry, ry - t / 2
    return f.st(f.S(cx - a, cy + h, k=.5523).L(cx + a, cy + h).H(cx + rx - s / 2, cy).V(cx + a, cy - h).L(cx - a, cy - h).H(cx - rx + s / 2, cy).V(cx - a, cy + h), s, t)


def arrowhead(x, y, an, r):
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    return poly((x + c * r, y + s * r), (x - c * r * .7 - s * r, y - s * r * .7 + c * r), (x - c * r * .7 + s * r, y - s * r * .7 - c * r))


def seq(a, b, n=24):
    return [a + (b - a) * i / n for i in range(n + 1)]


def poly_star(r, q=.42):
    import pathops
    p = pathops.Path()
    pts = [(math.cos(math.radians(90 + 36 * i)) * (r if i % 2 == 0 else r * q), math.sin(math.radians(90 + 36 * i)) * (r if i % 2 == 0 else r * q)) for i in range(10)]
    p.moveTo(*pts[0]); [p.lineTo(*z) for z in pts[1:]]; p.close()
    return p


def aster(r, w):
    return union([limb(0, 0, r * math.cos(math.radians(90 + 60 * i)), r * math.sin(math.radians(90 + 60 * i)), w) for i in range(6)])


def letters(shapes, k, gap):
    x, out = 0, []
    for q in shapes:
        q = affine(q, a=k, d=k)
        b = q.bounds
        out.append(shift(q, x - b[0], 0))
        x += b[2] - b[0] + gap
    return shift(union(out), -(x - gap) / 2, 0)


def G_c(f, ch):
    """A drawing taken back to the origin."""
    return shift(f.G[ch].shape, -R, -AX)
