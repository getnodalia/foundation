# SPDX-License-Identifier: OFL-1.1
"""Export Nodalia Arco outlines as normalized label components. Pass both TTF files."""

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import sys, json, string


def export(fonts):
    data = {}
    for c in (
        string.ascii_letters
        + string.digits
        + "#*@€£$¥©®™?!∞コサ月有指得割無禁可申合空祝秘営満"
    ):
        f = next(f for f in fonts if ord(c) in f.getBestCmap())
        g = f.getBestCmap()[ord(c)]
        gs = f.getGlyphSet()
        a = f["glyf"][g]
        w, h = a.xMax - a.xMin, a.yMax - a.yMin
        p = SVGPathPen(gs, ntos=lambda x: str(round(x, 3)))
        gs[g].draw(
            TransformPen(
                p, (100 / h, 0, 0, -100 / h, -a.xMin * 100 / h, a.yMax * 100 / h)
            )
        )
        data[c] = [round(100 * w / h, 3), p.getCommands()]
    return data


if __name__ == "__main__":
    assert len(sys.argv) == 3
    print(
        json.dumps(
            export([TTFont(p) for p in sys.argv[1:]]), ensure_ascii=False, indent=1
        )
    )
