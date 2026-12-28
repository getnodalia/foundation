# SPDX-License-Identifier: MIT
"""Enforce the diameter of the face itself, independently of any accessories."""
from fontTools.ttLib import TTFont
from inventory import rows
from build import name
from pathlib import Path
import csv
keys=list(rows)
def box(g):
    return g.xMin,g.yMin,g.xMax,g.yMax
def size(g):
    return g.xMax-g.xMin,g.yMax-g.yMin
def study(font):
    glyf=font['glyf']
    if font['COLR'].version==1:
        table=font['COLR'].table
        paints={r.BaseGlyph:r.Paint for r in table.BaseGlyphList.BaseGlyphPaintRecord}
    for i,k in enumerate(keys[:110],1):
        if i==11:continue  # melting face has an irregular puddle outline
        if font['COLR'].version==1:
            painted=[]
            paints[name(k)].traverse(table,painted.append)
            ids=[p.Glyph for p in painted if hasattr(p,'Glyph')]
        else:
            ids=[layer.name for layer in font['COLR'].ColorLayers[name(k)]]
        biggest=max((glyf[n] for n in ids),key=lambda g:min(size(g)))
        yield i,box(biggest)
def sizes(b):
    return b[2]-b[0],b[3]-b[1]
def inspect():
    with TTFont('prior/NodaliaEmojiPreview-Regular.ttf') as old, TTFont('out/NodaliaEmojiPreview-Regular.ttf') as new, TTFont('light/NodaliaEmoji-Regular.ttf') as light:
        before=dict(study(old));after=dict(study(new))
        with TTFont('prior/NodaliaEmoji-Regular.ttf') as ref:before_light=dict(study(ref))
        assert list(before)==list(after)
        print('Non-standard prior:',[(i,sizes(b)) for i,b in before.items() if sizes(b)!=(828,828)])
        print('Non-standard now:',[(i,sizes(b)) for i,b in after.items() if sizes(b)!=(828,828)])
        assert len(after)==109
        assert after==dict(study(light)), 'inconsistent base diameter between COLR editions'
        for i,b in after.items():
            assert sizes(b)==(828,828), (i,b)
        assert before[15]==after[15]==(86,-209,914,619)
        with open('../proof/diametros.csv','w',encoding='utf-8-sig',newline='') as fh:
            out=csv.writer(fh)
            out.writerow(['id','unicode','ancho_R22_plana','alto_R22_plana','ancho_R22_color','alto_R22_color','ancho_R23','alto_R23','izq','inferior','der','superior'])
            for i,b in after.items():
                out.writerow([i,' '.join('U+%04X'%ord(c) for c in keys[i-1]),*sizes(before[i]),*sizes(before_light[i]),*sizes(b),*b])
        print(len(after),'diameters OK')
if __name__=='__main__':inspect()
