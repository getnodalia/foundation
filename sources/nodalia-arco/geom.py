"""Drawing tools: variable-width strokes, flat-ended diagonals and boolean shapes.

Coordinates are upright font units. A face may carry a slant; strokes and diagonals are then
computed in slanted space and brought back, so an italic keeps even weight instead of the
swelling a plain skew produces.
"""
import math

import numpy as np
import pathops


# ------------------------------------------------------------------ paths
def _ccw(pts):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def poly(*pts):
    pts = _ccw(list(pts))
    p = pathops.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def union(*shapes):
    out = pathops.Path()
    for s in flat(shapes):
        out = pathops.op(out, s, pathops.PathOp.UNION)
    return out


def flat(items):
    for i in items:
        if isinstance(i, (list, tuple)):
            yield from flat(i)
        else:
            yield i


def minus(a, *b):
    return pathops.op(union(a), union(*b), pathops.PathOp.DIFFERENCE)


def counter(p):
    """The space a closed ring leaves inside it."""
    x0, y0, x1, y1 = union(p).bounds
    rest = minus(rect(x0 - 9, y0 - 9, x1 + 9, y1 + 9), p)
    out = pathops.Path()
    for c in rest.contours:
        if c.bounds[0] > x0 + 1:
            c.draw(out.getPen(glyphSet=None))
    return out


def clip(a, b):
    return pathops.op(union(a), union(b), pathops.PathOp.INTERSECTION)


def affine(p, a=1, b=0, c=0, d=1, e=0, f=0):
    """x' = a x + c y + e ; y' = b x + d y + f"""
    out = pathops.Path()
    for verb, pts in p.segments:
        q = [(a * x + c * y + e, b * x + d * y + f) for x, y in pts]
        if verb == "moveTo":
            out.moveTo(*q[0])
        elif verb == "lineTo":
            out.lineTo(*q[0])
        elif verb == "curveTo":
            out.cubicTo(*q[0], *q[1], *q[2])
        elif verb == "qCurveTo":
            cur = q
            for i in range(len(cur) - 1):
                end = cur[i + 1] if i == len(cur) - 2 else tuple((u + v) / 2 for u, v in zip(cur[i], cur[i + 1]))
                out.quadTo(*cur[i], *end)
        elif verb in ("closePath", "endPath"):
            out.close()
    if a * d - b * c < 0:
        out.reverse()
    return out


def shift(p, dx=0, dy=0):
    return affine(union(p), e=dx, f=dy)


def turn(p, w, h):
    """Rotate by 180 degrees inside the box w x h."""
    return affine(union(p), a=-1, d=-1, e=w, f=h)


def mirror(p, w):
    return affine(union(p), a=-1, e=w)


def flipv(p, h):
    return affine(union(p), d=-1, f=h)


# ------------------------------------------------------------------ centre lines
def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _split(c, t):
    p0, p1, p2, p3 = c
    a, b, cc = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, cc, t)
    f = _lerp(d, e, t)
    return (p0, a, d, f), (f, e, cc, p3)


class Skel:
    """A centre line of cubic segments, each point carrying a width factor."""

    def __init__(self, x, y, w=1.0, k=0.58):
        self.p, self.w, self.k = (x, y), w, k
        self.segs = []
        self.cut = None

    def _add(self, c, w):
        w = self.w if w is None else w
        self.segs.append((c, self.w, w))
        self.p, self.w = c[3], w
        return self

    def L(self, x, y, w=None):
        a, b = self.p, (x, y)
        if math.dist(a, b) < 0.5:
            return self
        return self._add((a, _lerp(a, b, 1 / 3), _lerp(a, b, 2 / 3), b), w)

    def C(self, x1, y1, x2, y2, x, y, w=None):
        return self._add((self.p, (x1, y1), (x2, y2), (x, y)), w)

    def _quarter(self, x, y, first, k, k2):
        a = self.p
        k, k2 = k or self.k, k2 or k or self.k
        if first == "h":
            return (a, (a[0] + (x - a[0]) * k, a[1]), (x, y - (y - a[1]) * k2), (x, y))
        return (a, (a[0], a[1] + (y - a[1]) * k), (x - (x - a[0]) * k2, y), (x, y))

    def H(self, x, y, w=None, part=1.0, k=None, k2=None):
        """Quarter superellipse that leaves horizontally and arrives vertically."""
        c = self._quarter(x, y, "h", k, k2)
        return self._add(c if part >= 1 else _split(c, part)[0], w)

    def end(self, x, y, w=None, k=None, deep=1.62):
        """Closing terminal: the curve carries on past (x, y) and is sliced level there.

        The slice falls where the stroke is still turning, so an opened round keeps the curvature of a
        closed one instead of hooking to meet its cut."""
        a, k = self.p, k or self.k
        lo, hi = 0.0, 1.0
        for _ in range(40):
            t = (lo + hi) / 2
            y1 = 3 * (1 - t) * t * t * (1 - k) + t ** 3
            lo, hi = (t, hi) if y1 < 1 / deep else (lo, t)
        u = 1 - t
        x1 = 3 * u * u * t * k + 3 * u * t * t + t ** 3
        self._add(self._quarter(a[0] + (x - a[0]) / x1, a[1] + (y - a[1]) * deep, "h", k, k), w)
        self.cut = (y, 1 if y > a[1] else -1)
        return self

    def V(self, x, y, w=None, part=1.0, k=None, k2=None):
        """Quarter superellipse that leaves vertically and arrives horizontally."""
        c = self._quarter(x, y, "v", k, k2)
        return self._add(c if part >= 1 else _split(c, part)[0], w)


def _bez(c, t):
    c = np.asarray(c)
    t = np.asarray(t)[:, None]
    u = 1 - t
    return u ** 3 * c[0] + 3 * u * u * t * c[1] + 3 * u * t * t * c[2] + t ** 3 * c[3]


def _dbez(c, t):
    c = np.asarray(c)
    t = np.asarray(t)[:, None]
    u = 1 - t
    return 3 * u * u * (c[1] - c[0]) + 6 * u * t * (c[2] - c[1]) + 3 * t * t * (c[3] - c[2])


def _side(c, w0, w1, hx, hy, side, ts):
    p, d = _bez(c, ts), _dbez(c, ts)
    ln = np.hypot(d[:, 0], d[:, 1])
    ln[ln < 1e-9] = 1e-9
    nx, ny = -d[:, 1] / ln * side, d[:, 0] / ln * side
    e = ts * ts * (3 - 2 * ts)
    w = w0 + (w1 - w0) * e
    r = np.hypot(hx * nx, hy * ny) * w
    return p + np.stack([nx * r, ny * r], 1)


def _fit(f, a, b, tol, depth=0):
    """Least-squares cubic through f(t), a<=t<=b, with end tangents taken from the curve."""
    ts = np.linspace(a, b, 17)
    q = f(ts)
    h = (b - a) * 1e-3
    t0 = f(np.array([a, a + h])); t1 = f(np.array([b - h, b]))
    u0, u1 = t0[1] - t0[0], t1[0] - t1[1]
    u0, u1 = u0 / (np.hypot(*u0) or 1), u1 / (np.hypot(*u1) or 1)
    p0, p3 = q[0], q[-1]
    chord = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    total = chord[-1] or 1
    s = chord / total
    if np.hypot(*(p3 - p0)) < 1e-6:
        return []
    for _ in range(6):
        v = 1 - s
        b0, b1, b2, b3 = v ** 3, 3 * v * v * s, 3 * v * s * s, s ** 3
        A1, A2 = u0[None] * b1[:, None], u1[None] * b2[:, None]
        rhs = q - (p0[None] * (b0 + b1)[:, None] + p3[None] * (b2 + b3)[:, None])
        m = np.array([[np.sum(A1 * A1), np.sum(A1 * A2)], [np.sum(A1 * A2), np.sum(A2 * A2)]])
        r = np.array([np.sum(A1 * rhs), np.sum(A2 * rhs)])
        det = np.linalg.det(m)
        al = np.linalg.solve(m, r) if abs(det) > 1e-9 else np.array([total / 3, total / 3])
        al = np.where((al < total * 0.02) | (al > total * 2), total / 3, al)
        c = np.array([p0, p0 + u0 * al[0], p3 + u1 * al[1], p3])
        d, e = _bez(c, s) - q, _dbez(c, s)
        den = np.sum(e * e, 1)
        den[den < 1e-9] = 1e-9
        s = np.clip(s - np.sum(d * e, 1) / den, 0, 1)
    err = np.max(np.hypot(*(_bez(c, s) - q).T))
    if err > tol and depth < 4:
        m_ = (a + b) / 2
        return _fit(f, a, m_, tol, depth + 1) + _fit(f, m_, b, tol, depth + 1)
    return [c]


def _hodograph(c, w0, w1, hx, hy, side):
    """Offset by moving the legs of the control polygon: stays clean where a true offset would fold."""
    leg = []
    for i in range(3):
        a, b = np.array(c[i]), np.array(c[i + 1])
        d = b - a
        ln = math.hypot(*d)
        leg.append(None if ln < 1e-6 else (a, d / ln, np.array([-d[1], d[0]]) / ln * side))
    w = (w0, (w0 + w1) / 2, w1)
    known = [l for l in leg if l is not None]
    lines = []
    for i in range(3):
        a, u, n = leg[i] if leg[i] is not None else (np.array(c[i]), *known[0 if i == 0 else -1][1:])
        lines.append((a + n * math.hypot(hx * n[0], hy * n[1]) * w[i], u))
    def meet(p, u, q, v, spare):
        den = u[0] * v[1] - u[1] * v[0]
        if abs(den) < 1e-4:
            return spare
        k = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        return p + u * k
    (p0, u0), (p1, u1), (p2, u2) = lines
    end = p2 + (np.array(c[3]) - np.array(c[2]))
    start = p0
    return np.array([start, meet(p0, u0, p1, u1, p1), meet(p1, u1, p2, u2, p2), end])


def _square_caps(sk, sides, slant):
    """In an italic the cuts stay horizontal (or follow the slant), as they do in the upright."""
    if not slant:
        return
    for end in (0, -1):
        c = sk.segs[end][0]
        near, far = (c[0], c[1:]) if end == 0 else (c[3], c[2::-1])
        q = next(p for p in far if math.dist(p, near) > 1e-6)
        u = np.array([q[0] - near[0], q[1] - near[1]])
        u = u / math.hypot(*u)
        us = np.array([u[0] + slant * u[1], u[1]])
        mid = np.array([near[0] + slant * near[1], near[1]])
        for side in sides.values():
            kind, pts = side[end]
            pts = np.array(pts, float)
            i = 0 if end == 0 else len(pts) - 1
            off = pts[i] - mid
            flat_off = np.array([off[0] - slant * off[1], off[1]])
            move = us * (-(flat_off @ u))
            pts[i] += move
            if kind == "C":
                pts[1 if end == 0 else 2] += move
            side[end] = (kind, pts)


def _quarter_edge(c, up, w0, w1, hx, hy, side):
    """One edge of a quarter turn: a quarter of its own between the two offset ends.

    An offset of the centre line would go flat outside and pinch inside once the pen is nearly as wide as
    the turn. Drawn this way both edges keep the shape of the curve at every weight."""
    legs = [(up[1][0] - up[0][0], up[1][1] - up[0][1]), (up[3][0] - up[2][0], up[3][1] - up[2][1])]
    if not (min(map(abs, legs[0])) < 1e-6 and min(map(abs, legs[1])) < 1e-6 and
            abs(legs[0][0] * legs[1][0] + legs[0][1] * legs[1][1]) < 1e-6 and
            abs(legs[0][0] * legs[1][1] - legs[0][1] * legs[1][0]) > 1e-6):
        return None

    def corner(p, u, q, v):
        den = u[0] * v[1] - u[1] * v[0]
        return p + u * (((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den)

    c = np.array(c, float)
    ends = _side(c, w0, w1, hx, hy, side, np.array([0.0, 1.0]))
    u, v = c[1] - c[0], c[3] - c[2]
    x, y = corner(c[0], u, c[3], v), corner(ends[0], u, ends[1], v)
    if (y - ends[0]) @ u <= 0 or (ends[1] - y) @ v <= 0:
        return None
    ka, kb = np.hypot(*u) / np.hypot(*(x - c[0])), np.hypot(*v) / np.hypot(*(c[3] - x))
    more = 0.30 * max(0.0, (ka + kb) / 2 - 0.585) if np.hypot(*(y - ends[0])) < np.hypot(*(x - c[0])) else 0.0
    ka, kb = min(ka + more, 0.94), min(kb + more, 0.94)
    return np.array([ends[0], ends[0] + (y - ends[0]) * ka, ends[1] + (y - ends[1]) * kb, ends[1]])


def _folds(c, w0, w1, hx, hy, side):
    ts = np.linspace(0, 1, 33)
    q, d = _side(c, w0, w1, hx, hy, side, ts), _dbez(c, (ts[1:] + ts[:-1]) / 2)
    e = np.diff(q, axis=0) * 32
    return np.min(np.sum(e * d, 1) / np.maximum(np.sum(d * d, 1), 1e-9)) < 0.18


def stroke(sk, sw, tw, slant=0.0, tol=0.35):
    """Outline of a centre line drawn with a pen sw wide (vertical strokes) and tw thick (horizontal ones)."""
    if sk.cut:
        y, way = sk.cut
        body, last = Skel(0, 0), Skel(0, 0)
        body.segs, last.segs = sk.segs[:-1], sk.segs[-1:]
        last = clip(stroke(last, sw, tw, slant, tol), rect(-9000, y - 9000, 9000, y) if way > 0 else rect(-9000, y, 9000, y + 9000))
        return union(stroke(body, sw, tw, slant, tol), last) if body.segs else last
    sides = {1: [], -1: []}
    for c, w0, w1 in sk.segs:
        cs = [(x + slant * y, y) for x, y in c]
        straight = all(abs((c[3][0] - c[0][0]) * (q[1] - c[0][1]) - (c[3][1] - c[0][1]) * (q[0] - c[0][0])) < 1e-6 for q in c[1:3])
        for side in sides:
            f = lambda ts, side=side: _side(cs, w0, w1, sw / 2, tw / 2, side, ts)
            if straight and w0 == w1:
                q = f(np.array([0.0, 1.0]))
                sides[side].append(("L", q))
            elif (q := _quarter_edge(cs, c, w0, w1, sw / 2, tw / 2, side)) is not None:
                sides[side].append(("C", q))
            elif _folds(cs, w0, w1, sw / 2, tw / 2, side):
                sides[side].append(("C", _hodograph(cs, w0, w1, sw / 2, tw / 2, side)))
            else:
                sides[side] += [("C", x) for x in _fit(f, 0.0, 1.0, tol)]
    _square_caps(sk, sides, slant)
    back = lambda pt: (float(pt[0] - slant * pt[1]), float(pt[1]))
    p = pathops.Path()
    p.moveTo(*back(sides[1][0][1][0]))
    for kind, q in sides[1]:
        p.lineTo(*back(q[0]))
        if kind == "L":
            p.lineTo(*back(q[1]))
        else:
            p.cubicTo(*back(q[1]), *back(q[2]), *back(q[3]))
    p.lineTo(*back(sides[-1][-1][1][-1]))
    for kind, q in reversed(sides[-1]):
        p.lineTo(*back(q[-1]))
        if kind == "L":
            p.lineTo(*back(q[0]))
        else:
            p.cubicTo(*back(q[2]), *back(q[1]), *back(q[0]))
    p.close()
    p.simplify(fix_winding=True)
    return p


def diagonal(x0, y0, x1, y1, w0, w1=None, slant=0.0):
    """Diagonal with flat horizontal ends; x0 and x1 are the centres of the cuts."""
    w1 = w0 if w1 is None else w1
    dy = y1 - y0
    f = math.hypot(x1 - x0 + slant * dy, dy) / abs(dy) / 2
    return poly((x0 - w0 * f, y0), (x0 + w0 * f, y0), (x1 + w1 * f, y1), (x1 - w1 * f, y1))


def halfcut(x0, y0, x1, y1, w, slant=0.0):
    """Half the length of the horizontal cut of a diagonal."""
    return w * math.hypot(x1 - x0 + slant * (y1 - y0), y1 - y0) / abs(y1 - y0) / 2


# ------------------------------------------------------------------ measuring
def segments(p, steps=10):
    """Flatten to an array of line segments."""
    out, cur, start = [], None, None
    for verb, pts in p.segments:
        if verb == "moveTo":
            cur = start = pts[0]
        elif verb == "lineTo":
            out.append((*cur, *pts[0])); cur = pts[0]
        elif verb == "curveTo":
            q = _bez((cur, *pts), np.linspace(0, 1, steps + 1))
            out += [(*q[i], *q[i + 1]) for i in range(steps)]; cur = pts[-1]
        elif verb == "qCurveTo":
            offs = list(pts[:-1])
            ends = [tuple((u + v) / 2 for u, v in zip(offs[i], offs[i + 1])) for i in range(len(offs) - 1)] + [pts[-1]]
            for o, e in zip(offs, ends):
                c = (cur, _lerp(cur, o, 2 / 3), _lerp(e, o, 2 / 3), e)
                q = _bez(c, np.linspace(0, 1, steps + 1))
                out += [(*q[i], *q[i + 1]) for i in range(steps)]; cur = e
        elif cur != start:
            out.append((*cur, *start)); cur = start
    return np.array(out, float).reshape(-1, 4)


def edges(p, ys):
    """Leftmost and rightmost ink on each scan line (nan where there is none)."""
    seg = segments(p)
    lo, hi = np.full(len(ys), np.nan), np.full(len(ys), np.nan)
    if not len(seg):
        return lo, hi
    x0, y0, x1, y1 = seg.T
    for i, y in enumerate(ys):
        m = (np.minimum(y0, y1) <= y) & (np.maximum(y0, y1) >= y)
        if not m.any():
            continue
        dy = y1[m] - y0[m]
        t = np.where(np.abs(dy) < 1e-9, 0, (y - y0[m]) / np.where(np.abs(dy) < 1e-9, 1, dy))
        xs = x0[m] + (x1[m] - x0[m]) * t
        flat_ = np.abs(dy) < 1e-9
        xs = np.r_[xs, x1[m][flat_]]
        lo[i], hi[i] = xs.min(), xs.max()
    return lo, hi
