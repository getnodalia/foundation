"""Checks on finished Arabic files:  python3 arabic_check.py out/NodaliaArco*Arabic-*.ttf

A heavier form keeps the strokes, the dots and the eyes of the light one; every form that joins reaches the edge
of its advance with the whole bar; a form of the Mono takes one cell, lam with alef two. Exits with 1 if not."""
import sys

import numpy as np
from fontTools.pens.freetypePen import FreeTypePen
from fontTools.ttLib import TTFont
from scipy import ndimage as nd


def picture(gs, n, w):
    pen = FreeTypePen(gs)
    gs[n].draw(pen)
    k = 0.25
    from fontTools.misc.transform import Offset
    return pen.array(width=round((w + 800) * k), height=round(1700 * k), transform=Offset(400 * k, 500 * k).scale(k), contain=False) > 0.5


def shape(a):
    parts = nd.label(a, np.ones((3, 3)))[1]
    lab, _ = nd.label(~a)
    return parts, int((np.bincount(lab.ravel())[1:] >= 6).sum()) - 1


bad = 0
light = {}
for path in sorted(sys.argv[1:], key=lambda p: "Light" not in p):
    f = TTFont(path)
    gs, hmtx, glyf = f.getGlyphSet(), f["hmtx"], f["glyf"]
    mono = "Mono" in path
    said = []
    for n in f.getGlyphOrder()[2:]:
        w = hmtx[n][0]
        if not getattr(glyf[n], "numberOfContours", 0):
            continue
        a = picture(gs, n, w)
        got = shape(a)
        ref = light.setdefault((mono, n), got)
        if got != ref:
            said.append("%s %s->%s" % (n, ref, got))
        g = glyf[n]
        joins = (n.endswith((".medi", ".fina")), n.endswith((".medi", ".init")))
        if joins[0] and g.xMax < w or joins[1] and g.xMin > 0:
            said.append(n + " does not reach its neighbour")
        if mono and w not in ((0,) if n in f["GDEF"].table.GlyphClassDef.classDefs and f["GDEF"].table.GlyphClassDef.classDefs[n] == 3 else (1200,) if n.startswith("lam_") else (600,)):
            said.append("%s is %d wide" % (n, w))
    print(path.split("/")[-1], len(said), "; ".join(said)[:1500])
    bad += len(said)
sys.exit(bad > 0)
