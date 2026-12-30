"""Nodalia Arco KR and Nodalia Arco Mono KR: every modern syllable of Hangul, to stand behind Arco and Arco Mono.

A syllable is a composite of the letters it is made of. Letters drawn for the same box are shared, so the 11,172
syllables come from about a thousand drawings and the files stay small.

    python3 korean.py out [Regular Bold ...]"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from pathops import Path

import build as arco
from face import WEIGHTS, Face, OV  # noqa: F401
from jamo import ADV, FOOT, LEAD, SIDE, SPLIT, TOP, Hangul


CELL = 640
MONO_ADV, MONO_SCALE = 2 * CELL, 1.18
COMPAT_CONSONANTS = "ㄱㄲㄳㄴㄵㄶㄷㄸㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅃㅄㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
COMPAT_VOWELS = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"


class Cached(Hangul):
    """The same letter in the same box is one drawing."""

    def __init__(self, f):
        super().__init__(f)
        self.kept = {}

    def once(self, kind, draw, a):
        key = (kind,) + tuple(round(x, 2) if isinstance(x, (int, float)) else x for x in a)
        if key not in self.kept:
            self.kept[key] = draw(*a)
        return self.kept[key]

    def letter(self, *a):
        return self.once("letter", super().letter, a)

    def standing(self, *a):
        return self.once("standing", super().standing, a)

    def lying(self, *a):
        return self.once("lying", super().lying, a)

    def part(self, *a):
        return self.once("part", super().part, a)

    def jamo(self, ch):
        """A letter on its own, as in a list or on a keyboard."""
        if ch in COMPAT_CONSONANTS:
            return [self.letter(ch, 150, 40, 770, 700, 0.92 if ch in SPLIT else 1.0, "over")]
        n = LEAD.index("ㅇ") * 588 + COMPAT_VOWELS.index(ch) * 28
        return self.syllable(chr(0xAC00 + n))[1:]


def scaled(p, k, dx, dy):
    out = Path()
    p.draw(TransformPen(out.getPen(), (k, 0, 0, k, dx, dy)))
    return out


def build(out, wname, mono):
    arco.VERSION = "1.100" if mono else "1.000"
    stem = WEIGHTS[wname][1] + (4 if mono and wname in ("Light", "Regular", "Medium") else 0)
    k = MONO_SCALE if mono else 1.0
    f = Face(stem / k, tech=mono)
    h = Cached(f)
    adv = MONO_ADV if mono else ADV
    dx = (adv - ADV * k) / 2
    dy = (TOP + FOOT) / 2 * (1 - k)
    order, glyphs, metrics, cmap, parts = [".notdef", "space"], {}, {}, {}, {}
    pen = TTGlyphPen(None)
    for q in (((60, 0), (60, 700), (440, 700), (440, 0)), ((130, 70), (370, 70), (370, 630), (130, 630))):
        pen.moveTo(q[0]); [pen.lineTo(z) for z in q[1:]]; pen.closePath()
    glyphs[".notdef"], glyphs["space"] = pen.glyph(), TTGlyphPen(None).glyph()
    metrics[".notdef"], metrics["space"] = (CELL if mono else 500, 60), (CELL if mono else 260, 0)
    cmap[0x20] = cmap[0xA0] = "space"
    late = []

    def piece(p):
        key = id(p)
        if key not in parts:
            n = parts[key] = "part%04d" % len(parts)
            glyphs[n] = arco.tt(scaled(p, k, dx, dy), 0, 0)
            metrics[n] = (adv, 0)
            late.append(n)
        return parts[key]

    from itertools import chain
    for u in chain(range(0xAC00, 0xD7A4), map(ord, COMPAT_CONSONANTS + COMPAT_VOWELS)):
        ch = chr(u)
        paths = h.syllable(ch) if u >= 0xAC00 else h.jamo(ch)
        n = "uni%04X" % u
        pen = TTGlyphPen({x: glyphs[x] for x in map(piece, paths)})
        for p in paths:
            pen.addComponent(piece(p), (1, 0, 0, 1, 0, 0))
        g = pen.glyph()
        g.components[0].flags |= 0x0400      # the parts of a syllable may touch
        order.append(n); glyphs[n] = g; metrics[n] = (adv, 0); cmap[u] = n
    order += late
    fam, ps = ("Nodalia Arco Mono KR", "NodaliaArcoMonoKR") if mono else ("Nodalia Arco KR", "NodaliaArcoKR")
    return arco.finish(out, fam, ps, wname, False, f, order, glyphs, metrics, cmap, "languagesystem DFLT dflt; languagesystem hang dflt;", CELL if mono else 0) + (len(late),)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    jobs = [(out, w, m) for w in sys.argv[2:] or list(WEIGHTS) for m in (False, True)]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(build, *zip(*jobs)):
            print("%-60s %5d glyphs %5d KB, %d drawings" % (r[0], r[1], r[2] // 1024, r[3]))
