# SPDX-License-Identifier: OFL-1.1
"""Stroke pen for Arco text. The standalone preview generator lives in ../CJK/cjk.py."""
import math
from fontTools.pens.basePen import BasePen

class Strokes(BasePen):
    def __init__(self, pen, width, scale, dx, dy, aspect=1):
        self.aspect = aspect
        super().__init__(None)
        self.pen = pen
        self.w = width / 2
        self.scale, self.dx, self.dy = scale, dx, dy
        self.points = []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        if self.points[-1] != p:
            self.points.append(p)

    def _curveToOne(self, p, q, r):
        a = self.points[-1]
        for i in range(1, 21):
            t = i / 20
            u = 1 - t
            self._lineTo(
                tuple(
                    u**3 * x + 3 * u * u * t * y + 3 * u * t * t * z + t**3 * w
                    for x, y, z, w in zip(a, p, q, r)
                )
            )

    def _qCurveToOne(self, p, q):
        a = self.points[-1]
        for i in range(1, 13):
            t = i / 12
            self._lineTo(
                tuple(
                    (1 - t) ** 2 * x + 2 * t * (1 - t) * y + t * t * z
                    for x, y, z in zip(a, p, q)
                )
            )

    def _endPath(self):
        points = [
            (x * self.scale * self.aspect + self.dx, y * self.scale + self.dy)
            for x, y in self.points
        ]
        ns = []
        for (x, y), (a, b) in zip(points, points[1:]):
            size = math.hypot(a - x, b - y)
            ns.append(((b - y) / size, (x - a) / size))
        # Bisect joins and clip excessively sharp mitres.
        left = []
        right = []
        for (x, y), (a, b), (c, d) in zip(points, [ns[0]] + ns, ns + [ns[-1]]):
            k = self.w / max(0.45, 1 + a * c + b * d)
            u, v = k * (a + c), k * (b + d)
            left.append((x + u, y + v))
            right.append((x - u, y - v))
        for i, (x, y) in enumerate(left + right[::-1]):
            (self.pen.lineTo if i else self.pen.moveTo)(
                (round(x * 10), round(850 - y * 10))
            )
        self.pen.closePath()

    _closePath = _endPath
