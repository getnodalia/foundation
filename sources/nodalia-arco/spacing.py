"""Optical spacing and kerning.

Side bearings come from the white each side of a letter holds (limited in depth, so an open side does
not count as endless white). Kerning is what remains: how much closer or further a pair sits, to the
eye, than each letter does beside a straight wall.
"""
import unicodedata

import numpy as np

from face import A, C, D, X
from geom import edges

YS = np.arange(-200, 781, 14.0)
WALL_LOW, WALL_CAP = "n", "H"


def script(ch):
    if len(ch) > 1 or not ch.isalpha():
        return "Zyyy"
    o = ord(ch)
    return "Grek" if 0x370 <= o < 0x400 else "Cyrl" if 0x400 <= o < 0x530 else "Latn"


class Metrics:
    def __init__(self, f):
        self.f = f
        g = f.g
        self.Tx = 80 - g * 0.36 + (3 if f.tech else 0)
        self.Tc = 86 - g * 0.36 + (3 if f.tech else 0)
        self.adv, self.dx, self.prof = {}, {}, {}
        for ch, gl in f.G.items():
            if gl.like is None:
                self.measure(ch, gl)
        for ch, gl in f.G.items():
            if gl.like is not None:
                self.adv[ch], self.dx[ch] = self.adv[gl.like], self.dx[gl.like]

    def measure(self, ch, gl):
        b = gl.shape.bounds if len(list(gl.shape.segments)) else (0, 0, 0, 0)
        if gl.zone == "m":
            self.adv[ch], self.dx[ch] = 0, 0
            return
        lo, hi = edges(gl.shape, YS)
        T, z1 = (self.Tc, C) if gl.zone == "C" else (self.Tx, X)
        zone = (YS >= 8) & (YS <= z1 - 8)
        x0, x1 = np.nanmin(np.where(zone, lo, np.nan)), np.nanmax(np.where(zone, hi, np.nan))
        cap = 0.20 * z1 + 12
        # an open side counts, but never more than `cap`
        L = np.where(np.isnan(lo), cap, np.minimum(lo - x0, cap))[zone].mean()
        R = np.where(np.isnan(hi), cap, np.minimum(x1 - hi, cap))[zone].mean()
        lsb = gl.lsb if gl.lsb is not None else T - L * (0.94 if z1 == X else 0.80)
        rsb = gl.rsb if gl.rsb is not None else T - R * (0.94 if z1 == X else 0.80)
        if gl.lsb is not None or gl.zone == "s":
            x0, x1 = b[0], b[2]
        if gl.adv is not None:
            self.adv[ch] = round(gl.adv)
            self.dx[ch] = round((gl.adv - (x1 - x0)) / 2 - x0)
            if gl.zone == "C":
                # figures: centre by white, not by the outline's box
                self.dx[ch] = round((gl.adv - (x1 - x0)) / 2 - x0 + (R - L) * 0.25)
        else:
            self.dx[ch] = round(lsb - x0)
            self.adv[ch] = round(x1 + self.dx[ch] + rsb)
        lo, hi = lo + self.dx[ch], self.adv[ch] - (hi + self.dx[ch])
        # ink reaches a little above and below where it is: corners must not touch
        self.prof[ch] = lo, hi

    # ---- kerning
    def kerns(self, strength=0.66):
        f, p = self.f, 2.4
        letters = [c for c in self.prof if len(c) == 1 and c.isalpha() and script(c) != "Zyyy" and f.G[c].zone in "xC" and unicodedata.category(c) in ("Lu", "Ll")]
        marks = [c for c in ".,:;…!?'\"’”‘“‚„-–—()[]{}/«»‹›*®™°&·" if c in self.prof]
        lefts, rights = letters + marks, letters + marks
        H = len(YS)
        far = 200.0
        R = np.array([np.where(np.isnan(self.prof[c][1]), far, np.clip(self.prof[c][1], -40, far)) for c in lefts])
        L = np.array([np.where(np.isnan(self.prof[c][0]), far, np.clip(self.prof[c][0], -40, far)) for c in rights])
        T = (self.Tx + self.Tc) / 2
        band = (YS >= -8) & (YS <= C + 8)
        W = np.where(YS[band] <= X, 1.0, 0.55); W /= W.sum()
        def eff(d):
            d = np.maximum(d, 14)
            return ((d ** -p * W).sum(-1)) ** (-1 / p)
        wall = np.full(band.sum(), T)
        eR, eL, e0 = eff(R[:, band] + wall), eff(L[:, band] + wall), eff(wall * 2)
        out = {}
        near = 2 * T * 0.42 + 22
        for i, a in enumerate(lefts):
            d = R[i] + L
            k = -(eff(d[:, band]) - eR[i] - eL + e0) * strength
            # never closer than a hair's breadth anywhere, looking at neighbouring heights too
            r = R[i]
            m = np.minimum.reduce([d.min(1), (r[1:] + L[:, :-1]).min(1), (r[:-1] + L[:, 1:]).min(1), (r[2:] + L[:, :-2]).min(1) + 4, (r[:-2] + L[:, 2:]).min(1) + 4])
            k = np.maximum(k, near - m)
            for j, b in enumerate(rights):
                sa, sb = script(a), script(b)
                if sa != sb and "Zyyy" not in (sa, sb):
                    continue
                if sa == sb == "Zyyy":
                    continue
                if len(a) == 1 and a.islower() and b.isupper():
                    continue
                v = int(round(float(np.clip(k[j], -92, 60))))
                if abs(v) >= 6:
                    out[a, b] = v
        return out


def classes(kerns, side):
    """Glyphs whose kerning is the same on one side share a class."""
    rows = {}
    for (a, b), v in kerns.items():
        me, other = (a, b) if side == 0 else (b, a)
        rows.setdefault(me, []).append((other, v))
    groups = {}
    for me, r in rows.items():
        groups.setdefault(tuple(sorted(r)), []).append(me)
    return list(groups.values())
