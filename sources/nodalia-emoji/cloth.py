# SPDX-License-Identifier: OFL-1.1
"""Cloth in glyph space. Bend every layer at the same x, including implicit close edges."""
from fontTools.pens.basePen import BasePen
from math import sin,pi,ceil

def profile(x,mode):
    if mode=='pair':
        return 10*sin(2*pi*(x-90)/412)
    if mode=='pennant':
        return 23*sin(2*pi*(x-221)/655)
    angle=2*pi*(x-85)/830
    return 30*(sin(angle)+.25*sin(2*angle))

class ClothPen(BasePen):
    def __init__(self,out,mode):
        super().__init__(None)
        self.out=out
        self.mode=mode
    def map(self,pt):
        x,y=pt
        # Preserve the central field, let the hems catch more wind.
        gain=.32+.68*((y-350)/310)**2 if self.mode=='wave' else 1
        return x,y+gain*profile(x,self.mode)
    def _moveTo(self,p):
        self.start=p
        self.out.moveTo(self.map(p))
    def segment(self,points):
        # Match the projected midpoint as well as both endpoints. Keep
        # vertical edges straight. Use shorter spans for crossed flags.
        def at(t):
            r=points
            while len(r)>1:
                r=[(x+(u-x)*t,y+(v-y)*t) for (x,y),(u,v) in zip(r,r[1:])]
            return self.map(r[0])
        xs=[pt[0] for pt in points]
        span=max(xs)-min(xs)
        if len(points)==2 and span<9:
            self.out.lineTo(self.map(points[-1]))
            return
        steps=max(ceil((max(p[1] for p in points)-min(p[1] for p in points))/100),ceil(span/(48 if self.mode=='pair' else 78)),[0,0,1,1,4][len(points)])
        x,y=at(0)
        for i in range(steps):
            a,b=at((i+.5)/steps)
            u,v=at((i+1)/steps)
            self.out.qCurveTo((2*a-(x+u)/2,2*b-(y+v)/2),(u,v))
            x,y=u,v
    def _lineTo(self,p):self.segment([self._getCurrentPoint(),p])
    def _qCurveToOne(self,p,q):self.segment([self._getCurrentPoint(),p,q])
    def _curveToOne(self,p,q,r):self.segment([self._getCurrentPoint(),p,q,r])
    def _closePath(self):
        if self._getCurrentPoint()!=self.start:self._lineTo(self.start)
        self.out.closePath()
    _endPath=_closePath

def cloth_mode(e,group,fill):
    if group!='Flags':return None
    if e in ('🚩','🎌'):
        if fill in ('262A35','526889'):return None
        return 'pair' if e=='🎌' else 'pennant'
    return 'wave'
