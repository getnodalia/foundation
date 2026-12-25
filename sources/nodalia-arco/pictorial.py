"""Arrows, mathematical brackets, shapes, numerals and small letters that complete the symbol blocks."""
import math

from face import A, C, D, OV, X, Face
import numpy as np

from geom import affine, clip, edges, minus, mirror, poly, rect, shift, union
import latin
from operators import seq
from symbols import limb, line

AY = 312            # height of the arrows' axis
ASC, DESC = 970, -260   # bracket pieces fill the line, so they join when lines are stacked


def turn(q, an):
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    return affine(union(q), a=c, b=s, c=-s, d=c)


def flop(q):
    return affine(union(q), a=-1)


def arrows(f):
    """Every arrow is drawn pointing right around the origin and turned; none leans in the italic."""
    keep, f.slant = f.slant, 0.0
    bold = max(f.g, 0)
    w = min(f.t * 1.02, 118)
    thin = min(w, 84)
    r0 = 196 + bold * .6

    def put(ch, sh, side=56):
        q = shift(union(sh), 300, AY)
        if keep:
            q = affine(q, c=-keep, e=keep * 300)
        f.put(ch, q, zone="s", lsb=side, rsb=side)

    def head(x, y=0, w=w, r=None):
        r = r or r0 * (.62 + .38 * w / max(w, 86))
        v = w * .7071
        return union(limb(x, y, x - r * .7071, y + r * .7071, w), limb(x, y, x - r * .7071, y - r * .7071, w), poly((x + v, y), (x, y + v), (x - v, y), (x, y - v)))
    def bar(x0, x1, y=0, w=w):
        return rect(x0, y - w / 2, x1, y + w / 2)
    def post(x, h=170, w=w):
        return rect(x - w / 2, -h, x + w / 2, h)
    def solid(x, y=0, r=130):
        return poly((x, y), (x - r * 1.25, y + r * .86), (x - r * 1.25, y - r * .86))
    L = 300
    four = lambda chs, sh, side=56: [put(c, turn(sh, a), side) for c, a in zip(chs, (180, 90, 0, -90)) if c]
    one = union(bar(-L, L), head(L))
    d = 80 + bold * .10
    tw = min(w * .92, 86)
    hd = head(L, w=tw * 1.04, r=276)
    two = union(bar(-L, L - d, d, tw), bar(-L, L - d, -d, tw), hd)
    four("⇐⇑⇒⇓", two)
    both = union(clip(union(bar(-L, L - d, d, tw), bar(-L, L - d, -d, tw)), rect(-L + d, -999, 999, 999)), hd, flop(hd))
    put("⇔", affine(both, a=1.0)); put("⇕", turn(both, 90))
    for c, a in zip("⇖⇗⇘⇙", (135, 45, -45, -135)):
        put(c, turn(two, a))
    long = lambda k: union(bar(-L * k, L * k), head(L * k))
    put("⟶", long(1.7)); put("⟵", flop(long(1.7))); put("⟷", union(long(1.7), flop(long(1.7))))
    l2 = union(bar(-510, 510 - d, d, tw), bar(-510, 510 - d, -d, tw), head(510, w=tw * 1.04, r=276))
    put("⟹", l2); put("⟸", flop(l2))
    q = clip(union(bar(-510, 510 - d, d, tw), bar(-510, 510 - d, -d, tw)), rect(-510 + d, -999, 999, 999))
    h2 = head(510, w=tw * 1.04, r=276)
    put("⟺", union(q, h2, flop(h2)))
    put("⟼", union(long(1.7), post(-510)))
    s3 = min(w * .80, 64)
    dd = 118
    tri = union([bar(-L, L - abs(y), y, s3) for y in (-dd, 0, dd)], head(L, w=s3 * 1.1, r=330))
    put("⇛", tri); put("⇚", flop(tri))
    # struck, tailed, doubled heads, from a bar
    strike = lambda sh, x=0: union(sh, limb(x - 70, -170, x + 70, 170, min(w * .8, 76)))
    put("↛", strike(one, -50)); put("↚", flop(strike(one, -50))); put("↮", strike(union(one, head(L), flop(one))))
    put("⇏", strike(two, -40)); put("⇍", flop(strike(two, -40))); put("⇎", strike(both))
    lead = union(one, shift(head(L), -r0 * .74, 0))
    four("↞↟↠↡", lead)
    put("↣", union(one, shift(head(0), -L + r0 * .60, 0))); put("↢", flop(union(one, shift(head(0), -L + r0 * .60, 0))))
    four("↤↥↦↧", union(one, post(-L)))
    ud = turn(union(bar(-L, L), head(L), flop(head(L))), 90)
    put("↕", ud); put("↨", union(shift(ud, 0, 40), bar(-170, 170, -L - 60 - w * .5)))
    put("↔", union(bar(-L - 40, L + 40), head(L + 40), flop(head(L + 40)))); four("←↑→↓", one)
    # wavy
    vw = min(w * .92, 84)
    wv = f.st(f.S(-L - 60, 0).C(-L - 20, 100, -L + 20, 100, -L + 65, 0).C(-L + 110, -100, -L + 150, -100, -L + 195, 0).C(-L + 235, 90, -L + 270, 60, -L + 320, 0).L(L, 0), vw, vw)
    for a, b in ("⇝⇜", "↝↜"):
        put(a, union(wv, head(L))); put(b, flop(union(wv, head(L))))
    n = L + 90
    put("↭", union(f.st(f.S(-n, 0).L(-n + 130, 0).C(-n + 210, 130, -80, 120, 0, 0).C(80, -120, n - 210, -130, n - 130, 0).L(n, 0), vw, vw), head(n), flop(head(n))))
    # harpoons: half a head
    up = lambda x=L, r=250: clip(head(x, w=thin, r=r), rect(-999, -thin / 2, 999, 999))
    har = union(bar(-L, L, 0, thin), up())
    dn = affine(har, d=-1)
    put("⇀", har); put("⇁", dn); put("↼", flop(har)); put("↽", flop(dn))
    put("↾", turn(dn, 90)); put("↿", turn(har, 90)); put("⇂", turn(har, -90)); put("⇃", turn(dn, -90))
    e = 84 + bold * .12
    put("⇌", union(shift(har, 0, e), shift(flop(dn), 0, -e))); put("⇋", union(shift(flop(har), 0, e), shift(dn, 0, -e)))
    # pairs
    small = union(bar(-L, L, 0, thin), head(L, w=thin, r=150 + bold * .2))
    e = 142 + bold * .25
    put("⇄", union(shift(small, 0, e), shift(flop(small), 0, -e))); put("⇆", union(shift(flop(small), 0, e), shift(small, 0, -e)))
    put("⇉", union(shift(small, 0, e), shift(small, 0, -e))); put("⇇", flop(union(shift(small, 0, e), shift(small, 0, -e))))
    put("⇈", turn(union(shift(small, 0, e), shift(small, 0, -e)), 90)); put("⇊", turn(union(shift(small, 0, e), shift(small, 0, -e)), -90))
    put("⇅", turn(union(shift(small, 0, e), shift(flop(small), 0, -e)), 90)); put("⇵", turn(union(shift(small, 0, e), shift(flop(small), 0, -e)), -90))
    three = [shift(small, 0, y) for y in (-e * 1.95, 0, e * 1.95)]
    put("⇶", three)
    # bent and round
    put("↰", union(rect(200 - w / 2, -300, 200 + w / 2, 160 + w / 2), shift(flop(union(bar(-200, 220), head(220))), -20, 160)))
    put("↱", flop(union(rect(200 - w / 2, -300, 200 + w / 2, 160 + w / 2), shift(flop(union(bar(-200, 220), head(220))), -20, 160))))
    put("↲", union(rect(200 - w / 2, -160 - w / 2, 200 + w / 2, 300), shift(flop(union(bar(-200, 220), head(220))), -20, -160)))
    put("↳", flop(union(rect(200 - w / 2, -160 - w / 2, 200 + w / 2, 300), shift(flop(union(bar(-200, 220), head(220))), -20, -160))))
    put("↴", union(bar(-260, 160 + w / 2, 200), shift(turn(union(bar(-240, 240), head(240)), -90), 160, -20)))
    arc = lambda a0, a1, r=230: line(w, *[(r * math.cos(math.radians(x)), r * math.sin(math.radians(x))) for x in seq(a0, a1)])
    k = 150 + bold * .5
    cw = union(arc(180, 22), poly((226 - k, 90), (226 + k, 90), (232, 90 - k * 1.25)))
    put("↷", shift(cw, 0, -90)); put("↶", flop(shift(cw, 0, -90)))
    v = min(w, 96)
    put("↯", union(line(v, (20, 330), (-120, 30), (110, 70), (40, -130)), poly((-100 - bold * .2, -90), (140 + bold * .2, -170), (-30, -320))))
    v = min(w * .92, 84)
    q = 118 + bold * .5
    loop = f.ring(-q, 0, q, q * 1.9, v, v, k=.5523)
    hooked = union(bar(-L + 40, L), head(L), shift(loop, -L + 40, -w / 2), rect(-L + 40, -w / 2, -L + 40 + 1, w / 2))
    put("↬", hooked); put("↫", flop(hooked))
    put("↵", union(rect(200 - w / 2, -160 - w / 2, 200 + w / 2, 130), shift(flop(union(bar(-200, 220), head(220))), -20, -160)))
    # dashed, outlined, and to a wall
    dash = union([bar(x, x + 110) for x in (-L, -L + 170)], bar(-L + 340, L), head(L))
    four("⇠⇡⇢⇣", dash)
    ow = min(w * .9, 78)
    out = [(-L, -110), (0, -110), (0, -260), (L, 0), (0, 260), (0, 110), (-L, 110)]
    body = lambda pts: line(ow, *pts, close=True)
    four("⇦⇧⇨⇩", body(out))
    wall = union(one, post(L + w * .7071 + w * .30, 240))
    put("⇥", wall); put("⇤", flop(wall))
    tabs = union(shift(affine(wall, a=.9), 0, 160 + bold * .2), shift(affine(flop(wall), a=.9), 0, -160 - bold * .2))
    put("↹", affine(tabs, a=1, d=.92))
    lock = [(-100, 40), (-100, -80), (100, -80), (100, 40), (230, 40), (0, 270), (-230, 40)]
    put("⇪", union(line(ow, *lock, close=True), rect(-100 - ow / 2, -290, 100 + ow / 2, -290 + ow)))
    pg = union(one, [limb(x - 0, -120, x, 120, thin * .84) for x in (-60 - bold * .3, -190 - bold * .3)])
    put("⇞", turn(pg, 90)); put("⇟", turn(pg, -90))
    nw = turn(union(bar(-230, 230), head(230)), 135)
    fr = lambda: union(rect(-280, 280 - thin, 280, 280), rect(-280, -280, -280 + thin, 280))
    put("⇱", union(fr(), shift(affine(nw, a=.86, d=.86), 40, -40))); put("⇲", affine(union(fr(), shift(affine(nw, a=.86, d=.86), 40, -40)), a=-1, d=-1))
    put("⇳", turn(union(line(ow, (-90, -110), (90, -110), (90, -240), (340, 0), (90, 240), (90, 110), (-90, 110), (-90, 240), (-340, 0), (-90, -240), close=True)), 90))
    put("⇴", union(one, f.ring(-150, -90, 30, 90, thin * .8, thin * .8, k=.5523)))
    tl = lambda n: union(one, [post(x, 170, thin * .84) for x in ((-60,) if n == 1 else (-10, -140))])
    put("⇸", tl(1)); put("⇷", flop(tl(1))); put("⇹", union(one, flop(one), post(0, 170, thin * .84))); put("⇻", tl(2)); put("⇺", flop(tl(2)))
    put("⇼", union(one, flop(one), post(-70, 170, thin * .84), post(70, 170, thin * .84)))
    op = lambda: line(min(w, 80), (90, 170), (L + 40, 0), (90, -170), close=True)
    put("⇾", union(bar(-L, 100), op())); put("⇽", flop(union(bar(-L, 100), op()))); put("⇿", union(bar(-100, 100), op(), flop(op())))
    put("➔", union(bar(-L, 100, 0, w * 1.3), solid(L + 20, 0, 190))); put("➜", union(bar(-L, 100, 0, w * 1.3), solid(L + 20, 0, 190)))
    f.slant = keep


def brackets(f):
    s, t, g = f.s, f.t, f.g
    bold = max(g, 0)
    def p(ch, *sh, l=60, r=60):
        f.put(ch, *sh, zone="s", lsb=l, rsb=r)
    top, bot = A + 34, -170
    mid = (top + bot) / 2
    w = min(s * .90, 124)
    ang = line(w * .96, (196, top + 60), (30, mid), (196, bot - 60))
    ang = clip(ang, rect(-99, bot, 999, top))
    e = 122 + bold * .5
    p("⟨", ang, l=60, r=34); p("⟩", mirror_(f, lambda: clip(line(w * .96, (196, top + 60), (30, mid), (196, bot - 60)), rect(-99, bot, 999, top))), l=34, r=60)
    thin = min(w, 92)
    two = lambda: union([shift(clip(line(thin * .96, (196, top + 60), (30, mid), (196, bot - 60)), rect(-99, bot, 999, top)), x, 0) for x in (0, e)])
    p("⟪", two(), l=60, r=34); p("⟫", mirror(two(), 0), l=34, r=60)
    f.G["〈"] = f.G["⟨"]; f.G["〉"] = f.G["⟩"]
    bw = 176 + g * .3
    stem = f.vb(0, bot, top)
    p("⌈", stem, f.hb(0, bw, top - t / 2), l=84, r=34); p("⌊", stem, f.hb(0, bw, bot + t / 2), l=84, r=34)
    stem = f.vb(bw - s, bot, top)
    p("⌉", stem, f.hb(0, bw, top - t / 2), l=34, r=84); p("⌋", stem, f.hb(0, bw, bot + t / 2), l=34, r=84)
    v = min(s * .84, 110)
    p("‖", rect(0, bot, v, top), rect(v + 96, bot, 2 * v + 96, top), l=90, r=90)
    p("⦀", *[rect(i * (v * .8 + 78), bot, i * (v * .8 + 78) + v * .8, top) for i in range(3)], l=90, r=90)
    c = min(t, 100)
    for ch, x, y in (("⌜", 0, 1), ("⌝", 1, 1), ("⌞", 0, 0), ("⌟", 1, 0)):
        q = union(rect(0, 0, 230, c), rect(0, 0, c, 230))
        q = affine(q, a=-1 if x else 1, d=-1 if y else 1, e=230 if x else 0, f=C if y else 0)
        p(ch, q, l=60, r=60)
    # pieces of tall brackets keep upright and one width, whatever the slant
    keep, f.slant = f.slant, 0.0
    W, x0 = 460, 150
    def piece(ch, sh):
        q = union(sh)
        if keep:
            q = affine(q, c=-keep, e=keep * X / 2)
        f.put(ch, q, zone="p", adv=W)
    a = min(s, 128)
    b = a / 2
    m = (ASC + DESC) / 2
    ext = rect(x0, DESC, x0 + a, ASC)
    r = W
    back = lambda q: affine(union(q), a=-1, e=r)
    hook = clip(f.st(f.S(x0 + b, DESC).L(x0 + b, DESC + 330).C(x0 + b, ASC - 480, x0 + 90, ASC - 160, x0 + 260, ASC - 10), a, a), rect(0, DESC, r, ASC))
    low = affine(hook, d=-1, f=ASC + DESC)
    for ch, sh in {"⎛": hook, "⎜": ext, "⎝": low, "⎞": back(hook), "⎟": back(ext), "⎠": back(low)}.items():
        piece(ch, sh)
    cap = rect(x0, ASC - 60 - a, x0 + 240, ASC - 60)
    sq = union(rect(x0, DESC, x0 + a, ASC - 60), cap)
    lw = affine(sq, d=-1, f=ASC + DESC)
    for ch, sh in {"⎡": sq, "⎢": ext, "⎣": lw, "⎤": back(sq), "⎥": back(ext), "⎦": back(lw)}.items():
        piece(ch, sh)
    cx = r / 2
    bar = rect(cx - b, DESC, cx + b, ASC)
    hk = f.st(f.S(cx, DESC).L(cx, ASC - 320).V(cx + 180, ASC - 60 - a / 2), a, a)
    lk = affine(hk, d=-1, f=ASC + DESC)
    md = union(f.st(f.S(cx, DESC).L(cx, m - 210).V(cx - 170, m), a, a), f.st(f.S(cx, ASC).L(cx, m + 210).V(cx - 170, m), a, a))
    for ch, sh in {"⎧": hk, "⎨": md, "⎩": lk, "⎪": bar, "⎫": back(hk), "⎬": back(md), "⎭": back(lk), "⎮": bar,
                   "⌠": hk, "⌡": back(lk), "⎰": union(clip(hk, rect(-99, m, 999, ASC + 9)), clip(back(lk), rect(-99, DESC - 9, 999, m + 1))), "⎱": back(union(clip(hk, rect(-99, m, 999, ASC + 9)), clip(back(lk), rect(-99, DESC - 9, 999, m + 1))))}.items():
        piece(ch, sh)
    f.slant = keep


def mirror_(f, fn):
    f.slant = -f.slant
    try:
        q = fn()
    finally:
        f.slant = -f.slant
    return mirror(q, 0)


def shapes(f):
    keep, f.slant = f.slant, 0.0
    bold = max(f.g, 0)
    w = min(f.t * 1.02, 96)
    def p(ch, *sh, side=56):
        q = shift(union(*sh), 300, AY)
        if keep:
            q = affine(q, c=-keep, e=keep * 300)
        f.put(ch, q, zone="s", lsb=side, rsb=side)
    R = 280
    k = .5523
    disc = lambda r, x=0, y=0: union(f.ring(x - r, y - r, x + r, y + r, r, r, k=k), rect(x - r * .4, y - r * .4, x + r * .4, y + r * .4))
    ring = lambda r=R, w=w: f.ring(-r, -r, r, r, w, w, k=k)
    half = {"◐": rect(-999, -999, 0, 999), "◑": rect(0, -999, 999, 999), "◒": rect(-999, -999, 999, 0), "◓": rect(-999, 0, 999, 999)}
    for c, h in half.items():
        p(c, ring(), clip(disc(R), h))
    p("◔", ring(), clip(disc(R), rect(0, 0, 999, 999))); p("◕", ring(), minus(disc(R), rect(-999, 0, 0, 999)))
    p("◖", clip(disc(R), half["◐"])); p("◗", clip(disc(R), half["◑"]))
    p("◌", [disc(max(24, w * .36), 236 * math.cos(math.radians(a)), 236 * math.sin(math.radians(a))) for a in range(0, 360, 30)])
    p("◯", ring(360)); p("⬤", disc(360)); p("◦", ring(130, min(w, 70))); p("⦿", ring(), disc(130))
    sq = lambda r=260, h=None: rect(-r, -(h or r), r, h or r)
    box = lambda r=260, h=None, w=w: minus(sq(r, h), rect(-r + w, -(h or r) + w, r - w, (h or r) - w))
    for c, h in {"◧": half["◐"], "◨": half["◑"], "⬓": half["◒"], "⬒": half["◓"], "◩": poly((-999, -999), (-999, 999), (999, 999)), "◪": poly((-999, -999), (999, -999), (999, 999))}.items():
        p(c, box(), clip(sq(), h))
    p("◫", box(), rect(-w / 2, -260, w / 2, 260)); p("▬", sq(300, 100)); p("▭", box(300, 130)); p("▮", sq(110, 290)); p("▯", box(140, 290))
    par = lambda r, h, q: poly((-r, -h), (r - q, -h), (r, h), (-r + q, h))
    p("▰", par(320, 120, 120)); p("▱", line(w, (-300, -110), (190, -110), (300, 110), (-190, 110), close=True))
    t45 = poly((-260, -260), (260, -260), (260, 260))
    for i, c in enumerate("◢◣◤◥"):
        p(c, turn(t45, -90 * i))
    p("◈", minus(poly((0, -320), (320, 0), (0, 320), (-320, 0)), poly((0, -320 + w * 1.4), (320 - w * 1.4, 0), (0, 320 - w * 1.4), (-320 + w * 1.4, 0))), poly((0, -120), (120, 0), (0, 120), (-120, 0)))
    small = lambda an: poly(*[(200 * math.cos(math.radians(an + a)), 200 * math.sin(math.radians(an + a))) for a in (0, 120, 240)])
    for c, an in (("▹", 0), ("▵", 90), ("◃", 180), ("▿", 270)):
        i = 200 - min(w, 62) * 2
        p(c, minus(small(an), affine(small(an), a=i / 200, d=i / 200)))
    ptr = poly((-240, 190), (260, 0), (-240, -190))
    p("►", ptr); p("◄", flop(ptr)); p("▻", line(w, (-220, 160), (220, 0), (-220, -160), close=True)); p("◅", flop(line(w, (-220, 160), (220, 0), (-220, -160), close=True)))
    st = [(math.cos(math.radians(90 + 36 * i)) * (330 if i % 2 == 0 else 138), math.sin(math.radians(90 + 36 * i)) * (330 if i % 2 == 0 else 138) - 20) for i in range(10)]
    q = min(w * .86, 60)
    star = line(q, *st, close=True)
    p("☆", star)
    tick = line(w, (-150, 0), (-40, -110), (160, 130))
    bb = box(270, w=min(w, 84))
    p("☐", bb); p("☑", bb, tick); p("☒", bb, limb(-130, -130, 130, 130, w), limb(-130, 130, 130, -130, w))
    p("✘", limb(-210, -250, 210, 250, w * 1.5), limb(-210, 250, 210, -250, w * 1.5)); p("➕", rect(-260, -w * .8, 260, w * .8), rect(-w * .8, -260, w * .8, 260)); p("➖", rect(-260, -w * .8, 260, w * .8))
    # signs people meet in documents
    r = 180
    o = f.ring(-r, -r, r, r, w, w, k=k)
    p("♀", shift(o, 0, 130), rect(-w / 2, -330, w / 2, -40), rect(-130, -220 - w / 2, 130, -220 + w / 2))
    male = union(shift(o, -70, -90), limb(40, 20, 250, 230, w), rect(70, 270 - w, 290, 270), rect(290 - w, 50, 290, 270))
    p("♂", male)
    import pathops
    def path(*cmd):
        q = pathops.Path(); q.moveTo(*cmd[0])
        for c in cmd[1:]:
            q.lineTo(*c) if len(c) == 2 else q.cubicTo(*c)
        q.close(); return q
    heart = lambda: path((0, -290), (-260, -80, -300, 20, -300, 118), (-300, 218, -228, 288, -140, 288), (-78, 288, -28, 254, 0, 200), (28, 254, 78, 288, 140, 288), (228, 288, 300, 218, 300, 118), (300, 20, 260, -80, 0, -290))
    foot = path((-120, -330), (-40, -250, -24, -160, -20, -40), (20, -40), (24, -160, 40, -250, 120, -330))
    p("♦", path((0, 330), (-60, 200, -140, 90, -240, 0), (-140, -90, -60, -200, 0, -330), (60, -200, 140, -90, 240, 0), (140, 90, 60, 200, 0, 330)))
    p("♠", affine(heart(), d=-.92, f=60), foot); p("♣", disc(140, 0, 170), disc(140, -160, -50), disc(140, 160, -50), rect(-60, -60, 60, 120), foot)
    note = lambda x, y: turn_oval(f, x, y, 108, 78)
    p("♪", note(-90, -230), rect(16 - w * .8, -230, 16, 330), path((16, 330), (40, 200, 190, 170, 150, -20), (150, 90, 80, 120, 16, 130)))
    p("♫", note(-200, -230), note(150, -190), rect(-94 - w * .8, -230, -94, 270), rect(256 - w * .8, -190, 256, 330), poly((-94 - w * .8, 150), (256, 210), (256, 330), (-94 - w * .8, 270)))
    v = min(w * .8, 66)
    p("♯", rect(-90 - v / 2, -310, -90 + v / 2, 270), rect(90 - v / 2, -270, 90 + v / 2, 310), poly((-190, 40), (190, 130), (190, 130 + v * 1.4), (-190, 40 + v * 1.4)), poly((-190, -190), (190, -100), (190, -100 + v * 1.4), (-190, -190 + v * 1.4)))
    p("♭", rect(-130, -230, -130 + v, 340), f.st(f.S(-130 + v / 2, 20).C(-60, 130, 120, 130, 110, 0).C(100, -90, -40, -170, -130 + v / 2, -200), v, v))
    p("♮", rect(-110, -200, -110 + v, 340), rect(110 - v, -340, 110, 200), poly((-110, 90), (110, 140), (110, 140 + v * 1.4), (-110, 90 + v * 1.4)), poly((-110, -200), (110, -150), (110, -150 + v * 1.4), (-110, -200 + v * 1.4)))
    p("⚡", poly((60, 340), (-210, -40), (-20, -40), (-70, -340), (210, 60), (10, 60)))
    p("☉", ring(250), disc(60 + bold * .2))
    p("⌂", line(w, (-230, 0), (-230, -260), (230, -260), (230, 0), (0, 230), close=True))
    p("⏻", line(w, *[(240 * math.cos(math.radians(a)), 240 * math.sin(math.radians(a)) - 20) for a in seq(125, 415)]), rect(-w / 2, 0, w / 2, 300))
    p("⏸", rect(-200, -260, -70, 260), rect(70, -260, 200, 260)); p("⏹", sq(250)); p("⏺", disc(270)); p("⏵", poly((-200, 270), (260, 0), (-200, -270))); p("⏴", flop(poly((-200, 270), (260, 0), (-200, -270))))
    two = union(poly((-320, 250), (0, 0), (-320, -250)), poly((0, 250), (320, 0), (0, -250)))
    p("⏩", two); p("⏪", flop(two)); nx = union(poly((-250, 260), (160, 0), (-250, -260)), rect(160, -260, 260, 260)); p("⏭", nx); p("⏮", flop(nx))
    f.slant = keep


def turn_oval(f, x, y, a, b):
    q = union(f.ring(-a, -b, a, b, b, b, k=.5523), rect(-a * .5, -b * .4, a * .5, b * .4))
    return shift(turn(q, 20), x, y)


def small_letters(f, stem):
    """Superior and inferior letters, fractions, Roman and enclosed numerals."""
    k = .60
    import scripts
    h = Face(min(stem * 1.28 + 4, 196), f.tech, f.slant)
    latin.lower(h); latin.upper(h); latin.figures(h); scripts.latin_more(h); scripts.cyrillic(h); scripts.greek(h)
    G = {c: affine(gl.shape, a=k, d=k) for c, gl in h.G.items()}
    up, dn = f.G["²"].shape.bounds[1], -140      # on the line the superior figures stand on
    def put(ch, sh, y, side=30):
        f.put(ch, shift(sh, 0, y), zone="s", lsb=side, rsb=side)
    for ch, l in dict(zip("ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᵝᵞᵟᵠᵡᶿ", "abcdefghijklmnoprstuvwxyzβγδφχθ")).items():
        put(ch, G[l], up)
    for ch, l in dict(zip("ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵦᵧᵨᵩᵪₔ", "aehijklmnoprstuvxβγρφχə")).items():
        put(ch, G[l], dn)
    for ch, l in dict(zip("ᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁⱽᵂ", "ABDEGHIJKLMNOPRTUVW")).items():
        put(ch, G[l], C - C * k)
    bar = f.dg(0, 0, 330, C, f.s * .74)
    fig = lambda t: joined([affine(h.G[c].shape, a=k, d=k) for c in t], 34)
    if f.tech:
        plain = Face(min(stem * 1.28 + 4, 196), False, f.slant); latin.lower(plain); latin.upper(plain); latin.figures(plain)
        h.G["0"] = plain.G["0"]
    air = 40 - max(f.g, 0) * .12
    for ch, (a, b) in {"½": "12", "⅓": "13", "⅔": "23", "¼": "14", "¾": "34", "⅛": "18", "⅜": "38", "⅝": "58", "⅞": "78", "⅕": "15",
                       "⅐": "17", "⅑": "19", "⅖": "25", "⅗": "35", "⅘": "45", "⅙": "16", "⅚": "56", "↉": "03", "⅒": ("1", "10"), "⅟": ("1", "")}.items():
        parts = [shift(fig(a), 0, C - C * k)]
        parts.append(beside(parts[0], bar, air))
        if b:
            parts.append(beside(parts[1], fig(b), air))
        f.put(ch, *parts, zone="s", lsb=40, rsb=36)
    # Roman numerals are words of the letters themselves
    big = "Ⅰ I,Ⅱ II,Ⅲ III,Ⅳ IV,Ⅴ V,Ⅵ VI,Ⅶ VII,Ⅷ VIII,Ⅸ IX,Ⅹ X,Ⅺ XI,Ⅻ XII,Ⅼ L,Ⅽ C,Ⅾ D,Ⅿ M"
    white = {"V": 6, "X": 10, "v": 6, "x": 10}
    for low in (False, True):
        for i, pair in enumerate(big.split(",")):
            ch, word = pair.split()
            if low:
                ch, word = chr(ord(ch) + 16), word.lower()
            x, out = 0, []
            for a in word:
                q = f.G[a].shape
                b = q.bounds
                e = white.get(a, 74 - f.g * .3)
                out.append(shift(q, x + e - b[0]))
                x += e * 2 + b[2] - b[0]
            q = union(out)
            f.put(ch, q, zone="s", lsb=white.get(word[0], 74 - f.g * .3) + 8, rsb=white.get(word[-1], 74 - f.g * .3) + 8)
    # numbers and letters in a ring
    d = 760
    ss, tt = f.s * .62, f.t * .66
    ring = f.ring(0, -22, d, d - 22, ss, tt, k=.5523)
    small = Face(stem * .82, f.tech, f.slant); latin.lower(small); latin.upper(small); latin.figures(small)
    if f.tech:
        pl = Face(stem * .82, False, f.slant); latin.lower(pl); latin.upper(pl); latin.figures(pl); small.G["0"] = pl.G["0"]
    def enc(word, q):
        g_ = joined([small.G[c].shape for c in word], 40)
        g_ = affine(g_, a=q * (.84 if len(word) > 1 else 1), d=q)
        b = g_.bounds
        return union(ring, shift(g_, d / 2 - (b[0] + b[2]) / 2, d / 2 - 22 - (b[1] + b[3]) / 2))
    for i in range(1, 21):
        f.put(chr(0x245F + i), enc(str(i), .58 if i < 10 else .52), zone="s", lsb=44, rsb=44)
    f.put("⓪", enc("0", .58), zone="s", lsb=44, rsb=44)
    for i in range(26):
        l = chr(65 + i)
        f.put(chr(0x24B6 + i), enc(l, .56 if l not in "MW" else .50), zone="s", lsb=44, rsb=44)
        f.put(chr(0x24D0 + i), enc(l.lower(), .54 if l in "MWBDFGHJKLPQTY" else .64), zone="s", lsb=44, rsb=44)


def beside(left, right, gap):
    """`right` moved until the least distance between the two, at any height, is `gap`."""
    ys = np.arange(-20, C + 20, 6.0)
    a, b = edges(left, ys)[1], edges(right, ys)[0]
    return shift(right, gap - np.nanmin(b - a), 0)


def joined(shapes, gap):
    x, out = 0, []
    for q in shapes:
        b = q.bounds
        out.append(shift(q, x - b[0], 0))
        x += b[2] - b[0] + gap
    return union(out)


def money(f):
    s, t, g, G = f.s, f.t, f.g, f.G
    w, S, st = f.figw, f.S, f.st
    bold = max(g, 0)
    th = t * (.76 - bold * .002)
    v = s * (.70 - bold * .002)
    def fig(ch, *sh):
        f.put(ch, *sh, zone="C", adv=f.tab)
    # letters crossed by bars leave the bars some room
    h = f if f.g < 40 else Face(126, f.tech, f.slant)
    if h is not f:
        latin.lower(h); latin.upper(h)
    def fit(l, a=None):
        q = union(h.G[l].shape)
        b = q.bounds
        a = a or min(1, (w - 30) / (b[2] - b[0]))
        return affine(q, a=a, e=w / 2 - (b[0] + b[2]) / 2 * a)
    bar = lambda y, x0=-6, x1=None: rect(x0, y - th / 2, w + 6 if x1 is None else x1, y + th / 2)
    m = C / 2
    e = 62 + bold * .15
    two = [bar(m + e), bar(m - e)]
    cs = lambda x: f.dg(x, -80, x + 130, C + 80, v)
    fig("₡", fit("C"), cs(w * .34), cs(w * .60))
    b = fit("F").bounds
    fig("₣", fit("F"), rect(b[0] - 70, 130 - th / 2, b[0] + 210, 130 + th / 2)); fig("₤", G["£"].shape, bar(210, 14, w * .74))
    fig("₦", fit("N"), two); fig("₭", fit("K"), bar(m, -10, w + 10)); fig("₮", fit("T"), limb(w * .26, 250, w * .74, 370, th), limb(w * .26, 390, w * .74, 510, th))
    fig("₳", fit("A"), bar(300, 0, w)); fig("₵", fit("C"), rect(w * .54 - v / 2, -90, w * .54 + v / 2, C + 90)); fig("₲", fit("G"), rect(w * .52 - v / 2, -90, w * .52 + v / 2, C + 90))
    fig("₼", st(S(s / 2 + 10, 0).L(s / 2 + 10, 280).V(w / 2, X).H(w - s / 2 - 10, 280).L(w - s / 2 - 10, 0), s, t), rect(w / 2 - v / 2, 0, w / 2 + v / 2, C - 20))
    e = v * (1 - bold * .0036)
    fig("₾", st(S(w - s / 2 - 8, 330).H(w - s / 2 - 8, 331).C(w - s / 2 - 8, 560, w * .74, X + 30, w / 2, X + 30).H(s / 2 + 8, 300).V(w / 2, t / 2).L(w - 10, t / 2), s * (1 - bold * .0044), t * (1 - bold * .0040)), rect(w * .38 - e / 2, 331, w * .38 + e / 2, C + 20), rect(w * .62 - e / 2, 331, w * .62 + e / 2, C + 20))
    fig("₥", affine(G["m"].shape, a=min(1, (w - 10) / G["m"].shape.bounds[2])), limb(w * .24, -120, w * .76, X + 120, v))
    f.put("₧", G["P"].shape, shift(affine(G["t"].shape, a=.9), G["P"].shape.bounds[2] + 30), shift(G["s"].shape, G["P"].shape.bounds[2] + G["t"].shape.bounds[2] + 60), zone="s", lsb=74, rsb=40)
    f.put("₨", G["R"].shape, shift(G["s"].shape, G["R"].shape.bounds[2] + 40), zone="s", lsb=74, rsb=40)


def punctuation(f):
    s, t, g, G, nd = f.s, f.t, f.g, f.G, f.nd
    n = nd / 2
    def p(ch, *sh, side=58, l=None, r=None):
        f.put(ch, *sh, zone="s", lsb=side if l is None else l, rsb=side if r is None else r)
    beside = lambda a, b, gap: union(G[a].shape, shift(G[b].shape, G[a].shape.bounds[2] - G[b].shape.bounds[0] + gap))
    gap = 56 - g * .1
    p("‼", beside("!", "!", gap)); p("⁇", beside("?", "?", gap), side=40); p("⁈", beside("?", "!", gap), l=40); p("⁉", beside("!", "?", gap), r=40)
    q = G["?"].shape
    h = f if f.g < 20 else Face(100, f.tech, f.slant)
    if h is not f:
        import symbols; latin.lower(h); latin.upper(h); latin.figures(h); symbols.punctuation(h)
    q = h.G["?"].shape
    p("‽", q, clip(shift(h.G["!"].shape, q.bounds[2] * .5 - h.nd / 2, 0), rect(-999, h.nd + 60, 999, C)), side=40)
    p("‥", f.node(n, n), f.node(n + 262, n)); p("‛", mirror(G["’"].shape, 0), side=50); p("‟", mirror(G["”"].shape, 0), side=50)
    h = min(t, 72)
    p("‗", rect(0, -66 - h, 500, -66), rect(0, -126 - 2 * h, 500, -126 - h), side=0)
    for a, b in zip("‵‶‷", "′″‴"):
        f.slant = -f.slant
        q = [f.dg(x, C - 236, x + 66, C, s * .66, s * .96) for x in [i * (s + 58) for i in range("‵‶‷".index(a) + 1)]]
        f.slant = -f.slant
        p(a, mirror(union(q), 0), side=44)
    q = [f.dg(i * (s + 58), C - 236, i * (s + 58) + 66, C, s * .66, s * .96) for i in range(4)]
    p("⁗", q, side=44)
    p("‣", poly((0, 312 - 150), (0, 312 + 150), (230, 312))); p("⁃", f.hb(0, 220, 312))
    star = G["*"].shape
    b = star.bounds
    low = shift(star, 0, -(b[1] + b[3]) / 2 + 160)
    p("⁎", low, side=40); p("⁑", shift(star, 0, 0), shift(star, 0, 40 - b[1]), side=40)
    st = affine(star, a=.86, d=.86); b = st.bounds; m = (b[0] + b[2]) / 2
    p("⁂", shift(st, 0, C - b[3]), shift(st, -190 - g * .2, 40 - b[1]), shift(st, 190 + g * .2, 40 - b[1]), side=40)
    r = 300
    v = min(s * .8, 92)
    x = limb(-r, -r, r, r, v), limb(-r, r, r, -r, v)
    p("※", [shift(union(x), r, 330)], [f.node(r + a, 330 + c, min(nd * .86, 118)) for a, c in ((0, 236), (0, -236), (236, 0), (-236, 0))])
    p("⁓", affine(G["~"].shape, a=1.5), side=30); p("⁄", G["⁄"].shape, side=-60)
    w = G["%"].shape
    p("‱", G["‰"].shape, shift(clip(G["‰"].shape, rect(lowest(G), -99, 9999, 360)), G["‰"].shape.bounds[2] - lowest(G) + 46), side=38)
    p("⁏", mirror(G[";"].shape, 0)); p("⁒", f.dg(0, 0, 330, C, s * .82), f.node(60, C - 60, nd), f.node(290, 60, nd))
    for c, a, k in (("⁅", "[", 1), ("⁆", "]", -1)):
        q = G[a].shape; b = q.bounds
        p(c, q, f.hb(b[0], b[2], (b[1] + b[3]) / 2), l=84 if k > 0 else 34, r=34 if k > 0 else 84)


def lowest(G):
    """Where the last ring of the per mille sign begins."""
    return max(c.bounds[0] for c in union(G["‰"].shape).contours if c.bounds[1] < 0)


def add(f, stem):
    arrows(f); brackets(f); shapes(f); small_letters(f, stem); money(f); punctuation(f)
