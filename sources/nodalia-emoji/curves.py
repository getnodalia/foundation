# SPDX-License-Identifier: OFL-1.1
"""Opt-in fillets at corners between long straight segments of organic parts."""
from functools import lru_cache
from math import hypot
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from inventory import rows
INDEX={k:i for i,k in enumerate(rows,1)}
def weight(i):
    if 2612<=i<=2677:return 3.2
    if 2678<=i<=2742 and i!=2738:return 1.65
    if 2744<=i<=2772 and i not in (2757,2766):return 1.1
    if 1743<=i<=1796 or 1803<=i<=1880 or 1899<=i<=2242:return 2.25
    if 1309<=i<=1356 or 1671<=i<=1742 or 3214<=i<=3245:return 1.8
    return 0
def taper(pt):
    return ' '.join(str(round(x,4)) for x in pt)
def fillet(vertices,r):
    # parse_path emits the closing line explicitly, including for a Z.
    if len(vertices)<3 or vertices[-1][1][-1]!=vertices[0][1][-1]:return None
    seg=vertices[1:]
    corners={}
    for i,(op,pts) in enumerate(seg):
        nextop,q=seg[(i+1)%len(seg)]
        if op!='lineTo' or nextop!='lineTo':continue
        x,y=pts[-1]
        a,b=seg[i-1][1][-1]
        u,v=q[-1]
        l1=hypot(a-x,b-y)
        l2=hypot(u-x,v-y)
        if min(l1,l2)<4.5:continue
        cos=((a-x)*(u-x)+(b-y)*(v-y))/(l1*l2)
        if not -.92<cos<.86:continue
        trim=min(r,.32*l1,.32*l2)
        corners[i]=((x+(a-x)*trim/l1,y+(b-y)*trim/l1),(x+(u-x)*trim/l2,y+(v-y)*trim/l2))
    if not corners:return None
    d='M'+taper(corners[len(seg)-1][1] if len(seg)-1 in corners else vertices[0][1][0])
    for i,(op,pts) in enumerate(seg):
        if i in corners:
            t,w=corners[i]
            d+='L'+taper(t)+'Q'+taper(pts[-1])+' '+taper(w)
        else:
            d+={'lineTo':'L','qCurveTo':'Q','curveTo':'C'}[op]+' '.join(map(taper,pts))
    return d+'Z'
@lru_cache(None)
def polish(d,r):
    if not any(x in d for x in 'LH Vlhv'.replace(' ','')):return d
    pen=RecordingPen()
    parse_path(d,pen)
    from fontTools.pens.svgPathPen import SVGPathPen
    start=0
    out=[]
    changed=False
    for i,(op,pts) in enumerate(pen.value):
        if op=='endPath':return d
        if op!='closePath':continue
        piece=pen.value[start:i]
        path=fillet(piece,r)
        if path:changed=True
        else:
            p=SVGPathPen(None)
            for cmd,values in piece:getattr(p,cmd)(*values)
            p.closePath()
            path=p.getCommands()
        start=i+1
        out.append(path)
    return ''.join(out) if changed else d
def smooth(e,a):
    from edition999 import artworks as current
    if e.replace("\ufe0f","") in current:return a
    from edition998 import artworks
    if e.replace("\ufe0f","") in artworks:return a
    r=weight(INDEX[e])
    return [(c,polish(d,r),m) for c,d,m in a] if r else a
