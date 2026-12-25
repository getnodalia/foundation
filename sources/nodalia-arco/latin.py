"""Basic Latin letters and figures."""
import math

from face import A, C, D, OV, X
from geom import affine, clip, counter, minus, mirror, poly, rect, shift, turn, union


def lower(f):
    s, t, g, S, st = f.s, f.t, f.g, f.S, f.st
    T, it = f.tech, f.slant > 0
    ov = OV if not T else 6
    nw = 452 + g * 0.80
    ow = (540 if not T else 510) + g * 0.62
    bw = (512 if not T else 496) + g * 0.72
    f.nw, f.ow, f.bw = nw, ow, bw
    p = f.put
    p("n", f.vb(0, 0, X), f.arch(0, nw))
    p("h", f.vb(0, 0, A), f.arch(0, nw))
    p("u", turn(union(f.vb(0, 0, X), f.arch(0, nw)), nw, X))
    mw = 402 + g * 0.86
    p("m", f.vb(0, 0, X), f.arch(0, mw), f.arch(mw - s, mw), rect(mw - s / 2, 0, mw, X - f.step - s * f.w * 1.12))
    rw = 292 + g * 0.55
    yc = X + ov - t / 2
    p("r", f.vb(0, 0, X), f.spring(s, X, rw - 58, yc)[0], f.hb(rw - 58, rw, yc))
    f.ring_o = lambda w=ow: f.ring(0, -OV, w, X + OV)
    p("o", f.ring_o())
    # c and e: the ring opened by flat horizontal cuts
    def cee(w, hi=X + OV, lo=-OV, cut=None, s=s, t=t):
        a, b, yt, yb = s / 2, w - s / 2, hi - t / 2, lo + t / 2
        m, c, h = w * 0.515, (yt + yb) / 2, yt - yb
        q = cut or h * 0.29
        return union(st(S(m, yt).end(b - w * 0.03, yt - q), s * 0.98, t),
                     st(S(m, yt).H(a, c).V(m, yb).end(b - w * 0.03, yb + q), s, t))
    f.cee = cee
    cw = ow - 46
    p("c", cee(cw))
    ew = ow - 8
    bar = X * 0.505
    a, b, yt, yb = s / 2, ew - s / 2, X + OV - t / 2, -OV + t / 2
    m = ew / 2
    tb = t * 0.95
    p("e", st(S(b, bar - tb / 2).L(b, bar).V(m, yt).H(a, (yt + yb) / 2).V(m + 8, yb).end(b - 16, yb + 118 - g * 0.10)),
      f.hb(s * 0.5, ew - s * 0.5, bar, tb))
    p("b", f.vb(0, 0, A), f.bowl(0, bw, ov=ov))
    p("p", f.vb(0, D, X), f.bowl(0, bw, ov=ov))
    p("d", mirror(union(f.vb(0, 0, A), mirror_bowl(f, bw, ov)), bw))
    p("q", mirror(union(f.vb(0, D, X), mirror_bowl(f, bw, ov)), bw))
    bx = bw - s / 2
    hook = S(bx, X).L(bx, D + 178).V(bx - 176, D + t / 2, k=0.60).L(48, D + t / 2)
    p("g", mirror(mirror_bowl(f, bw, ov), bw), st(hook), f.vb(bw - s, 0, X))
    # a: two storeys as in the wordmark; one storey in the italic
    aw = 442 + g * 0.80
    a, b, yt, yb = s / 2, aw - s / 2, X + OV - t / 2, -OV + t / 2
    m = aw * 0.49
    thin = t * (0.97 - max(g, 0) * 0.0022)   # three strokes share the x-height
    yt, yb = X + OV - thin / 2, -OV + thin / 2
    by = 306 - max(g, 0) * 0.10
    turn_ = S(m, yt).H(b, yt - 168)
    ter = S(m, yt).end(a + 22, max(yt - 122, by + thin / 2 + 40))
    low = S(b, by).L(m + 10, by).H(a, (by + yb) / 2).V(m - 14, yb)
    foot = f.spring(aw - s, 0, m - 14, yb, -1, -1, s, thin, 0.7, (m - 14 - a, (by - yb) / 2))[0]
    body = [st(turn_, s, thin), st(ter, s * 0.98, thin), st(low, s, thin)]
    f.a_round = body[1:] + [st(S(m, yt).H(b, yt - 168).L(b, yb + 168).V(m - 14, yb), s, thin)]    # in ae the e closes it, in the italic too
    if it:
        p("a", mirror(union(f.vb(0, 0, X), mirror_bowl(f, bw, ov)), bw))
    else:
        p("a", body, foot, f.vb(aw - s, 0, yt - 168))
    p("s", f.ess(424 + g * 0.72, -OV, X + OV))
    dot = max(C - 4, X + 108 + g * 0.5) + (g > 60) * 6
    f.doty = dot
    if not T:
        p("i", f.vb(0, 0, X), f.node(s / 2, dot))
        p("ı", f.vb(0, 0, X))
        p("l", st(S(s / 2, A).L(s / 2, 132).V(s / 2 + 112, t / 2, k=0.62).L(s / 2 + 142 + g * 0.2, t / 2)))
    else:
        w = 318 + g * 0.65
        cx = w * 0.53
        body = [f.vb(cx - s / 2, 0, X), f.hb(24, cx, X - t / 2), f.hb(0, w, t / 2)]
        p("i", body, f.node(cx - 6, dot))
        p("ı", body)
        lx = w * 0.40
        p("l", f.hb(0, lx, A - t / 2), st(S(lx, A).L(lx, 138).V(lx + 124, t / 2, k=0.64).L(w + 6, t / 2)))
    jx = 146 + g * 0.2
    body = st(S(jx, X).L(jx, D + 140).V(jx - 118, D + t / 2, k=0.62).L(jx - 146 - g * 0.2, D + t / 2))
    head = f.hb(jx - 128, jx, X - t / 2) if T else []
    p("j", body, head, f.node(jx - (6 if T else 0), dot))
    p("ȷ", body, head)
    fx = 74 + s / 2
    p("f", st(S(fx, 0).L(fx, A - 146).V(fx + 122, A - t / 2, k=0.62).L(fx + 158 + g * 0.2, A - t / 2)), f.hb(0, fx + 142 + g * 0.35, X - t / 2))
    p("t", st(S(fx, X + 138).L(fx, 146).V(fx + 122, t / 2, k=0.62).L(fx + 160 + g * 0.2, t / 2)), f.hb(0, fx + 150 + g * 0.35, X - t / 2))
    p("k", kay(f, 452 + g * 0.88, X, A, s))
    vw = 492 + g * 0.72
    f.vw = vw
    p("v", f.vee(0, vw, X))
    ww = 744 + g * 1.5
    hf = ww / 2 + s * 0.30
    p("w", f.vee(0, hf, X, s * 0.95), f.vee(ww - hf, hf, X, s * 0.95))
    p("x", ex(f, 474 + g * 0.75, X, s))
    m, e = vw / 2, s * 0.56
    p("y", wye_tail(f, m, e, X, D, s))
    zw = 420 + g * 0.70
    p("z", f.hb(0, zw, X - t / 2), f.hb(0, zw, t / 2), f.zed(0, zw, t * 0.98, X - t * 0.98, s * 0.98))


def wye_tail(f, m, e, h, low, s, reach=98, v=None):
    """y: one long diagonal and a short arm that stops where the two outer edges meet."""
    v = v or f.v
    tail, arm = (m - reach, low, 2 * m - e, h), (m - s * 0.10, -40, e, h)
    def edge(d, w0, w1):
        x0, y0, x1, y1 = d
        n = math.hypot(x1 - x0 + f.slant * (y1 - y0), y1 - y0) / (y1 - y0) / 2
        a, b = x0 - w0 * n, x1 - w1 * n
        return (b - a) / (y1 - y0), a - y0 * (b - a) / (y1 - y0)
    k0, c0 = edge(tail, s * 0.98, s)
    k1, c1 = edge(arm, s * v, s)
    meet = (c1 - c0) / (k0 - k1)
    return union(f.dg(*tail, s * 0.98, s), clip(clip(f.dg(*arm, s * v, s), f.half(*tail, right=False)), rect(-900, meet, 3000, h)))


def mirror_bowl(f, w, ov, **kw):
    """Bowl drawn for a mirrored letter: the slant has to be mirrored with it."""
    sl, f.slant = f.slant, -f.slant
    try:
        return f.bowl(0, w, ov=ov, **kw)
    finally:
        f.slant = sl


def ex(f, w, h, s):
    e = s * 0.57
    i = w * 0.03
    return [f.dg(e, 0, w - e - i, h, s), f.dg(w - e, 0, e + i, h, s)]


def kay(f, w, h, top, s):
    arm = (s * 0.32, h * 0.19, w - s * 0.66, h)
    leg = f.dg(w - s * 0.58, 0, w * 0.34, h, s, s * 0.9)
    return [f.vb(0, 0, top, s), clip(f.dg(*arm, s * 0.86, s * 0.97), rect(s * 0.2, 0, 3000, h)),
            clip(leg, f.half(*arm))]


def upper(f):
    s, t, g, S = f.sc, f.tc, f.g, f.S
    T = f.tech
    st = lambda sk, a=None, b=None: f.st(sk, a or s, b or t)
    q = 0.94 if T else 1.0
    p = lambda ch, *sh, **kw: f.put(ch, *sh, zone="C", **kw)
    V = lambda x, y0=0, y1=C: f.vb(x, y0, y1, s)
    H = lambda x0, x1, y, tt=None: f.hb(x0, x1, y, tt or t)
    mid = C * 0.512
    hw = 556 + g * 0.9
    f.hw = hw
    p("H", V(0), V(hw - s), H(0, hw, mid))
    if T:
        iw = 306 + g * 0.6
        p("I", V(iw / 2 - s / 2), H(0, iw, t / 2), H(0, iw, C - t / 2))
    else:
        p("I", V(0))
    ew = 450 + g * 0.95
    p("E", V(0), H(0, ew, C - t / 2), H(0, ew - 34, mid), H(0, ew, t / 2))
    p("F", V(0), H(0, ew - 6, C - t / 2), H(0, ew - 44, C * 0.475))
    p("L", V(0), H(0, ew - 20, t / 2))
    tw = 556 + g * 0.8
    p("T", V(tw / 2 - s / 2), H(0, tw, C - t / 2))
    ow = 694 * q + g * 0.72
    f.Ow = ow
    O = lambda w=ow: f.ring(0, -OV, w, C + OV, s, t)
    f.Oring = O
    p("O", O())
    # the tail is a straight stroke, square where it starts and flat on the baseline
    x0, y0, x1, y1 = ow * 0.575, 206 + g * 0.10, ow - s * 0.36, 0
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy, r = (x1 - x0) / n, (y1 - y0) / n, s * 0.44
    p("Q", O(), clip(poly((x0 - uy * r, y0 + ux * r), (x1 + ux * s - uy * r, y1 + uy * s + ux * r),
                          (x1 + ux * s + uy * r, y1 + uy * s - ux * r), (x0 + uy * r, y0 - ux * r)), rect(-99, 0, 1200, C)))
    a, b, yt, yb = s / 2, ow - s / 2, C + OV - t / 2, -OV + t / 2
    m, c, h = ow * 0.51, C / 2, yt - yb
    cut = h * 0.262
    top = st(S(m, yt).end(b - 14, yt - cut), s * 0.98)
    p("C", top, st(S(m, yt).H(a, c).V(m, yb).end(b - 14, yb + cut)), lsb=None)
    gy = C * 0.455
    p("G", top, st(S(m, yt).H(a, c).V(m, yb).H(b, yb + h * 0.37).L(b, gy + t / 2)), H(ow * 0.53, ow - s / 2, gy))
    dee = lambda w, y0, y1: deep(f, w, y0, y1, s, t)
    p("D", V(0), dee(612 * q + g * 0.8, 0, C))
    p("P", V(0), dee(508 + g * 0.88, C * 0.402, C))
    split = C * 0.515
    p("B", V(0), dee(492 + g * 0.88, split - t / 2, C), dee(528 + g * 0.90, 0, split + t / 2))
    rw = 520 + g * 0.92
    p("R", V(0), dee(rw - 6, C * 0.412, C), f.dg(rw - s * 0.46, 0, rw * 0.50, C * 0.45, s * 1.0))
    jw = 404 + g * 0.85
    b = jw - s / 2
    p("J", st(S(b, C).L(b, 212).V(jw * 0.485, yb).end(s / 2, yb + 172)))
    p("K", kay(f, 556 + g * 0.95, C, C, s))
    mw = 716 + g * 1.15
    p("M", V(0), V(mw - s), [f.dg(mw / 2 - s * 0.08, C * 0.20, s * 0.60, C, s * f.v, s * 0.98), f.dg(mw / 2 + s * 0.08, C * 0.20, mw - s * 0.60, C, s * f.v, s * 0.98)])
    nw = 580 + g * 0.95
    p("N", V(0), V(nw - s), f.dg(nw - s * 0.62, 0, s * 0.62, C, s * 0.98))
    uw = 556 + g * 0.9
    a, b = s / 2, uw - s / 2
    p("U", st(S(a, C).L(a, yb + (b - a) * 0.52).V(uw / 2, yb).H(b, yb + (b - a) * 0.52).L(b, C)))
    vw = 636 + g * 0.8
    p("V", f.vee(0, vw, C, s))
    ax = [flipA(f, vw, s)]
    p("A", ax, clip(H(0, vw, C * 0.262, t * 0.97), poly((s * 0.5, 0), (vw - s * 0.5, 0), (vw / 2, C))))
    ww = 960 + g * 1.7
    hf = ww / 2 + s * 0.33
    p("W", f.vee(0, hf, C, s * 0.96), f.vee(ww - hf, hf, C, s * 0.96))
    p("X", ex(f, 596 + g * 0.8, C, s))
    yw = 596 + g * 0.8
    m, e = yw / 2, s * 0.56
    p("Y", wye(f, yw, C, C * 0.40, s))
    zw = 536 + g * 0.8
    p("Z", H(0, zw, C - t / 2), H(0, zw, t / 2), f.zed(0, zw, t * 0.98, C - t * 0.98, s * 0.99))
    p("S", f.ess(518 + g * 0.84, -OV, C + OV, s, t))


def deep(f, w, y0, y1, s, t):
    """The right side of D, B, P, R and their Cyrillic relatives."""
    a, b, lo, hi = s / 2, w - s / 2, y0 + t / 2, y1 - t / 2
    r, c = min((hi - lo) / 2 * 1.06, b - a - 20), (lo + hi) / 2
    return f.st(f.S(a, hi).L(b - r, hi).H(b, c).V(b - r, lo).L(a, lo), s, t)


def three(f, w, lo, hi, s, t, waist=0.535, inset=22, term=0.215, neck=66):
    a, b, yt, yb, m = s / 2, w - s / 2, hi - t / 2, lo + t / 2, w / 2
    h = yt - yb
    yw = lo + (hi - lo) * waist
    S = f.S
    return [f.st(S(m, yt).end(a + inset, yt - h * (term - 0.01)), s * 0.98, t),
            f.st(S(m, yt).H(b - inset, (yt + yw) / 2).V(m + 4, yw).L(m - neck, yw), s, t),
            f.st(S(m - 40, yw).L(m, yw).H(b, (yw + yb) / 2).V(m - 2, yb).end(a + 2, yb + h * term), s, t)]


def wye(f, w, h, fork, s):
    """Two arms on a stem, trimmed so no arm shows past the stem's sides."""
    m, e = w / 2, s * 0.56
    lo = fork - 130
    dx = (m - s * 0.08 - e) / (h - fork)
    left = f.dg(m - s * 0.08 + dx * 130, lo, e, h, s * f.v, s)
    right = f.dg(m + s * 0.08 - dx * 130, lo, w - e, h, s * f.v, s)
    far = 3000
    return [clip(left, rect(-far, 0, m + s / 2, h)), clip(right, rect(m - s / 2, 0, far, h)), f.vb(m - s / 2, 0, fork, s)]


def flipA(f, w, s, h=C):
    m, e, o = w / 2, s * 0.56, s * 0.10
    return [f.dg(e, 0, m - o, h, s, s * f.v), f.dg(w - e, 0, m + o, h, s, s * f.v)]


def figures(f):
    s, g, S = f.s * 1.02, f.g, f.S
    t = f.t * 1.01
    T = f.tech
    st = lambda sk, a=None, b=None: f.st(sk, a or s, b or t)
    w = 492 + g * 0.62
    f.tab = 604 + g * 0.55
    f.figw = w
    a, b, yt, yb, m = s / 2, w - s / 2, C + OV - t / 2, -OV + t / 2, w / 2
    h = yt - yb
    p = lambda ch, *sh, **kw: f.put(ch, *sh, zone="C", adv=f.tab, **kw)
    zero = f.ring(4, -OV, w - 4, C + OV, s, t, k=0.62 if not T else 0.76)
    slash = clip(f.dg(m - w * 0.30, 168, m + w * 0.30, C - 168, s * 0.66), rect(s * 0.6, 0, w - s * 0.6, C))
    if T:
        p("0", zero, slash)
    else:
        p("0", zero)
    f.put("0.zero", zero, slash, zone="C", adv=f.tab)
    # 1: the flag's upper edge starts at the stem's corner, so the head is one clean point
    ox = 262 + g * 0.3
    xl, fl = ox - s / 2, ox - s / 2 - 142 - g * 0.12
    k = 0.70
    drop = t * math.hypot(1, k)
    one = [f.vb(xl, 0, C, s), poly((xl + s * 0.3, C), (xl, C), (fl, C - (xl - fl) * k), (fl, C - (xl - fl) * k - drop), (xl, C - drop), (xl + s * 0.3, C - drop))]
    if T:
        one.append(f.hb(ox - 170 - g * 0.2, ox + 170 + g * 0.2, t / 2, t))
    p("1", one)
    # 2: the neck runs into the corner of the base
    br = yt - h * 0.275
    x0, x1 = 8, w - 6
    way = (0.66, 0.75)
    half = math.hypot(s * way[1], t * way[0]) / 2
    # its upper edge comes down to the base's own left edge, a little above the bar
    aim = (x0 + s * 0.60, t * 1.12 - half * way[0] + (s * 0.60 - half * way[1]) * way[1] / way[0])
    two = S(m, yt).H(b - 8, br).C(b - 8, br - h * 0.20, aim[0] + way[0] * 215, aim[1] + way[1] * 215, *aim).L(aim[0] - way[0] * 90, aim[1] - way[1] * 90)
    p("2", st(S(m, yt).end(a + 14, yt - h * 0.215), s * 0.98),
      clip(st(two), rect(x0, t * 0.5, w + 90, C + 50)), f.hb(x0, x1, t / 2, t))
    p("3", three(f, w, -OV, C + OV, s, t))
    # 4: a triangle on a stem; the diagonal's outer edge starts at the bar's corner
    fx = w - 92 - s * 0.5 - g * 0.05
    by = 172 - g * 0.10
    dw = s * (0.96 - max(g, 0) * 0.0018)
    low, tip = by + t / 2, fx - s / 2 - s * 0.10
    n = dw * math.hypot(tip + f.slant * (C - low), C - low) / (C - low)
    p("4", f.vb(fx - s / 2, 0, C, s), f.hb(0, w + 8, by, t),
      clip(poly((0, low - 1), (n, low - 1), (tip + n, C), (tip, C)), rect(-900, 0, fx, C)))
    # 5: flag, stem and a bowl that leaves the stem as it does in b
    xs, lean = 44 - g * 0.10, 18
    crown = C * 0.655 - t * 0.5 + g * 0.05
    level = crown + t / 2 - 66
    side = xs + s * 0.98 - lean
    neck, foot = f.spring(side, level + f.step, m + 8, crown, 1, 1, s, t, ahead=(b - m - 8, (crown - yb) / 2))
    sk = S(m + 8, crown).H(b, (crown + yb) / 2).V(m - 4, yb).end(a + 4, yb + h * 0.200)
    p("5", poly((xs, C), (xs + s * 0.98, C), (side, foot), (xs - lean, foot)), f.hb(xs, w - 30, C - t / 2, t), neck, st(sk))
    # 6 and 9: a round bowl against the back of a 0, which turns over it and opens
    top6 = C * 0.628 + g * 0.16
    r6 = (top6 - OV) / 2
    bowl6 = union(st(S(a + 2, r6).V(m, top6 - t / 2).H(b - 2, r6).V(m, yb).H(a + 2, r6)))
    back = S(a + 2, r6).L(a + 2, C * 0.49).V(m + 4, yt, k=0.62 if not T else 0.76, k2=0.62 if not T else 0.74)    # the back of the 0
    over = st(back.end(b - 6, yt - h * 0.215))
    ring = [bowl6, minus(over, counter(bowl6))]    # the turn stays out of the bowl, whose counter is one clean oval
    p("6", ring)
    p("9", turn(union(ring), w, C))
    p("7", f.hb(4, w - 6, C - t / 2, t), f.zed(96 - g * 0.3, w - 6, 0, C - t * 0.98, s))
    ym = C * 0.525
    p("8", f.ring(26, ym - t * 0.5, w - 26, C + OV, s * 0.98, t * 0.97), f.ring(2, -OV, w - 2, ym + t * 0.47, s, t))
