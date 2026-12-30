"""Hangul of Nodalia Arco: every syllable is put together from letters drawn for the room they get.

A letter is drawn by its box and its two stroke widths, never scaled, so a stroke has the same weight in a
crowded syllable and in an open one apart from the thinning chosen here."""
import math

from geom import Skel, poly, rect, stroke, union

LEAD = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
VOWEL = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
TAIL = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"
SPLIT = {"ㄲ": "ㄱㄱ", "ㄸ": "ㄷㄷ", "ㅃ": "ㅂㅂ", "ㅆ": "ㅅㅅ", "ㅉ": "ㅈㅈ", "ㄳ": "ㄱㅅ", "ㄵ": "ㄴㅈ", "ㄶ": "ㄴㅎ", "ㄺ": "ㄹㄱ",
         "ㄻ": "ㄹㅁ", "ㄼ": "ㄹㅂ", "ㄽ": "ㄹㅅ", "ㄾ": "ㄹㅌ", "ㄿ": "ㄹㅍ", "ㅀ": "ㄹㅎ", "ㅄ": "ㅂㅅ"}
ADV, TOP, FOOT = 920, 792, -78
SIDE, UNDER = "ㅏㅐㅑㅒㅓㅔㅕㅖㅣ", "ㅗㅛㅜㅠㅡ"
MIXED = {"ㅘ": "ㅗㅏ", "ㅙ": "ㅗㅐ", "ㅚ": "ㅗㅣ", "ㅝ": "ㅜㅓ", "ㅞ": "ㅜㅔ", "ㅟ": "ㅜㅣ", "ㅢ": "ㅡㅣ"}


class Hangul:
    def __init__(self, f):
        self.f = f
        self.S0 = f.s * 0.885 - max(f.g, 0) * 0.13
        self.T0 = f.t * 0.880 - max(f.g, 0) * 0.13

    def pens(self, thin=1.0):
        k = 1 - (1 - thin) * (1 + self.f.g / 130)       # crowding costs a bold face more than a light one
        return self.S0 * k, self.T0 * k

    # ---- letters in a box
    def letter(self, ch, x0, y0, x1, y1, thin=1.0, where="side"):
        """where: beside a standing vowel, over a lying one, or at the foot of the syllable."""
        if ch in SPLIT:
            return self.pair(SPLIT[ch], x0, y0, x1, y1, thin, where)
        s, t = self.pens(thin)
        w, h, m = x1 - x0, y1 - y0, (x0 + x1) / 2
        t = min(t, h * {"ㅂ": 0.245, "ㄹ": 0.25, "ㅌ": 0.25}.get(ch, 1))      # three bars leave room between them
        s = min(s, w * 0.375) if ch in "ㅁㅂ" else s                            # a quarter of the width stays open
        bar = lambda y, a=x0, b=x1: rect(a, y, b, y + t)
        post = lambda x, a=y0, b=y1: rect(x, a, x + s, b)
        if ch in "ㄱㅋ":
            out = [bar(y1 - t)]
            if where == "side":
                k = min(0.60 * w, h * 0.60)
                sk = Skel(x1 - s / 2, y1 - t / 2, k=0.60).L(x1 - s / 2, y1 - t)
                a = poly((x1 - s, y1), (x1, y1), (x1, y1 - t), (x1 - s, y1 - t))
                out += [a, self.sweep(x1, y1 - t * 0.6, x1 - k, y0, s)]
                if ch == "ㅋ":
                    y = y0 + h * 0.50
                    out.append(rect(x0 + w * 0.04, y - t / 2, x1 - s * 0.9 - k * 0.10, y + t / 2))
            else:
                out.append(post(x1 - s))
                if ch == "ㅋ":
                    y = y0 + (h - t) * 0.47
                    out.append(bar(y, x0, x1 - s / 2))
            return union(*out)
        if ch == "ㄴ":
            return union(post(x0), bar(y0))
        if ch in "ㄷㅌ":
            out = [post(x0), bar(y0), bar(y1 - t)]
            if ch == "ㅌ":
                out.append(bar(y0 + (h - t) / 2, x0, x1 - w * 0.03))
            return union(*out)
        if ch == "ㄹ":
            c = y0 + (h - t) / 2
            return union(bar(y1 - t), bar(c), bar(y0), post(x1 - s, c, y1), post(x0, y0, c + t))
        if ch == "ㅁ":
            return union(post(x0), post(x1 - s), bar(y0), bar(y1 - t))
        if ch == "ㅂ":
            return union(post(x0), post(x1 - s), bar(y0), bar(y0 + (h - t) * 0.50))
        if ch == "ㅅ":
            return self.legs(m, x0, x1, y0, y1, s)
        if ch in "ㅈㅊ":
            top = y1
            out = []
            if ch == "ㅊ":
                n = self.dot(thin)
                out.append(self.lid(m, y1, n))
                top = y1 - n - self.air(h)
            out += [rect(x0 + w * 0.03, top - t, x1 - w * 0.03, top), self.legs(m, x0, x1, y0, top - t * 0.5, s, flat=True)]
            return union(*out)
        if ch == "ㅇ":
            return self.ring(x0, y0, x1, y1, min(s, w * 0.30), min(t, h * 0.30))
        if ch == "ㅍ":
            i = w * 0.235
            return union(bar(y0), bar(y1 - t), post(x0 + i - s / 2), post(x1 - i - s / 2))
        if ch == "ㅎ":
            # The mark, the bar and the ring share the height: where it runs out, all of them get thinner together,
            # so the ring always keeps an eye of a third of its height.
            air = self.air(h)
            t = min(t, (h - 2 * air) / 4.72)
            n = min(self.dot(thin), t * 1.02)
            top = y1 - n - air
            r = top - t - air
            ww = min(w * (0.86 if h > 200 else 0.92), (r - y0) * 1.55)
            return union(self.lid(m, y1, n), rect(x0, top - t, x1, top), self.ring(m - ww / 2, y0, m + ww / 2, r, min(s, ww * 0.30), min(t, (r - y0) * 0.37)))
        raise KeyError(ch)

    def dot(self, thin):
        return self.pens(thin)[1] * 1.02

    def air(self, h):
        return max(h * 0.068, 18 - self.f.g * 0.05)

    def lid(self, m, y1, n):
        """The mark over ㅊ and ㅎ: the node, drawn out."""
        w = n * 1.95
        r = n * (0.16 if not self.f.tech else 0.06)
        return self.f._node(m - w / 2, y1 - n, m + w / 2, y1, r, r * 0.45)

    def ring(self, x0, y0, x1, y1, s, t):
        o = 4
        return self.f.ring(x0 - o, y0 - o, x1 + o, y1 + o, s, t, k=0.62 if not self.f.tech else 0.72)

    def sweep(self, x, y, xe, ye, s):
        """The leg of ㄱ beside a standing vowel: down, then away to the left."""
        h = y - ye
        c = [(x - s / 2, y), (x - s / 2, y - h * 0.46), (x - s / 2 - (x - xe) * 0.42, ye + h * 0.22), (xe + s * 0.32, ye)]
        return self.tape(c, s)

    def legs(self, m, x0, x1, y0, y1, s, flat=False):
        """The two legs of ㅅ: from one point, bending out to the feet."""
        h = y1 - y0
        a = h * (0.60 if not flat else 0.62)

        def foot(out, dx, dy):
            """How far in the middle of a foot stands, so its corner lands on the edge of the box."""
            return max(0.30 * s, min(0.5 * s * math.hypot(dx, dy) / dy, out * (0.27 if out > 160 else 0.46)) * 0.95)
        fl = foot(m - x0, (m - x0) * 0.40, h * 0.23)
        fr = foot(x1 - m, (x1 - m) * 0.38, a * 0.24)
        l = [(m, y1), (m - s * 0.02, y0 + h * 0.54), (x0 + (m - x0) * 0.52, y0 + h * 0.23), (x0 + fl, y0)]
        # The right leg grows out of the left one, wherever the bend has taken it at that height.
        t = min((i / 40 for i in range(41)), key=lambda t: abs(sum(w * q[1] for w, q in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), l)) - y0 - a))
        root = sum(w * q[0] for w, q in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), l))
        v = 0.93
        lw = self.tape(l, s * v, top=y1)
        r = [(min(m, root + s * 0.10), y0 + a), (m + (x1 - m) * 0.16, y0 + a * 0.62), (m + (x1 - m) * 0.55, y0 + a * 0.24), (x1 - fr, y0)]
        rw = self.tape(r, s * v, top=None)
        return union(lw, rw)

    def tape(self, c, s, top=None, n=18):
        """A curved stroke of even weight, cut level at its foot."""
        def at(t):
            u = 1 - t
            return tuple(u**3 * c[0][i] + 3 * u * u * t * c[1][i] + 3 * u * t * t * c[2][i] + t**3 * c[3][i] for i in (0, 1))

        def way(t):
            u = 1 - t
            d = [3 * u * u * (c[1][i] - c[0][i]) + 6 * u * t * (c[2][i] - c[1][i]) + 3 * t * t * (c[3][i] - c[2][i]) for i in (0, 1)]
            q = math.hypot(*d) or 1
            return d[0] / q, d[1] / q
        from pathops import Path
        def offset(side):
            """One cubic whose ends and handles keep the distance to the centre line."""
            p0, p3, d0, d3 = at(0), at(1), way(0.001), way(1)
            o = lambda p, d: (p[0] - d[1] * side * s / 2, p[1] + d[0] * side * s / 2)
            a, b = o(p0, d0), o(p3, d3)
            want = o(at(0.5), way(0.5))
            l0 = math.hypot(c[1][0] - c[0][0], c[1][1] - c[0][1]); l3 = math.hypot(c[3][0] - c[2][0], c[3][1] - c[2][1])
            best = None
            for i in range(50, 151, 5):
                for j in range(50, 151, 5):
                    q = [a, (a[0] + d0[0] * l0 * i / 100, a[1] + d0[1] * l0 * i / 100), (b[0] - d3[0] * l3 * j / 100, b[1] - d3[1] * l3 * j / 100), b]
                    e = 0
                    for t in (0.25, 0.5, 0.75):
                        u = 1 - t
                        g = [u**3 * q[0][k] + 3 * u * u * t * q[1][k] + 3 * u * t * t * q[2][k] + t**3 * q[3][k] for k in (0, 1)]
                        w, z = at(t), way(t)
                        e += abs(abs((g[0] - w[0]) * -z[1] + (g[1] - w[1]) * z[0]) - s / 2)
                    if best is None or e < best[0]:
                        best = (e, q, d3)
            return best[1], best[2]
        (l, d), (r, _) = offset(1), offset(-1)
        foot = c[3][1]
        ext = lambda p: (p[0] + d[0] * (foot - p[1]) / d[1], foot) if abs(d[1]) > 0.05 else p
        p = Path()
        far = lambda q: (q[0] + d[0] * s, q[1] + d[1] * s)
        p.moveTo(*l[0]); p.cubicTo(*l[1], *l[2], *l[3]); p.lineTo(*far(l[3])); p.lineTo(*far(r[3])); p.lineTo(*r[3]); p.cubicTo(*r[2], *r[1], *r[0]); p.close()
        p.simplify(fix_winding=True)
        from geom import clip
        return clip(p, rect(-2000, foot, 3000, top if top is not None else 3000))

    def pair(self, two, x0, y0, x1, y1, thin, where):
        a, b = two
        w = x1 - x0
        thin *= 0.90 if where != "foot" else 0.88
        gap = max(w * 0.075, 26) - max(self.f.g, 0) * 0.08
        share = {"ㄹ": 1.06, "ㅅ": 1.10, "ㅈ": 1.12, "ㅎ": 1.12, "ㄴ": 0.90, "ㄱ": 0.94, "ㅁ": 0.98}
        p, q = share.get(a, 1), share.get(b, 1)
        if a == b and a in "ㅅㅈ":
            gap = max(gap * 0.8, 20)
        cut = (w - gap) * p / (p + q)
        return union(self.letter(a, x0, y0, x0 + cut, y1, thin, where), self.letter(b, x0 + cut + gap, y0, x1, y1, thin, where))

    # ---- vowels
    def standing(self, v, x0, x1, y0, y1, thin=1.0):
        """A standing vowel whose ink fills x0..x1."""
        s, t = self.pens(thin)
        mid = (y0 + y1) / 2 + (y1 - y0) * 0.02
        d = max((y1 - y0) * 0.105, t / 2 + 17)
        post = lambda x: rect(x, y0, x + s, y1)
        tick = lambda y, a, b: rect(a, y - t / 2, b, y + t / 2)
        ys = [mid] if v in "ㅏㅐㅓㅔ" else [mid + d, mid - d] if v != "ㅣ" else []
        if v in "ㅏㅑ":
            return union(post(x0), *[tick(y, x0, x1) for y in ys])
        if v in "ㅐㅒ":
            s = min(s, (x1 - x0 - 50) / 2)
            return union(post(x0), post(x1 - s), *[tick(y, x0, x1) for y in ys])
        if v in "ㅓㅕ":
            return union(post(x1 - s), *[tick(y, x0, x1) for y in ys])
        if v in "ㅔㅖ":
            gap = s * 0.98 + 34 - max(self.f.g, 0) * 0.42
            a = x1 - s - gap - s * 0.0
            a = x1 - 2 * s - max(46 - max(self.f.g, 0) * 0.16, 30)
            return union(rect(a, y0 + (y1 - y0) * 0.035, a + s, y1 - (y1 - y0) * 0.035), post(x1 - s), *[tick(y, x0, a + s) for y in ys])
        return post(x1 - s)

    def lying(self, v, x0, x1, y, reach, thin=1.0):
        """A lying vowel: bar centred on y, short strokes that end at reach."""
        s, t = self.pens(thin)
        m, w = (x0 + x1) / 2, x1 - x0
        xs = {"ㅗ": [m], "ㅜ": [m], "ㅛ": [m - w * 0.165, m + w * 0.165], "ㅠ": [m - w * 0.165, m + w * 0.165], "ㅡ": []}[v]
        lo, hi = min(y, reach), max(y, reach)
        return union(rect(x0, y - t / 2, x1, y + t / 2), *[rect(x - s / 2, lo, x + s / 2, hi) for x in xs])

    # ---- the room each part gets
    def room(self, l, v, tail):
        """Boxes and thinning: (lead box, thin), [vowel drawings], (tail box, thin)."""
        f, B = self.f, 6 * max(self.f.g, 0) / 80
        heavy = l in SPLIT
        out = []
        dense = 0.92 if tail in SPLIT or tail in "ㄹㅌㅍㅎㅊ" else 0.96
        if v in SIDE:
            y0, y1 = (108, 706) if not tail.strip() else (372, 770)
            vy0, vy1 = (FOOT, TOP) if not tail.strip() else (302, TOP)
            th = 1.0 if not tail.strip() else 0.95
            if v in "ㅐㅒㅔㅖ":
                th *= 0.95
            box = {"ㅏ": (656, 880, 556), "ㅑ": (656, 880, 556), "ㅣ": (0, 796, 640), "ㅓ": (520, 796, 494), "ㅕ": (520, 796, 494),
                   "ㅐ": (572, 818, 474), "ㅒ": (572, 818, 474), "ㅔ": (468, 826, 440), "ㅖ": (468, 826, 440)}[v]
            x0 = 62
            x1 = box[2] + (14 if heavy else 0)
            if v == "ㅣ":
                x1 = min(x1, box[1] - self.pens(th)[0] - 46)        # a heavy post leaves the letter less room
            if l == "ㅇ":
                x0 += 4; x1 -= 4
            lead = (x0, y0, x1, y1)
            if v in "ㅓㅔㅕㅖ" and l in "ㄱㅋㄲ":
                lead = (x0, y0, x1 - 6, y1)
            out.append(self.standing(v, box[0], box[1], vy0, vy1, th))
            return lead, th * (0.93 if heavy else 1), "side", out, (188, FOOT, 806, 226), dense * th
        if v in UNDER:
            if not tail.strip():
                y0, y1 = (376, 776) if v in "ㅗㅛ" else (404, 776) if v in "ㅜㅠ" else (330, 748)
                if v in "ㅗㅛ":
                    out.append(self.lying(v, 42, 878, 62, 320, 1.0))
                elif v in "ㅜㅠ":
                    out.append(self.lying(v, 42, 878, 268, FOOT, 1.0))
                else:
                    out.append(self.lying(v, 42, 878, 118, 118, 1.0))
                return (156, y0, 764, y1), (0.93 if heavy else 0.99), "over", out, None, 1
            if v in "ㅗㅛ":
                out.append(self.lying(v, 42, 878, 322, 446, 0.94)); y0 = 484
            elif v in "ㅜㅠ":
                out.append(self.lying(v, 42, 878, 402, 268, 0.94)); y0 = 494
            else:
                out.append(self.lying(v, 42, 878, 352, 352, 0.94)); y0 = 452
            return (164, y0, 756, TOP), (0.86 if heavy else 0.90), "over", out, (172, FOOT, 748, 218 if v not in "ㅡ" else 236), dense * 0.94
        a, b = MIXED[v]
        x1 = {"ㅣ": 0, "ㅏ": -72, "ㅓ": 0, "ㅐ": -80, "ㅔ": -70}[b]
        right = {"ㅣ": (0, 806), "ㅏ": (700, 892), "ㅓ": (612, 806), "ㅐ": (636, 836), "ㅔ": (560, 836)}[b]
        end = {"ㅣ": 660, "ㅏ": 636, "ㅓ": 640, "ㅐ": 574, "ㅔ": 610}[b]
        th = 0.95 if b not in "ㅐㅔ" else 0.89
        if b == "ㅔ":
            end = min(end, right[1] - 2 * self.pens(th)[0] - max(46 - max(self.f.g, 0) * 0.16, 30) - 36)
        if not tail.strip():
            bar, reach, y0 = {"ㅗ": (122, 330, 380), "ㅜ": (282, 0, 402), "ㅡ": (150, 150, 346)}[a]
            if a == "ㅜ":
                reach = FOOT + 40
            vy0, y1 = FOOT, 760
        else:
            bar, reach, y0 = {"ㅗ": (342, 456, 492), "ㅜ": (412, 280, 498), "ㅡ": (356, 356, 452)}[a]
            vy0, y1, th = 268, 784, th * 0.94
        lead = (78, y0, end - 82, y1)
        out.append(self.lying(a, 38, end, bar, reach, th))
        if b in "ㅓㅔ":
            s, t = self.pens(th)
            y = (bar + TOP) / 2 if False else bar - max(118 if not tail.strip() else 84, t + 34)
            out.append(self.part(b, right, vy0, TOP, y, th))
        else:
            out.append(self.standing(b, right[0], right[1], vy0, TOP, th))
        return lead, th * (0.92 if heavy else 0.97), "over", out, (188, FOOT, 806, 206), dense * 0.95

    def part(self, b, right, y0, y1, y, thin):
        """ㅓ and ㅔ after ㅜ: their tick passes under the bar."""
        s, t = self.pens(thin)
        x0, x1 = right
        if b == "ㅓ":
            return union(rect(x1 - s, y0, x1, y1), rect(x0 - 60, y - t / 2, x1, y + t / 2))
        a = x1 - 2 * s - max(46 - max(self.f.g, 0) * 0.16, 30)
        return union(rect(a, y0 + 26, a + s, y1 - 26), rect(x1 - s, y0, x1, y1), rect(x0 - 40, y - t / 2, a + s, y + t / 2))

    def syllable(self, ch):
        n = ord(ch) - 0xAC00
        l, v, t = LEAD[n // 588], VOWEL[n % 588 // 28], TAIL[n % 28]
        lead, th, where, vowels, foot, ft = self.room(l, v, t)
        out = [self.letter(l, *lead, th, where), *vowels]
        if t.strip():
            out.append(self.letter(t, *foot, ft, "foot"))
        return out
