# SPDX-License-Identifier: OFL-1.1
"""Local relighting of retained contours, with gradients clipped to each plane."""
from forms23 import *
import revision22
from art import draw
from inventory import rows
names=list(rows)
def original(i):
    k=names[i-1]
    return revision22.extra(k,draw(k,rows[k][1]))

def sculpt(i,n):
    z=[]
    def volume(x,y,w,d,a=0):
        return rad(x,y,w,d,(0,l),(.45,b),(.76,m),(.96,s),(1,mix(e,s,.72)),a=a)
    def depth(x,y,w,d,a=0):
        return rad(x,y,w,d,(0,e,.91),(.47,e,.54),(1,s,0),a=a)
    def pad(x,y,w,d,a=0,strength=.82):
        return rad(x,y,w,d,(0,l,strength),(.48,b,strength*.82),(1,m,0),a=a)
    if n==413:
        k=names[i-1]
        variants=[ord(c)-127994 for c in k if 127995<=ord(c)<=127999] or [0]
        left=skin(variants[0]);right=skin(variants[-1])
        for j,(col,path,t) in enumerate(original(413)):
            p=left if j<5 else right
            e,s,m,b,l,h=p
            role=[0,2,3,4,1,0,2,3,4,1,4][j] if j<11 else [0,3,4][(j-11)%3]
            v={0:lin(30,10,20,80,(0,s),(1,e)),
               2:volume(34,37,48,30,39),7:volume(65,27,42,21,-24),
               3:lin(30,20,33,77,(0,h,.73),(.86,l,.23),(1,m,0)),
               8:lin(50,22,50,54,(0,l,.85),(1,b,.08)),10:volume(33,40,9,7)}.get(j)
            if j>=11:
                if role==3:v=volume(48,46,12,17,-8)
                if role==4:v=pad(46,45,6,9)
            add(z,path,p[role],v,t)
            if j==2:
                for q in [depth(42,43,24,10,-32),depth(29,66,34,11,45),pad(14,26,10,21,30)]:add(z,path,None,q,t)
            if j==7:
                for q in [pad(41,32,19,7,-37),pad(81,22,12,15),depth(64,43,18,8,-9)]:add(z,path,None,q,t)
        return z

    p=skin(i-n)
    e,s,m,b,l,h=p
    seq=original(i)
    if seq[0][0]==tones[i-n][4]:seq=seq[1:]
    main={}
    masks={}
    if n==215:
        main={1:roll(33,72,48,63,p),4:volume(43,37,56,26,17),5:volume(43,34,60,21,12),7:roll(55,46,42,62,p),9:roll(65,40,57,57,p)}
        masks={4:[depth(53,55,20,7,30),pad(54,70,19,8,36),pad(89,52,5,11,-37)],5:[pad(35,31,34,8),pad(65,36,26,7,23)],7:[pad(67,66,12,5,43)]}
    if n==221:
        main={1:volume(53,55,49,21,-19),2:volume(48,54,49,20,-14),5:volume(37,44,12,31,31)}
        masks={2:[pad(15,63,12,14),depth(47,54,24,10,-12),pad(73,51,25,5,-21)],5:[pad(42,32,6,8),pad(38,54,18,10,2)]}
    if n in (227,233):
        main={1:roll(29,42,53,42,p),2:volume(32,58,17,62,1),6:volume(47,58,13,28,21)}
        masks={1:[pad(37,22,4,26),pad(45,28,4,20),pad(71,73,30,12)],2:[pad(70,74,32,14),pad(27,30,5,26),pad(30,71,13,16),depth(43,56,9,23,21)],6:[pad(51,42,6,10,14),pad(42,68,18,8,-31)]}
    if n in (293,299,305,317):
        main={2:volume(43,49,47,30,1),3:volume(35,48,38,33)}
        masks={3:[depth(57,55,10,15),pad(47,26,16,6,-34),pad(13,50,18,13),pad(76,40,28,7,-2),pad(88,39,9,5),pad(57,54,12,6),pad(55,64,10,5),pad(50,72,9,4)]}
    if n==311:
        main={2:volume(47,54,39,47)}
        masks={2:[depth(39,44,4,18,-6),depth(57,43,4,16),depth(74,49,4,12),pad(48,24,9,31),pad(29,46,11,13),pad(65,44,10,14),pad(79,48,6,11),pad(44,81,20,8)]}
    if n in (371,377):
        main={1:volume(48,50,53,31),2:volume(46,40,55,31),5:rad(56,47,33,12,(0,l),(.51,b),(.77,m),(.97,m,.52),(1,s,0),a=12)}
        masks={1:[pad(12,48,20,21),depth(66,57,15,12),pad(67,69,21,9)],2:[depth(59,55,27,14),pad(16,44,21,17),pad(69,29,21,8),pad(84,42,9,7),pad(82,56,9,7),pad(70,67,13,6)],5:[pad(46,45,21,7),pad(71,55,10,6,34)]}
    if n==445:
        main={2:volume(55,48,48,34),3:volume(53,36,51,26,13),4:volume(42,69,18,11),18:volume(32,44,25,11,-45),20:volume(58,51,40,18),25:volume(39,60,24,10,-29)}
        masks={3:[depth(44,48,10,35,40),pad(52,30,19,8,7)],20:[depth(44,59,26,13,-21)],25:[pad(29,64,6,5)]}
    if n==451:
        main={2:volume(40,66,37,34),39:volume(44,66,37,36)}
        for j in (3,12,21,30):
            main[j+2]=roll(-7,40,8,40,p)
            main[j+6]=lin(-7,20,7,20,(0,'9D1A54'),(.29,'F43376'),(.58,'E61075'),(.9,'AE1466'),(1,'841659'))
            main[j+7]=lin(-6,14,4,14,(0,'FF6CAC',.29),(.42,'FF9DC8',.8),(1,'FB5194',0))
        masks={39:[pad(43,76,23,21,12),depth(27,61,5,16)]}
    if n==457:
        main={2:roll(21,66,37,84,p),20:volume(39,50,9,21,24),24:volume(84,52,12,25)}
        masks={2:[pad(41,68,16,9,-31)],20:[pad(42,42,6,7)],24:[pad(83,y,12,5) for y in [37,48,58,68]]}
    if n==463:
        main={2:volume(46,62,47,34,5),5:volume(33,19,15,7,-19)}
        masks={2:[pad(23,50,11,32,-4),pad(30,13,16,10),depth(44,62,9,21,-27),pad(66,55,25,16,-14)]}
    assert main,n
    for j,(c,path,t) in enumerate(seq):
        v=main.get(j)
        if n in (371,377) and j==5:path="M17 53Q39 36 57 41Q69 43 78 53C83 63 69 67 60 54Q52 53 48 57Q31 72 17 53Z"
        if n in (371,377) and j==4:v=lin(31,59,46,54,(0,e,0),(.9,e,.94),(1,e))
        if c in tones[i-n]:
            role=tones[i-n].index(c)
            if role==0 and v is None:v=lin(12,10,27,85,(0,s),(.6,e),(1,mix(e,s,.2)))
            if v is None and role>=4:v=lin(11,10,21,90,(0,h,.69),(.46,l,.76),(1,l,.28))
            if v is None and role==1:v=lin(22,25,35,73,(0,e,.8),(1,s,.73))
            c=(mix(e,s,.12),mix(e,s,.68),mix(m,b,.16),b,l,h)[role]
        add(z,path,c,v,t)
        for q in masks.get(j,[]):add(z,path,None,q,t)
    if n in (293,299,305,317):
        t=seq[0][2]
        add(z,'M79.7 36.3Q93 32.6 93.4 39.3Q94 45.7 81 45Q78.2 42 79.7 36.3Z',l,rad(86,39,8,7,(0,h,.98),(.65,l,.8),(1,m,.58)),t)
    if n==311:
        add(z,'M44.7 11Q46 6 50 7Q56 7 55 17Q51 20 45 18Z',l,rad(49,12,6,7,(0,h),(.91,l),(1,m)))
    return z

cut={31:22,32:21,33:32,34:23,36:22,37:22}
def faces(p,n):
    e,s,m,b,l,h=p
    z=[]
    if n==31:
        wash(z,50,78,34,16,e,.68)
        z+=pair(shift(palm(p,185),move(20,77,.402,-27,True)))
    if n in (32,33):
        wash(z,51,70,30,19,e,.8)
        z+=shift(palm(p,389,True),move(48.6,76.4,.51,64,False,sy=.535))
    if n==34:
        wash(z,53,60,37,29,e,.75)
        # Keep the aperture around the eye. Local light follows the five rays.
        for j,(c,d,t) in enumerate(original(n)[23:]):
            role=tones[0].index(c)
            k=j%15
            v=lin(23,40,20,91,(0,s),(.6,e),(1,s))
            if k in range(7,12):
                import re
                vals=list(map(float,re.findall(r'-?\d+(?:\.\d+)?',d)))
                x,y=vals[:2];u,w=vals[4:6];a=atan2(w-y,u-x)
                v=roll(x,y,x-9*sin(a),y+9*cos(a),p)
            elif k==12:v=rad(22,67,22,29,(0,l),(.55,b),(.88,m),(1,s))
            elif k==6:v=lin(20,45,21,88,(0,m),(.72,b),(1,m))
            elif k>=13:v=lin(15,35,15,84,(0,p[role],.8),(1,p[role],.4))
            add(z,d,p[role],v,t)
            if k==12:
                for x,y in [(15,61),(23,58),(31,59),(38,64)]:
                    add(z,d,None,rad(x,y,7,10,(0,l,.69),(.46,b,.68),(1,m,0)),t)
                add(z,'M14 68Q22 73 35 68Q25 75 14 68Z',s,lin(15,69,34,69,(0,s,.3),(.55,e,.55),(1,s,.16)),t)
    if n==36:
        add(z,'M32 58C37 50 55 51 59 59Q60 61 57 60Q47 55.8 34 60Q31 61 32 58Z','582638')
        wash(z,47,81,31,14,e,.71,-8)
        for j,(_,d,t) in enumerate(original(n)[22:]):
            add(z,d,[e,s,b,m,l,h][j],rad(46,79,36,16,(0,l),(.6,b),(.92,m),(1,s),a=-12) if j==2 else None,t)
            if j==2:
                for q in [rad(24,68,6.6,13,(0,l),(1,m,0),a=-31),rad(57,77,24,7,(0,l),(.7,b),(1,m,0),a=-18)]:add(z,d,None,q,t)
        add(z,'M29 70Q31 67 34 69Q30 69 29 70Z M46 85Q53 84 58 87Q54 85.7 46 85Z',s)
    if n==37:
        wash(z,67,31,30,8,e,.72,-17)
        for j,(_,d,t) in enumerate(original(n)[22:]):
            add(z,d,[e,m,b,l,s][j],rad(69,26,38,10,(0,l),(.52,b),(.96,m),(1,s),a=-19) if j==2 else None,t)
            if j==2:add(z,d,None,rad(86,29,18,8,(0,l),(.73,b),(1,b,0),a=30),t)
    return z
