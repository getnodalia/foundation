"""Letters used as symbols: double-struck, script, Fraktur and Hebrew, and the ones that name units."""
import math

from face import A, C, D, OV, X, Face
from geom import Skel, affine, clip, minus, mirror, poly, rect, shift, union
import latin
from symbols import limb, line


def curve(pts, tension=.5):
    """A smooth centre line through the points; None starts a corner."""
    sk = Skel(*pts[0])
    n = len(pts)
    def tan(i):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        return ((b[0] - a[0]) * tension, (b[1] - a[1]) * tension)
    for i in range(n - 1):
        p, q = pts[i], pts[i + 1]
        d = math.dist(p, q)
        def leg(j):
            t = tan(j)
            m = math.hypot(*t) or 1
            return (t[0] / m * d / 3 * 1.06, t[1] / m * d / 3 * 1.06)
        u, v = leg(i), leg(i + 1)
        sk.C(p[0] + u[0], p[1] + u[1], q[0] - v[0], q[1] - v[1], *q)
    return sk


BLACKBOARD = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ"))


def blackboard(f):
    bold = max(f.g, 0)
    pen = min(f.s * .66, 84) * (1 if not f.tech else 1 / .97)
    h = Face(pen / 1.05, f.tech, f.slant)
    latin.lower(h); latin.upper(h)
    s, t = h.sc, h.tc
    gap = max(62 - bold * .06, 54)
    step = s + gap
    G = h.G

    def put(l, *sh, zone="s", side=66):
        f.put(BLACKBOARD[l], *sh, zone=zone, lsb=side, rsb=side if l not in "BCDGOPQRSU" else side - 20)
    second = [rect(-step, 0, -step + s, C), rect(-step, 0, 9, t), rect(-step, C - t, 9, C)]
    for l in "BDEFHKLPR":
        put(l, G[l].shape, second)
    post = [rect(0, 0, s, C), rect(step, 0, step + s, C), rect(0, 0, step + s, t), rect(0, C - t, step + s, C)]
    put("I", post)
    b = G["T"].shape.bounds
    put("T", shift(union(post), (b[2] - step - s) / 2, 0), rect(b[0], C - t, b[2], C))
    b = G["U"].shape.bounds
    put("U", G["U"].shape, clip(rect(step, 0, step + s, C), inside(G["U"].shape, C)), rect(0, C - t, step + s, C))
    b = G["J"].shape.bounds
    put("J", G["J"].shape, clip(rect(b[2] - s - step, 0, b[2] - step, C), union(rect(b[0], 260, b[2], C), hull(union(G["J"].shape, rect(b[0], 150, b[2], 260))))), rect(b[2] - step - s, C - t, b[2], C))
    for l in "CGOQ":
        b = G["O"].shape.bounds
        put(l, G[l].shape, clip(rect(step, -99, step + s, C + 99), hull(G["O"].shape)))
    # diagonals: the second line runs beside the first, closed at both ends
    def beside(x0, y0, x1, y1, d):
        return f.dg(x0 + d, y0, x1 + d, y1, s * .98)
    k = step * 1.12
    for l, w in (("A", 640), ("V", 640)):
        e = s * .56
        m = w / 2
        up = [f.dg(e, 0, m, C, s), f.dg(w - e, 0, m, C, s)]
        two = clip(beside(e, 0, m, C, k), half_plane((w - e, 0), (m, C), (0, 0)))
        base = rect(0, 0, e + k + s * .4, t)
        q = [up, two, clip(base, rect(e, 0, 999, C)), ]
        if l == "A":
            y = C * .26
            q.append(clip(rect(0, y - t / 2, w, y + t / 2), half_plane((e + k, 0), (m + k, C), (w, 0))))
            q[-1] = clip(q[-1], half_plane((w - e, 0), (m, C), (0, 0)))
            put(l, q, side=20)
        else:
            put(l, affine(union(q), d=-1, f=C), side=20)
    w, e = 900, s * .56
    a, b_, c = w * .28, w * .5, w * .72
    W = [f.dg(a, 0, e, C, s), f.dg(a, 0, b_, C, s), f.dg(c, 0, b_, C, s), f.dg(c, 0, w - e, C, s),
         clip(f.dg(a + k, 0, e + k, C, s), half_plane((a, 0), (b_, C), (0, C))), rect(e, C - t, e + k, C)]
    put("W", W, side=20)
    m = 700
    hd = lambda x: rect(x, 0, x + s, C)
    put("M", second, hd(0), hd(m), clip([f.dg(m / 2 + s / 2, 170, s * .56, C, s), f.dg(m / 2 + s / 2, 170, m + s * .44, C, s)], rect(0, 170, m + s, C)))
    n = 560
    put("N", hd(0), hd(n), f.dg(n + s * .44, 0, s * .56 + k, C, s), f.dg(n + s * .44 - k, 0, s * .56, C, s), rect(0, C - t, s * .56 + k, C), rect(n + s * .44 - k, 0, n + s, t))
    x = 600
    put("X", f.dg(s * .56, 0, x - s * .56, C, s), f.dg(x + k - s * .56, 0, s * .56 + k, C, s), f.dg(x - s * .56, 0, s * .56, C, s), rect(s * .56, C - t, s * .56 + k, C), rect(x - s * .56, 0, x + k - s * .56, t), side=24)
    y = 600
    ym = 300
    put("Y", rect(y / 2 - step / 2 - s / 2, 0, y / 2 - step / 2 + s / 2, ym), rect(y / 2 + step / 2 - s / 2, 0, y / 2 + step / 2 + s / 2, ym), rect(y / 2 - step / 2, 0, y / 2 + step / 2, t),
        f.dg(y / 2 - step / 2, ym - 9, s * .56, C, s), f.dg(y / 2 + step / 2, ym - 9, y - s * .56, C, s),
        clip(f.dg(y / 2 - step / 2 + k, ym - 9, s * .56 + k, C, s), half_plane((y / 2 + step / 2, ym - 9), (y - s * .56, C), (0, C))), rect(s * .56, C - t, s * .56 + k, C), side=20)
    z = 560
    put("Z", rect(20, C - t, z, C), rect(0, 0, z, t), f.dg(s * .60, 0, z - k - s * .60, C, s), f.dg(s * .60 + k, 0, z - s * .60, C, s), side=40)
    # S: the letter drawn wide and hollowed
    w = 500
    wide = step * .92
    es = f.ess(w, -OV + s / 2, C + OV - s / 2, wide, wide * .92)
    rim = affine(es)
    rim.stroke(s * .92, 0, 0, 4)
    rim.simplify(fix_winding=True)
    put("S", rim)


def inside(p, top):
    """What a letter open at the top encloses."""
    b = p.bounds
    return hull(union(p, rect(b[0], top - 1, b[2], top)))


def hull(p):
    """The shape with its counters filled."""
    from pathops import Path
    q = union(p)
    out = Path()
    big = max(q.contours, key=lambda c: (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1]))
    big.draw(out.getPen(glyphSet=None))
    out.simplify(fix_winding=True)
    return out


def half_plane(a, b, side):
    """The side of the line a-b on which the point lies."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (-dy, dx)
    k = 1 if (side[0] - a[0]) * n[0] + (side[1] - a[1]) * n[1] > 0 else -1
    q = 4000 / math.hypot(dx, dy)
    far = lambda p, m: (p[0] + dx * q * m, p[1] + dy * q * m)
    p0, p1 = far(a, -1), far(b, 1)
    return poly(p0, p1, (p1[0] + n[0] * q * k, p1[1] + n[1] * q * k), (p0[0] + n[0] * q * k, p0[1] + n[1] * q * k))


def script(f):
    """Script capitals: one pen, few strokes, leaning like handwriting even in the upright."""
    bold = max(f.g, 0)
    s, t = min(f.s, 86 + bold * .45) * .92, min(f.t, 80 + bold * .42) * .92
    lean = .20 if not f.slant else 0
    keep, f.slant = f.slant, f.slant or lean
    st = lambda *pts, w=1.0: f.st(curve(pts), s * w, t * w)
    out = {}
    H = C
    out["ℒ"] = [st((86, 470), (150, 420), (330, 520), (392, 640), (330, H - 34), (232, 620), (190, 380), (140, 150), (60, 44), (20, 100), (110, 120), (260, 50), (400, 30), (520, 120))]
    out["ℱ"] = [st((40, 560), (90, H - 60), (230, H - 46), (430, H - 50), (600, H - 10)), st((370, H - 50), (320, 480), (270, 210), (180, 50), (70, 44), (40, 120)), st((190, 366), (320, 372), (470, 380))]
    out["ℋ"] = [st((20, 580), (80, H - 40), (170, H - 60), (190, 560), (160, 330), (110, 100), (20, 40)), st((640, H - 20), (540, H - 90), (480, 420), (460, 140), (520, 40), (620, 110)), st((150, 372), (320, 350), (486, 392))]
    out["ℰ"] = [st((470, 590), (440, H - 50), (320, H - 40), (200, 590), (210, 440), (330, 384), (360, 384)), st((330, 384), (150, 350), (40, 200), (100, 50), (260, 36), (440, 150))]
    out["ℬ"] = [st((230, H - 50), (200, 400), (140, 130), (40, 40)), st((40, 560), (110, H - 60), (300, H - 38), (470, 610), (420, 450), (260, 380), (230, 380)), st((250, 380), (440, 350), (510, 200), (400, 50), (230, 40), (150, 110))]
    out["ℐ"] = [st((60, 470), (60, 600), (200, H - 40), (420, H - 30)), st((340, H - 40), (270, 480), (220, 210), (130, 50), (20, 70), (30, 180), (180, 260), (330, 290))]
    out["ℳ"] = [st((20, 50), (90, 70), (150, 250), (270, H - 34)), st((262, H - 60), (290, 420), (330, 90)), st((322, 90), (470, 420), (620, H - 34)), st((612, H - 60), (590, 380), (600, 110), (660, 38), (740, 110))]
    out["ℛ"] = [st((230, H - 50), (200, 400), (140, 130), (40, 40)), st((40, 540), (100, H - 70), (300, H - 38), (480, 600), (440, 440), (290, 366), (230, 366)), st((280, 366), (380, 300), (430, 120), (500, 36), (600, 110))]
    out["ℯ"] = [st((60, 220), (230, 250), (340, 370), (270, X - 40), (120, 420), (50, 220), (120, 50), (250, 40), (390, 150))]
    out["ℴ"] = [f.st(f.S(200, X - 40).H(370, 260).V(190, 40).H(40, 240).V(200, X - 40), s, t), st((200, X - 40), (290, X - 70), (420, X - 20))]
    out["ℊ"] = [st((360, 440), (260, X - 36), (110, 420), (60, 220), (140, 90), (270, 170), (370, 420)), st((380, X - 10), (340, 200), (270, -80), (130, D + 40), (40, -120), (150, -20), (300, 60), (420, 130))]
    out["℘"] = [st((250, 330), (150, 260), (190, 130), (330, 140), (400, 300), (320, X - 34), (180, 460), (80, 260), (60, -20), (110, D + 50), (190, D + 120), (150, 0), (60, 60))]
    f.slant = keep
    for ch, sh in out.items():
        q = union(sh)
        if not keep:
            q = affine(q, c=lean)
        f.put(ch, q, zone="s", lsb=44, rsb=44)


def hands(f):
    """Fraktur I and R, the Hebrew cardinals, and the letters that stand for units."""
    bold = max(f.g, 0)
    s, t, G = f.s, f.t, f.G
    n = min(1.0, 112 / s)
    st = lambda *pts, w=1.0: f.st(curve(pts), s * w * n, t * w * n)
    def p(ch, *sh, side=48, **kw):
        f.put(ch, *sh, zone="s", lsb=kw.get("lsb", side), rsb=kw.get("rsb", side))
    p("ℑ", st((470, 560), (420, 640), (330, 600), (240, 660), (120, C - 40), (50, 590), (110, 480), (210, 480)), st((330, 600), (420, 420), (420, 200), (300, 50), (130, 40), (40, 150), (90, 230)))
    p("ℜ", st((210, 480), (110, 480), (50, 590), (120, C - 40), (230, 640), (250, 450), (240, 200), (170, 60), (60, 40)), st((236, 600), (330, C - 40), (460, 640), (470, 500), (380, 410), (250, 390)), st((330, 400), (440, 350), (440, 180), (500, 50), (590, 90)))
    w = n * s
    p("ℵ", limb(40, C - 60, 500, 30, w * 1.04), st((440, C - 40), (440, 540), (400, 420), (300, 330)), st((210, 440), (90, 300), (90, 160), (110, 30)))
    a = min(s, 118); b = min(t, 108)
    p("ℶ", f.st(f.S(40, C - 60 - b / 2).L(230, C - 60 - b / 2).H(400, 440).L(400, b), a, b), rect(0, 0, 510, b))
    p("ℷ", f.st(f.S(70, C - 60 - b / 2).L(130, C - 60 - b / 2).H(290, 470).L(290, 0), a, b), clip(f.dg(40, 0, 280, 260, a), rect(-99, 0, 290, 300)))
    p("ℸ", rect(0, C - 60 - b, 480, C - 60), rect(340 - a / 2, 0, 340 + a / 2, C - 60))
    # Planck's constant is an italic h
    keep = f.slant
    h = G["h"].shape
    up = lambda q: q if keep else affine(q, c=.17, e=-.17 * 200)
    p("ℎ", up(h), side=56)
    y = 640
    p("ℏ", up(union(h, limb(-92, y - 48, 232 + s * .4, y + 62, min(t * .84, 90)))), side=56)
    e, e_ = f.ow + 40, min(s * .86, 128)
    p("℮", minus(f.ring(0, -OV, e, X + OV, e_, e_ * .94), rect(e / 2, 150, e + 9, X / 2 - e_ * .45)), rect(e_ * .5, X / 2 - e_ * .45, e - 9 - e_ * .3, X / 2 + e_ * .45))
    p("℩", mirror(G["ι"].shape, 0), side=60)
    p("℧", affine(G["Ω"].shape, d=-1, f=C), side=48); p("Ⅎ", affine(G["F"].shape, a=-1, d=-1, f=C), side=60)
    p("℈", mirror(G["є"].shape, 0) if "є" in G else G["ɜ"].shape)
    r = G["R"].shape
    b_ = r.bounds
    p("℞", r, clip(limb(b_[2] - 250, -190, b_[2] + 90, 170, s * .86), rect(-99, -150, 1999, 200)), lsb=78, rsb=30)
    q = .60
    small = lambda c: f.enc_small[c]
    for ch, (x, z) in {"℀": "ac", "℁": "as", "℅": "co", "℆": "cu"}.items():
        num, den = shift(small(x), 0, C - X * q), small(z)
        nw = num.bounds[2]
        p(ch, num, f.dg(nw - 60, 0, nw + 250, C, s * .74), shift(den, nw + 190 - den.bounds[0], 0), side=38)


def add(f, stem):
    heavy = Face(stem * 1.28 + 4, f.tech, f.slant)
    latin.lower(heavy)
    f.enc_small = {c: affine(heavy.G[c].shape, a=.60, d=.60) for c in "acosu"}
    blackboard(f); script(f); hands(f)
