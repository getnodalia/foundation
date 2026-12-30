"""The letters of Armenian, made of Arco's stems, arches and bowls. Used by armenian_font.py.

Most small letters are an n, an h or a u of Arco with a longer stem or a foot; capitals are the U and its arch."""
import latin
from face import A, C, D, OV, X
from geom import affine, clip, minus, rect, shift, union
from latin import turn


def flip(p, h):
    return affine(p, d=-1, f=h)


def back(p, w):
    return affine(p, a=-1, e=w)


def small(f, put):
    s, t, g, S, st = f.s, f.t, f.g, f.S, f.st
    vb, hb = f.vb, f.hb
    w = f.nw
    mw = 402 + g * 0.86 if f.wide == 1.0 else w * 0.86
    foot = 104 + g * 0.42 + s * 0.2          # how far a foot goes past its stem

    def n(q=w, lo=0, leg=0, hi=X):
        """An n whose left stem goes from lo to hi and whose right one lands on leg."""
        return union(vb(0, lo, hi), f.arch(0, q, base=leg))

    def u(q=w, left=X, lo=0, hi=X):
        """A u: the left leg up to left, the right stem from lo to hi."""
        return turn(union(vb(0, X - hi, X - lo), f.arch(0, q, base=X - left)), q, X)
    two = lambda: union(n(mw), f.arch(mw - s, mw), rect(mw - s / 2, 0, mw, X - f.step - s * f.w * 1.12))
    W = 2 * mw - s
    low = D + t / 2
    r = lambda q: (q - s) / 2 * 1.06

    put("ա", turn(two(), W, X), "n", "n")
    part = X * 0.52
    half = minus(n(), rect(w - s * 1.6, -9, w + 9, part))
    put("բ", union(half, vb(0, D, X), hb(0, w + foot * 0.25, t / 2)), "n", "x")
    q = f.G["q"].shape
    bw = f.bw
    put("գ", union(q, hb(bw - s, bw + foot, t / 2)), "o", "x")
    put("դ", union(n(leg=D), hb(w - s, w + foot, t / 2)), "n", "x")
    put("ե", union(u(left=A, hi=part), hb(0, w + foot * 0.1, X - t / 2)), "n", "x")
    put("զ", union(q, hb(bw - s, bw + foot, low)), "o", "x")
    ew = w * 0.84
    put("է", union(vb(0, 0, A), hb(0, ew, X - t / 2), hb(0, ew, t / 2)), "n", "x")
    put("ը", union(n(lo=D), hb(0, w, low)), "n", "n")

    def loop(h, base, a, b, tail, by):
        """The leg of թ: it comes down on the right, turns round and leaves to the right."""
        m = (a + b) / 2
        yb = base - OV + t / 2
        return st(S(b, h).L(b, (by + yb) / 2).V(m, yb).H(a, (by + yb) / 2).V(m, by).L(tail, by))
    # room for the white on both sides of the loop's near side
    near = max(w * 0.38, s * 1.5 + 62 - max(g, 0) * 0.15)
    tw = max(w * 1.10, near + s * 1.5 + 74)
    put("թ", union(vb(0, D, X), minus(f.arch(0, tw), rect(tw - s * 1.5, -9, tw + 9, X * 0.5)), loop(X * 0.5 + 2, 0, near, tw - s / 2, tw + foot, X * 0.47 + max(g, 0) * 0.3)), "n", "x")
    bw = f.bw
    b = bw - s / 2
    c = X / 2
    ry = (X - t) / 2 * 1.0
    put("ժ", st(S(bw + foot, X - t / 2).L(bw * 0.5, X - t / 2).H(s / 2, c).V(bw * 0.49, -OV + t / 2).H(b, c * 0.9).L(b, A)), "o", "x")
    put("ի", n(lo=D, hi=A), "n", "n")
    put("լ", union(vb(0, D, X), hb(0, s + foot, low)), "n", "x")
    x1 = max(w * 0.40 + s * 0.62, s * 2 + 62)
    put("խ", union(vb(0, D, A), hb(0, x1, X - t / 2), shift(u(w * 0.94), x1 - s, 0)), "n", "n")
    ow = f.ow * 0.96
    top = X - t / 2
    put("ծ", union(st(S(ow + foot * 0.5, top).L(ow * 0.5, top).H(s / 2, c).V(ow * 0.5, -OV + t / 2).H(ow - s / 2, c).V(ow * 0.5, top)),
                   clip(st(S(ow * 0.66, A + 60).L(ow * 0.22, X + (A - X) * 0.36).L(ow * 0.66, X - t * 0.9)), rect(-99, X - t * 0.8, 999, A))), "o", "x")
    put("կ", u(left=A, lo=D), "n", "n")
    put("հ", f.G["h"].shape, "n", "n")
    yt = X + OV - t / 2
    body = union(minus(back(bowl_only(f, bw), bw), rect(bw * 0.52, c, 999, 999)), st(S(bw * 0.5, yt).H(b, X * 0.55).L(b, 0)), vb(bw - s, 0, X * 0.5))
    up, thin = max(g, 0), 1 - max(g, 0) * 0.0032
    cup = clip(st(S(bw * 0.52, A + 40).L(bw * 0.44, A - 20).C(bw * 0.20, A - 130, bw * 0.42, X + 20 + up * 0.75, bw * 0.86, X + 118 + up * 0.35), s * thin, t * thin), rect(-99, 0, 999, A))
    put("ձ", union(body, cup), "o", "n")
    put("ղ", union(n(leg=D), hb(w - s, w + foot, low)), "n", "x")
    put("ճ", union(st(S(bw + 4, A - t / 2).L(bw * 0.78, A - t / 2).H(s / 2, X * 0.52).V(bw * 0.49, -OV + t / 2).H(b, c * 0.9).L(b, X - r(bw) * 0.95).V(bw * 0.52, top).L(-foot * 0.35, top)), vb(bw - s, 0, X * 0.55)), "x", "n")
    put("մ", union(u(hi=A), hb(w - s, w + foot, A - t / 2)), "n", "x")
    put("յ", f.G["ȷ"].shape, "j", "n")
    nx = foot * 0.9
    put("ն", union(shift(u(left=A), nx, 0), hb(0, nx + s, A - t / 2)), "x", "n")
    fig = f.G["2"].shape
    k = (X - D + OV) / (C + OV)
    put("շ", affine(fig, a=0.93, d=k, f=D), "x", "x")
    put("ո", n(), "n", "n")
    zw = 398 + g * 0.8
    hx = zw - s * 0.62
    put("չ", clip(st(S(zw * 0.40, X + 60).L(zw * 0.32, X - 10).C(zw * 0.02, X - 150, zw * 0.34, X - 260, hx, X - 170)
                     .C(hx - 70, X - 330, s / 2 + 6, 60, s / 2 + 6, D + 150).V(s / 2 + 150, low).L(zw, low)), rect(-99, D, 999, X)), "x", "x")
    put("պ", union(turn(two(), W, X), vb(W - s, D, X)), "n", "n")
    m = ow * 0.5
    jr = ow - s / 2
    put("ջ", union(st(S(m, X + OV - t / 2).H(jr, X * 0.62).C(jr, X * 0.25, s / 2 + 26, 40, s / 2 + 14, D + 130).V(s / 2 + 140, low).L(ow - 10, low)),
                   st(S(m, X + OV - t / 2).H(s / 2, X * 0.66).C(s / 2, X * 0.36, m + 6, X * 0.40, m + 6, X * 0.17))), "o", "x")
    put("ռ", union(n(), hb(w - s, w + foot, t / 2)), "n", "x")
    put("ս", u(), "n", "n")
    put("վ", union(u(lo=D, hi=A), hb(w - s, w + foot, low)), "n", "x")
    put("տ", union(turn(n(mw), mw, X), shift(n(mw), mw - s, 0)), "n", "n")
    put("ր", n(lo=D), "n", "n")
    put("ց", f.G["g"].shape, "o", "n")
    put("ւ", union(vb(0, 0, X), hb(0, s + foot * 1.15, t / 2)), "n", "x")
    put("փ", union(u(mw), shift(n(mw, D, hi=A), mw - s, 0)), "n", "n")
    e = foot * 0.62
    put("ք", union(shift(f.G["p"].shape, e, 0), hb(0, f.bw + e * 0.8, D * 0.56)), "x", "x")
    put("օ", f.G["o"].shape, "o", "o")
    fw = 560 + g * 1.0
    xs = fw * 0.50
    q = X - t / 2 - 8 - max(g, 0) * 0.5
    thin = t * (1 - max(g, 0) * 0.0030)
    put("ֆ", union(vb(xs - s / 2, D, A), st(S(xs, A - thin / 2).L(xs - 10, A - thin / 2).H(s / 2 + fw * 0.08, (A - thin / 2 + q) / 2).V(xs - 10, q).L(xs + 40, q).H(fw - s / 2, (q + thin / 2 - OV) / 2).V(xs, -OV + thin / 2).H(s / 2, X * 0.42).L(s / 2, X * 0.50), s, thin)), "o", "o")
    put("և", union(u(left=A), hb(w - s, w + foot * 1.15, t / 2)), "n", "x")


def bowl_only(f, w):
    sl, f.slant = f.slant, -f.slant
    try:
        return f.bowl(0, w, ov=OV)
    finally:
        f.slant = sl


def capital(f, put):
    s, t, g, S = f.sc, f.tc, f.g, f.S
    st = lambda sk, a=None, b=None: f.st(sk, a or s, b or t)
    V = lambda x, y0=0, y1=C: f.vb(x, y0, y1, s)
    H = lambda x0, x1, y: f.hb(x0, x1, y, t)
    w = 556 + g * 0.9
    a, b, yb, yt, m = s / 2, w - s / 2, -OV + t / 2, C + OV - t / 2, w / 2
    r = (b - a) * 0.52
    foot = 112 + g * 0.42 + s * 0.1
    end, arm, bar = C * 0.62, C * 0.37, C * 0.36
    up = lambda lo, x0=a, x1=b: S(x0, lo).L(x0, yt - r).V((x0 + x1) / 2, yt).H(x1, yt - r)     # the arch, from the end of its left leg
    dn = lambda hi, x0=a, x1=b: S(x0, hi).L(x0, yb + r).V((x0 + x1) / 2, yb).H(x1, yb + r)     # the U
    U = f.G["U"].shape
    N = flip(U, C)

    put("Ա", union(U, clip(st(S(w * 0.56, C * 0.27).L(w + 40, -40), s * 0.92, s * 0.92), rect(-9, 0, 999, C))), "N", "x")
    base = lambda: union(st(up(0).L(b, end)), H(0, w - s * 0.2, bar))
    put("Բ", base(), "N", "x")
    put("Գ", st(S(w + foot, bar).L(m, bar).H(a, (yt + bar) / 2).V(m, yt).H(b, yt - r).L(b, 0)), "O", "x")
    put("Դ", union(st(up(end).L(b, 0)), H(b, w + foot, bar)), "x", "x")
    put("Ե", flip(base(), C), "N", "x")
    put("Զ", union(st(up(end).L(b, C * 0.50).V(m - 30, t / 2).L(0, t / 2)), H(0, w + 6, t / 2), V(0, 0, C * 0.23)), "x", "x")
    ew = 450 + g * 0.95
    put("Է", union(V(0), H(0, ew, C * 0.70), H(0, ew, t / 2)), "N", "x")
    put("Ը", union(st(up(0).L(b, end)), H(0, w, t / 2)), "N", "x")
    a2 = max(w * 0.36, s * 1.5 + 62 - max(g, 0) * 0.15)
    tb = max(b, a2 + s + 74)
    mm = (a2 + tb) / 2
    by = C * 0.40
    put("Թ", st(up(0, a, tb).L(tb, (by + yb) / 2).V(mm, yb).H(a2, (by + yb) / 2).V(mm, by).L(tb + s / 2 + foot, by)), "N", "x")
    h = C * 0.80
    c = (h + yb) / 2
    put("Ժ", st(S(w + foot, h).L(m, h).H(a, c).V(m, yb).H(b, c * 0.9).L(b, C)), "O", "x")
    iw = w * 0.94
    ib = iw - s / 2
    k = h + OV
    put("Ի", union(V(0), st(S(s * 0.6, k - 92).C(s * 0.9 + 30, k - 20, iw * 0.38, k, iw * 0.54, k).H(ib, k - r * 0.9).L(ib, C * 0.24))), "N", "N")
    put("Լ", f.G["L"].shape, "N", "x")
    x1 = w * 0.42
    wide = x1 + w * 0.86
    put("Խ", union(V(0), H(0, x1 + s, h), st(dn(h + t / 2, x1 + s / 2, wide - s / 2).L(wide - s / 2, h + t / 2))), "N", "N")
    ow = f.Ow * 0.92
    o, om = ow - s / 2, ow / 2
    low2 = C * 0.77
    put("Ծ", union(st(S(ow - 6, C - t / 2).L(om + 50, C - t / 2).H(a, C * 0.40).V(om, yb).H(o, (low2 + yb) / 2).V(om, low2).L(0, low2)), V(0, low2 - t / 2, C)), "O", "O")
    kb = C * 0.25
    put("Կ", union(st(S(a, C).L(a, kb + r * 0.9).V(m, kb).L(b, kb)), V(w - s, 0, C * 0.78)), "N", "N")
    put("Հ", union(st(S(w * 0.52, C).L(w * 0.86, C * 0.74).C(w * 0.60, C * 0.62, a + 6, C * 0.46, a + 6, C * 0.335).C(a + 6, C * 0.25, w * 0.42, C * 0.17, w, t * 0.55), s * 0.96, t))
        , "x", "x")
    lw = w * 0.60
    lt = C * 0.33 + max(g, 0) * 0.4
    put("Ձ", st(S(a, end).L(a, yt - r).V(m, yt).H(b, yt - r).C(b, C * 0.30, lw * 0.95, yb, lw * 0.5, yb).H(a, (yb + lt) / 2).V(lw * 0.5, lt).C(lw * 0.95, lt, w * 0.80, C * 0.14, w + 20, t * 0.1)), "x", "x")
    put("Ղ", union(st(up(end).L(b, 0)), H(b, w + foot, t / 2)), "x", "x")
    cw = 640 + g * 0.9
    e = s * 0.56
    p = lambda x0, x1_: f.dg(x0, 0, x1_, C, s)
    put("Ճ", union(p(e, cw - e - cw * 0.12), p(cw - e, e + cw * 0.12), H(e, cw - e, t / 2)), "x", "x")
    put("Մ", union(U, H(b, w + foot, C - t / 2)), "N", "x")
    put("Յ", union(*latin.three(f, w * 0.96, -OV, C + OV, s, t, neck=w * 0.48)), "x", "O")
    nx = foot
    put("Ն", union(st(dn(C, a + nx, b + nx).L(b + nx, arm)), H(0, nx + s, C - t / 2)), "x", "N")
    put("Շ", union(st(S(b, arm).L(b, yb + r).V(m, yb).H(a, C * 0.42).V(m, C * 0.82).C(m + 50, C * 0.82, w * 0.70, C * 0.80, w * 0.86, C * 0.752)),
                   st(S(0, C - t / 2).L(w * 0.24, C - t / 2).C(w * 0.42, C - t / 2, w * 0.62, C * 0.84, w, C * 0.70))), "x", "O")
    put("Ո", N, "N", "N")
    put("Չ", union(st(up(end).L(b, C * 0.56).C(b, C * 0.30, w * 0.72, C * 0.160, w * 0.46, C * 0.160)), st(S(8, C * 0.27).L(w * 0.83, t * 0.38))), "x", "O")
    pw = w * 1.14
    put("Պ", union(st(up(end, a, pw - s / 2).L(pw - s / 2, 0)), V(pw / 2 - s / 2, C * 0.27, C - t / 2)), "x", "N")
    x2 = w * 0.62
    put("Ջ", union(st(S(m, yt).H(b, C * 0.60).C(b, C * 0.24, w * 0.66, t / 2, w * 0.34, t / 2)), st(S(m, yt).H(a, C * 0.70).V(w * 0.34, C * 0.44).H(x2, C * 0.22).L(x2, t / 2)), H(0, w + 6, t / 2), V(0, 0, C * 0.20)), "x", "x")
    put("Ռ", union(N, H(b, w + foot, bar)), "N", "x")
    put("Ս", U, "N", "N")
    put("Վ", union(back(st(S(a, C).L(a, C * 0.5)), w), V(w - s), st(S(a, C * 0.78).L(a, kb + r * 0.9).V(m, kb).L(b, kb)), H(b, w + foot, t / 2)), "N", "x")
    put("Տ", f.G["S"].shape, "S", "S")
    put("Ր", st(up(0).L(b, end)), "N", "x")
    qw = w * 0.98
    q0, q1 = s / 2 + 16, qw - s / 2 - 16
    mid = C * 0.515
    put("Ց", union(st(S(qw / 2, yt).H(q0, (yt + mid) / 2).V(qw / 2, mid).H(q1, (yt + mid) / 2).V(qw / 2, yt)), st(S(0, mid).L(qw / 2, mid).H(qw - s / 2, (mid + yb) / 2).V(qw / 2, yb).end(s / 2 + 4, yb + C * 0.205))), "x", "O")
    put("Ւ", union(V(0), H(0, w * 0.74, C * 0.70)), "N", "x")
    pw = 720 + g * 1.1
    put("Փ", union(f.ring(0, C * 0.12, pw, C * 0.88, s, t), V(pw / 2 - s / 2)), "O", "O")
    e = foot * 0.7
    put("Ք", union(shift(union(V(0), latin.deep(f, w * 0.96, C * 0.33, C, s, t)), e, 0), H(0, w * 0.92 + e, C * 0.15)), "x", "O")
    put("Օ", f.G["O"].shape, "O", "O")
    fw = 620 + g * 1.0
    xs = fw * 0.47
    y1 = C * 0.665 - max(s - 90, 0) * 0.35
    thin = t * (1 - max(s - 90, 0) * 0.0026)
    put("Ֆ", union(V(xs - s / 2), st(S(xs, C - thin / 2).L(xs - 10, C - thin / 2).H(s / 2 + fw * 0.10 - max(s - 90, 0) * 0.55, (C - thin / 2 + y1) / 2).V(xs - 10, y1).L(xs + 40, y1).H(fw - s / 2, (y1 + yb) / 2).V(xs, yb).H(s / 2, C * 0.30).L(s / 2, C * 0.35), s, thin)), "O", "O")


def signs(f, put):
    s, t, g, S, st = f.s, f.t, f.g, f.S, f.st
    q = 1 - max(g, 0) * 0.0030
    s, t = s * q, t * q
    d = f.nd * 1.02
    top = A - 4
    k = s * 0.86
    put("՚", shift(affine(union(*f.comma(0, 0, d)), a=1), d, C - d / 2), "x", "x")
    put("ՙ", affine(union(*f.comma(0, 0, d)), a=-1, d=-1, e=d, f=C - d * 1.4), "x", "x")
    put("՛", f.dg(0, C - 160, 130, top, k), "x", "x")
    put("՝", f.dg(130, C - 160, 0, top, k), "x", "x")
    put("՜", st(S(s / 2, C - 170).C(s / 2, C - 40, 110, C - 72, 150, C - 72).C(200, C - 72, 236 + s * .3, C - 60, 236 + s * .3, top), s * 0.9, t * 0.9), "x", "x")
    put("՞", st(S(s / 2, C - 150).V(140, top - t / 2).H(258 + s * .2, top - 96).V(190, C - 158).L(150, C - 158), s * 0.88, t * 0.86), "x", "x")
    put("՟", union(f.vb(0, C - 110, C + 10, s * 0.9), f.hb(0, 330, C - 110 + t * .45, t * 0.9)), "x", "x")
    put("։", union(f.node(d / 2, d / 2, d), f.node(d / 2, X - d / 2, d)), "n", "n")
    put("֊", st(S(0, 262).C(80, 214, 190, 214, 270, 262)), "x", "x")
    w = 556 + g * 0.9
    r = (w - s) * 0.52
    put("֏", union(f.cap(S(s / 2, C * 0.62).L(s / 2, C - t / 2 - r).V(w / 2, C + OV - t / 2).H(w - s / 2, C - t / 2 - r).L(w - s / 2, 0)),
                   f.hb(w * 0.56, w + 130, C * 0.40, t * 0.9), f.hb(w * 0.56, w + 130, C * 0.40 - t * 1.75, t * 0.9)), "x", "x")


def lettering(f):
    """Every letter: {character: (shape, left side, right side)}, with its left edge on 0."""
    if not f.G:
        latin.lower(f); latin.upper(f); latin.figures(f)
    out = {}

    def put(ch, shape, left, right):
        b = shape.bounds
        out[ch] = (shift(shape, -b[0], 0), left, right)
    small(f, put); capital(f, put); signs(f, put)
    return out
