# SPDX-License-Identifier: OFL-1.1
"""Arco 1.240. Centre lines for modern Georgian. 0..50 marks the lowercase bowl."""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.misc.transform import Transform
from fontTools.pens.transformPen import TransformPen
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CJK'))
from cjk import Strokes
forms={
'ა':'M17 -1C17 12 35 17 35 31C35 44 29 50 17 50Q-3 50 1 25',
'ბ':'M10 -25C10 -14 28 -19 20 1 M39 25C39 -9 0 -8 0 25C0 59 39 59 39 25',
'გ':'M4 13Q3 0 20 0C40 0 42 23 22 25Q0 25 0 51C0 83 41 83 41 51Q41 25 20 25',
'დ':'M49 73C45 64 34 61 19 56Q0 49 0 26C0 -9 33 -8 33 21V28C33 58 70 58 70 25C70 -9 33 -8 33 21 M5 64Q24 56 39 64',
'ე':'M4 21Q1 0 20 0Q39 0 39 20V54Q39 75 19 75Q-4 75 1 45',
'ვ':'M3 17Q1 0 21 0C44 0 45 32 24 33H16 M20 33Q41 33 41 54C41 82 -7 84 1 48',
'ზ':'M17 3C-6 3 -5 -25 13 -25Q35 -25 24 4 M44 27C44 -4 5 -6 5 27C5 58 44 58 44 27',
'თ':'M37 24C37 -8 0 -8 0 25C0 57 37 58 37 24C37 -9 71 -8 71 20Q71 36 65 51',
'ი':'M6 51C-4 27 -3 0 19 0C40 0 42 26 32 51',
'კ':'M21 0C42 0 42 31 22 31H14 M20 31C48 31 45 75 20 75Q-4 75 1 48',
'ლ':'M58 74C50 65 36 61 21 55Q0 48 0 23C0 -8 29 -8 29 19V32 M29 19C29 -7 58 -7 58 20V32 M58 18C58 -7 88 -7 88 23Q88 36 83 48 M8 64Q27 56 43 63',
'მ':'M2 -9Q2 -24 21 -24Q40 -24 40 -5V24C40 59 0 58 0 24C0 -7 40 -8 40 24',
'ნ':'M39 -24H16Q0 -24 0 -7V25C0 58 40 58 40 25C40 -8 0 -8 0 25',
'ო':'M5 51C-4 25 -3 0 15 0Q33 0 33 21V33 M33 20C33 -10 66 -6 66 21Q66 37 61 51',
'პ':'M17 -26C17 -12 37 -18 37 -5Q37 7 19 7H14 M18 7Q41 7 41 29C41 57 -7 60 1 26',
'ჟ':'M0 19C0 35 24 35 24 20Q24 9 10 8 M10 8Q28 6 46 -1V56C46 82 -2 83 4 47',
'რ':'M50 -24C14 -21 0 -15 0 20Q0 38 6 51 M0 20C0 -7 31 -7 31 20V33 M31 20C31 -8 63 -7 63 21Q63 37 57 51',
'ს':'M0 -26V30Q0 50 20 50Q39 50 39 30C39 16 26 12 26 -2',
'ტ':'M59 37C59 -12 0 -12 0 37C0 87 59 87 59 37 M29 -14V34',
'უ':'M0 0H7Q20 0 20 15V28 M20 15C20 -6 46 -6 46 15V54C46 82 -3 82 5 44',
'ფ':'M34 22C34 -8 0 -8 0 22C0 51 34 51 34 22C34 -7 68 -8 68 19Q68 39 49 39H44 M49 39C77 39 68 75 40 75Q13 75 14 56',
'ქ':'M4 20Q1 0 21 0Q39 0 39 21 M39 -25V51C39 83 -7 83 1 45',
'ღ':'M42 73Q38 64 17 55Q0 48 0 24C0 -7 32 -9 32 18V32 M32 18C32 -7 63 -7 63 21Q63 33 57 46 M6 64Q22 57 34 64',
'ყ':'M5 -1Q-9 37 17 37Q39 37 39 15 M39 -1V54C39 82 -6 82 1 50',
'შ':'M-3 -23Q14 -29 14 -11V-6 M14 -10Q14 -24 27 -24Q41 -24 41 -8V25C41 58 1 58 1 25C1 -8 41 -8 41 25',
'ჩ':'M0 51V-6C0 -30 32 -30 32 -12Q32 -3 18 2Q0 7 0 25 M0 25C0 -9 40 -9 40 22Q40 35 35 51',
'ც':'M8 -1C2 12 0 25 0 39Q0 75 26 75C59 75 56 34 31 34H22 M29 34C50 34 48 16 38 10Q32 6 32 -2',
'ძ':'M40 -25V25C40 58 0 58 0 25C0 -8 40 -8 40 25',
'წ':'M0 26V-8C0 -29 25 -30 25 -13V-6 M25 -13Q26 -28 42 -23 M0 26C0 -6 40 -7 40 26C40 58 0 58 0 26',
'ჭ':'M43 3H15C-1 3 -3 28 14 28Q27 28 27 13 M27 -25V19C27 34 39 39 39 54C39 81 -5 83 2 47',
'ხ':'M0 -25V25C0 58 40 58 40 25C40 -8 0 -8 0 25',
'ჯ':'M0 9L43 17 M21 -1V22C21 33 38 39 38 55Q38 75 18 75Q-2 75 1 50',
'ჰ':'M17 -25C17 -16 35 -20 35 -10Q35 -2 22 -2H15 M21 -2C39 -2 39 17 22 17H15 M23 17C48 17 44 50 20 50Q0 50 0 32',
}
assert list(map(ord,forms))==list(range(0x10d0,0x10f1))

class GeorgianPen(Strokes):
    def _endPath(self):
        a=self.points
        # Overlap a short portion of the returning arc at counter joins.
        if len(a)>4:
            if a[-1]==a[0]:
                a.append(a[1])
            elif a[-1] in a[:-2]:
                k=a.index(a[-1])
                a.append(a[k+1])
        super()._endPath()
        # Round the meeting point only, keeping all open terminals flat.
        if len(a)>4 and a[-2] in a[:-3]:
            import math
            x,y=a[-2]
            for j in range(16):
                u=2*math.pi*j/16
                pt=round(10*(x*self.scale*self.aspect+self.dx+self.w*math.cos(u))),round(850-10*(y*self.scale+self.dy+self.w*math.sin(u)))
                (self.pen.lineTo if j else self.pen.moveTo)(pt)
            self.pen.closePath()

def draw(c,path,weight,slant,mono,tech,cap):
    pen=TTGlyphPen(None)
    b=BoundsPen(None)
    parse_path(path,b)
    l,b0,r,b1=b.bounds
    stem={300:59,400:81,500:97,600:112,700:127,800:140}[weight]
    if c in 'ლფღშწჟჰ':stem*=.925
    if mono and r-l>57:stem*=.85
    if mono and c in "ლპჰრ":stem*=.88
    if cap:
        y=(730-stem)/(b1-b0)
        dy=(850-723+stem/2+b0*y*-1)/10
    else:
        y=(550-stem)/50
        dy=(850-542+stem/2)/10
    x=(9.85 if tech else 9.5)*(1.14 if cap else 1)
    if mono:x=min(x,(558-stem)/(r-l))
    parse_path(path,GeorgianPen(pen,stem/10,y/10,0,dy,x/y))
    g=pen.glyph()
    a=g.coordinates
    lo=min(q[0] for q in a);hi=max(q[0] for q in a)
    pad=round(47+stem*.08+(10 if tech else 0))
    advance=640 if mono else hi-lo+2*pad
    sx=min(1,(advance-72)/(hi-lo))
    for j,(u,v) in enumerate(a):
        a[j]=(round((u-(hi+lo)/2)*sx+advance/2+slant*(v-320)),v)
    if g.numberOfContours>1:g.flags[0]|=0x40
    g.recalcBounds(None)
    return g,advance

def expand(f):
    tag=f['name'].getDebugName(6)
    table=f['glyf']
    weight=f['OS/2'].usWeightClass
    ital=bool(f['head'].macStyle&2)
    mono='Mono' in tag
    for ch,path in forms.items():
        for cap in (False,True):
            cp=ord(ch.upper() if cap else ch)
            assert cp not in f.getBestCmap(),cp
            name='uni%04X'%cp
            g,aw=draw(ch,path,weight,.169 if ital else 0,mono,'Tecnica' in tag,cap)
            assert -330<=g.yMin and g.yMax<960 and g.numberOfContours>0
            assert name not in table
            table[name]=g
            f['hmtx'][name]=(aw,g.xMin)
            for ct in f['cmap'].tables:
                if ct.isUnicode():ct.cmap[cp]=name
    f['OS/2'].recalcUnicodeRanges(f)
