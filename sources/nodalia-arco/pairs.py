"""Letter pairs that touch, or almost do, once kerned: python pairs.py FONT…"""
import sys

import pathops
import uharfbuzz as hb
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

LATIN = "abcdefghijklmnopqrstuvwxyzíïîñťďľßøł", "ABCDEFGHIJKLMNOPQRSTUVWXYZÍÏĽŤØŁ"
CYRILLIC = "абвгджзиклмостуфхцчщыьэюяїђћ", "АБВГДЖЗИКЛОСТУФХЦЧЩЫЬЭЮЯ"
GREEK = "αβγδεζηθικλνξοπρστυφχψω", "ΑΒΓΔΕΖΗΘΚΛΜΞΟΠΣΤΥΦΧΨΩ"
FIGURES = "0123456789"
PAIRS = [a + b for low, up in (LATIN, CYRILLIC, GREEK) for a in low + up + FIGURES for b in low + up + FIGURES
         if not (a in low and b in up)]
GAP = 10


def tight(path):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    tt = TTFont(path)
    glyphs, order, shapes, out = tt.getGlyphSet(), tt.getGlyphOrder(), {}, []

    def shape(name, dx):
        if (name, dx) not in shapes:
            q = pathops.Path()
            glyphs[name].draw(TransformPen(q.getPen(glyphSet=glyphs), (1, 0, 0, 1, dx, 0)))
            shapes[name, dx] = q
        return shapes[name, dx]

    for pair in PAIRS:
        buf = hb.Buffer()
        buf.add_str(pair)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        if len(buf.glyph_infos) != 2:
            continue
        a, b = (order[i.codepoint] for i in buf.glyph_infos)
        if pathops.op(shape(a, 0), shape(b, buf.glyph_positions[0].x_advance - GAP), pathops.PathOp.INTERSECTION).area:
            out.append(pair)
    return out


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        r = tight(p)
        bad += len(r)
        print(p.rsplit("/")[-1], len(r), *r)
    sys.exit(bool(bad))
