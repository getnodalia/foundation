"""Basic Latin letters and figures."""
from face import A, C, D, OV, X
from geom import affine, clip, minus, mirror, poly, rect, shift, turn, union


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
    p("m", f.vb(0, 0, X), f.arch(0, mw), f.arch(mw - s, mw))
    rw = 292 + g * 0.55
    yc = X + ov - t / 2
    p("r", f.vb(0, 0, X), st(S(s / 2, yc - 205, f.j).V(rw - 66, yc, 1, k=0.62).L(rw, yc)))
    f.ring_o = lambda w=ow: f.ring(0, -OV, w, X + OV)
    p("o", f.ring_o())
    # c and e: the ring opened by flat horizontal cuts
    def cee(w, hi=X + OV, lo=-OV, cut=None, s=s, t=t):
        a, b, yt, yb = s / 2, w - s / 2, hi - t / 2, lo + t / 2
        m, c, h = w * 0.515, (yt + yb) / 2, yt - yb
        q = cut or h * 0.29
        return union(st(S(m, yt).H(b - w * 0.02, yt - q, **f.tk), s * 0.98, t),
                     st(S(m, yt).H(a, c).V(m, yb).H(b - w * 0.02, yb + q, **f.tk), s, t))
    f.cee = cee
    cw = ow - 46
    p("c", cee(cw))
    ew = ow - 8
    bar = X * 0.505
    a, b, yt, yb = s / 2, ew - s / 2, X + OV - t / 2, -OV + t / 2
    m = ew / 2
    tb = t * 0.95
    p("e", st(S(b, bar - tb / 2).L(b, bar).V(m, yt).H(a, (yt + yb) / 2).V(m + 8, yb).H(b - 16, yb + 118 - g * 0.10, **f.tk)),
      f.hb(s * 0.5, ew - s * 0.5, bar, tb))
    p("b", f.vb(0, 0, A), f.bowl(0, bw, ov=ov))
    p("p", f.vb(0, D, X), f.bowl(0, bw, ov=ov))
    p("d", mirror(union(f.vb(0, 0, A), mirror_bowl(f, bw, ov)), bw))
    p("q", mirror(union(f.vb(0, D, X), mirror_bowl(f, bw, ov)), bw))
    bx = bw - s / 2
    hook = S(bx, X).L(bx, D + 178).V(bx - 176, D + t / 2, k=0.60).L(48, D + t / 2)
    p("g", mirror(mirror_bowl(f, bw, ov), bw), st(hook), f.vb(bw - s, 0, X))
    # a: two storeys as in the wordmark; one storey in the italic
    if it:
        p("a", mirror(union(f.vb(0, 0, X), mirror_bowl(f, bw, ov)), bw))
    else:
        aw = 442 + g * 0.80
        a, b, yt, yb = s / 2, aw - s / 2, X + OV - t / 2, -OV + t / 2
        m = aw * 0.49
        by = 308 + g * 0.10
        top = S(m, yt).H(b, yt - 168).L(b, 0)
        ter = S(m, yt).H(a + 26, yt - 116 - g * 0.06, **f.tk)
        yl = (by + yb) / 2
        low = S(b, by).L(m + 10, by).H(a, yl).V(m - 14, yb, 1).H(b, yb + 172, f.j, k=0.60)
        p("a", st(top), st(ter, s * 0.98), st(low, s, t * 0.97))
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
    tail = (m - 98, D, vw - e, X)
    p("y", f.dg(*tail, s * 0.98, s), clip(f.dg(m - s * 0.10, -40, e, X, s * f.v, s), union(f.half(*tail, right=False))))
    zw = 420 + g * 0.70
    p("z", f.hb(0, zw, X - t / 2), f.hb(0, zw, t / 2), f.zed(0, zw, t * 0.98, X - t * 0.98, s * 0.98))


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
    p("Q", O(), st(S(ow * 0.565, 192).L(ow - s * 0.42, -14), s * 0.96, s * 0.96))
    a, b, yt, yb = s / 2, ow - s / 2, C + OV - t / 2, -OV + t / 2
    m, c, h = ow * 0.51, C / 2, yt - yb
    cut = h * 0.262
    top = st(S(m, yt).H(b - 14, yt - cut, **f.tk), s * 0.98)
    p("C", top, st(S(m, yt).H(a, c).V(m, yb).H(b - 14, yb + cut, **f.tk)), lsb=None)
    gy = C * 0.455
    p("G", top, st(S(m, yt).H(a, c).V(m, yb).H(b, yb + h * 0.36, **f.tk).L(b, gy + t / 2)), H(ow * 0.53, ow - s / 2, gy))
    dee = lambda w, y0, y1: deep(f, w, y0, y1, s, t)
    p("D", V(0), dee(612 * q + g * 0.8, 0, C))
    p("P", V(0), dee(508 + g * 0.88, C * 0.402, C))
    split = C * 0.515
    p("B", V(0), dee(492 + g * 0.88, split - t / 2, C), dee(528 + g * 0.90, 0, split + t / 2))
    rw = 520 + g * 0.92
    p("R", V(0), dee(rw - 6, C * 0.412, C), f.dg(rw - s * 0.46, 0, rw * 0.50, C * 0.45, s * 1.0))
    jw = 404 + g * 0.85
    b = jw - s / 2
    p("J", st(S(b, C).L(b, 212).V(jw * 0.485, yb).H(s / 2, yb + 172, **f.tk)))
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
    return [f.st(S(m, yt).H(a + inset, yt - h * (term - 0.01), **f.tk), s * 0.98, t),
            f.st(S(m, yt).H(b - inset, (yt + yw) / 2).V(m + 4, yw).L(m - neck, yw), s, t),
            f.st(S(m - 40, yw).L(m, yw).H(b, (yw + yb) / 2).V(m - 2, yb).H(a + 2, yb + h * term, **f.tk), s, t)]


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
    ox = 252 + g * 0.3
    one = [f.vb(ox - s / 2, 0, C, s), clip(st(S(ox - 176 - g * 0.25, C - 176).L(ox + 8, C - t * 0.44), s, t), rect(-200, 0, ox, C))]
    if T:
        one.append(f.hb(ox - 170 - g * 0.2, ox + 170 + g * 0.2, t / 2, t))
    p("1", one)
    br = yt - h * 0.268
    two = S(m, yt).H(b - 10, br).C(b - 10, br - 150, a + 118, 214, a + 14, t * 0.55)
    p("2", st(S(m, yt).H(a + 14, yt - h * 0.225, **f.tk), s * 0.98),
      clip(st(two), rect(6, 0, w + 50, C + 50)), f.hb(6, w - 8, t / 2, t))
    p("3", three(f, w, -OV, C + OV, s, t))
    fx = w - 96 - s * 0.5 - g * 0.15
    by = 176 - g * 0.05
    dx0, dx1 = s * 0.62, fx - s * 0.62
    p("4", f.vb(fx - s / 2, 0, C, s), f.hb(0, w + 6, by, t), f.dg(dx0, by, dx1 + s * 0.35, C, s * (0.96 - g * 0.0012), s * (0.95 - g * 0.0022)))
    fl = a + 36
    p("5", minus([f.hb(fl - s * 0.46, w - 34, C - t / 2, t), f.dg(fl - 14, 340, fl + 6, C, s * 0.96),
      st(S(fl - 10, 372, 0.9).C(fl + 40, 424, m - 60, 456 - t * 0.02, m, 456 - t * 0.02, w=1).H(b, 226).V(m - 6, yb).H(a + 2, yb + h * 0.205, **f.tk))], rect(-200, 250, fl + s * 0.7, 356)))
    top6 = 462 + g * 0.22
    six = [f.ring(2, -OV, w - 2, top6, s, t),
           st(S(a + 2, top6 * 0.48).V(m + 26, yt, k=0.72, k2=0.52).H(b - 14, yt - h * 0.178 - g * 0.05, **f.tk))]
    p("6", six)
    p("9", turn(union([f.ring(2, -OV, w - 2, top6, s, t),
           st(S(a + 2, top6 * 0.48).V(m + 26, yt, k=0.72, k2=0.52).H(b - 14, yt - h * 0.178 - g * 0.05, **f.tk))]), w, C))
    p("7", f.hb(4, w - 6, C - t / 2, t), f.zed(104 - g * 0.3, w - 6, 0, C - t * 0.98, s))
    ym = C * 0.525
    p("8", f.ring(26, ym - t * 0.5, w - 26, C + OV, s * 0.98, t * 0.97), f.ring(2, -OV, w - 2, ym + t * 0.47, s, t))
