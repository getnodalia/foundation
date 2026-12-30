"""Nodalia Arco Armenian and Nodalia Arco Mono Armenian, to stand behind Arco and Arco Mono.

    python3 armenian_font.py out [Regular Bold ...]"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.ttGlyphPen import TTGlyphPen

import build as arco
from armenian import lettering
from face import WEIGHTS, Face
from geom import affine

CELL = 640
MONO = {"Light": 62, "Regular": 82, "Medium": 100, "SemiBold": 116, "Bold": 131, "ExtraBold": 145}


def sides(f, stem):
    """Room beside a straight side, a round one and an open one, for small letters and capitals; Arco's own."""
    g = stem - 86
    n = 84 - g * 0.24
    return {"n": n, "o": n * 0.58, "x": n * 0.40, "j": n * 0.10, "N": n * 1.04, "O": n * 0.60, "S": n * 0.55}


def build(out, wname, mono=False):
    arco.VERSION = "1.100" if mono else "1.000"
    stem = MONO[wname] if mono else WEIGHTS[wname][1]
    f = Face(stem)
    G = lettering(f)
    if mono:
        # a letter wider than its cell is drawn with the stem it will lose
        drawn = {}
        for ch in list(G):
            room = CELL - 2 * (34 if G[ch][0].bounds[2] > 470 else 60)
            wide = G[ch][0].bounds[2]
            if wide > room:
                k = min(wide / room, 1.6)
                if k not in drawn:
                    h = Face(stem)
                    h.s *= k; h.sc *= k
                    drawn[k] = lettering(h)
                shape = drawn[k][ch][0]
                G[ch] = affine(shape, a=room / shape.bounds[2]), "x", "x"
    order, glyphs, metrics, cmap = [".notdef", "space"], {}, {}, {0x20: "space", 0xA0: "space"}
    pen = TTGlyphPen(None)
    for q in (((60, 0), (60, 700), (440, 700), (440, 0)), ((130, 70), (370, 70), (370, 630), (130, 630))):
        pen.moveTo(q[0]); [pen.lineTo(z) for z in q[1:]]; pen.closePath()
    glyphs[".notdef"], glyphs["space"] = pen.glyph(), TTGlyphPen(None).glyph()
    metrics[".notdef"], metrics["space"] = (CELL if mono else 500, 60), (CELL if mono else 240, 0)
    side = sides(f, stem)
    for ch, (shape, l, r) in sorted(G.items()):
        n = "uni%04X" % ord(ch)
        wide = shape.bounds[2]
        x, adv = ((CELL - wide) / 2, CELL) if mono else (side[l], wide + side[l] + side[r])
        order.append(n); glyphs[n] = arco.tt(shape, round(x), 0); metrics[n] = (round(adv), 0); cmap[ord(ch)] = n
    fea = "languagesystem DFLT dflt; languagesystem armn dflt;"
    return arco.finish(out, "Nodalia Arco Mono Armenian" if mono else "Nodalia Arco Armenian", "NodaliaArcoMonoArmenian" if mono else "NodaliaArcoArmenian", wname, False, f, order, glyphs, metrics, cmap, fea, CELL if mono else 0)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    jobs = [(out, w, m) for w in sys.argv[2:] or list(WEIGHTS) for m in (False, True)]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(build, *zip(*jobs)):
            print("%-60s %5d glyphs %5d KB" % (r[0], r[1], r[2] // 1024))
