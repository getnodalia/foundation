"""Extended Latin letters, Cyrillic and Greek."""
from face import A, C, D, OV, X
from geom import clip, halfcut, minus, mirror, poly, rect, shift, turn, union
from latin import deep, ex, flipA, kay, mirror_bowl, three


def latin_more(f):
    s, t, g, S, st, p, G = f.s, f.t, f.g, f.S, f.st, f.put, f.G
    T, it = f.tech, f.slant > 0
    sc, tc = f.sc, f.tc
    up = lambda ch, *sh, **kw: p(ch, *sh, zone="C", **kw)
    yt, yb = X + OV - t / 2, -OV + t / 2
    # ae and oe: the second letter is an e whose left side serves as the shared stem
    ew = f.ow - 26
    def e_at(x):
        G0 = G["e"].shape
        return shift(G0, x)
    # the two-storey a, in the italic too, or it would read as oe
    p("æ", f.a_round, e_at(442 + g * 0.80 - s))
    p("œ", f.ring_o(f.ow - 16), e_at(f.ow - 16 - s))
    ow, mid = f.Ow, C * 0.512
    aew = 860 + g * 1.4
    x1 = aew * 0.47
    up("Æ", f.vb(x1, 0, C, sc), f.hb(x1, aew, C - tc / 2, tc), f.hb(x1, aew - 34, mid, tc), f.hb(x1, aew, tc / 2, tc),
       clip(f.dg(sc * 0.56, 0, x1 + sc * 0.5, C, sc), rect(-200, 0, x1 + sc, C)), f.hb(aew * 0.17, x1 + 10, C * 0.262, tc))
    oew = ow * 0.52 + 440 + g
    x1 = ow * 0.52
    half = clip(f.Oring(ow), rect(-50, -50, x1 + sc, C + 50))
    up("Œ", half, f.vb(x1, 0, C, sc), f.hb(ow * 0.5, oew, C + 0 - tc / 2, tc), f.hb(x1, oew - 34, mid, tc), f.hb(ow * 0.5, oew, tc / 2, tc))
    # eszett and beta share the double-bowled shape
    def sz(w, base, s, t, closed=False, top=A):
        a, b, hi = s / 2, w - s / 2, top - t / 2 + 6
        m, wa = w * 0.49, top * 0.545
        out = [st(S(a, base).L(a, hi - 190).V(m, hi).H(b - 34 - g * 0.05, (hi + wa) / 2).V(m + 6, wa).L(m - 40 + max(g, 0) * 0.42, wa), s, t)]
        low = S(m - 30, wa).L(m + 6, wa).H(b, (wa + yb) / 2).V(m + (0 if closed else -6), yb)
        out.append(st(low.H(a, yb + 170, f.j) if closed else low.L(m - 62 + max(g, 0) * 0.52, yb), s, t))
        return out
    p("ß", sz(486 + g * 0.8, 0, s, t))
    p("β", sz(490 + g * 0.8, D, s, t, closed=True))
    zw = 590 + g
    dx0, dx1, wy = zw * 0.50 - g * 0.1, zw - 116 - g * 0.35, C * 0.555
    up("ẞ", st(S(sc / 2, 0).L(sc / 2, C - 240).V(sc / 2 + 230, C + OV - tc / 2).L(dx1, C + OV - tc / 2), sc, tc),
       f.dg(dx0, wy - tc / 2, dx1, C + OV, sc * 0.92, sc * 0.96),
       st(S(dx0, wy).L(zw * 0.58, wy).H(zw - sc / 2, C * 0.275).V(zw * 0.58, tc / 2 - OV).L(zw * 0.42, tc / 2 - OV), sc, tc))
    p("þ", f.vb(0, D, A), f.bowl(0, f.bw))
    up("Þ", f.vb(0, 0, C, sc), shift(deep(f, 508 + g * 0.88, C * 0.215, C * 0.80, sc, tc)))
    # eth: a ring with a leaning ascender
    w = f.ow - 6
    b = w - s / 2
    lean = lambda x: 604 + (x - w * 0.5) * 0.30
    x0, x1, h = w * 0.13, w * 0.86, t * 0.45
    p("ð", f.ring(0, -OV, w, 470 + g * 0.12), clip(st(S(b, 228).C(b, 420 if not T else 505, w * 0.66, 610, w * 0.20, A + 60)), rect(-99, 0, 999, A)),
      poly((x0, lean(x0) - h), (x0, lean(x0) + h), (x1, lean(x1) + h), (x1, lean(x1) - h)))
    bar = lambda x0, x1, y, tt=None: f.hb(x0, x1, y, (tt or t) * 0.88)
    p("đ", G["d"].shape, bar(f.bw * 0.42, f.bw + 62, A - 104))
    up("Đ", G["D"].shape, bar(-62, 300, C * 0.512, tc)); up("Ð", G["Đ"].shape)
    p("ħ", G["h"].shape, bar(-62, 238, A - 104))
    up("Ħ", G["H"].shape, bar(-52, f.hw + 52, C - 172, tc))
    slash = lambda x0, y0, x1, y1, w: poly((x0, y0 - w / 2), (x1, y1 - w / 2), (x1, y1 + w / 2), (x0, y0 + w / 2))
    lx = s / 2 if not T else (318 + g * 0.65) * 0.40
    p("ł", G["l"].shape, slash(lx - 124, 316, lx + 124, 470, t * 0.98))
    up("Ł", G["L"].shape, slash(-78, 262, 262 + g * 0.3, 456, tc * 0.96))
    p("ŧ", G["t"].shape, bar(-6, 74 + s + 120, 262))
    up("Ŧ", G["T"].shape, bar(110, 446 + g * 0.8, 330, tc))
    hook = lambda b, sc_, tc_: st(S(b, 260).L(b, D + 150).V(b - 122, D + tc_ / 2).L(b - 150, D + tc_ / 2), sc_, tc_)
    p("ŋ", G["n"].shape, hook(f.nw - s / 2, s, t))
    up("Ŋ", G["N"].shape, hook(580 + g * 0.95 - sc / 2, sc, tc))
    p("ø", f.ring_o(), f.dg(f.ow * 0.16, -52, f.ow * 0.84, X + 52, s * 0.72))
    up("Ø", f.Oring(), f.dg(ow * 0.17, -52, ow * 0.83, C + 52, sc * 0.70))
    # schwa
    e = G["e"].shape
    w = f.ow - 8
    p("ə", turn(e, w, X))
    m, a, b = ow * 0.49, sc / 2, ow - sc / 2
    hy, ly = C + OV - tc / 2, -OV + tc / 2
    up("Ə", st(S(m, hy).end(a + 14, hy - (hy - ly) * 0.24), sc * 0.98, tc),
       st(S(m, hy).H(b, C / 2).V(m, ly).H(a, C * 0.47).L(a, C * 0.47 + 1), sc, tc), f.hb(sc * 0.5, ow - sc * 0.5, C * 0.47, tc))
    kx = 452 + g * 0.88
    p("ĸ", kay(f, kx, X, X, s))
    # horn letters
    def horn(x, y, s, t):
        return st(S(x - 34, y).L(x, y).H(x + 74, y + 108), s * 0.74, t * 0.80)
    p("ơ", f.ring_o(), horn(f.ow * 0.80, X - t * 0.72, s, t))
    p("ư", G["u"].shape, horn(f.nw - s * 0.30, X - t * 0.40, s, t))
    up("Ơ", f.Oring(), horn(ow * 0.84, C - 76, sc, tc))
    up("Ư", G["U"].shape, horn(556 + g * 0.9 - sc * 0.3, C - tc * 0.40, sc, tc))


def cyrillic(f):
    p, G = f.put, f.G
    same = {"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "ѕ": "s", "і": "i", "ј": "j",
            "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T",
            "Х": "X", "Ѕ": "S", "І": "I", "Ј": "J"}
    for c, l in same.items():
        g_ = G[l]
        p(c, g_.shape, zone=g_.zone)
    cyr(f, False)
    cyr(f, True)


def cyr(f, cap):
    g, S, G, T = f.g, f.S, f.G, f.tech
    s, t, H = (f.sc, f.tc, C) if cap else (f.s, f.t, X)
    st = lambda sk, a=None, b=None: f.st(sk, a or s, b or t)
    n = lambda c: c.upper() if cap else c
    def p(ch, *sh):
        f.put(n(ch), *sh, zone="C" if cap else "x")
    V = lambda x, y0=0, y1=H: f.vb(x, y0, y1, s)
    B = lambda x0, x1, y: f.hb(x0, x1, y, t)
    W = (lambda lo, up: (up + g * 0.9) if cap else (lo + g * 0.85))
    ft = -150 if cap else -132          # how far the feet of д ц щ reach
    mid = H * 0.512
    hw = f.hw if cap else 462 + g * 0.84
    if not cap:
        ym = X * 0.515
        p("в", V(0), deep(f, 420 + g * 0.82, ym - t / 2, X, s, t), deep(f, 450 + g * 0.84, 0, ym + t / 2, s, t))
        p("к", kay(f, 446 + g * 0.88, X, X, s))
        p("м", V(0), V(610 + g * 1.1 - s), f.dg((610 + g * 1.1) / 2 - s * 0.08, 60, s * 0.60, X, s * f.v, s * 0.97),
          f.dg((610 + g * 1.1) / 2 + s * 0.08, 60, 610 + g * 1.1 - s * 0.60, X, s * f.v, s * 0.97))
        p("н", V(0), V(hw - s), B(0, hw, mid))
        tw = 450 + g * 0.8
        p("т", V(tw / 2 - s / 2), B(0, tw, X - t / 2))
    gw = W(364, 430)
    p("г", V(0), B(0, gw, H - t / 2))
    p("ґ", V(0), B(0, gw, H - t / 2), V(gw - s, H - t, H + (120 if cap else 104)))
    # б: a tall letter in both cases
    if cap:
        p("б", V(0), B(0, 462 + g, C - t / 2), deep(f, 510 + g * 0.9, 0, C * 0.585, s, t))
        up_w = 596 + g * 0.8
        o = s * 0.10
        tail = (up_w / 2 - 78, 0, up_w - s * 0.56, C)
        # У: right stroke runs to the baseline with a short curved foot
        p("у", f.dg(up_w * 0.36, 0, up_w - s * 0.56, C, s * 0.98, s),
          clip(f.dg(up_w * 0.52, C * 0.22, s * 0.56, C, s * f.v, s), f.half(up_w * 0.36, 0, up_w - s * 0.56, C, right=False)))
    else:
        w = f.ow - 4
        a, b = s / 2, w - s / 2
        p("б", f.ring(0, -OV, w, 500 + g * 0.1),
          st(S(a, 245).C(a, 520, w * 0.20, A - 112 - t * 0.5, w * 0.52, A - 88 - t * 0.5).C(w * 0.74, A - 72 - t * 0.5, w * 0.84, A - 50, w * 0.86, A + 14)))
    # д
    dw = W(500, 628)
    in0, in1 = dw * 0.145, dw - dw * 0.125
    x0, x1 = in0 - s * 0.10, in0 + (70 if not cap else 92) - s * 0.09
    leg = 2 * halfcut(x0, 0, x1, H, s * 0.98, f.slant)
    dl = [poly((x0, t * 0.5), (x0 + leg, t * 0.5), (x1 + leg, H), (x1, H)), V(in1 - s), B(x1, in1, H - t / 2)]
    p("д", dl, B(0, dw, t / 2), V(0, ft, t), V(dw - s, ft, t))
    # л: the left leg runs down and turns out on the baseline
    lw = W(470, 578)
    lx = lw * 0.30
    p("л", V(lw - s), B(lx - s * 0.36, lw, H - t / 2),
      st(S(0, t / 2).L(20, t / 2).C(lx * 0.72, t / 2, lx - 10, H * 0.18, lx, H * 0.52).C(lx + 4, H * 0.68, lx + 10, H * 0.8, lx + 12, H)))
    f.el = lw
    # ж: a stem with a k on each side
    zw = W(716, 896) + g * 0.5
    side = zw / 2 + s / 2
    k_ = kay(f, side, H, H, s)[1:]
    sl, f.slant = f.slant, -f.slant
    k2 = kay(f, side, H, H, s)[1:]
    f.slant = sl
    p("ж", V(zw / 2 - s / 2), shift(union(k_), zw / 2 - s / 2), mirror(shift(union(k2), zw / 2 - s / 2), zw))
    p("з", three(f, W(418, 494), -OV, H + OV, s, t, waist=0.525, inset=16, term=0.225, neck=56 if not cap else 70))
    iw = hw if cap else 470 + g * 0.85
    p("и", V(0), V(iw - s), f.dg(s * 0.62, 0, iw - s * 0.62, H, s * 0.98))
    p("п", V(0), V(hw - s), B(0, hw, H - t / 2))
    # ф
    fw = W(716, 800) + g * 0.35
    if cap:
        p("ф", f.ring(0, C * 0.115, fw, C * 0.885, s, t), V(fw / 2 - s / 2, 0, C))
    else:
        fw = 740 + g * 0.95
        p("ф", V(fw / 2 - s / 2, D, A), f.ring(0, -OV, fw / 2 + s * 0.5, X + OV, s * 0.97), f.ring(fw / 2 - s * 0.5, -OV, fw, X + OV, s * 0.97))
    foot = s * 0.80
    p("ц", V(0), V(hw - s), B(0, hw + foot, t / 2), V(hw + foot - s, ft, t))
    p("џ", V(0), V(hw - s), B(0, hw, t / 2), V(hw / 2 - s / 2, ft, t))
    cw = W(440, 520)
    cy = H * 0.40
    p("ч", V(cw - s), st(S(s / 2, H).L(s / 2, cy + 168).V(s / 2 + 178, cy).L(cw - s / 2, cy)))
    sw = W(676, 812) + g * 0.35
    p("ш", V(0), V(sw / 2 - s / 2), V(sw - s), B(0, sw, t / 2))
    p("щ", G[n("ш")].shape, B(0, sw + foot, t / 2), V(sw + foot - s, ft, t))
    # signs: soft, hard, yery and the ligatures built with them
    bh = H * (0.60 + max(g, 0) * 0.0008 if not cap else 0.585)
    bw = W(424, 500)
    soft = union(V(0), deep(f, bw, 0, bh, s, t))
    p("ь", soft)
    hx = 118 if not cap else 146
    p("ъ", shift(soft, hx), B(0, hx + s * 0.5, H - t / 2))
    yw = bw - 14 + (118 if not cap else 142) + s * 0.92
    p("ы", V(0), deep(f, bw - 14, 0, bh, s, t), V(yw - s))
    ligb = shift(union(deep(f, bw - 6, 0, bh, s, t)), 0)
    p("љ", G[n("л")].shape, shift(ligb, lw - s))
    p("њ", V(0), V(hw - s), B(0, hw, bh - t / 2), shift(ligb, hw - s))
    # є э
    ew = (f.Ow - 34) if cap else (f.ow - 60)
    a, b, yt, yb = s / 2, ew - s / 2, H + OV - t / 2, -OV + t / 2
    m, c, q = ew * 0.51, H / 2, (yt - yb) * (0.262 if cap else 0.29)
    def eps(f):
        return union(f.st(S(m, yt).end(b - ew * 0.02, yt - q), s * 0.98, t),
                     f.st(S(m, yt).H(a, c).V(m, yb).end(b - ew * 0.02, yb + q), s, t), f.hb(a, ew * 0.70, mid - 4, t))
    p("є", eps(f))
    f.slant = -f.slant
    r = eps(f)
    f.slant = -f.slant
    p("э", mirror(r, ew))
    # ю
    ro = (f.Ow - 60) if cap else (f.ow - 44)
    gx = 136 if not cap else 170
    p("ю", V(0), B(0, s + gx + 0, mid), f.ring(s + gx - s * 0.5, -OV, s + gx - s * 0.5 + ro, H + OV, s, t))
    # я
    rw = W(446, 520)
    f.slant = -f.slant
    ya = [f.vb(0, 0, H, s), deep(f, rw - 4, H * 0.40, H, s, t), f.dg(rw - s * 0.50, 0, rw * 0.50, H * 0.44, s)]
    f.slant = -f.slant
    p("я", mirror(union(ya), rw))
    # ђ ћ
    if cap:
        tw = 560 + g * 0.8
        x0 = tw * 0.24
        w = 700 + g - x0
        b = x0 + w - s / 2
        yc = C * 0.575
        body = [f.hb(0, tw, C - t / 2, t), f.vb(x0, 0, C, s)]
        p("ћ", body, st(S(x0 + s / 2, yc).L(b - 200, yc).H(b, yc - 200).L(b, 0)))
        p("ђ", body, st(S(x0 + s / 2, yc).L(b - 200, yc).H(b, yc - 200).L(b, 190).V(b - 170, t / 2).L(b - 206, t / 2)))
    else:
        bar = f.hb(-62, 238, A - 104, t * 0.88)
        p("ћ", G["h"].shape, bar)
        b = f.nw - s / 2
        p("ђ", G["h"].shape, bar, st(S(b, 260).L(b, D + 150).V(b - 122, D + t / 2).L(b - 150, D + t / 2)))


def greek(f):
    s, t, g, S, st, p, G = f.s, f.t, f.g, f.S, f.st, f.put, f.G
    T = f.tech
    for c, l in {"ο": "o", "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N",
                 "Ο": "O", "Ρ": "P", "Τ": "T", "Υ": "Y", "Χ": "X", "ν": "v"}.items():
        p(c, G[l].shape, zone=G[l].zone)
    yt, yb = X + OV - t / 2, -OV + t / 2
    bw, nw, ow = f.bw, f.nw, f.ow
    b = bw - s / 2
    tail = lambda x, y=X: st(S(x, y).L(x, 124).V(x + 96, t / 2).L(x + 118 + g * 0.2, t / 2))
    p("α", mirror(mirror_bowl(f, bw, OV), bw), tail(b))
    vw = f.vw - 6
    m, e = vw / 2, s * 0.56
    gl = m - s / 2 + halfcut(m, 0, e, X, s * f.v, f.slant)
    gr = m + s / 2 - halfcut(m, 0, vw - e, X, s * f.v, f.slant)
    p("γ", clip(f.dg(gl, 0, e, X, s * f.v, s), rect(-99, 0, 999, X)), f.dg(gr, 0, vw - e, X, s * f.v, s), f.vb(m - s / 2, D, 0))
    w = ow - 6
    b = w - s / 2
    hi = A - t / 2 + 4
    p("δ", f.ring(0, -OV, w, 486 + g * 0.12),
      st(S(w - 58, hi).L(w * 0.42, hi).C(w * 0.10, hi, w * 0.08, 612, w * 0.36, 530).C(w * 0.74, 420, b, 380, b, 236)))
    eps = lambda: three(f, 424 + g * 0.72, -OV, X + OV, s, t, waist=0.525, inset=16, term=0.225, neck=56)
    f.slant = -f.slant
    r = union(eps())
    f.slant = -f.slant
    p("ε", mirror(r, 424 + g * 0.72))
    # zeta, xi, final sigma: they end in the same small hook
    zw = 410 + g * 0.7
    a = s / 2
    end = lambda sk, w: sk.H(w - s / 2 - 8, -92).V(w - s / 2 - 150, D + 14).L(w - s / 2 - 230, D + 14)
    k = 0.45    # past the top, for the clip to cut
    p("ζ", f.hb(30, zw - 60 - g * .3, A - t / 2), clip(st(end(S(zw - 14 + k * (zw * 0.58 - 14), A + 26 + k * (A - 534)).L(zw - 14, A + 26).C(zw * 0.42, 560, a, 420, a, 236).V(zw * 0.52, t / 2).L(zw * 0.58, t / 2), zw)), rect(-99, D - 99, 999, A)))
    ym = 412
    p("ξ", f.hb(zw * 0.62 - 1, zw - 10, A - t / 2),
      st(S(zw * 0.62, A - t / 2).H(a + 18, 584).V(zw * 0.52, ym).L(zw - 52, ym)),
      st(end(S(zw * 0.58, ym).L(zw * 0.52, ym).H(a, 226).V(zw * 0.52, t / 2).L(zw * 0.60, t / 2), zw)))
    cw = ow - 66
    q = (yt - yb) * 0.29
    p("ς", st(S(cw * 0.515, yt).end(cw - s / 2 - 8, yt - q), s * 0.98),
      st(end(S(cw * 0.515, yt).H(a, 250).V(cw * 0.52, t / 2).L(cw * 0.58, t / 2), cw - 14)))
    p("η", f.vb(0, 0, X), f.arch(0, nw), f.vb(nw - s, D, 200))
    th = 470 + g * 0.72
    p("θ", f.ring(0, -OV, th, A + OV, k=0.62 if not T else 0.76), f.hb(a, th - a, A * 0.505, t * 0.95))
    p("ι", tail(a))
    p("κ", G["к"].shape)
    lw = 480 + g * 0.72
    long = (lw - s * 0.56, 0, s * 0.60, A)
    p("λ", f.dg(*long, s, s), clip(f.dg(s * 0.56, 0, lw * 0.50, X * 0.82, s, s * f.v), f.half(long[0], 0, long[2], A, right=False)))
    mu = [G["u"].shape, f.vb(0, D, 220)]
    p("μ", mu); p("µ", mu)
    pw = 540 + g * 0.9
    p("π", f.hb(0, pw, X - t / 2), f.vb(82 - g * 0.1, 0, X), f.vb(pw - s - 82 + g * 0.1, 0, X))
    p("ρ", f.vb(0, D, X / 2), f.ring(0, -OV, bw, X + OV))
    p("σ", f.ring(0, -OV, ow, X), f.hb(ow / 2, ow + 48, X - t / 2))
    tw = 420 + g * 0.8
    p("τ", f.hb(0, tw, X - t / 2), tail(tw * 0.44))
    uw = nw + 4
    b = uw - s / 2
    p("υ", st(S(a, X).L(a, 226).V(uw / 2, yb).H(b, 226).L(b, X)))
    p("φ", G["ф"].shape)
    xw = 474 + g * 0.75
    p("χ", f.dg(s * 0.57, D, xw - s * 0.57, X), f.dg(xw - s * 0.57, D, s * 0.57, X))
    psw = 640 + g * 0.95
    p("ψ", st(S(a, X).L(a, 236).V(psw / 2, yb).H(psw - a, 236).L(psw - a, X)), f.vb(psw / 2 - s / 2, D, A))
    ww = 720 + g * 1.3
    top = rect(-99, -99, ww + 99, X)
    p("ω", clip([st(S(a + 62, X + 40).C(a + 16, X - 110, a, 350, a, 236).V(ww * 0.265, yb).H(ww / 2, 200).L(ww / 2, 330)),
                 st(S(ww - a - 62, X + 40).C(ww - a - 16, X - 110, ww - a, 350, ww - a, 236).V(ww * 0.735, yb).H(ww / 2, 200))], top))
    # capitals
    s, t = f.sc, f.tc
    u = lambda ch, *sh: p(ch, *sh, zone="C")
    u("Γ", G["Г"].shape)
    dw = 660 + g * 0.8
    outer = f.vee(0, dw, C, s)
    tri = [flipA(f, dw, s), f.hb(s * 0.55, dw - s * 0.55, t / 2, t)]
    u("Δ", tri); u("∆", tri)
    u("Θ", f.Oring(), f.hb(f.Ow * 0.27, f.Ow * 0.73, C / 2, t))
    u("Λ", flipA(f, 630 + g * 0.8, s))
    xw = 500 + g * 0.9
    u("Ξ", f.hb(0, xw, C - t / 2, t), f.hb(36, xw - 36, C / 2, t), f.hb(0, xw, t / 2, t))
    u("Π", G["П"].shape)
    sw = 520 + g * 0.9
    px = sw * 0.52
    lx, ym = px - s * 0.60, C * 0.51    # left edges run from the bars' corners to one point, right edges beside them to another
    lo, hi = 2 * halfcut(0, t, lx, ym, s, f.slant), 2 * halfcut(0, C - t, lx, ym, s, f.slant)
    ka, kb = lx / (ym - t), lx / (C - t - ym)
    yr = (lo - hi - ka * t - kb * (C - t)) / -(ka + kb)
    rx = lo + ka * (yr - t)
    u("Σ", f.hb(0, sw, C - t / 2, t), f.hb(0, sw, t / 2, t),
      poly((0, t - 1), (lo - ka, t - 1), (rx, yr), (hi - kb, C - t + 1), (0, C - t + 1), (lx, ym)))
    u("Φ", G["Ф"].shape)
    pw = 720 + g
    u("Ψ", f.vb(pw / 2 - s / 2, 0, C, s), f.st(S(s / 2, C).L(s / 2, 430).V(pw / 2, 218).H(pw - s / 2, 430).L(pw - s / 2, C), s, t))
    w = 700 + g * 0.9
    ya = C + OV - t / 2
    fx = w * 0.345
    leg = f.st(S(fx, t * 0.5).C(fx - 34, t * 0.5 + 92, s / 2, 214, s / 2, 400).V(w / 2, ya).H(w - s / 2, 400).C(w - s / 2, 214, w - fx + 34, t * 0.5 + 92, w - fx, t * 0.5), s, t)
    toe = clip(leg, rect(-99, t - 2, w / 2, t)).bounds[2]    # each foot ends where the round lands on it
    heel = clip(leg, rect(w / 2, t - 2, w + 99, t)).bounds[0]
    om = [clip(leg, rect(-99, t - 1, w + 99, C + 99)), f.hb(16, toe, t / 2, t), f.hb(heel, w - 16, t / 2, t)]
    u("Ω", om); u("Ω", om)
