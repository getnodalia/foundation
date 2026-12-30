"""Proportions, weights and shared parts of Nodalia Arco."""
import math

from pathops import Path

from geom import Skel, affine, clip, diagonal, minus, poly, rect, shift, stroke, union

UPM = 1000
X, C, A, D, OV = 535, 715, 760, -212, 11

# name: (usWeightClass, stem)
WEIGHTS = {
    "Light": (300, 64), "Regular": (400, 86), "Medium": (500, 107),
    "SemiBold": (600, 126), "Bold": (700, 146), "ExtraBold": (800, 166),
}


class Glyph:
    __slots__ = ("shape", "zone", "adv", "lsb", "rsb", "marks", "like", "dx")

    def __init__(self, shape, zone="x", adv=None, lsb=None, rsb=None, marks=None, like=None):
        self.shape, self.zone, self.adv, self.lsb, self.rsb = shape, zone, adv, lsb, rsb
        self.marks = marks or {}
        self.like = like            # (left class, right class): spaced and kerned like these glyphs
        self.dx = 0


class Face:
    def __init__(self, stem, tech=False, slant=0.0):
        self.tech, self.slant = tech, slant
        self.s = stem * (0.97 if tech else 1.0)
        self.g = g = stem - 86
        self.t = self.s * (0.915 - 0.0011 * g)
        self.sc = self.s * 1.05         # capitals are drawn a little heavier
        self.tc = self.t * 1.03
        self.k = 0.74 if tech else 0.585
        self.j = max(0.42, 0.60 - 0.0022 * g)   # how much a curve thins where it leaves a stem
        self.v = max(0.70, 0.90 - 0.0024 * g)   # the same for diagonals at a vertex
        self.w = max(0.56, 0.82 - 0.0030 * g)   # a curve where it leaves a stem
        self.step = 51 - max(g, 0) * 0.08               # and how far below the stem's end it does
        self.nd = self.s * 1.24 - g * 0.14      # side of the node
        self.wide = 1.0         # a letter drawn to be narrowed later: its nodes are drawn this much wider
        self.mids, self.feet, self.unders, self.beside = {}, {}, {}, {}   # where marks go on letters drawn anew
        self.G = {}

    # ---- pens
    def S(self, x, y, w=1.0, k=None):
        return Skel(x, y, w, k or self.k)

    def st(self, sk, s=None, t=None):
        return stroke(sk, s or self.s, t or self.t, self.slant)

    def cap(self, sk):
        return stroke(sk, self.sc, self.tc, self.slant)

    def dg(self, x0, y0, x1, y1, w0=None, w1=None):
        w0 = w0 or self.s
        return diagonal(x0, y0, x1, y1, w0, w1, self.slant)

    def hb(self, x0, x1, y, t=None):
        """Horizontal bar centred on y."""
        t = t or self.t
        return rect(x0, y - t / 2, x1, y + t / 2)

    def vb(self, x, y0, y1, s=None):
        """Vertical bar whose left edge is x."""
        return rect(x, y0, x + (s or self.s), y1)

    # ---- parts
    def node(self, cx, cy, a=None):
        """The mark's node: a square with softly rounded corners."""
        a = (a or self.nd) / 2
        r = a * (0.30 if not self.tech else 0.12)
        q = r * 0.4477
        x0, y0, x1, y1 = cx - a, cy - a, cx + a, cy + a
        if self.wide != 1.0:
            return affine(self._node(x0, y0, x1, y1, r, q), a=self.wide, e=cx * (1 - self.wide))
        return self._node(x0, y0, x1, y1, r, q)

    @staticmethod
    def _node(x0, y0, x1, y1, r, q):
        p = Path()
        p.moveTo(x0 + r, y0); p.lineTo(x1 - r, y0); p.cubicTo(x1 - q, y0, x1, y0 + q, x1, y0 + r)
        p.lineTo(x1, y1 - r); p.cubicTo(x1, y1 - q, x1 - q, y1, x1 - r, y1)
        p.lineTo(x0 + r, y1); p.cubicTo(x0 + q, y1, x0, y1 - q, x0, y1 - r)
        p.lineTo(x0, y0 + r); p.cubicTo(x0, y0 + q, x0 + q, y0, x0 + r, y0); p.close()
        return p

    def ring(self, x0, y0, x1, y1, s=None, t=None, k=None):
        """Oval ring whose outer box is given."""
        s, t = s or self.s, t or self.t
        a, b, lo, hi = x0 + s / 2, x1 - s / 2, y0 + t / 2, y1 - t / 2
        m, c = (a + b) / 2, (lo + hi) / 2
        sk = self.S(m, hi, k=k).H(b, c).V(m, lo).H(a, c).V(m, hi)
        return self.st(sk, s, t)

    def spring(self, x, level, m, yc, side=1, up=1, s=None, t=None, deep=1.0, ahead=None):
        """What joins a stem to the flat of a curve at (m, yc): thin at the stem, full weight at the flat.

        x is the stem's edge, level its end (top when up is 1), side the way the curve goes. Its two edges
        are drawn apart, each in one sweep, so neither can bend or fold however heavy the face is, and the
        outer one meets the stem a clear step from its end: the corner stays a corner at every weight.
        ahead gives the radii of the quarter that follows the flat, so the bend carries over it.
        Gives the shape and the height at which its inner edge meets the stem."""
        s, t = s or self.s, t or self.t
        yo = level - up * self.step * deep
        yi = yo - up * s * self.w * 1.12
        dx = abs(m - x)

        def edge(y0, y3, turn, out, a):
            """One sweep from the stem to the flat, arriving there as bent as the curve that goes on."""
            dy = abs(y3 - y0)
            flat = dx * 0.55
            if ahead:
                rx, ry = ahead[0] + out * s / 2, ahead[1] + out * t / 2
                bend = (1 - self.k) * ry / (self.k * rx) ** 2
                flat = min(max(math.sqrt(dy * (1 - a) / bend), dx * 0.44), dx * 0.55)
            slope = math.tan(math.radians(turn))
            run = min(dy * a / slope, (dx - flat) * 0.96)
            slope = dy * a / run
            back = s * 0.5
            return (x - side * back, y0 - up * back * slope), (x, y0), (x + side * run, y0 + up * dy * a), (m - side * flat, y3), (m, y3)

        o = edge(yo, yc + up * t / 2, 41 if not self.tech else 43, 1, 0.47 if not self.tech else 0.64)
        i = edge(yi, yc - up * t / 2, 47, -1, 0.60 if not self.tech else 0.72)
        p = Path()
        p.moveTo(*o[0]); p.lineTo(*o[1]); p.cubicTo(*o[2], *o[3], *o[4])
        p.lineTo(*i[4]); p.cubicTo(*i[3], *i[2], *i[1]); p.lineTo(i[0][0], yi); p.close()
        p.simplify(fix_winding=True)
        return p, yi

    def bowl(self, x, w, lo=0, hi=X, ov=OV, s=None, t=None):
        """Bowl on the right of a stem whose left edge is x."""
        s, t = s or self.s, t or self.t
        a, b = x + s / 2, x + w - s / 2
        yb, yt = lo - ov + t / 2, hi + ov - t / 2
        m = a + (b - a) * (0.53 + max(self.g, 0) * 0.0004)
        go = (b - m, (yt - yb) / 2)
        return union(self.spring(x + s, hi, m, yt, 1, 1, s, t, 0.85, go)[0], self.spring(x + s, lo, m, yb, 1, -1, s, t, 0.85, go)[0],
                     self.st(self.S(m, yt).H(b, (yb + yt) / 2).V(m, yb), s, t))

    def arch(self, x, w, hi=X, base=0, ov=OV, s=None):
        """The arch of the mark: leaves the stem thin, turns and lands as a full stem."""
        s = s or self.s
        a, b, yc = x + s / 2, x + w - s / 2, hi + ov - self.t / 2
        r = (b - a) / 2
        m = a + (b - a) * (0.54 + max(self.g, 0) * 0.0007)
        return union(self.spring(x + s, hi, m, yc, 1, 1, s, ahead=(b - m, r * 1.06))[0], self.st(self.S(m, yc).H(b, yc - r * 1.06).L(b, base), s))

    def ess(self, w, lo, hi, s=None, t=None, head=True, foot=True):
        s, t = s or self.s, t or self.t
        a, b, yb, yt = s / 2, w - s / 2, lo + t / 2, hi - t / 2
        h = yt - yb
        mt, mb = w * 0.505, w * 0.49
        yu, yl = yt - h * 0.262, yb + h * 0.272
        au = a + w * 0.018
        # the spine's two edges, each with a long leg outside the turn and a short one inside
        fall = yu - yl
        gap = t * 1.28
        both = 2 * fall - (b - au) * (0.42 if not self.tech else 0.30)
        far, near = (both + gap) / 2, max((both - gap) / 2, fall * 0.26)
        r = s / 2
        p = Path()
        p.moveTo(au - r, yu); p.cubicTo(au - r, yu - far, b - r, yl + near, b - r, yl)
        p.lineTo(b + r, yl); p.cubicTo(b + r, yl + far, au + r, yu - near, au + r, yu); p.close()
        out = [self.st(self.S(mt, yt).H(au, yu), s, t), p, self.st(self.S(mb, yb).H(b, yl), s, t)]
        if head:
            out.append(self.st(self.S(mt, yt).end(b - w * 0.03, yt - h * 0.235), s * 0.98, t))
        if foot:
            out.append(self.st(self.S(mb, yb).end(a - w * 0.004, yb + h * 0.235), s, t))
        return union(*out)

    def vee(self, x, w, h, s=None, v=None):
        """Two diagonals meeting on the baseline."""
        s, v = s or self.s, v or self.v
        m, e = x + w / 2, s * 0.56
        o = s * 0.10
        return [self.dg(m - o, 0, x + e, h, s * v, s), self.dg(m + o, 0, x + w - e, h, s * v, s)]

    def zed(self, x0, x1, y0, y1, w):
        """Diagonal whose outer edges meet the corners of the bars above and below."""
        hw = w * 0.6
        for _ in range(16):
            hw = w * math.hypot(x1 - x0 - 2 * hw + self.slant * (y1 - y0), y1 - y0) / (y1 - y0) / 2
        return poly((x0, y0), (x0 + 2 * hw, y0), (x1, y1), (x1 - 2 * hw, y1))

    def half(self, x0, y0, x1, y1, right=True):
        """Half plane beside the line through two points."""
        k, far = (x1 - x0) / (y1 - y0), 4000 if right else -4000
        lo, hi = -900, 1700
        return poly((x0 + k * (lo - y0), lo), (far, lo), (far, hi), (x0 + k * (hi - y0), hi))

    def comma(self, cx, y, a=None):
        """Node with a tail; y is the centre of the node."""
        a = (a or self.nd) / 2
        tail = poly((cx - a * 0.12, y - a * 0.9), (cx + a, y - a * 0.9), (cx + a, y - a * 0.55), (cx - a * 0.02, y - a * 3.05), (cx - a * 1.05, y - a * 3.05))
        return [self.node(cx, y, a * 2), tail, rect(cx, y - a, cx + a, y - a * 0.5)]

    def put(self, ch, *shapes, zone="x", **kw):
        self.G[ch] = Glyph(union(*shapes), zone, **kw)
        return self.G[ch]
