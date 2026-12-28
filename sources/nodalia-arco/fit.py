# SPDX-License-Identifier: OFL-1.1
"""Measure optical gaps with and without OpenType shaping, in font units."""

import sys
import unicodedata as ud
from pathlib import Path

import numpy as np
from fontTools.otlLib.builder import buildLookup, buildSinglePos
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.otBase import ValueRecord


# 4-unit slices across the em. Project every segment on all the slices it
# touches, including horizontal segments. No hinting or bytecode involved.
class Edges(BasePen):
    def __init__(self):
        super().__init__(None)
        self.lo = np.full(400, 4096, dtype=np.float64)
        self.hi = self.lo.copy()

    def _moveTo(self, pt):
        self.first = self.at = pt

    def _lineTo(self, pt):
        x, y = self.at
        self.at = pt
        u, v = pt
        if y > v:
            x, y, u, v = u, v, x, y
        i, j = int((y + 400) // 4), int((v + 400) // 4)
        if i == j:
            self.lo[i] = min(self.lo[i], min(x, u))
            self.hi[i] = min(self.hi[i], -max(x, u))
            return
        a = np.arange(i, j + 2) * 4 - 400
        a[0], a[-1] = round(y), round(v)
        xx = x + (u - x) * np.clip((a - y) / (v - y), 0, 1)
        xx[0], xx[-1] = x, u
        sl = slice(i, j + 1)
        self.lo[sl] = np.minimum(self.lo[sl], np.minimum(xx[:-1], xx[1:]))
        self.hi[sl] = np.minimum(self.hi[sl], -np.maximum(xx[:-1], xx[1:]))

    def _qCurveToOne(self, control, end):
        x, y = self.at
        for i in range(1, 9):
            b = i / 8
            a = 1 - b
            self._lineTo(
                (
                    a * a * x + 2 * a * b * control[0] + b * b * end[0],
                    a * a * y + 2 * a * b * control[1] + b * b * end[1],
                )
            )

    def _closePath(self):
        self._lineTo(self.first)


def fit(font, gap=36):
    chars = {
        n: chr(cp)
        for cp, n in font.getBestCmap().items()
        if (cp < 0x530 or 0x1E00 <= cp < 0x2000)
        and ud.category(chr(cp)) in ("Ll", "Lu", "Lt")
    }
    names = list(chars)
    edges = []
    for n in names:
        pen = Edges()
        font["glyf"][n].draw(pen, font["glyf"])
        edges.append([pen.lo, font["hmtx"][n][0] + pen.hi])
    left, right = np.asarray(edges).transpose(1, 0, 2)
    # Share the missing space between the two exposed edges. On italic
    # outlines the dividing line itself follows the slant.
    slope = font["hhea"].caretSlopeRun / font["hhea"].caretSlopeRise
    lean = (np.arange(400) * 4 - 400 - 340) * slope
    left = np.floor(left + 1e-8).astype(np.int32) - np.rint(lean).astype(np.int32)
    right = np.floor(right + 1e-8).astype(np.int32) + np.rint(lean).astype(np.int32)
    before = np.min(left.min(axis=0) + right.min(axis=0))

    def deficit(a, b):
        # Only the rows with a real neighbour that needs the space contribute.
        return np.maximum(0, np.minimum((gap // 2) - a, gap - a - b.min(axis=0))).max(
            axis=1
        )

    l, r = deficit(left, right), deficit(right, left)
    after = np.min((left + l[:, None]).min(axis=0) + (right + r[:, None]).min(axis=0))
    assert after >= gap
    return (
        {name: (int(a), int(b)) for name, a, b in zip(names, l, r) if a + b > 0},
        int(before),
        int(after),
    )


def apply(font, pads):
    # A basic renderer needs the bearings in hmtx. On engines that apply
    # kern, cancel those extra bearings in the same feature. The original
    # context-dependent spacing and letterforms remain in force.
    glyf = font["glyf"]
    values = {}
    for n, (l, r) in pads.items():
        advance, bearing = font["hmtx"][n]
        if l:
            g = glyf[n]
            g.coordinates.translate((l, 0))
            g.recalcBounds(glyf)
        font["hmtx"][n] = (advance + l + r, bearing + l)
        v = ValueRecord()
        v.XPlacement = -l
        v.XAdvance = -l - r
        values[n] = v
    table = font["GPOS"].table
    for lookup in table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for t in lookup.SubTable:
                for n, rec in zip(t.BaseCoverage.glyphs, t.BaseArray.BaseRecord):
                    for anchor in rec.BaseAnchor:
                        if anchor:
                            anchor.XCoordinate += pads.get(n, (0, 0))[0]
    if values:
        # Keep lookup order consistent: simple placement precedes mark attachment.
        idx = 1
        table.LookupList.Lookup.insert(
            idx, buildLookup(buildSinglePos(values, font.getReverseGlyphMap()))
        )
        table.LookupList.LookupCount += 1
        for record in table.FeatureList.FeatureRecord:
            f = record.Feature
            f.LookupListIndex = [i + (i >= idx) for i in f.LookupListIndex]
            if record.FeatureTag == "kern":
                f.LookupListIndex.append(idx)
            f.LookupCount = len(f.LookupListIndex)


if __name__ == "__main__":
    dest = Path("optical")
    dest.mkdir(exist_ok=True)
    for path in map(Path, sys.argv[1:]):
        f = TTFont(path, recalcTimestamp=False)
        pads, b, a = fit(f)
        print(
            path.name,
            b,
            a,
            len(pads),
            sorted(pads.items(), key=lambda x: -sum(x[1]))[:4],
            flush=True,
        )
        apply(f, pads)
        f.save(dest / path.name)
