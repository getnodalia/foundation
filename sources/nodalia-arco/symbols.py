"""Punctuation, currency, mathematics, arrows and the marks engineering drawings use."""
import math

from face import A, C, D, OV, X, Face
from geom import affine, clip, minus, mirror, poly, rect, shift, turn, union
import latin


def punctuation(f):
    s, t, g, S, st, nd = f.s, f.t, f.g, f.S, f.st, f.nd
    T = f.tech
    def p(ch, *sh, side=62, **kw):
        kw.setdefault("lsb", side); kw.setdefault("rsb", side)
        return f.put(ch, *sh, zone="s", **kw)
    n = nd / 2
    p(".", f.node(n, n)); p(",", f.comma(n, n)); p(":", f.node(n, n), f.node(n, X - n - 12))
    p(";", f.comma(n, n), f.node(n, X - n - 12)); p("…", [f.node(n + i * 262, n) for i in range(3)])
    p("·", f.node(n, 312)); p("•", f.node(n * 1.5, 312, nd * 1.5)); p("‧", f.node(n, 312)); p("∙", f.node(n, 312))
    bang = lambda y0, y1: poly((n - s * 0.42, y0), (n + s * 0.42, y0), (n + s * 0.54, y1), (n - s * 0.54, y1))
    p("!", f.node(n, n), bang(nd + 92 - g * 0.3, C))
    p("¡", turn(f.G["!"].shape, nd, X))
    w = 406 + g * 0.7
    a, b = s / 2, w - s / 2
    yt = C + OV - t / 2
    foot = nd + 84 - g * 0.42
    q = [st(S(w * 0.49, yt).end(a, yt - 172), s * 0.98),
         st(S(w * 0.49, yt).H(b, yt - 168).C(b, yt - 296, w * 0.50, foot + 150, w * 0.50, foot + 12).L(w * 0.50, foot))]
    p("?", q, f.node(w * 0.50, n), lsb=40, rsb=40)
    p("¿", turn(f.G["?"].shape, w, X), lsb=40, rsb=40)
    # quotes
    hi = C - n
    p("’", f.comma(n, hi), side=50); p("”", f.comma(n, hi), f.comma(n + (nd * 1.42 + 14), hi), side=50)
    lo = lambda x: turn(union(f.comma(n, 0)), nd, 0)
    drop = C - lo(0).bounds[3]
    p("‘", shift(lo(0), 0, drop), side=50); p("“", shift(lo(0), 0, drop), shift(lo(0), (nd * 1.42 + 14), drop), side=50)
    p("‚", f.comma(n, n), side=50); p("„", f.comma(n, n), f.comma(n + (nd * 1.42 + 14), n), side=50)
    tick = lambda x: poly((x + s * 0.12, C - 236), (x + s * 0.88, C - 236), (x + s, C), (x, C))
    p("'", tick(0), side=64); p('"', tick(0), tick(s + 74), side=64)
    pr = lambda x: f.dg(x, C - 236, x + 66, C, s * 0.66, s * 0.96)
    p("′", pr(0), side=44); p("″", pr(0), pr(s + 58), side=44); p("‴", pr(0), pr(s + 58), pr(2 * s + 116), side=44)
    # guillemets and chevrons share one stroke
    def chev(x, y0, y1, d, w=None):
        w = w or s * 0.96
        m = (y0 + y1) / 2
        e = w * 0.62
        return union(clip(f.dg(x + e * 0.2, m - 0, x + d, y1, w), rect(x - 200, m - 1, x + d + 300, y1)),
                     clip(f.dg(x + d, y0, x + e * 0.2, m, w), rect(x - 200, y0, x + d + 300, m + 1)))
    f.chev = chev
    y0, y1 = 96, 456
    p("‹", chev(0, y0, y1, 128), side=52); p("›", mirror(chev_m(f, chev, 0, y0, y1, 128), 0), side=52)
    dd = 176 + g * 0.5
    p("«", chev(0, y0, y1, 128), chev(dd, y0, y1, 128), side=52)
    p("»", mirror(union(chev_m(f, chev, 0, y0, y1, 128), chev_m(f, chev, dd, y0, y1, 128)), 0), side=52)
    p("-", f.hb(0, 262 + g * .4, 276), side=50); p("\u2010", f.hb(0, 262 + g * .4, 276), side=50); p("\u2011", f.hb(0, 262 + g * .4, 276), side=50)
    p("–", f.hb(0, 470, 276), side=48); p("—", f.hb(0, 860, 276), side=48); p("―", f.hb(0, 860, 276), side=48)
    p("_", rect(0, -150, 500, -150 + t), side=0); p("‾", rect(0, A + 20, 500, A + 20 + t), side=0)
    # brackets
    top, bot = A + 34, -170
    mid = (top + bot) / 2
    paren = st(S(196, top).C(98, top - 150, 42, mid + 160, 42, mid).C(42, mid - 160, 98, bot + 150, 196, bot))
    p("(", clip(paren, rect(-99, bot, 999, top)), lsb=56, rsb=34)
    f.slant = -f.slant
    paren = st(S(196, top).C(98, top - 150, 42, mid + 160, 42, mid).C(42, mid - 160, 98, bot + 150, 196, bot))
    f.slant = -f.slant
    p(")", mirror(clip(paren, rect(-99, bot, 999, top)), 0), lsb=34, rsb=56)
    bw = 176 + g * 0.3
    p("[", f.vb(0, bot, top), f.hb(0, bw, top - t / 2), f.hb(0, bw, bot + t / 2), lsb=84, rsb=34)
    p("]", f.vb(bw - s, bot, top), f.hb(0, bw, top - t / 2), f.hb(0, bw, bot + t / 2), lsb=34, rsb=84)
    x = 92 + s / 2
    def brace():
        e = x + 128 + g * .2
        return union(st(S(e, top - t / 2).L(x + 96, top - t / 2).H(x, top - 140).L(x, mid + 116).V(x - 92 - s * .3, mid)),
                     st(S(e, bot + t / 2).L(x + 96, bot + t / 2).H(x, bot + 140).L(x, mid - 116).V(x - 92 - s * .3, mid)), f.hb(0 - s * .3, x - 60, mid))
    p("{", brace(), lsb=44, rsb=34)
    f.slant = -f.slant
    r = brace()
    f.slant = -f.slant
    p("}", mirror(r, 0), lsb=34, rsb=44)
    p("/", f.dg(s * .5, bot + 60, 300 + g * .3, top, s * .92), side=30); p("\\", f.dg(300 + g * .3, bot + 60, s * .5, top, s * .92), side=30)
    p("|", f.vb(0, bot, top, s * .84), side=96); p("¦", f.vb(0, mid + 60, top, s * .84), f.vb(0, bot, mid - 60, s * .84), side=96)
    # & @ § ¶ † ‡ * #
    aw = 640 + g * 0.9
    a = s / 2
    yb = -OV + t / 2
    knee, heel = (aw * 0.285, C * 0.565), aw - s * 0.62
    dx, dy = (knee[0] - heel) * 0.13, knee[1] * 0.13
    low = (heel - (knee[0] - heel) * 0.2, -knee[1] * 0.2)    # starts under the baseline, for the clip to cut
    amp = S(*low).L(*knee).C(knee[0] + dx, knee[1] + dy, aw * 0.185, C * 0.69, aw * 0.185, C * 0.765).V(aw * 0.40, C + OV - t / 2).H(aw * 0.615, C * 0.775)
    amp.C(aw * 0.615, C * 0.60, a, C * 0.52, a, C * 0.262).V(aw * 0.40, yb).C(aw * 0.66, yb, aw * 0.82, C * 0.20, aw * 0.845, C * 0.62)
    amp.cut = (C * 0.50, 1)
    p("&", minus(st(amp), rect(heel - s * 0.9, -999, 1999, 0)), lsb=40, rsb=16)
    W, lo, up = 880, -150, 690
    m, c = W / 2, (lo + up) / 2
    ss, tt = s * (0.80 - g * .0012), t * (0.82 - g * .0012)
    ax0, ax1 = 236, 236 + 372
    inner = [f.st(S(ax1 - ss / 2, 470).L(ax1 - ss / 2, 210).V(ax1 + 74, 104).H(W - ss / 2, c + 10).V(m + 6, up - tt / 2).H(ss / 2, c).V(m + 10, lo + tt / 2).L(m + 40, lo + tt / 2).C(m + 110, lo + tt / 2, m + 170, lo + 60, m + 206, lo + 84), ss, tt),
             f.ring(ax0, 88, ax1, 484, ss, tt)]
    p("@", inner, side=46)
    sw = 420 + g * .7
    lap = t * (.86 - g * .0022) * .46
    H = 2 * (C + OV + 150 + lap) / 3
    se = lambda y, **ends: f.ess(sw, y, y + H, s * (.86 - g * .0014), t * (.86 - g * .0022), **ends)   # one S grows out of the other
    p("§", se(-150, head=False), se(-150 + H / 2 - lap, foot=False), side=44)
    p("¶", f.vb(400, -120, C, s * .8), f.vb(400 + s * .8 + 70, -120, C, s * .8), f.hb(200, 470 + s * 1.6, C - t * .4, t * .8), pil(f, C), side=50)
    p("†", f.vb(200 - s / 2, -100, C), f.hb(0, 400, 470), side=40); p("‡", f.vb(200 - s / 2, -100, C), f.hb(0, 400, 490), f.hb(0, 400, 130), side=40)
    r = 158
    star = []
    for k in range(5):
        an = math.radians(90 + 72 * k)
        star.append(limb(170, C - r, 170 + r * math.cos(an), C - r + r * math.sin(an), s * .72))
    p("*", star, side=36)
    p("#", f.dg(150, 0, 236, C, s * .88), f.dg(372 + g * .3, 0, 458 + g * .3, C, s * .88), f.hb(24, 596 + g * .3, 478, t * .92), f.hb(0, 572 + g * .3, 232, t * .92), side=36)


def chev_m(f, fn, *a):
    f.slant = -f.slant
    try:
        return fn(*a)
    finally:
        f.slant = -f.slant


def pil(f, top):
    import pathops
    p = pathops.Path()
    p.moveTo(450, top); p.lineTo(210, top); p.cubicTo(80, top, 0, top - 80, 0, top - 195); p.cubicTo(0, top - 310, 80, top - 390, 210, top - 390); p.lineTo(450, top - 390); p.close()
    return p


def limb(x0, y0, x1, y1, w):
    """Straight stroke with square ends at any angle."""
    d = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
    return poly((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))


def line(w, *pts, close=False):
    """Constant stroke through the points, with sharp mitred corners."""
    import pathops
    p = pathops.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    p.stroke(w, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 12)
    p.simplify(fix_winding=True)
    return p


def small_figures(f, stem):
    """Superiors, inferiors, fractions and enclosed letters, redrawn heavier before scaling."""
    k = 0.60
    h = Face(stem * 1.30 + 4, f.tech, f.slant)
    latin.lower(h); latin.upper(h); latin.figures(h)
    G = {c: affine(h.G[c].shape, a=k, d=k) for c in "0123456789" + "naoCRPSTM" + "x"}
    if f.tech:
        plain = Face(stem * 1.30 + 4, False, f.slant); latin.lower(plain); latin.upper(plain); latin.figures(plain)
        G["0"] = affine(plain.G["0"].shape, a=k, d=k)
    adv = h.tab * k + 6
    def put(ch, sh, y, **kw):
        f.put(ch, shift(sh, 0, y), zone="s", **kw)
    up, dn = C - C * k + 24, -140
    for i, (a, b) in enumerate(zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉")):
        put(a, G[str(i)], up, adv=adv); put(b, G[str(i)], dn, adv=adv)
    s, t = h.s * k, h.t * k
    plus = [rect(0, 212 - t / 2, 230, 212 + t / 2), rect(115 - s / 2, 97, 115 + s / 2, 327)]
    for ch, y in (("⁺", up), ("₊", dn)):
        put(ch, union(plus), y, lsb=26, rsb=26)
    for ch, y in (("⁻", up), ("₋", dn)):
        put(ch, plus[0], y, lsb=26, rsb=26)
    for ch, y in (("⁼", up), ("₌", dn)):
        put(ch, union(shift(plus[0], 0, 62), shift(plus[0], 0, -62)), y, lsb=26, rsb=26)
    pl, pr = (affine(f.G[c].shape, a=0.62, d=0.55) for c in "()")
    put("⁽", pl, up + 60, lsb=30, rsb=16); put("⁾", pr, up + 60, lsb=16, rsb=30); put("₍", pl, dn + 60, lsb=30, rsb=16); put("₎", pr, dn + 60, lsb=16, rsb=30)
    put("ⁿ", G["n"], up, lsb=34, rsb=34); put("ₓ", G["x"], dn, lsb=16, rsb=16)
    low = 430
    line = rect(0, 330, 0, 330)
    for ch, l in (("ª", "a"), ("º", "o")):
        w = G[l].bounds[2]
        put(ch, union(G[l], rect(10, -130, w - 10, -130 + t * .9)), C - X * k, lsb=36, rsb=36)
    bar = f.dg(0, 0, 330, C, f.s * .74)
    for ch, (a, b) in {"½": "12", "⅓": "13", "⅔": "23", "¼": "14", "¾": "34", "⅛": "18", "⅜": "38", "⅝": "58", "⅞": "78", "⅕": "15"}.items():
        num, den = shift(G[a], 0, C - C * k), G[b]
        nw = num.bounds[2]
        put(ch, union(num, shift(bar, nw - 74), shift(den, nw + 134 - den.bounds[0])), 0, lsb=40, rsb=36)
    put("⁄", bar, 0, lsb=-60, rsb=-60)
    put("∕", f.dg(0, 0, 330, C, f.s * .74), 0, lsb=20, rsb=20)
    # enclosed letters
    d = 760
    ss, tt = f.s * .66, f.t * .70
    ring = f.ring(0, -22, d, d - 22, ss, tt, k=0.5523)
    kk = 0.88
    small = Face(stem * .80, f.tech, f.slant); latin.lower(small); latin.upper(small); latin.figures(small)
    small.G["Ⓢ"] = small.G["S"]
    def enc(l, q=0.56):
        g_ = affine(small.G[l].shape, a=q, d=q)
        b = g_.bounds
        return union(ring, shift(g_, d / 2 - (b[0] + b[2]) / 2 + (8 if l in "RP" else 0), d / 2 - 22 - (b[1] + b[3]) / 2))
    f.enc = enc
    for ch, l in {"©": "C", "®": "R", "℗": "P", "Ⓜ": "M", "Ⓛ": "L", "Ⓟ": "P", "Ⓕ": "F", "Ⓢ": "S", "Ⓣ": "T", "Ⓤ": "U", "Ⓔ": "E"}.items():
        put(ch, enc(l), 0, lsb=44, rsb=44)
    tm = [G["T"], shift(G["M"], G["T"].bounds[2] + 36)]
    q = 0.86
    put("™", affine(union(tm), a=q, d=q), C - C * k * q, lsb=36, rsb=40)
    put("℠", affine(union(G["S"], shift(G["M"], G["S"].bounds[2] + 50)), a=q, d=q), C - C * k * q, lsb=36, rsb=40)
    no = [f.G["N"].shape, shift(affine(union(G["o"]), a=1.0, d=1.0), f.G["N"].shape.bounds[2] + 74, C - X * k), rect(f.G["N"].shape.bounds[2] + 84, 200, f.G["N"].shape.bounds[2] + 64 + G["o"].bounds[2], 200 + t * .95)]
    put("№", union(no), 0, lsb=78, rsb=40)


def money_and_maths(f):
    s, t, g, S, st, nd = f.s, f.t, f.g, f.S, f.st, f.nd
    T, G = f.tech, f.G
    def fig(ch, *sh):
        return f.put(ch, *sh, zone="C", adv=f.tab)
    def p(ch, *sh, side=48, **kw):
        kw.setdefault("lsb", side); kw.setdefault("rsb", side)
        return f.put(ch, *sh, zone="s", **kw)
    w = f.figw
    bar = lambda x0, x1, y: f.hb(x0, x1, y, t * .88)
    a, b, m = s / 2, w - s / 2, w / 2
    yt, yb = C + OV - t / 2, -OV + t / 2
    h = yt - yb
    x0 = 58
    c = S(m + 44, yt)
    fig("€", st(S(m + 44, yt).end(b + 14, yt - h * .235), s * .98), st(S(m + 44, yt).H(x0 + a, C / 2).V(m + 44, yb).end(b + 14, yb + h * .235)),
        bar(0, w * .76, C / 2 + 66 + g * .1), bar(0, w * .72, C / 2 - 66 - g * .1))
    es = f.ess(w - 12, 34, C - 34, s, t * .98)
    fig("$", shift(es, 6), f.vb(m - s * .38, -76, 90, s * .76), f.vb(m - s * .38, C - 90, C + 76, s * .76))
    cw = w - 30
    cc = lambda: [st(S(cw * .53, X + OV - t / 2).end(cw - s / 2 - 8, X - 170), s * .98), st(S(cw * .53, X + OV - t / 2).H(a, X / 2).V(cw * .53, yb).end(cw - s / 2 - 8, 170))]
    fig("¢", cc(), f.vb(cw * .53 - s * .38, -90, 70, s * .76), f.vb(cw * .53 - s * .38, X - 70, X + 96, s * .76))
    lx = 104 + a
    fig("£", st(S(lx, 60).L(lx, C - 196).V(lx + 158, yt).end(b + 6, yt - 150)), f.hb(14, w - 6, t / 2), bar(14, w * .74, 330))
    yw = w + 36
    fig("¥", latin.wye(f, yw, C, C * .40, s), bar(52, yw - 52, 262), bar(52, yw - 52, 122))
    fig("₴", three(f, w), f.hb(-6, w + 6, C / 2 + 62 + g * .15, t * (.74 - g * .002)), f.hb(-6, w + 6, C / 2 - 62 - g * .15, t * (.74 - g * .002)))
    rs = G["Р"].shape
    fig("₽", shift(affine(rs, a=.92), 66), bar(0, 340, C * .402 * 1 + t * .5 - 0), bar(0, 340, 146))
    tl = 150 + a
    fig("₺", f.vb(tl - a, 0, C), st(S(tl, t / 2).L(tl + 60, t / 2).H(b, 300).L(b, 330)), incl(0, 330, 372, 500, t * .88), incl(0, 200, 372, 370, t * .88))
    fig("₹", f.hb(20, w - 10, C - t / 2), f.hb(20, w - 10, C - 206, t * .92), st(S(40, C - t / 2).L(m - 20, C - t / 2).H(b - 60, C - 206).V(m - 20, C - 392).L(30, C - 392)), f.dg(b - 40, 0, 150, C - 392 + t * .3, s))
    fig("₿", shift(affine(G["B"].shape, a=.90), 34), f.vb(150, -84, 40, s * .7), f.vb(290, -84, 40, s * .7), f.vb(150, C - 40, C + 84, s * .7), f.vb(290, C - 40, C + 84, s * .7))
    fig("₫", shift(affine(G["đ"].shape, a=.88, d=.88), 20, 90), f.hb(30, w - 40, t / 2 - 40, t * .88))
    ww, sv = (w + 70) / 2, s * (.80 - g * .0016)
    fig("₩", f.vee(-25, ww + sv * .3, C, sv), f.vee(w + 25 - ww - sv * .3 + 10, ww + sv * .3, C, sv), f.hb(-46, w + 60, C * .60, t * (.72 - g * .001)), f.hb(-46, w + 60, C * .38, t * (.72 - g * .001)))
    sq_ = s * (.86 - g * .0032)
    xs = [10 + sq_ / 2 + i * (w - 20 - sq_) / 3 for i in range(4)]
    tq = min(t, sq_)
    fig("₪", st(S(xs[0], 0).L(xs[0], C - 40 - tq / 2).L(xs[1], C - 40 - tq / 2).H(xs[2], C - 210).L(xs[2], 210), sq_, tq), poly((xs[0] - sq_ / 2, C - 200), (xs[0] + sq_ / 2, C - 200), (xs[0] + sq_ / 2, C - 40), (xs[0] - sq_ / 2, C - 40)),
        st(S(xs[3], C - 40).L(xs[3], 210).V(xs[2], tq / 2).L(xs[1], tq / 2).L(xs[1], tq / 2 + 1), sq_, tq), rect(xs[1] - sq_ / 2, 0, xs[1] + sq_ / 2, C - 250))
    fig("ƒ", st(S(20, D + t / 2).L(40, D + t / 2).C(130, D + t / 2, 160, D + 90, 180, 40).L(270, 560).C(290, 690, 330, yt, 430, yt).L(462, yt)), bar(70, 420, 400))
    fig("¤", f.ring(90, 170, w - 90, 170 + w - 180), [limb(x, y, x2, y2, s * .8) for x, y, x2, y2 in ((40, 120, 150, 230), (w - 40, 120, w - 150, 230), (40, 170 + w - 130, 150, 60 + w - 130), (w - 40, 170 + w - 130, w - 150, 60 + w - 130))])
    # operators share the figure width, so columns of numbers line up
    ax, r = C * .478, 212
    mw = 2 * r
    def op(ch, *sh):
        return f.put(ch, *sh, zone="C", adv=f.tab)
    H = lambda y, tt=t: f.hb(0, mw, y, tt)
    V = f.vb(r - s / 2, ax - r, ax + r)
    op("+", H(ax), V); op("−", H(ax)); op("=", H(ax + 92), H(ax - 92)); op("≡", H(ax + 150), H(ax), H(ax - 150))
    e = 158
    X_ = [limb(r - e, ax - e, r + e, ax + e, s * .94), limb(r - e, ax + e, r + e, ax - e, s * .94)]
    op("×", X_); op("÷", H(ax), f.node(r, ax + 176), f.node(r, ax - 176))
    op("±", H(ax + 62), f.vb(r - s / 2, ax + 62 - 170, ax + 62 + 190), H(t / 2)); op("∓", H(ax + r + 20 - t / 2 + 30), f.vb(r - s / 2, 0, 372), H(186))
    def ang(y0, y1, flip=False, sl=None):
        m_ = (y0 + y1) / 2
        w_ = t * 1.0
        k = [poly((0, m_ - w_ * .52), (0, m_ + w_ * .52), (mw, y1), (mw, y1 - w_ * 1.08)), poly((0, m_ - w_ * .52), (0, m_ + w_ * .52), (mw, y0 + w_ * 1.08), (mw, y0))]
        k = union(k)
        return mirror(k, mw) if flip else k
    op("<", ang(ax - 200, ax + 200)); op(">", ang(ax - 200, ax + 200, True))
    op("≤", ang(ax - 110, ax + 236), H(t / 2 + 6)); op("≥", ang(ax - 110, ax + 236, True), H(t / 2 + 6))
    op("≪", nest(f, ax, mw)); op("≫", mirror(nest(f, ax, mw), mw))
    op("≠", H(ax + 92), H(ax - 92), limb(r - 118, ax - 236, r + 118, ax + 236, s * .84))
    def wave(y, h_=62):
        return f.st(S(8, y - h_ * .8).C(40, y + h_ * 1.1, 130, y + h_ * 1.2, r, y).C(mw - 130, y - h_ * 1.2, mw - 40, y - h_ * 1.1, mw - 8, y + h_ * .8), s * .92 - max(g, 0) * .30, t * .96 - max(g, 0) * .30)
    op("~", wave(ax)); op("≈", wave(ax + 98 + max(g, 0) * .1, 50), wave(ax - 98 - max(g, 0) * .1, 50)); op("≅", wave(ax + 168, 50), H(ax - 20), H(ax - 176)); op("≃", wave(ax + 80, 50), H(ax - 110)); op("∼", wave(ax))
    op("¬", H(ax + 50), f.vb(mw - s, ax - 130, ax + 50)); op("^", line(s * .86, (30, 400), (r, C - 40), (mw - 30, 400)))
    op("∝", st(S(mw + 10, ax + 130).C(mw - 110, ax + 130, r + 40, ax - 130, 140, ax - 130).H(a, ax).V(140, ax + 130).C(r + 40, ax + 130, mw - 110, ax - 130, mw + 10, ax - 130), s * .9, t * .9))
    iw = 660
    p("∞", st(S(iw / 2, ax).C(iw * .36, ax + 118, iw * .30, ax + 152, iw * .235, ax + 152).H(a, ax).V(iw * .235, ax - 152).C(iw * .30, ax - 152, iw * .36, ax - 118, iw / 2, ax).C(iw * .64, ax + 118, iw * .70, ax + 152, iw * .765, ax + 152).H(iw - a, ax).V(iw * .765, ax - 152).C(iw * .70, ax - 152, iw * .64, ax - 118, iw / 2, ax), s * .94, t * .94))
    pd = f.ow - 20
    p("∂", f.ring(0, -OV, pd, 470), st(S(pd - a, 200).C(pd - a, 480, pd * .72, C + OV - t / 2, pd * .36, C + OV - t / 2).C(pd * .24, C + OV - t / 2, pd * .16, C - 60, pd * .10, C - 90)))
    p("∇", flipd(G["Δ"].shape), side=24)
    iw = 360
    intg = lambda x=0: shift(st(S(iw + 6, A + 40 - t / 2).L(iw - 20, A + 40 - t / 2).C(iw - 120, A + 40 - t / 2, iw * .56, A - 40, iw * .5, 300).C(iw * .44, -80, 120, -200 + t / 2, 20, -200 + t / 2).L(-6, -200 + t / 2), s * .94, t * .94), x)
    p("∫", intg(), side=30); p("∬", intg(), intg(210), side=30); p("∮", intg(), f.ring(iw / 2 - 150, 150, iw / 2 + 150, 450, s * (.66 - max(g, 0) * .003), t * (.66 - max(g, 0) * .003), k=.5523), side=30)
    k = G["Σ"].shape; b_ = k.bounds
    p("∑", affine(k, a=1.12, d=1.22, f=-90), side=44); p("∏", affine(G["П"].shape, a=1.08, d=1.22, f=-90), side=60)
    p("√", line(s * .74, (0, 330), (110, 372), (232, 40), (430, A + 30 - t * .4), (660, A + 30 - t * .4)), lsb=30, rsb=0)
    # sets and logic
    u = 460
    o = 236
    p("∈", f.hb(a, u, ax), arc_c(f, u, ax, o)); p("∉", G["∈"].shape, limb(u / 2 - 110, ax - 300, u / 2 + 130, ax + 300, s * .8))
    p("⊂", arc_c(f, u, ax, o)); p("⊃", mirror(arc_c(f, u, ax, o), u)); p("⊆", shift(arc_c(f, u, ax, o - 40), 0, 70), f.hb(0, u, t / 2)); p("⊇", mirror(union(G["⊆"].shape), u))
    ut = st(S(a, C - 60).L(a, 240).V(u / 2, yb).H(u - a, 240).L(u - a, C - 60))
    p("∪", ut); p("∩", affine(ut, d=-1, f=C - 60))
    p("∧", f.vee_up(u, 560)); p("∨", affine(f.vee_up(u, 560), d=-1, f=560))
    p("∀", affine(G["A"].shape, d=-1, f=C), side=20); p("∃", mirror(G["E"].shape, 0), side=70)
    er = 600
    p("∅", f.ring(0, C / 2 - er / 2, er, C / 2 + er / 2, s, t, k=.5523), limb(er / 2 - 270, C / 2 - 300, er / 2 + 270, C / 2 + 300, s * .8))
    p("⌀", f.ring(0, C / 2 - er / 2, er, C / 2 + er / 2, s * .84, t * .88, k=.5523), limb(er / 2 - 250, C / 2 - 340, er / 2 + 250, C / 2 + 340, s * .74))
    p("⊥", f.vb(230 - a, 0, 560), f.hb(0, 460, t / 2)); p("⟂", G["⊥"].shape); p("∥", f.vb(0, -20, C + 20), f.vb(s + 118, -20, C + 20), side=80)
    p("∠", line(t, (510, 510), (60, t / 2), (560, t / 2)))
    p("∟", f.vb(0, 0, 520), f.hb(0, 520, t / 2)); p("∴", f.node(n0(nd), nd / 2 + 60), f.node(300, nd / 2 + 60), f.node((n0(nd) + 300) / 2, nd / 2 + 300)); p("∵", f.node(n0(nd), nd / 2 + 300), f.node(300, nd / 2 + 300), f.node((n0(nd) + 300) / 2, nd / 2 + 60))
    # degrees and percentages
    d = 258 + g * .35
    deg = f.ring(0, C + OV - d, d, C + OV, s * .80, t * .84, k=.5523)
    p("°", deg, side=44)
    p("℃", deg, shift(G["C"].shape, d + 60), side=44); p("℉", deg, shift(G["F"].shape, d + 90), side=44)
    pw = 292 + g * .55
    ps, pt = s * .84, t * .86
    hi_, lo_ = lambda x: f.ring(x, C + OV - 342 - g * .2, x + pw, C + OV, ps, pt), lambda x: f.ring(x, -OV, x + pw, 331 + g * .2, ps, pt)
    x2 = pw + 176 + g * .1
    slash = f.dg(pw * .62, 0, x2 + pw * .38, C, s * .82)
    p("%", hi_(0), lo_(x2), slash, side=38); p("‰", hi_(0), lo_(x2), lo_(x2 + pw + 46), slash, side=38)
    f.ell = p("ℓ", st(S(20, 190).C(150, 300, 290, 480, 290, 620).C(290, A - t * .2, 180, A - t * .2, 170, 560).C(150, 420, 150, 300, 150, 190).V(258, t / 2 - 6).C(300, t / 2 - 6, 330, 40, 356, 90), min(s * .84, 100), min(t * .84, 96)), side=34)


def nest(f, ax, mw):
    w = f.t * (.90 - max(f.g, 0) * .0036)
    q = lambda x: line(w, (x + 208, ax + 176), (x + 20, ax), (x + 208, ax - 176))
    return union(q(0), q(mw - 214))


def n0(nd):
    return nd / 2


def three(f, w):
    # the hryvnia is a mirrored s
    return shift(mirror(chev_m(f, lambda: f.ess(w - 40, -OV, C + OV, f.s, f.t * .94)), w - 40), 20)


def incl(x0, y0, x1, y1, h):
    return poly((x0, y0 - h / 2), (x1, y1 - h / 2), (x1, y1 + h / 2), (x0, y0 + h / 2))


def flipd(p):
    return affine(p, d=-1, f=C)


def arc_c(f, u, ax, o):
    a, t = f.s / 2, f.t
    return f.st(f.S(u, ax + o - t / 2).L(o, ax + o - t / 2).H(a, ax).V(o, ax - o + t / 2).L(u, ax - o + t / 2))


def vee_up(f, w, h):
    s = f.s
    m, e, o = w / 2, s * .56, s * .10
    return union(f.dg(e, 0, m - o, h, s, s * f.v), f.dg(w - e, 0, m + o, h, s, s * f.v))


def arrows(f):
    """Arrows, interface marks and geometric tolerancing, all upright so they never lean in the italic."""
    keep, f.slant = f.slant, 0.0
    s, t, S, st, nd = f.s, f.t, f.S, f.st, f.nd
    k = keep
    def p(ch, *sh, side=56, base=300):
        # undo the slant that every glyph gets at the end, pivoting on the glyph's middle
        q = union(*sh)
        if k:
            q = affine(q, c=-k, e=k * base)
        f.put(ch, q, zone="s", lsb=side, rsb=side)
    ax = 312
    w = t * 1.02
    v = w * (.92 - max(f.g, 0) * .0030)
    def head(x, y, an, r=196 + max(f.g, 0) * 0.6, w=w):
        out = []
        for da in (135, -135):
            q = math.radians(an + da)
            out.append(limb(x, y, x + r * math.cos(q), y + r * math.sin(q), w))
        c, si = math.cos(math.radians(an)), math.sin(math.radians(an))
        # mitre the point
        v = w * .7071
        out.append(poly((x + c * v, y + si * v), (x - si * v, y + c * v), (x - c * v, y - si * v), (x + si * v, y - c * v)))
        return out
    def arrow(x0, y0, x1, y1, two=False):
        an = math.degrees(math.atan2(y1 - y0, x1 - x0))
        o = [limb(x0, y0, x1, y1, w), head(x1, y1, an)]
        if two:
            o.append(head(x0, y0, an + 180))
        return o
    L = 580
    p("→", arrow(0, ax, L, ax)); p("←", arrow(L, ax, 0, ax)); p("↔", arrow(0, ax, L + 90, ax, True))
    p("↑", arrow(150, 0, 150, 600)); p("↓", arrow(150, 620, 150, 20)); p("↕", arrow(150, -30, 150, 650, True))
    p("↗", limb(0, 80, 430, 510, w), f.hb(130, 430 + w * .5, 510, w), f.vb(430 - w * .5, 210, 510 + w * .5, w)); p("↘", affine(union(f.G["↗"].shape) if not k else union(limb(0, 80, 430, 510, w), f.hb(130, 430 + w * .5, 510, w), f.vb(430 - w * .5, 210, 510 + w * .5, w)), d=-1, f=590))
    ne = union(limb(0, 80, 430, 510, w), f.hb(130, 430 + w * .5, 510, w), f.vb(430 - w * .5, 210, 510 + w * .5, w))
    p("↘", affine(ne, d=-1, f=590)); p("↖", mirror(ne, 430)); p("↙", affine(ne, a=-1, d=-1, e=430, f=590))
    p("↵", f.vb(560, ax, 620, w), arrow(560 + w * .5, ax, 0, ax)); p("↩", st(S(120, 560 - 70).L(400, 490).H(560, 330).V(400, 170).L(0, 170), w, w), head(0, 170, 180))
    p("↪", mirror(union(st(S(120, 490).L(400, 490).H(560, 330).V(400, 170).L(0, 170), w, w), head(0, 170, 180)), 560))
    def dbl(x0, x1, y):
        d = 78
        o = [f.hb(x0, x1 - 78, y + d, w * .92), f.hb(x0, x1 - 78, y - d, w * .92), head(x1, y, 0, 270)]
        return union(o)
    p("⇒", dbl(0, 640, ax)); p("⇐", mirror(dbl(0, 640, ax), 640)); p("⇔", dbl(200, 760, ax), mirror(dbl(200, 760, ax), 760))
    p("⇧", outline_arrow(f, w * .9)); p("⇪", outline_arrow(f, w * .9, 110), f.hb(150 + 0, 430, 40, w))
    p("⇥", arrow(0, ax, 540, ax), f.vb(610, 90, 534, w)); p("⇤", mirror(union(arrow(0, ax, 540, ax), f.vb(610, 90, 534, w)), 610 + w))
    # keyboard
    q = 150
    cm = [f.ring(x, y, x + q + w, y + q + w, w * .92, w * .92, k=.5523) for x in (0, 390) for y in (30, 420)]
    x0, x1, y0, y1 = q + w * .54, 390 + w * .46, 30 + q + w * .54, 420 + w * .46
    c = w * .46
    sq = lambda x, y, X2, Y2: rect(min(x, X2), min(y, Y2), max(x, X2), max(y, Y2))
    x0, x1, y0, y1 = q + w / 2, 390 + w / 2, 30 + q + w / 2, 420 + w / 2
    fill = [sq(x0 - q / 2, y0 - w * .46, x1 + q / 2, y0 + w * .46), sq(x0 - q / 2, y1 - w * .46, x1 + q / 2, y1 + w * .46), sq(x0 - w * .46, y0 - q / 2, x0 + w * .46, y1 + q / 2), sq(x1 - w * .46, y0 - q / 2, x1 + w * .46, y1 + q / 2)]
    holes = [rect(x0 - q / 2, y0 - q / 2, x0 - w * .46, y0 - w * .46), rect(x1 + w * .46, y0 - q / 2, x1 + q / 2, y0 - w * .46), rect(x0 - q / 2, y1 + w * .46, x0 - w * .46, y1 + q / 2), rect(x1 + w * .46, y1 + w * .46, x1 + q / 2, y1 + q / 2)]
    p("⌘", minus([cm, fill], holes))
    p("⌥", line(w, (0, 540), (206, 540), (416, 90), (640, 90)), f.hb(390, 640, 540, w))
    p("⌃", line(w, (0, 330), (210, 560), (420, 330)))
    kw_ = w * (.96 - f.g * .003)
    box = [line(kw_, (30, 315), (200, 540), (720, 540), (720, 90), (200, 90), close=True), line(kw_, (340, 205), (560, 425)), line(kw_, (340, 425), (560, 205))]
    _ = [f.hb(180, 720, 540, w), f.hb(180, 720, 90, w), f.vb(720 - w, 90, 540, w), limb(190, 540, 0, 315, w), limb(190, 90, 0, 315, w), poly((0 - w * .55, 315), (20, 315 + w * .7), (20, 315 - w * .7))]
    p("⌫", box); p("⌦", mirror(union(box), 760))
    p("⏎", G_(f, "↵", k)); p("⎋", f.ring(0, 30, 560, 590, w, w, k=.5523), arrow(300, 290, 40, 560)) if False else p("␣", f.vb(0, -60, 130, w), f.vb(520 - w, -60, 130, w), f.hb(0, 520, -60 + w / 2, w))
    # checks and pointers
    p("✓", line(w * 1.08, (0, 262), (186, 76), (540, 556))); p("✔", line(w * 1.6, (0, 276), (192, 92), (540, 556)))
    p("✕", limb(0, 70, 460, 530, w * 1.08), limb(0, 530, 460, 70, w * 1.08)); p("✗", limb(0, 70, 460, 530, w * 1.08), limb(0, 530, 460, 70, w * 1.08)); p("✖", limb(0, 80, 450, 530, w * 1.6), limb(0, 530, 450, 80, w * 1.6))
    tri = lambda x, y, r, an: poly(*[(x + r * math.cos(math.radians(an + a)), y + r * math.sin(math.radians(an + a))) for a in (0, 120, 240)])
    for big, small, an in (("▶", "▸", 0), ("▲", "▴", 90), ("◀", "◂", 180), ("▼", "▾", 270)):
        p(big, tri(0, ax, 330, an)); p(small, tri(0, ax - 20, 200, an))
    for ch, an in (("▷", 0), ("△", 90), ("◁", 180), ("▽", 270)):
        p(ch, minus(tri(0, ax, 330, an), tri(0, ax, 330 - w * 2, an)))
    c4 = .5523
    disc = lambda r, y=ax: union(f.ring(-r, y - r, r, y + r, r, r, k=c4), rect(-r * .3, y - r * .3, r * .3, y + r * .3))
    p("●", disc(280)); p("○", f.ring(-280, ax - 280, 280, ax + 280, w, w, k=c4)); p("◉", f.ring(-280, ax - 280, 280, ax + 280, w * .8, w * .8, k=c4), disc(118)); p("◎", f.ring(-280, ax - 280, 280, ax + 280, v * .9, v * .9, k=c4), f.ring(-146, ax - 146, 146, ax + 146, v * .8, v * .8, k=c4))
    p("■", rect(0, ax - 260, 520, ax + 260)); p("□", minus(rect(0, ax - 260, 520, ax + 260), rect(w, ax - 260 + w, 520 - w, ax + 260 - w))); p("▪", rect(0, ax - 130, 260, ax + 130)); p("▫", minus(rect(0, ax - 130, 260, ax + 130), rect(w * .8, ax - 130 + w * .8, 260 - w * .8, ax + 130 - w * .8)))
    dia = lambda r: poly((0, ax - r), (r, ax), (0, ax + r), (-r, ax))
    p("◆", dia(320)); p("◇", minus(dia(320), dia(320 - w * 1.5)))
    p("◊", minus(affine(dia(320), a=.72), affine(dia(320 - w * 1.7), a=.72)))
    st5 = [(math.cos(math.radians(90 + 36 * i)) * (330 if i % 2 == 0 else 138), ax - 20 + math.sin(math.radians(90 + 36 * i)) * (330 if i % 2 == 0 else 138)) for i in range(10)]
    import pathops
    sp = pathops.Path(); sp.moveTo(*st5[0]); [sp.lineTo(*q) for q in st5[1:]]; sp.close()
    p("★", sp)
    # geometric tolerancing (ISO 1101) and dimensioning (ISO 129)
    f.S0 = S
    p("⏤", f.hb(0, 620, ax, v)); p("⏥", line(v, (20, 140), (180, 480), (640, 480), (480, 140), close=True))
    p("⌭", f.ring(-180, ax - 180, 180, ax + 180, v, v, k=c4), limb(-370, ax - 270, -190, ax + 270, v), limb(190, ax - 270, 370, ax + 270, v))
    p("⌒", st(S(0, 130).C(60, 400, 180, 480, 310, 480).C(440, 480, 560, 400, 620, 130), v, v)); p("⌓", clip(st(S(v / 2, 90).L(v / 2, 132 + v).V(310, 480).H(620 - v / 2, 132 + v).L(620 - v / 2, 90), v, v), rect(-9, 130, 629, 999)), f.hb(0, 620, 130 + v / 2, v))
    p("⌯", f.hb(80, 540, ax + 130, v), f.hb(0, 620, ax, v), f.hb(80, 540, ax - 130, v))
    p("⌖", f.ring(-215, ax - 215, 215, ax + 215, v, v, k=c4), f.hb(-340, 340, ax, v * .9), f.vb(-v * .45, ax - 340, ax + 340, v * .9))
    p("⌰", slanted_arrows(v, limb, head, two=True)); p("⫽", limb(0, 60, 210, 560, v), limb(190, 60, 400, 560, v))
    p("↧", arrow(150, 480, 150, 0), f.hb(0, 300, 540, v)); p("↥", arrow(150, 60, 150, 540), f.hb(0, 300, 0, v))
    p("⌴", f.vb(0, 60, 400, v), f.vb(560 - v, 60, 400, v), f.hb(0, 560, 60 + v / 2, v)); p("⌵", line(v, (0, 440), (270, 100), (540, 440)))
    p("⌲", line(v * .9, (30, ax), (540, ax + 130), (540, ax - 130), close=True)); p("⌳", G_(f, "⌲", k)) if False else None
    p("℄", *[affine(union(f.G["C"].shape), a=.86), shift(affine(union(f.G["L"].shape), a=.8), 250, -110)]) if not k else p("℄", *[affine(union(f.G["C"].shape), a=.86, c=0), shift(affine(union(f.G["L"].shape), a=.8), 250, -110)])
    f.slant = keep


def G_(f, ch, k):
    q = f.G[ch].shape
    return affine(q, c=k, e=-k * 300) if k else q


def slanted_arrows(v, limb, head, two):
    out = []
    for dx in (0, 260):
        out += [limb(dx, 60, dx + 230, 540, v), head(dx + 230, 540, math.degrees(math.atan2(480, 230)), 170, v)]
    return out


def outline_arrow(f, w, base=0):
    o = poly((0, 330), (290, 640), (580, 330), (420, 330), (420, 20 + base), (160, 20 + base), (160, 330))
    pts = [(0, 330), (290, 640), (580, 330), (420, 330), (420, 20 + base), (160, 20 + base), (160, 330)]
    i = [(w * 2.05, 330 + w * .86), (290, 640 - w * 1.42), (580 - w * 2.05, 330 + w * .86), (420 - w, 330 + w * .86), (420 - w, 20 + base + w), (160 + w, 20 + base + w), (160 + w, 330 + w * .86)]
    import pathops
    def mk(q):
        p = pathops.Path(); p.moveTo(*q[0]); [p.lineTo(*z) for z in q[1:]]; p.close(); return p
    return pathops.op(mk(pts), mk(i), pathops.PathOp.DIFFERENCE)


Face.vee_up = vee_up


def all_symbols(f, stem):
    punctuation(f); money_and_maths(f); small_figures(f, stem); arrows(f)
