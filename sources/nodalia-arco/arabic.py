"""The Arabic script of Nodalia Arco: the same pen, the same flat cuts, the same square node.

Letters are drawn as bodies without dots in the shapes a word needs (alone, first, inside, last); dots and
marks are parts of their own. Everything joins on one bar that lies on the baseline."""
from geom import Skel, affine, clip, minus, poly, rect, shift, union

TOOTH, LOOP, STEM, DEEP = 316, 372, 715, -205       # heights of a tooth, a loop, an alef; depth of a bowl
LAP = 12                                            # how far a join runs into its neighbour


class Arabic:
    def __init__(self, f):
        self.f = f
        self.s, self.t = f.s * 0.98, f.t * 1.0
        self.c = self.t / 2                         # centre of the bar everything joins on
        self.b = 46 - f.g * 0.12                    # white at a side that does not join
        self.nd = f.nd * 0.93 - max(f.g, 0) * 0.42
        self.G = {}                                 # name -> (shape, advance, {anchor: (x, y)})
        self.draw()

    # ---- pens
    def st(self, sk, s=None, t=None):
        return self.f.st(sk, s or self.s, t or self.t)

    def S(self, x, y, k=0.60):
        return Skel(x, y, 1.0, k)

    def bar(self, x0, x1):
        return rect(x0, 0, x1, self.t)

    def post(self, cx, y1, y0=0):
        return rect(cx - self.s / 2, y0, cx + self.s / 2, y1)

    def put(self, name, adv, top, low, *shapes, cx=None, lx=None):
        """top and low: where the ink ends above and below, for dots; cx, lx: the middle of each."""
        cx = adv / 2 if cx is None else cx
        lx = cx if lx is None else lx
        self.G[name] = (union(*shapes), round(adv), {"top": (round(cx), round(top)), "low": (round(lx), round(low))})

    def forms(self, name, draw, which="ifmn"):
        """n alone, f last, i first, m inside: draw(right joined, left joined)."""
        for k, (r, l) in {"n": (0, 0), "f": (1, 0), "i": (0, 1), "m": (1, 1)}.items():
            if k in which:
                draw(name + {"n": "", "f": ".fina", "i": ".init", "m": ".medi"}[k], r, l)

    # ---- parts, all given by centre lines
    def bowl(self, xl, xr, top, lefttop=None):
        """The deep bowl of noon, seen, sad, lam: down from the right, up at the left."""
        lo, m = DEEP + self.t / 2, (xl + xr) / 2
        r = min((xr - xl) / 2, 215)
        lt = 40 if lefttop is None else lefttop
        return self.S(xr, top).L(xr, lo + 175).V(xr - r, lo).L(xl + r, lo).H(xl, lo + 175).L(xl, max(lt, lo + 176))

    def flat(self, xl, xr, right=None):
        """The flat bowl of beh, feh, kaf. right is the height of its right end, or None when it joins."""
        r, h = 128, 262
        up = self.t / 2 + r
        sk = self.S(xr, right).L(xr, up).V(xr - r, self.c) if right else self.S(xr, self.c)
        return sk.L(xl + r, self.c).H(xl, up).L(xl, h)

    def loop(self, xl, xr, h, low=0.0, k=None):
        return self.f.ring(xl - self.s / 2, low, xr + self.s / 2, h, self.s, self.t, k or 0.62)

    def draw(self):
        s, t, c, b, S, st, bar, post, put = self.s, self.t, self.c, self.b, self.S, self.st, self.bar, self.post, self.put
        h = s / 2
        lo = DEEP + t / 2
        f_g = self.f.g

        # alef
        put("alef", 2 * b + s + 14, STEM, 0, post(b + 7 + h, STEM))
        a = b + h
        put("alef.fina", a + 150, STEM, 0, st(S(a, STEM).L(a, c + 105).V(a + 118, c).L(a + 150 + LAP, c)), cx=a)

        # beh: a flat bowl alone and last, a tooth first and inside
        def beh(n, r, l):
            if not l:
                w = 640 + s
                xl, xr = b + h, b + w - h
                adv = b + w + (0 if r else b)
                put(n, adv, 262, 0, st(self.flat(xl, adv + LAP if r else xr, None if r else 262)), cx=(xl + xr) / 2)
            else:
                self.tooth(n, r, TOOTH)
        self.forms("beh", beh)

        def noon(n, r, l):
            if l:
                return
            w = 440 + s * 0.9
            xl, xr = b + h, b + w - h
            adv = xr + h + (70 if r else b)
            put(n, adv, 150 if not r else 170, DEEP, st(self.bowl(xl, xr, TOOTH if r else 268)), *([bar(xr, adv + LAP)] if r else []), cx=(xl + xr) / 2 - (0 if not r else 8))
        self.forms("noon", noon, "nf")

        # hah: a bar on top, a stroke back from its right end, a deep bowl open to the right
        def hah(n, r, l):
            top = 330 + t * 0.2
            if not l:
                w = 500 + s * 0.8
                xl, xr = b + h, b + w
                y = top - t / 2
                adv = xr + (60 if r else b * 0.7)
                m = xl + 235
                sk = S(xr, y).L(xr - 70, y).C(xr - 235, y - 6, xl, 190, xl, 14).V(m, lo).L(xr - 40, lo)
                parts = [rect(b + 18, top - t, xr, top), clip(st(sk, s * (1 - max(f_g, 0) * 0.0016)), rect(-99, -999, 9999, top))]
                if r:
                    parts.append(bar(xl, adv + LAP))
                put(n, adv, top, DEEP, *parts, cx=b + w / 2, lx=b + w * 0.56)
                # the dot of jeem lies inside the bowl
                self.G[n][2]["in"] = (round(b + w * 0.60 + s * 0.1), round((lo + (0 if r else 90)) / 2 + (0 if r else 8)))
            else:
                w = 430 + s * 0.8
                xr = w - (0 if r else b)
                y = top - t / 2
                sk = S(70, y).C(210, y, 250, 150, xr - 30, c)
                put(n, w + (b * 0 if r else 0), top, 0, st(sk), bar(-LAP, (w + LAP) if r else xr), cx=175, lx=w * 0.5)
        self.forms("hah", hah)

        # dal: two strokes that meet at the right
        for n, r in (("dal", 0), ("dal.fina", 1)):
            w = 300 + s * 0.9
            xr = b + w - h
            top = 345
            adv = b + w + (40 if r else b)
            sk = S(xr - 118, top).C(xr - 40, top - 95, xr, 205, xr, c + 92).V(xr - 92, c).L(b, c)
            put(n, adv, top + t * 0.42, 0, st(sk), *([bar(xr - 92, adv + LAP)] if r else []), cx=xr - 125)

        # reh
        w = 250 + s
        xr = b * 0.2 + w - h
        put("reh", xr + h + b, 235, DEEP, st(S(xr, 235).L(xr, 20).V(xr - w + h + 10, lo)), cx=xr - 40)
        w = 262 + s
        xr = b * 0.2 + w - h
        put("reh.fina", xr + h + 74, t + 40, DEEP, st(S(xr, t).L(xr, -8).V(xr - w + h + 10, lo, k=0.62)), bar(xr - h, xr + h + 74 + LAP), cx=xr + 6)

        # waw: a loop and the tail of reh
        for n, r in (("waw", 0), ("waw.fina", 1)):
            wl = 215 + s * 0.5
            xr = b * 0.2 + 290 + s * 0.6
            adv = xr + h + (60 if r else b)
            put(n, adv, 350, DEEP, self.loop(xr - wl, xr, 350), st(S(xr, 170).L(xr, 20).V(b * 0.2 + 10, lo)), *([bar(xr - wl / 2, adv + LAP)] if r else []), cx=xr - wl / 2)

        # seen: three teeth, then the bowl
        def seen(n, r, l):
            p = 132 + s * 0.72
            if l:
                w = 3 * p + (70 if r else b + h) + 40
                x3 = w - ((60 + h) if r else b + h)
                xs = [x3 - 2 * p, x3 - p, x3]
                put(n, w, TOOTH, 0, bar(-LAP, w + LAP) if r else bar(-LAP, x3), *[post(x, TOOTH - (0 if i != 1 else 26)) for i, x in enumerate(xs)] if r else
                    [post(xs[0], TOOTH), post(xs[1], TOOTH - 26), st(S(x3, TOOTH).L(x3, c + 100).V(x3 - 100, c))] + [], cx=xs[1])
                if not r:
                    g = self.G[n]
                    self.G[n] = (union(rect(-LAP, 0, x3 - 99, t), post(xs[0], TOOTH), post(xs[1], TOOTH - 26), st(S(x3, TOOTH).L(x3, c + 100).V(x3 - 100, c))), g[1], g[2])
            else:
                wb = 390 + s * 0.8
                xl, x1 = b + h, b + wb - h
                x3 = x1 + 2 * p
                adv = x3 + h + ((60 - h * 0 if r else b))
                last = [post(x3, TOOTH), bar(x1, adv + LAP)] if r else [st(S(x3, TOOTH).L(x3, c + 100).V(x3 - 100, c)), bar(x1, x3 - 99)]
                put(n, adv, TOOTH, DEEP, st(self.bowl(xl, x1, TOOTH)), post(x1 + p, TOOTH - 26), *last, cx=x1 + p, lx=(xl + x1) / 2)
        self.forms("seen", seen)

        # sad and tah share a long loop, pointed at its left
        def eye(x0, x1, top=340):
            y = top - t / 2
            sk = S(x0, c).C(x0 + (x1 - x0) * 0.22, c + 120, x0 + (x1 - x0) * 0.42, y, x0 + (x1 - x0) * 0.66, y).H(x1, (y + c) / 2 + 8).V(x1 - (x1 - x0) * 0.34, c)
            return union(clip(st(sk), rect(x0 - h * 0.2, 0, 9999, 999)), rect(x0, 0, x1 - (x1 - x0) * 0.33, t))

        def sad(n, r, l):
            e = 385 + s * 0.55
            if l:
                x0 = 62 + s * 1.05
                xt = x0 - s * 0.62
                x1 = x0 + e
                w = x1 + h + (30 if r else b)
                put(n, w, 340, 0, eye(x0, x1), post(xt, 215), bar(-LAP, w + LAP if r else x0 + 60), cx=x0 + e * 0.60)
            else:
                wb = 390 + s * 0.8
                xl, xm = b + h, b + wb - h
                x0 = xm + s * 0.62
                x1 = x0 + e
                w = x1 + h + (30 if r else b)
                put(n, w, 340, DEEP, eye(x0, x1), bar(xm, w + LAP if r else x0 + 60), st(self.bowl(xl, xm, 215)), cx=x0 + e * 0.60)
        self.forms("sad", sad)

        def tah(n, r, l):
            e = 385 + s * 0.55
            x0 = (40 if l else b + 6) + h * 0.4
            x1 = x0 + e
            w = x1 + h + (30 if r else b)
            put(n, w, 340, 0, eye(x0, x1), post(x0 + h + 62, STEM), bar(-LAP if l else x0 - h * 0.4, w + LAP if r else x0 + 60), cx=x0 + e * 0.66 + 14)
        self.forms("tah", tah)

        # ain
        def ain(n, r, l):
            if not l:
                w = 440 + s * 0.8
                xl, xr = b + h, b + w
                m = xl + 215
                if r:
                    adv = xr + 34
                    cx, ww, top = xr - 150 + 6, 108 + s * 0.56, 344
                    head = [self.wedge(cx, ww, top), bar(cx, adv + LAP)]
                    sk = S(cx + 20, c).C(cx - 90, c, xl, c - 40, xl, lo + 118).V(m, lo).L(xr - 30, lo)
                    put(n, adv, top, DEEP, *head, st(sk), cx=cx)
                else:
                    top = 398
                    y, q = top - t / 2, 128 + t * 0.2
                    head = st(S(xr - 62, y).L(xr - 140, y).H(xl + 78, (y + q) / 2).V(xr - 150, q).L(xr - 34, q))
                    sk = S(xr - 34, q).L(xl + 225, q).H(xl, lo + 160).V(m, lo).L(xr - 30, lo)
                    put(n, xr + b * 0.8, top, DEEP, head, st(sk), cx=xr - 150)
            elif r:
                w = 330 + s * 1.0
                put(n, w, 338, 0, self.wedge(w / 2, 108 + s * 0.56, 344), bar(-LAP, w + LAP))
            else:
                w = 370 + s * 0.6
                xr = w - b * 0.8
                y = 360 - t / 2
                put(n, w, 360, 0, st(S(xr - 46, y).L(xr - 130, y).H(xr - 270, (y + c) / 2 + 4).V(xr - 140, c)), bar(-LAP, xr), cx=xr - 140)
        self.forms("ain", ain)

        # feh and qaf
        def feh(n, r, l, name=None):
            wl = 210 + s * 0.55
            if l:
                x0 = (52 if r else 40) + h
                xr = x0 + wl
                w = xr + h + (52 if r else b)
                put(n, w, LOOP, 0, self.loop(x0, xr, LOOP), bar(-LAP, (w + LAP) if r else (x0 + xr) / 2), cx=(x0 + xr) / 2)
            else:
                tail = 420 + s * 0.3
                xl = b + h
                x0 = xl + tail
                xr = x0 + wl
                w = xr + h + (46 if r else b)
                put(n, w, LOOP, 0, self.loop(x0, xr, LOOP), st(self.flat(xl, (w + LAP) if r else (x0 + xr) / 2)), cx=(x0 + xr) / 2)
        self.forms("feh", feh)

        def qaf(n, r, l):
            if l:
                return
            wl = 210 + s * 0.55
            xl = b + h
            xr = xl + 395 + s * 0.35
            w = xr + h + (46 if r else b)
            put(n, w, LOOP, DEEP, self.loop(xr - wl, xr, LOOP), st(self.bowl(xl, xr, LOOP / 2)), *([bar(xr - wl / 2, w + LAP)] if r else []), cx=xr - wl / 2)
        self.forms("qaf", qaf, "nf")

        # kaf
        def kaf(n, r, l):
            if l:
                return
            xl = b + h
            xr = xl + 430 + s * 0.5
            w = xr + h + (56 if r else b)
            y = 330
            z = 62 + s * 0.10                     # the small sign inside
            cx = (xl + xr) / 2 + 12
            tt = t * 0.80
            sk = S(cx + z, y + 66).L(cx - z * 0.3, y + 66).H(cx - z, y + 42).C(cx - z, y + 6, cx + z, y + 12, cx + z, y - 32).V(cx + z * 0.3, y - 66).L(cx - z, y - 66)
            put(n, w, STEM, 0, st(self.flat(xl, xr, STEM)), st(sk, s * 0.78, tt * 0.92), *([bar(xr - 128, w + LAP)] if r else []))
        self.forms("kaf", kaf, "nf")

        def keheh(n, r, l, gaf=False):
            pre = 0 if l else 330 + s * 0.2
            xl = 60 + h + pre
            xr = xl + 235 + s * 0.35
            w = xr + h + (40 if r else b * 0.7)
            top = STEM + 5
            arm = self.f.dg(xl + 14, 452, xr + 66, top - 40, s * 0.93)
            arm = clip(arm, rect(xl - h * 0.2, -999, 9999, 9999))
            sk = S(xl + h * 0.5, 470).C(xl + 30, 330, xr, 300, xr, c + 110).V(xr - 110, c)
            sk = sk.L(-LAP, c) if l else sk.L(b + h + 128, c).H(b + h, c + 128).L(b + h, 262)
            put(n, w, top, 0, st(sk), arm, *([bar(xr - 110, w + LAP)] if r else []), cx=(xl + xr) / 2)
        self.forms("keheh", keheh)

        # lam
        def lam(n, r, l):
            if l and r:
                w = 210 + s
                put(n, w, STEM, 0, post(w / 2, STEM), bar(-LAP, w + LAP))
            elif l:
                w = 118 + s + b
                x = w - b - h
                put(n, w, STEM, 0, st(S(x, STEM).L(x, c + 105).V(x - 105, c).L(-LAP, c)), cx=x)
            else:
                xl = b + h
                xr = xl + 385 + s * 0.3
                w = xr + h + (56 if r else b)
                put(n, w, STEM, DEEP, st(self.bowl(xl, xr, STEM)), *([bar(xr, w + LAP)] if r else []), cx=(xl + xr) / 2)
        self.forms("lam", lam)

        # meem
        def meem(n, r, l):
            wl, top = 196 + s * 0.55, 300 + t * 0.15
            if l:
                x0 = (44 if r else 40) + h
                xr = x0 + wl
                w = xr + h + (44 if r else b)
                put(n, w, top, 0, self.loop(x0, xr, top), bar(-LAP, (w + LAP) if r else (x0 + xr) / 2))
            else:
                xt = b + h
                x0 = xt + 60 + s * 0.45
                xr = x0 + wl
                w = xr + h + (40 if r else b)
                put(n, w, top, DEEP - 10, self.loop(x0, xr, top), st(S((x0 + xr) / 2, c).L(xt + 100, c).H(xt, c - 100).L(xt, DEEP - 10)), *([bar((x0 + xr) / 2, w + LAP)] if r else []))
        self.forms("meem", meem)

        # heh
        wl, top = 262 + s * 0.6, 402
        x0 = b + h
        put("heh", x0 + wl + h + b, top, 0, self.loop(x0, x0 + wl, top))
        x0, top = b + h, 430
        xr = x0 + 210 + s * 0.45
        w = xr + h + 60
        put("heh.fina", w, top, 0, post(xr, top), st(S(xr, 322).L(xr - 40, 322).H(x0, (322 + c) / 2).V(x0 + 130, c).L(w + LAP, c)), cx=(x0 + xr) / 2)
        x0 = 46 + h
        wl = 340 + s * 0.95
        xr = x0 + wl
        put("heh.init", xr + h + b, 415, 0, self.loop(x0, xr, 415), bar(-LAP, (x0 + xr) / 2), st(S(x0 + wl * 0.46, 415 - c).C(x0 + wl * 0.60, 300, x0 + wl * 0.60, 130, x0 + wl * 0.42, c)))
        wl = 200 + s * 0.6
        x0 = 56 + h
        w = 2 * x0 + wl
        put("heh.medi", w, 326, DEEP - 24, self.loop(x0, x0 + wl, 326), self.loop(x0 + 6, x0 + wl - 6, t, DEEP - 24), bar(-LAP, w + LAP))

        # yeh without dots, alone and last
        xl = b + h
        xr = xl + 440 + s * 0.4
        m = xl + 220
        y = 352 - t / 2
        mid = 104
        sk = S(xr - 6, y).L(xr - 90, y).H(xr - 214, (y + mid) / 2).V(xr - 110, mid).H(xr, (mid + lo) / 2).V(xr - 130, lo).L(xl + 150, lo).H(xl, lo + 130).L(xl, 40)
        put("yeh", xr + h + b, 352, DEEP, st(sk), cx=(xl + xr) / 2)
        lo2 = DEEP + t / 2
        xr = xl + 400 + s * 0.4
        w = xr + h + 34
        w = xr + h + 74
        sk = S(xr, t).L(xr, -20).V(xr - 126, lo2, k=0.62).L(xl + 150, lo2).H(xl, lo2 + 130).L(xl, 46)
        put("yeh.fina", w, 160, DEEP, st(sk), bar(xr - h, w + LAP), cx=(xl + xr) / 2)

        # hamza alone, and the small one that rides on another letter
        put("hamza", 2 * b + 262 + s * 0.5, 350, 0, shift(self.hamza(262 + s * 0.5, 350, s, t), b, 0))
        k = 0.72 - max(f_g, 0) * 0.0014
        self.small = self.hamza((230 + s * 0.4) * 0.80, 238, s * k, t * k)
        self.smallw = (230 + s * 0.4) * 0.80

        # lam and alef together
        for n, r in (("lamalef", 0), ("lamalef.fina", 1)):
            xl = b + 6
            xr = xl + 330 + s * 1.1
            w = xr + h + (56 if r else b)
            sk = S(xr, STEM).L(xr, c + 120).V(xr - 150, c).L(xl + 150, c)
            put(n, w, STEM, 0, st(sk), clip(self.f.dg(xl, STEM + 40, xl + 236 + s * 0.35, 0, s), rect(-99, 0, 9999, STEM)), *([bar(xr - 150, w + LAP)] if r else []), cx=xl + h + 8)

    def hamza(self, w, h, s, t):
        """A small open round on a slanting foot."""
        y, x0 = h - t / 2, s / 2 + w * 0.06
        foot = t + w * 0.04
        q = foot + t * 0.45
        up = self.S(w * 0.90, y).L(w * 0.62, y).H(x0, (y + q) / 2 + t * 0.1).V(w * 0.56, q).L(w * 0.8, q + w * 0.02)
        base = poly((0, 0), (w, w * 0.17), (w, w * 0.17 + t), (0, t))
        return union(self.st(up, s, t), base)

    def tooth(self, n, r, top):
        s, t, c, b = self.s, self.t, self.c, self.b
        if r:
            w = 176 + s * 1.18
            self.put(n, w, top, 0, self.post(w / 2, top), self.bar(-LAP, w + LAP))
        else:
            w = 104 + s + b
            x = w - b - s / 2
            self.put(n, w, top, 0, self.st(self.S(x, top).L(x, c + 100).V(x - 100, c).L(-LAP, c)), cx=x - 14)

    def wedge(self, cx, half, top):
        """The closed head of ain inside a word: flat on top, narrow at the bar."""
        s, t = self.s, self.t
        out = poly((cx - half - s * 0.28, top), (cx + half + s * 0.28, top), (cx + half + s * 0.28, top - t * 0.9), (cx + s * 0.62, 0), (cx - s * 0.62, 0), (cx - half - s * 0.28, top - t * 0.9))
        inn = half - s * 0.42
        eye = poly((cx - inn, top - t), (cx + inn, top - t), (cx, t * 1.02))
        return minus(out, eye)
