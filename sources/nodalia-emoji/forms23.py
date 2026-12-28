# SPDX-License-Identifier: OFL-1.1
"""Vector hands. All light maps are defined on the part before projection."""
from fontTools.misc.transform import Transform
from fontTools.ttLib.tables.otTables import PaintFormat as PF
from edition999 import tones
from art import mix
from math import hypot,atan2,pi,sin,cos
from functools import lru_cache
I=Transform()
def move(x=50,y=50,s=1,a=0,mirror=False,origin=(50,50),sy=None):
    return I.translate(x,y).rotate(a*pi/180).scale(-s if mirror else s,sy if sy is not None else s).translate(-origin[0],-origin[1])
def shift(z,t):return [(d,flat,shade,t.transform(m)) for d,flat,shade,m in z]
def pair(z):return [el for rec in z for el in [rec]+shift([rec],move(mirror=True))]
def add(z,d,f,shader=None,t=I):z.append((d,f,shader,t))
def disk(x,y,w,h):
    return f'M{x-w} {y} C{x-w} {y-h*1.333} {x+w} {y-h*1.333} {x+w} {y} C{x+w} {y+h*1.333} {x-w} {y+h*1.333} {x-w} {y} Z'
def lin(x,y,a,b,*cols):return ('L',x,y,a,b,cols)
def rad(x,y,w,h,*cols,a=0):return ('R',x,y,w,h,a,cols)
def wash(z,x,y,w,h,col,op=.6,a=0):
    t=move(x,y,1,a,origin=(0,0))
    add(z,disk(0,0,w,h),None,rad(0,0,w,h,(0,col,op),(.45,col,op*.65),(1,col,0)),t)
def roll(x,y,a,b,p):
    e,s,m,b0,l,h=p
    return lin(x,y,a,b,(0,s),(.1,m),(.29,l),(.47,b0),(.72,m),(.93,s),(1,mix(e,s,.35)))
def skin(t):
    if t==0:return ('A54915','DD7110','FBA318','FFC531','FFE979','FFF8C9')
    e,s,m,b,l,h=tones[t]
    return (mix(e,s,.10),s,m,b,mix(l,b,.14),mix(h,l,.16))
def paint(mark,index):
    d,f,v,t=mark
    def line(st):
        return dict(ColorStop=[dict(StopOffset=n,PaletteIndex=index(c),Alpha=al[0] if al else 1.) for n,c,*al in st])
    def pos(x,y):
        X,Y=t.transformPoint((x,y))
        return round(50+9*X),round(800-9*Y)
    if v is None:return dict(Format=PF.PaintSolid,PaletteIndex=index(f),Alpha=1.)
    if v[0]=='L':
        _,x,y,X,Y,inks=v
        a,b=pos(x,y);u,w=pos(X,Y)
        return dict(Format=PF.PaintLinearGradient,ColorLine=line(inks),x0=a,y0=b,x1=u,y1=w,x2=a+b-w,y2=b+u-a)
    _,x,y,w,h,a,inks=v
    # Unit circle to a rotated ellipse. The centre remains fixed.
    T=t.transform(move(x,y,1,a,origin=(0,0)))
    cx,cy=pos(x,y)
    r=round(9*w*hypot(T.xx,T.xy))
    A,B,C,D=9*w*T.xx/r,-9*w*T.xy/r,-9*h*T.yx/r,9*h*T.yy/r
    # Use the symmetric square root of the projected covariance. Because the
    # source is circular it is invariant under the removed orthogonal factor.
    d=abs(A*D-B*C);scale=(A*A+B*B+C*C+D*D+2*d)**.5
    A,B,C,D=(A*A+C*C+d)/scale,(A*B+C*D)/scale,(A*B+C*D)/scale,(B*B+D*D+d)/scale
    base=dict(Format=PF.PaintRadialGradient,ColorLine=line(inks),x0=cx,y0=cy,x1=cx,y1=cy,r0=0,r1=r)
    return dict(Format=PF.PaintTransform,Paint=base,Transform=dict(xx=A,xy=C,yx=B,yy=D,dx=cx-A*cx-C*cy,dy=cy-B*cx-D*cy))

def heart(p):
    e,s,m,b,l,h=p
    z=[]
    # Only the small folded pads behind the index are visible from this angle.
    add(z,'M14 43Q19 27 30 23L45 25Q48 35 42 37.5Q38.5 39.3 36.3 36.9C34.5 38.6 32.6 38.9 31.3 38.7Q29 42 24.9 42.8L21 48Z',e,lin(28,27,34,40,(0,e),(.76,s),(1,e)))
    add(z,'M22 40L30 29Q33.7 34.8 30.5 38.3Q28.9 40 25.4 41Z',m,rad(28.6,38,4,4.7,(0,m),(.75,s),(1,e)))
    add(z,'M26 36Q29 29 34 27L39 30C39 33.6 35.6 37.8 32.4 37.2Q29.2 36.6 31 33Z',m,rad(32.3,35.8,5.1,4.4,(0,b),(.46,m),(.8,s),(1,e)))
    add(z,'M35.8 32.8Q36 28 40 28L46 31C46 36 42.4 37.7 39.3 37Q36.3 36.2 35.8 32.8Z',s,rad(38.4,34.8,5.3,4,(0,b),(.4,m),(.91,s),(1,e)))
    # Index extends from the dorsum through PIP and DIP joints toward its mate.
    # The outer border carries through the thenar web, thumb and wrist.
    add(z,'M-3.1 69C3 60 7.3 54.2 9.2 45.4L13.5 31.7Q14.3 28.1 18 25.7L30.2 17.6C34 15.1 37.8 15 41 18L47.6 24.9Q50.8 28 50.35 34.6C50.3 39.9 44.6 41.3 41.3 37.3L36 31.1Q33.7 29.6 29 34.7Q25.6 39 25.5 45C25.6 49.4 28 52 33.4 53.8L42.3 57.1Q48.5 60.2 49.8 66.7Q51.2 71.3 49.9 75.6C49 78.9 44.8 79.4 42.6 76.9L37.8 71.5Q32.5 69.9 28 69.9C21.7 70.7 20 72 17.9 75.8L11 86C5.4 86 -4.7 76.1 -3.1 69Z',e,lin(26,15,24,84,(0,s),(.34,e),(.7,mix(e,s,.25)),(1,e)))
    add(z,'M-1.55 69.6C5.3 59.3 8.6 54.7 10.8 45.7L15 32.3Q15.9 29 19 27L31 19Q35.6 15.5 40 19.3L46.5 25.9Q49.3 29 48.9 34.7C48.7 39 44.5 39.1 42.6 36.3L37 29.9C34.5 26.9 25 33.6 24 43.9C23.4 49.6 26.7 53 33 55.5L41.9 58.9C47.7 61.6 50 71 48.4 75C47.6 77.2 45.6 77.8 43.8 75.8L38.7 70.1Q33.4 68.3 28.6 68.3C20.8 68.7 18.9 70.7 16.4 75.1L10.4 84.4C5.3 83.3 -2.6 75.1 -1.55 69.6Z',b,rad(17,45,12,30,(0,l),(.38,b),(.7,m),(.91,s),(1,s),a=17))
    add(z,'M-1.55 69.6C5.3 59.3 8.6 54.7 10.8 45.7Q11.4 60 28.6 68.3C20.8 68.7 18.9 70.7 16.4 75.1L10.4 84.4C5.3 83.3 -2.6 75.1 -1.55 69.6Z',m,lin(6,58,21.8,68.3,(0,s),(.13,m),(.37,l),(.62,b),(.92,m),(1,s)))
    add(z,'M10.8 45.7L15 32.3Q15.9 29 19 27L31 19Q35.6 15.5 40 19.3L46.5 25.9Q49.3 29 48.9 34.7C48.7 39 44.5 39.1 42.6 36.3L37 29.9Q32 24.8 22 49Z',b,rad(29,25.9,18,8,(0,l),(.43,b),(.77,m),(.96,s,.45),(1,s,0),a=-32))
    add(z,'M29 20.5Q35.5 15.2 40 19.3L46.5 25.9Q49.3 29 48.9 34.7C48.7 39 44.5 39.1 42.6 36.3L37 29.9Q34 26.6 30 29.5Z',b,rad(43.1,29,17,7.8,(0,l,.93),(.44,b),(.72,m,.66),(.87,m,.29),(1,s,0),a=48))
    # Thumb slopes out of the web and bends at its IP joint. Its pad faces inwards.
    add(z,'M13 57Q18 61 24.4 47.8Q26.7 53 33 55.5L41.9 58.9C47.7 61.6 50 71 48.4 75C47.6 77.2 45.6 77.8 43.8 75.8L38.7 70.1Q33.4 68.3 28.6 68.3Q18 69 13 57Z',b,lin(30,55,26.8,69.8,(0,s,.3),(.22,b),(.48,l),(.68,b),(.93,m),(1,s)))
    add(z,'M37.5 57.35L41.9 58.9C47.7 61.6 50 71 48.4 75C47.6 77.2 45.6 77.8 43.8 75.8L38.7 70.1Q37.6 65.2 34.8 63Z',b,rad(43.1,66.8,5.7,11,(0,l),(.5,b),(.9,m,.69),(1,s,0),a=-32))
    wash(z,16.9,51,6.8,14,l,.84,20)
    wash(z,18.4,36,6.6,10,l,.87,27)
    wash(z,20.5,31.7,6.5,9,l,.56,40)
    wash(z,14.4,57.4,5.8,9.5,l,.63,-23)
    wash(z,22,61.6,11.1,5.7,b,.76,18)
    wash(z,16.9,42,4.7,11,h,.54,20)
    wash(z,33.6,21.7,5.6,3.8,h,.63,-23)
    wash(z,42,26.8,4.2,6,l,.95,-35)
    wash(z,21.6,52.4,3.8,6,s,.45,-34)
    wash(z,14,66,8,2.4,s,.24,31)
    wash(z,13,58,8,13,b,.85,28)
    wash(z,16,58,9,7,l,.68,13)
    wash(z,23,62,11,6,b,.74,12)
    wash(z,36,24,7,6,b,.85,21)
    wash(z,38,24,7,4.3,l,.73,30)
    wash(z,37.9,62.2,4,2.2,h,.81,12)
    # Oblique slivers of nail follow, rather than span, the tip.
    add(z,'M46.6 27.5Q49.1 30.3 48 35.4Q46.4 35.6 45.1 31.6Q44.4 28.3 46.6 27.5Z',l,lin(45.1,32,48.2,31,(0,l,.35),(.55,h,.86),(1,l,.28)))
    add(z,'M46.1 65.8Q49 69.8 47.9 74.15Q45.7 73.4 43.8 69.9Q42.6 66.5 46.1 65.8Z',l,lin(43.2,70.2,47.9,68.4,(0,l,.16),(.57,h,.81),(1,l,.44)))
    add(z,'M21.3 29Q24.3 25.9 30.9 22.2Q27.2 25.4 21.3 29Z ',l,lin(13,62,26,28,(0,h,.28),(1,h,.62)))
    add(z,'M36.1 23.6Q35 25 34.8 27.5Q34.2 24.8 36.1 23.6Z M39.9 62.3Q39.9 65.1 38.5 66.4Q39.3 64.9 39.9 62.3Z M21.7 44.2Q20.3 49.3 21.8 52Q19.3 50.3 21.7 44.2Z',s,lin(18,44,40,47,(0,s,.56),(1,e,.47)))
    return pair(z)

def finger(p,root,tip,r=8,dorsal=False,bend=0,distal=True):
    e,s,m,b,l,h=p
    u,v=tip[0]-root[0],tip[1]-root[1]
    length=hypot(u,v)
    t=move(*root,r/8,atan2(u,-v)*180/pi,origin=(0,0))
    y=-length*8/r
    def contour(q):
        R=8-q;w=R-1.08;J=y*.47;F=y*.78
        return f'M{-R} 5 Q{-R-.35} {J*.5} {bend-R} {J} Q{bend-R} {J-3} {-w} {y} C{-w+.15} {y-w*1.35} {w-.35} {y-w*1.35} {w} {y} Q{bend+R} {J-3} {bend+R} {J} Q{R+.35} {J*.5} {R} 5Z'
    z=[]
    add(z,contour(0),e,lin(-8,0,8,0,(0,s),(.4,m),(.9,e),(1,e)))
    add(z,contour(1.25),b,lin(-7,0,7,0,(0,s),(.14,m),(.39,mix(l,b,.28)),(.65,b),(.86,m),(1,s)))
    wash(z,-.75,y+.2,5.9,6.1,l,.88)
    wash(z,-2+bend,y*.46,4.1,7,l,.5)
    add(z,f'M{-3.2+bend} {y*.47}q3.5 1.15 7.1 -.2q-2.6 2.4 -7.1 .2Z',m,lin(-4,0,5,0,(0,s,0),(.5,e,.47),(1,s,0)))
    if dorsal:
        add(z,f'M-4.9 {y-1.3}Q-4 {y-4.6} 0 {y-4.5}Q4.6 {y-4.4} 4.7 {y-.8}L4.1 {y+4.4}Q.3 {y+7.6} -4.1 {y+4.4}Z',l,rad(-1,y,6,6,(0,h,.86),(.76,l,.79),(1,b,.86)))
        add(z,f'M-4.4 {y+3.1}Q-2 {y+6.5} 4.4 {y+3.8}Q.2 {y+8.1} -4.4 {y+3.1}Z',m,lin(-4,0,4,0,(0,m,.4),(.6,e,.54),(1,m,.4)))
    elif distal and length>24:
        add(z,f'M-3.5 {y*.75}q3.4 1.25 6.7 .1q-2.6 2.2 -6.7 -.1Z',m,lin(-4,0,5,0,(0,m,0),(.46,s,.78),(1,m,0)))
    return shift(z,t)

def fan(p,parts,back=False):
    sections=[finger(p,*spec[:3],back,*spec[3:]) for spec in parts]
    # The base and pads are grouped by depth. Fold lines sit on the pads.
    return [sect[j] for j in range(max(map(len,sections))) for sect in sections if len(sect)>j]

def palm(p,style=191,back=False,arm=False):
    e,s,m,b,l,h=p
    positions={
    173:[(21,17),(39,10),(59,12),(79,23)],
    179:[(30,14),(46.5,8),(63,12),(79,25)],
    185:[(16,18),(39,9),(64,13),(87,26)],
    197:[(18,16),(32.5,9),(68,11),(82,21)],
    389:[(16,17),(39,9),(62,12),(84,24)],
    401:[(16,16),(39,9),(62,12),(84,25)]}
    tips=positions.get(style,[(30,14),(44.8,8),(60,12),(74,24)])
    roots=[(32.4,49),(47,47),(61.5,48),(75,51)]
    if style in (185,197,173,389,401):
        roots=[(30.8,49),(45.3,47),(61.6,48),(75.3,51)]
    fingers=fan(p,[(f,t,r,a) for f,t,r,a in zip(roots,tips,[8.6,8.65,8.3,7.36],[-.42,-.22,.42,.45])],back)
    z=[]
    if arm:
        add(z,'M32 77H72L71 126Q54 132 32 126Z',e)
        add(z,'M34 79H70L69 124Q48 130 34 124Z',b,roll(33,90,70,90,p))
    else:
        add(z,'M30 80Q36 89 36 95Q54 100 70.5 94Q69 88 77 78Z',e)
        add(z,'M32.5 81Q37.6 88 37.6 93.7Q54 98 68.7 92.8Q68.3 89 74 79Z',m,roll(36,87,70,87,p))
    z+=fingers
    add(z,'M23.4 49Q24.3 60 21 55C13 42 1 43 .6 50Q.3 53 5 58.2C10.7 64 12.5 72.9 22.2 80Q28 85 34.8 89C43.3 92 64.8 91 71.9 85.7Q80.8 74.4 82 60L82.4 51L75.5 52Q58 60 26 52Z',e,lin(0,51,83,60,(0,s),(.3,e),(.87,s),(1,e)))
    add(z,'M24.6 49.6Q25.6 55 23.8 57.5Q22 59 19.5 55.8C12 44.6 2.3 44 2.3 50C2.1 53.9 9.6 58.8 13.7 67.7Q19.3 79.5 35 87C46 93.5 63.9 92.7 70.8 84.4Q79.6 73 80.4 59L81 52Q78 52 75 51Q63 49 47 49Q31 49 24.6 49.6Z',b,rad(47,54,38,43,(0,l),(.51,b),(.78,m),(1,s),a=-7))
    # Thenar eminence and the free thumb, with the web tucked behind them.
    add(z,'M39 87Q20 81 13.7 67.7C10 60.3 2 54 2.3 50C2.3 44 12 44.6 19.5 55.8C26 63 36 57 43 74Q46 82 39 87Z',m,rad(23,65,13.8,31,(0,l),(.35,b,.86),(.65,m,.49),(.98,s,0),(1,m,0),a=-43))
    wash(z,11,53.6,5.2,9,l,.9,-47)
    wash(z,25,66,8.5,14,l,.95,-47)
    wash(z,70,64,7.3,16,l,.64,15)
    for (x,y),w in zip(roots,[6.2,6.1,6.1,5.2]):
        wash(z,x,y+1,w+1.7,14,b,1.)
        wash(z,x,y,w+1.1,10.5,b,.98)
        wash(z,x-.8,y+1,w,11,l,.67)
    for a,q in [(39,49),(54,49),(68,50)]:wash(z,a,q,5.5,10,b,.98)
    for a,q in [(39,49),(54,49),(68,50)]:wash(z,a,q,4,10,s,.34)
    wash(z,49,85,19,6,m,.88)
    wash(z,53,90,17,5.7,m,.92)
    wash(z,47,91,9,5,l,.33)
    if back:
        add(z,'M5 49Q10 45 15.2 52Q14 55 11 56Q7 56 5 49Z',l,lin(6,47,13,56,(0,h),(.65,l),(1,m)))
        add(z,'M29 52Q31 63 46 77Q35 63 29 52Z M47 51Q46 60 52 75Q48 55 47 51Z M62 53Q63 64 60 77Q65 67 62 53Z M76 56Q73 68 66 78Q75 69 76 56Z',m,lin(44,50,45,77,(0,m,0),(.32,s,.46),(1,s,0)))
    else:
        add(z,'M20 59C32 57 43 67 44 80Q40 64 20 59Z M32 54C47 58.2 60 56 73 51.4Q62 59.4 32 54Z M41 62.5Q59 55.8 69 62.8Q57.7 57.4 41 62.5Z M11.5 60Q13 57.7 17.8 56.6Q14 58.8 11.5 60Z',s,lin(34,49,32,78,(0,e,.53),(.47,s,.84),(1,e,.3)))
        wash(z,42,66,16,6.3,s,.19,42)
    add(z,'M36.4 86Q51 91.6 68 85Q53 92.4 36.4 86Z',s,lin(37,84,66,84,(0,s,.1),(.62,e,.56),(1,s,.05)))
    return z

def rays(z,kind):
    if kind==173:
        add(z,'M2 57Q7 80 24 89Q6 87 2 68Q1 65 2 57Z M0 72Q9 88 16 92Q4 89 0 72Z M63 4Q85 8 91 30Q80 13 63 4Z M78 3Q93 7 96 21Q87 10 78 3Z','437FCE',lin(0,0,60,78,(0,'679FBF'),(.5,'266CD1'),(1,'265794')))
    else:
        t=move(50 if kind==389 else 34,3.8 if kind==389 else 5,1 if kind==389 else .83,0 if kind==389 else -20,origin=(50,3))
        add(z,'M25 14Q16 4 21 3Q24 1 28 12Q29 16 25 14Z M40 10Q33 -3 39 -2Q43 -3 44 10Q43 13 40 10Z M56 10Q57 -3 61 -2Q67 -3 60 10Q59 13 56 10Z M72 12Q76 1 80 3Q84 4 75 14Q71 16 72 12Z','367CCA',lin(20,-3,20,16,(0,'729FC5'),(1,'2565B2')),t)

def opened(p,n):
    if n==173:
        z=shift(palm(p,n),move(49,52,.94,-36,True))
        rays(z,n);return z
    if n in (179,185,191,197):
        return shift(palm(p,n,n==179),move(46 if n==179 else 54,50,1,0,n!=179))
    if n in (203,209):
        z=shift(palm(p,191),move(52,54,1.02,90))
        return z if n==203 else shift(z,move(mirror=True))
    if n in (389,401,407):
        if n==389:z=pair(shift(palm(p,n,arm=True),move(23,52,.494,0,True,sy=.61)))
        if n==401:z=pair(shift(palm(p,n),move(23.8,50,.549,-26,True,sy=.69)))
        if n==407:z=pair(shift(palm(p,191),move(31.5,49,.592,.85,False,sy=.87)))
        if n==407:
            for x in (37,63):wash(z,x,63,10,14,p[1],.57)
        if n==389:rays(z,n)
        return z
    if n==383:
        z=shift(palm(p,191),move(62,49,.80,-36,True))
        wash(z,58,50,23,36,p[0],.72,-43)
        z+=shift(palm(p,191,True),move(47,59,.86,-49,True))
        rays(z,n)
        return z

def curl(p,x,y,w=18,k=25,a=0,front=True):
    """Foreshortened flexed digit. The dorsal arc covers the nail in long curls."""
    e,s,m,b,l,h=p
    z=[]
    add(z,'M-9 4Q-9.8 -3 -8 -9C-5 -14 5.2 -14 8.3 -9Q10 -5 9.2 4Q8.4 12.5 0 12.5Q-8.8 12.5 -9 4Z',e,lin(0,-12,0,13,(0,s),(.4,e),(1,mix(e,'55212B',.24))))
    add(z,'M-7.9 4Q-8.3 -3 -6.8 -8C-5 -12 4.8 -12.7 7 -8Q8.6 -5 7.7 4C7.2 13.3 -7.3 13.3 -7.9 4Z',b,rad(-1.9,-4,11.1,15.2,(0,l),(.45,b),(.72,m),(.92,s),(1,mix(e,s,.52))))
    wash(z,-2.5,-6,5.4,4.7,h,.62)
    add(z,'M-5 1Q.6 -1.7 4.4 1.4Q.5 .2 -5 1Z M-4 3Q-.3 2 2 3.2Q-.4 2.8 -4 3Z',m if front else None,lin(-4,0,5,0,(0,m,0),(.5,s,.63 if front else .23),(1,e,0)))
    return shift(z,move(x,y,w/19.4,a,origin=(0,0),sy=k/25))

def grip(p,n):
    e,s,m,b,l,h=p
    z=[]
    # Project the four finger rays out from the knuckle line.
    config={257:[((30,55),(16,17)),((47,53),(58,9))],263:[((30,55),(53,13)),((49,53),(31,10))],
        275:[((29,54),(22,15)),((76,58),(85,23))],
        281:[((29,54),(21,15)),((76,58),(84,23))],
        323:[((30,55),(30,12))]}
    for j,(root,tip) in enumerate(config.get(n,[])):
        if j==1 and n==263:wash(z,41,34,8,11,e,.9,28)
        z+=finger(p,root,tip,8.85 if j==0 else 8.7 if n in (257,263) else 7.45,False,-.39 if j==0 else .7)
    add(z,'M21 54Q26 49 32 49L57 50Q78 48 81 59Q83 73 75 84L70 96Q52 100 35 96C33 85 18 84 19 64Z',e,lin(25,42,50,96,(0,s),(.38,e),(.92,e),(1,s)))
    add(z,'M22.7 55Q27 51 32 51L57 52Q76 50 79.5 59Q81 72 73 83L68.6 94.6Q52 98 36.7 94.3C33.9 84 20.5 82.4 20.6 64Z',b,rad(52,65,35,34,(0,s),(.38,m),(.72,b),(.91,m),(1,s)))
    palm_inside=z[-1][0]
    for root,tip in config.get(n,[]):
        wash(z,root[0],root[1]-5.5,8,12,b,.93)
        wash(z,root[0],root[1],7.7,12,b,1.)
        wash(z,root[0],root[1],5.9,11,l,.7)
    wash(z,66,79,9,13,l,.64,28)
    add(z,'M38.1 88.8Q50 94 68 88Q56 95.1 38.1 88.8Z',s,lin(37,89,66,89,(0,s,.31),(.6,e,.45),(1,s,.18)))
    if n==269:
        z+=finger(p,(37,52),(20,28),9,False,-2)
    if n==359:
        z=shift(z,move(53,50,1.22,0,origin=(51,60)))
    items=[(31,45,20,30,-5),(48.2,43.7,20.7,32,1),(65,46.6,19.5,31,5),(79.5,51,16.9,27,9)]
    if n==359:
        items=[(23,36,23,35,-6),(43,32,23.3,36,-1),(63,33,23,36,4),(81.5,39,20,31,10)]
    elif n==269:
        items=[(31,43,20,30,-5),(58,47,19.8,29,-43),(69,57.4,19.8,26,-43),(76,68,16.9,23,-49)]
    elif n in (275,281):items=[(30,46,19,29,0),(46,50,20,27,-4),(62,51,19,27,5),(78,45,17,28,8)]
    start=0 if n==359 else (1 if n in (269,323,275,281) else 2)
    for x,y,w,k,a in reversed(items[start:(3 if n in (275,281) else 4)]):
        add(z,palm_inside,None,rad(x,y+9.2,w*.72,k*.55,(0,e,.91),(.4,e,.64),(1,s,0),a=a),move(53,50,1.22,0,origin=(51,60)) if n==359 else I)
        z+=curl(p,x,y,w,k,a)
    if n==275:
        add(z,'M36 88Q21 85 13.2 68L.7 48C-3 40 6 36 13 40Q22 45 31 60L43 78Z',e)
        add(z,'M36 87Q23 85 14.6 67L2.4 47C-.1 41 5.3 38 12 41.5Q20 46 27 58C35 62 47 73 46 85Q44 91 36 87Z',b,rad(26,65,11.6,36,(0,l),(.46,b),(.81,m),(1,s),a=-34))
        wash(z,9,46,5.7,8,h,.68,-54)
        add(z,'M27 58Q43 60 47 82Q40 64 27 58Z M12 56Q16 51 20 52Q14 53 12 56Z',s)
    elif n==269:
        wash(z,39,55,11,21,e,.89,36)
        add(z,'M20 78C8 65 21 51 29 44L57 19C64 12 77 19 68 31L48 55Q39 67 36 82Z',e,lin(29,51,49,71,(0,e),(.59,e),(1,s,0)))
        add(z,'M24 79C11 68 21.3 53 30.6 45L58.4 20C66 14 74 21 66 30.7L46.5 54Q38 71 44 87Q32 86 24 79Z',b,lin(32,42,50,59,(0,m),(.26,l),(.47,b),(.72,m),(.96,m,.18),(1,m,0)))
        wash(z,61,24,5.5,8,l,.95,51)
        wash(z,33,70,10.6,15.3,b,.89,18)
        wash(z,36,77,8,7.5,b,.81)
        add(z,'M41 39Q47 39 50 45Q45 40 41 39Z',s)
        add(z,'M37.5 25C33 21 23 14 27 7C29 3 35 3 37.5 7C42 1 50 5 49.2 11Q49 17 37.5 25Z','D33154',rad(34,9,16,17,(0,'FF8C96'),(.62,'F13B58'),(1,'B01E49')))
    else:
        z1=[]
        add(z,palm_inside,None,rad(45,64,28,16,(0,e,.87),(.58,e,.53),(1,s,0),a=-19),move(53,50,1.22,0,origin=(51,60)) if n==359 else I)
        add(z1,'M23 79C14 71 15 56 26 52Q39 46 54 46C67 46 67 60 55 64L43 69C42 77 40 86 37 87Z',e,lin(25,52,36,75,(0,s),(.57,e),(.83,s,.83),(1,e,.3)))
        add(z1,'M26 79C16 70 17 57 27 53.6Q39 48.4 54.5 47.7C65 47.5 64 59.4 54.2 62.1L45.3 66.4Q39 68.5 43 76.6L48 82.4Q40 92 26 79Z',b,lin(38,51,46,83,(0,l),(.36,b),(.58,m),(.87,m,.43),(1,b,0)))
        wash(z1,31,68,11,15,b,.96,-31)
        wash(z1,35.6,76,9,11.4,b,.97,-31)
        wash(z1,40,78,11,8,b,.83,-25)
        wash(z1,27.5,64,7.7,10,l,.84,20)
        add(z1,'M50 50.5Q56 47.5 59 51Q61 54 58.2 58.4Q53 61 49.5 59.7Q46.6 57 50 50.5Z',l,rad(53,53.6,7,6,(0,h,.95),(.74,l),(1,m)))
        add(z1,'M39 52Q43 54 43 61Q41 55 39 52Z M37 53Q40.3 56 40 58Q39 55 37 53Z',s,lin(37,54,43,60,(0,s,.38),(.6,e,.62),(1,s,.24)))
        z+=shift(z1,move(49,44,1.18,7)) if n==359 else z1
    return z

def detail(p,n):
    e,s,m,b,l,h=p
    z=[]
    if n==239:
        # Distal contact of index and thumb, three fingers fanning out behind.
        z=fan(p,[((50,34),(42,10),8.65,-1),((60,50),(68,14),8.6,1),((72,57),(89,31),7.8,1)])
        add(z,'M20 93C24 76 8 68 5 54C3 47 7 42 12 44C18 44 33 60 39 61C46 63 48 51 35 40Q29 36 16 44C8 50 1 39 9 32Q28 14 46 27Q54 30 56 39L77 50Q89 55 78 71L61 86Q58 92 58 100Z',e)
        add(z,'M22 91C25 75 9 68 6.7 53C6 48 9 45 13 47C21 50 32 62 39 63C50 65 50 51 36 38.6Q29 34 15 42.6C8.6 46.5 4 39 10.1 33Q28 16.4 45 28.5Q51 31 55.2 40L77 52Q86.7 56 76 70L60 85Q56.5 91 56 98Z',b,rad(52,52,39,47,(0,l),(.6,b),(.86,m),(1,s)))
        add(z,'M11 33Q28 16.4 45 28.5Q49.8 33 54 41L49 48L36.3 38.6Q29 34 15 42.6C8.6 46.5 4 39 11 33Z',b,rad(25,28.6,24,12,(0,l),(.67,b),(.94,m,.86),(1,m,0),a=-14))
        wash(z,52,40,7,13,b,.99,-20)
        wash(z,56,41,9,12,b,.97,-9)
        wash(z,36,35,10,6,b,.83,26)
        wash(z,43,35,13,6,l,.77,20)
        wash(z,21,59,17,7.3,l,.91,38)
        wash(z,34,73,9,16,l,.65,-45)
        for x,y in [(46,33),(59,45),(73,54)]:wash(z,x,y,6.6,10,b,.88,8)
        add(z,'M20 56Q33 74 40 77Q35 70 20 56Z M27 25Q31 27 30 33Q29 28 27 25Z M54 60Q66 62 75 56Q67 64 54 60Z M27 79Q42 91 52 88Q39 92 27 79Z',s,lin(26,64,69,34,(0,s,.83),(1,e,.53)))
        add(z,'M7.5 51Q9 46 14 48L20 53Q18 57 13 57Z',l,lin(10,48,16,57,(0,h),(1,b)))
        return shift(z,move(49,50,.99,5))
    if n==245:
        # Foreshortened distal group. Two pads overlap the inner index.
        for j,(x,y,a) in enumerate([(74,36,-26),(66,28,-25),(56.4,22,-18)]):
            z+=curl(p,x,y,18,42,a)
        add(z,'M3 69L18 67Q28 65 32 49L36 24C39 12 44 8 50 10C59 11 68 25 72 36L83 38Q96 51 81 64L58 79Q53 84 47 97L4 97Z',e)
        add(z,'M5 71L18 68.7Q29 68 34 50L37.8 24C40.5 13 44 10 50 11.6C58 12 67 28 70 39L82 39Q93 50 79.6 62.6L57 77Q50 84 45.7 95L5.5 95Z',b,rad(37,69,49,26,(0,l),(.5,b),(.8,m),(1,s),a=-17))
        add(z,'M38 40L42 18Q44 8 53 13L67 28L73 46Q75 57 59 64Q49 59 39 52Z',m,rad(52,34,18,29,(0,e),(.56,s),(.85,s,.72),(1,m,0)))
        add(z,'M47 13Q56 7 68 23L78 43Q80 52 65 60L59 48L57 32Q51 26 47 13Z',e)
        add(z,'M48 14Q56 9 67 24L76 43Q78 54 63 58Q65 40 56.9 29Q51 23 48 14Z',b,roll(64,20,51,29,p))
        add(z,'M17 76C34 64 33 35 39 20C41 12 46 8 51 14Q55 17 51 29L49 45Q60 62 46 74Z',s,lin(25,40,56,52,(0,s,0),(.68,e),(1,s,0)))
        add(z,'M14 79C32 69 32 53 37.7 24Q41 10 48 13C55 16 49.5 26 48 38C45 47 55 54 50.6 64Q46 79 25 87Z',b,rad(39,46,12,39,(0,l),(.6,b),(.87,m),(1,m,0),a=15))
        wash(z,44.5,23,5.6,10,h,.78,15);wash(z,35,69,9,13,l,.79,26)
        wash(z,32,72,17,7.8,b,.98,-9)
        wash(z,66,57,9,8,m,.87,10)
        wash(z,18,79,12,7,l,.61,-9)
        wash(z,56,61,13,9,b,.94,-21)
        add(z,'M41 25Q42 14 46 15Q52 15 47 27Q42 28 41 25Z',l,lin(42,15,48,27,(0,h),(1,l,.3)))
        add(z,'M36 40Q43 43 47 41Q44 45 36 40Z M27 80Q42 85 51 73Q43 87 27 80Z M65 58Q80 47 76 35Q82 48 65 58Z',s)
        return shift(z,move(54,48,1,7))
    if n==251:
        # Thumb and index oppose one another. Keep a clean negative space.
        add(z,'M93 60L64 32Q52 19 37 19L10 22C-1 24 1 38 11 38L34 36Q47 37 49 49L40 55L13 47C1 43 -3 57 8 62L34 74Q44 80 58 80L77 95Q93 83 99 66Z',e)
        path='M92 61L63 33.6Q52 21 37 21L10 23.8C1.5 25 3 36.5 11 36.3L34 34.4Q49 35 51 49L40 57L12 48.5C3 46 1 56.9 9 60.3L35 72.6Q44 78 59 78.4L77 93Q92 82 97 66.6Z'
        add(z,path,b,rad(59,50,45,34,(0,l),(.53,b),(.86,m),(1,s),a=36))
        add(z,path,None,lin(30,21,30,37,(0,s,.25),(.26,l),(.6,b),(.83,m),(.95,m,.28),(1,e,0)))
        add(z,path,None,rad(63,76,15,40,(0,l),(.54,b),(.98,m,0),(1,s,0),a=-54))
        add(z,path,None,rad(42,45,28,21,(0,e),(.46,e,.8),(1,s,0)))
        for x,y,sz,a in [(53,60,26,93),(52,50,30,97),(45,42,27,98)]:z+=curl(p,x,y,13.2,sz,a)
        add(z,'M6 49Q8 47 13 48.6L45 56Q57 54 73 70Q66 82 59 78.4Q45 79 35 72.6L9 60Q2 57 6 49Z',b,rad(34,61,35,9,(0,l),(.63,b),(.9,m,.7),(1,m,0),a=21))
        wash(z,13,54,9,5,l,.79,25)
        wash(z,54,68,16,8,b,.98,26)
        wash(z,61,52,10,20,b,.86,-27)
        add(z,'M6.6 50Q10 47.6 16 50Q20 54 16 56L8 54Z',l,lin(11,49,10,56,(0,h),(1,b)))
        add(z,'M28 23Q29 26 28 31Q31 26 28 23Z M32 55Q30 57 30 62Q29 58 32 55Z M64 67Q71 66 74 61Q71 68 64 67Z',s)
        return shift(z,move(50,46,1,-2))
    raise ValueError(n)

def closure(p,n):
    e,s,m,b,l,h=p
    z=[]
    if n in (335,341,287):
        call=n==287

        add(z,'M3 47C25 47 29 40 38 29Q45 21 45 11C45 0 57 -1 62 8Q69 19 60 35L81 35L83 79Q78 96 53 94Q33 93 23 85L4 84Q.2 69 3 47Z',e)
        path='M4.6 48.8C26 48.8 30.6 40.2 39.5 30Q46.8 21 46.8 11C46.8 2 56 1.8 60.5 9Q67 19 57.5 36.6L80 37L81 78Q77 94 53 92.4Q33 91.3 23.6 83.3L5.5 82.4Q2 68 4.6 48.8Z'
        add(z,path,b,rad(35,58,43,37,(0,l),(.45,b),(.85,m),(1,s)))
        add(z,path,None,lin(13,46,13,84,(0,m,.2),(.27,l,.67),(.55,b,.3),(.89,m,.8),(1,s)))
        add(z,'M16 52Q28 46 39.5 30Q46.8 21 46.8 11C46.8 2 56 1.8 60.5 9Q67 19 57.5 36.6Q49 50 42 65Z',b,rad(46,29,12,34,(0,l),(.56,b),(.93,m,.7),(1,m,0),a=30))
        wash(z,54,13,7.3,9,l,.79,-14)
        add(z,path,None,rad(32,49,10,19,(0,l,.91),(.35,l,.56),(1,l,0),a=36))
        add(z,path,None,rad(58,62,20,34,(0,e),(.59,e,.85),(1,s,0)))
        add(z,'M43 23Q50 27 57 25Q52 29 43 23Z M22 52Q18 71 25 78Q20 67 22 52Z M37 43Q47 47 49 58Q48 47 37 43Z',s,lin(46,17,28,69,(0,e,.65),(1,s,.68)))
        parts=[(68,84,17.1,35,86),(71,72,18.1,41,88),(72,58.4,19,46.6,92),(70,44.1,20.3,45.3,95)]
        if call:
            parts=[(62,72.7,17,34,83),(63,58,19,40,89),(61,43.7,19.5,40,94)]
            # The ulnar edge continues into the free little finger.

            for j,(d,c,v,t) in enumerate(z):
                d=d.replace('L81 35L83 79Q78 96 53 94Q33 93 23 85','L70 35Q82 42 80 74L95 79.6C104 83 101.5 98 92 96L69 90Q62 89 51 89Q35 89 23 85').replace('L80 37L81 78Q77 94 53 92.4Q33 91.3 23.6 83.3','L69 37Q80 42 78 75.5L94 81.3C101 83 100 96.5 92 94L69 88.4Q62 87.6 51 87.4Q35 87 23.6 83.3')
                z[j]=(d,c,v,t)
            wash(z,85,85,13,5,b,.98,17)
            wash(z,92,86.8,5,4,l,.76,12)
        for x,y,w,k,a in parts:z+=curl(p,x,y,w,k,a)
        if n==341:return shift(z,move(50,50,1,180,True))
        return z
    if n in (347,353):
        add(z,'M35 94C35 76 27 66 6 56C-5 50 3 35 25 41L37 45L41 28L89 24Q101 44 88 68L76 85L76 94Q54 101 35 94Z',e)
        add(z,'M37 92.5C37 74 28 64 7 54.4C-3 49 6 38 25 43L39 47L42 30L88 26Q98 44 86 67L74 84L74 92.5Q54 98.6 37 92.5Z',b,rad(49,62,47,38,(0,s),(.6,b),(.85,m),(1,s)))
        wash(z,18,48,15,6,l,.98,7)
        wash(z,37,61,24,8,l,.87,44)
        wash(z,64,78,19,9,l,.88,-19)
        add(z,'M19 48Q26 47 29 43Q27 48 19 48Z M36 58Q41 71 62 76Q44 75 36 58Z M43 86Q58 92 69 86Q59 94 43 86Z',s)
        for q in [(39,36.4,19,35,-7),(55,34,21,41,-5),(72,32.5,22,44,-4),(87,33.7,17.5,36,-4)]:z+=curl(p,*q)
        if n==353:return shift(z,move(mirror=True))
        return z
    if n==365:
        add(z,'M6 48C12 34 42 14 69 18C85 14 96 29 96 49L96 64Q94 93 67 88Q46 81 24 78Q4 77 6 48Z',e)
        add(z,'M8 48C12 34 44 15 69 20C84 16 94 29 94 49L94 64Q91 91 67 86Q46 79 24 76Q6 76 8 48Z',m,lin(0,51,0,85,(0,s),(.35,e),(.83,m),(1,s)))
        add(z,'M93 50Q89 55 77 56Q48 58 47 70C46 82 75 87 89 76Z',e)
        add(z,'M94 51Q89 57 77 58Q50 60 49.5 70C48.9 79 76 86 89 75Q96 68 94 51Z',b,rad(70,69,21,13,(0,l),(.6,b),(1,s)))
        for q in [(15,52.2,21.5,44,-5),(34.5,45.8,24.5,53,-2),(57,41,26,58,0),(81,38.6,26,48,2)]:z+=curl(p,*q,False)
        return z
    if n==439:
        add(z,'M7 72L18 60L29 32L36 12Q38 6 41 6Q45 0 50 6V67Q48 74 37 80L28 93Z',e)
        add(z,'M9 72L20 60L30 33L37 13Q40 7 43 7Q46 3 49 7L48.7 65Q48 73 35 79L26 91Z',b,roll(26,35,48,41,p))
        add(z,'M24 61C34 48 36 23 40 10Q44 11 41 27L35 53Q31 62 24 61Z',m,lin(31,35,38,38,(0,l),(.6,b),(1,s)))
        add(z,'M31 70Q39 50 41 40Q44 31 50 37L49.8 65Q48 72 35 79Z',s)
        add(z,'M28 75Q38 61 43 41Q45 34 49 38L48.5 64Q47 72 34 79Z',b,rad(41,58,7.6,20,(0,l),(.6,b),(1,s),a=16))
        add(z,'M-3 77L11 62Q28 69 37 88L26 100L-3 100Z','124591')
        add(z,'M-1.6 78L11 64Q27 71 35 88L25.4 98.5L-1.6 98.5Z','227CBF',lin(19,70,2,94,(0,'183B8B'),(.34,'2878E2'),(.63,'40ABEE'),(1,'2B62BC')))
        add(z,'M10 65Q21 69 29 82Q17 71 8.5 67Z','74D4FF')
        return pair(z)
