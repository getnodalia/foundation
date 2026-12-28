
# SPDX-License-Identifier: OFL-1.1
"""Gesture masters. Coordinates are in the same 100 unit square as art.py.
A finger is defined by the direction of the proximal phalanx, offset of
the fingertip and width at its root. The webbing belongs to the palm.
"""
from art import layer as P, put as T, dot as D, box as B, stroke as L
from art import mix,skins,tones,snow,blue,gold,ink,red,heart
from math import hypot,atan2,degrees
from functools import lru_cache

def colors(c):
    if c==gold: return 'AE5A20','E49226','FFBA35','FFE17A','FFF3B5','FFE598'
    i=skins.index(c) if c in skins else 3
    warm='833732' if i<4 else '220F1D'
    h='FFF1D8' if i<3 else 'FFDBC4'
    return (mix(c,warm,.59),mix(c,warm,.37),mix(c,warm,.145),mix(c,h,.37 if i<4 else .22),
            mix(c,snow,.61 if i<4 else .4),mix(c,'FFEBDE',.5 if i<4 else .33))

def pair(a):return a+T(a,mirror=True)
def joint(c,x,y,size=1,angle=0,paint=None):
    """A visible dorsal distal phalanx only. Local free edge faces up."""
    e,b,m,l,h,n=colors(c)
    return T(P(b,'M44.7 47Q45 44 50 44Q55 44 55.3 47L55 52Q50 56 45 52Z')+
             P(paint or n,'M45.6 47Q50 44 54.4 47L54 51Q50 54 46 51Z')+
             P(snow if paint else h,'M46.5 47.6Q49 45.4 53 47.1Q49 46.7 46.5 49Z'),x,y,size,angle)

def digit(c,root,tip,r=7.6,bend=0,back=False,blend=False,paint=None):
    e,b,m,l,h,n=colors(c)
    dx,dy=tip[0]-root[0],tip[1]-root[1]
    d=hypot(dx,dy)
    t=degrees(atan2(dx,-dy))
    # Keep the tip round at any length. More width over the middle joint.
    q=50+bend
    X=50-r;Y=50+r;y=50-d
    a=P(e,f'M{X} 55 Q{X-1} 46 {q-r} {50-.42*d} Q{X+.6} {y+5} {X+1} {y} C{X+1} {y-r*1.14} {Y-1} {y-r*1.14} {Y-1} {y} Q{Y-.6} {y+6} {q+r} {50-.42*d} Q{Y+1} 47 {Y} 53Z')
    a+=P(m,f'M{X+1} 53Q{X} 45 {q-r+1} {50-.42*d}L{X+2} {y}C{X+2} {y-r} {Y-2} {y-r} {Y-2} {y}L{q+r-1} {50-.42*d}L{Y-1} 55Z')
    a+=P(c,f'M{X+1} 53Q{X} 44 {q-r+1} {50-.42*d}L{X+2} {y}Q{50} {y-r*1.35} {Y-3} {y+1}L{q+r-2.6} {50-.42*d}Q{Y-3} 48 {Y-1} 55Z')
    a+=P(l,f'M{X+2} {y+2}Q{X+4} {y-5} 52 {y-3}Q{X+4} {y} {q-r+3} {50-.39*d}Z')
    a+=P(b,f'M{q-r*.62} {50-.46*d}q{r*.68} 2 {r*1.18} -.4q{-r*.4} 3 {-r*1.18} .4Z')
    if back:a+=joint(c,50,y+2,r*.106,paint=paint)
    else:a+=P(m,f'M{X+3} {y+8}q{r*.5} 2 {r*1.1} .2q{-r*.4} 3 {-r*1.1} -.2Z')
    # Palm pads have a continuous light plane, never a separate fleck.
    if blend:
        a+=P(c,f'M{X+1} 47L{Y-1} 47L{Y-1} 54Q50 58 {X+1} 54Z')
    return T(a,*root,1,t)

def palm(c,back=False):
    e,b,m,l,h,n=colors(c)
    a=P(e,'M25 42Q29 36 42 40Q54 35 67 41L85 44Q88 53 83 68C80 80 72 82 73 91Q71 99 42 96Q35 96 36 89Q34 81 27 76Q21 64 25 42Z')
    a+=P(m,'M26 42Q42 36 58 41L83 44Q86 59 79 74L71 85L71 92Q61 97 38 93L37 85Q16 66 26 42Z')
    a+=P(c,'M26 41Q37 36 53 39L82 43Q87 59 74 75Q65 82 67 92Q50 96 39 92L38 85Q22 73 26 41Z')
    a+=P(l,'M28 42Q35 37 45 43Q34 44 30 55Z M42 87Q44 90 45 92L41 91Z')
    a+=P(b,'M40 85Q56 89 71 83Q58 91 40 85Z')
    if back:
        a+=P(m,'M32 51Q39 70 50 81L37 58Z M50 48L56 79L53 56Z M68 49L63 77L71 53Z M75 50Q80 67 70 72Q76 65 75 50Z')
        a+=P(l,'M33 53L40 66L35 53ZM47 49L51 68L51 50ZM66 49L62 66L68 51Z')
    else:
        a+=P(m,'M39 54Q63 59 78 45Q75 52 65 54Q64 64 57 72Q61 59 39 54Z')
        a+=P(b,'M37 50Q60 54 76 46Q67 54 37 50Z M38 56Q56 53 67 63Q56 57 38 56Z M58 71Q61 66 60 62Q63 67 58 71Z')
        a+=P(l,'M66 74Q78 62 81 54Q80 66 66 74Z')
    return a

def wide_thumb(c,back=False):
    e,b,m,l,h,n=colors(c)
    a=P(e,'M32 78Q21 73 16 60L5 46C-2 34 10 29 20 38L34 50L43 63Z')
    a+=P(m,'M34 79C20 69 22 66 12 53L5 43C2 34 11 31 19 39L34 53L43 69Z')
    a+=P(c,'M39 82C23 73 25 63 13 52L5 43Q2 34 12 36Q16 37 23 45C29 51 51 54 48 74L46 82Z')
    a+=P(l,'M6 42Q4 35 13 38Q19 40 24 48Q9 37 6 42Z M24 52Q39 54 44 66Q34 57 27 57Z')
    a+=P(b,'M14 53L20 48Q18 52 14 53Z M31 52Q53 55 50 75Q46 57 31 52Z')
    if back:a+=joint(c,11,41,.79,-47)
    return a

def open_hand(p,c,paint=None):
    back=p=='🤚'
    tips={'🖐':[(23,14),(47,7),(70,13),(91,25)],'🖖':[(18,16),(34,9),(73,11),(89,21)],
          '👋':[(25,14),(43,7),(65,11),(83,23)],'🤚':[(30,14),(47,8),(64,11),(80,22)]}.get(p,[(32,14),(47,8),(62,12),(77,22)])
    a=[]
    for j,(x,y) in enumerate([(32,44),(48,41),(64,43),(78,47)]):
        a+=digit(c,(x,y),tips[j],[8.6,8.6,8.15,7.25][j],[-1,-.55,.65,.95][j],back,paint=paint)
    a+=palm(c,back)
    # Short creases at the finger roots stay inside the palm.
    a+=P(c,"M27 41Q34 38 40 40Q53 37 66 41L80 44L68 44Q46 43 32 47Z")
    a+=wide_thumb(c,back)
    if p=='👋':
        a=T(a,50,51,.88,-19)
        a+=P('438AD9','M6 35Q0 14 19 12Q8 16 6 35ZM12 35Q7 24 20 20Q14 24 12 35Z M80 89Q92 82 89 71Q97 85 80 89Z M82 96Q98 90 95 74Q103 92 82 96Z')
    return a

# Curled fingertips bend across the palm in a cascade.
def fold(c,x,y,s=1,t=0,back=False):
    """A foreshortened phalanx. The distal end is tucked behind the bend.
    Back view exposes a soft knuckle ridge. No nail and no oval glint.
    """
    e,b,m,l,h,n=colors(c)
    a=P(e,'M40 50Q39 37 48 36C56 34 62 40 61 48L59 59C56 71 39 69 39 59Z')
    a+=P(m,'M41 50Q41 38 48 38Q61 35 60 48L57 59Q53 68 44 64Q39 61 41 50Z')
    a+=P(c,'M41 51Q41 38 48 38Q59 36 59 47L56 57Q52 64 44 62Q39 60 41 51Z')
    if back:
        a+=P(l,'M42 49Q45 35 55 41Q48 40 42 49Z')
        a+=P(b,'M43 53Q48 56 55 53Q50 58 43 53Z M43 56Q46 58 49 57L46 58Z')
    else:
        a+=P(l,'M42 51Q43 38 54 40L49 42Q45 45 42 51Z')
        a+=P(b,'M44 50Q49 47 56 51Q49 49 44 51Z M43 53Q47 51 52 53L46 53Z')
    return T(a,x,y,s,t)

def across(c):
    e,b,m,l,h,n=colors(c)
    return (P(e,'M24 74Q15 51 36 51L54 46C71 45 68 62 54 65L46 67Q47 75 40 83Z')+
        P(m,'M25 74Q16 54 36 53L55 47Q73 51 55 62L42 68L42 82Z')+
        P(c,'M36 85Q19 72 25 59Q27 54 38 54L55 48Q68 48 60 57L41 66Q45 74 41 81Z')+
        P(l,'M25 66Q25 54 39 55L53 50L45 55Q28 58 25 66Z')+
        P(b,'M40 54Q45 57 44 61Z M42 67Q45 74 40 80Q43 75 39 69Z')+joint(c,57,54,.81,68))
def partial(p,c):
    e,b,m,l,h,n=colors(c)
    a=palm(c)
    index={'✌':(17,15),'🤞':(54,13),'🤟':(24,12),'🤘':(22,12),'☝':(34,11),'👆':(31,11)}.get(p,(31,13))
    if p in '✌🤞':
        a+=digit(c,(48,44),(60,9) if p=='✌' else (28,9),9.2,1.8,blend=True)
    if p not in '🤙':a+=digit(c,(33,44),index,9,-1.7,blend=True)
    if p in '🤙🤘🤟':a+=digit(c,(77,48),(91,18 if p!='🤙' else 26),7.6,.6,blend=True)
    if p=='🤙':a+=fold(c,33,45,1.12,-6)
    if p not in '✌🤞':a+=fold(c,49,46,1.09,-2)
    a+=fold(c,66,48,1,1)
    if p not in '🤙🤘🤟':a+=fold(c,81,52,.86,3)
    if p in '🤙🤟':a+=wide_thumb(c)
    else:a+=across(c)
    if p=='🤙':return T(a,50,46,1,-17)
    return a
def pointing(p,c):
    e,b,m,l,h,n=colors(c)
    mid=p=='🖕'
    a=palm(c,True)
    a+=digit(c,(49 if mid else 33,47),(50 if mid else 30,11),9.6,-1.3,True,True)
    a+=P(b,'M28 61Q41 67 50 80Q39 71 28 69Z')
    a+=P(e,'M29 75Q5 68 16 46Q26 31 36 43L37 61Z')+P(c,'M35 76Q8 68 18 46Q25 36 34 43L39 63L47 77Z')+P(l,'M16 58Q18 42 28 44L21 48Z')
    for j,(x,y) in enumerate([(31,49),(49,47),(65,49),(79,53)]):
        if j!=(1 if mid else 0):a+=fold(c,x,y,[1,1,.95,.8][j],-8+j*4,True)
    a+=P(l,'M23 65Q39 70 46 81Q35 72 26 70Z')
    return T(a,angle={'👈':-90,'👉':90,'👇':180}.get(p,0),mirror=p=='👈')
def gesture(k):
    p=k[0];cs=[skins[tones.index(i)+1] for i in k if i in tones] or [gold];c=cs[0]
    if p in '👋🤚🖐✋🖖':return open_hand(p,c)
    if p in '✌🤞🤟🤘🤙☝':return partial(p,c)
    if p in '👆👇👈👉🖕':return pointing(p,c)
    if '🫲' in k and len(k)>2:return None
    if p in '👍👎🫹🫺':return thumb(p,c)
    if p in '👊✊🤛🤜🫵':return fist(p,c)
    if p in '🫷🫸🫱🫲🫳🫴':return side(p,c)
    if p in '👌🤌🤏🫰':return precise(p,c)
    return None


def thumb(p,c):
    e,b,m,l,h,n=colors(c)
    a=P(e,'M5 46Q21 46 32 30Q38 22 39 10C40 -2 57 1 57 17Q58 26 53 36L69 37Q78 38 79 53L74 84Q76 94 60 94Q33 95 21 87L6 87Q1 83 5 46Z')
    a+=P(m,'M6 48Q24 47 35 29Q41 17 41 9Q47 -2 55 13Q57 25 50 38L76 37L74 88Q54 98 21 85L6 85Z')
    a+=P(c,'M7 49Q24 48 35 29Q41 18 42 9Q47 1 53 14Q54 27 46 41L66 39L62 85Q50 94 22 82L7 83Z')
    a+=P(l,'M9 51Q29 46 37 31Q30 47 13 54L10 71Z M22 57Q31 54 37 47Q34 54 22 57Z')
    a+=P(b,'M20 50Q17 64 21 79Q15 69 20 50Z M37 26Q42 29 47 28Q43 31 37 26Z M26 48Q46 52 44 77Q40 56 26 48Z M28 75Q31 64 38 62Q31 70 28 75Z')
    # Finger roots are at the outside of the fist. The four distal ends
    # wrap back toward the thenar eminence, never toward the outer edge.
    for x,y,s,t in [(65,84,.78,80),(70,72,.92,85),(73,58,1,90),(68,44,1.025,97)]:
        a+=T(P(e,'M40 46Q39 34 48 32C57 31 61 37 60 46L59 64C58 77 39 76 40 61Z')+
             P(m,'M41 45C40 30 59 30 59 45L58 63C56 75 41 74 41 61Z')+
             P(c,'M43 45Q43 30 54 36Q59 39 58 48L57 62Q54 74 44 66Q41 58 43 45Z')+
             P(l,'M57 42Q57 36 49 36Q59 34 58 45L57 62Q54 69 49 69Q55 65 55 54Z')+
             P(b,'M43 51Q49 48 56 52Q49 50 43 53Z M44 54L52 54L47 55Z M48 66Q53 68 56 62Q55 68 48 66Z'),x,y,s,t)
    a+=P(l,'M44 9Q47 2 51 11L51 17Q48 9 44 9Z')
    return T(a,angle={'👍':0,'👎':180,'🫹':-90,'🫺':90}[p],mirror=p=='🫺')
def fist(p,c):
    e,b,m,l,h,n=colors(c)
    if p=='👊' or p=='🫵':
        from touchup import front
        return front(c,p=='🫵')
    a=palm(c)
    for x,y,s,t in [(79,45,.84,3),(64,41,1.01,2),(47,39,1.10,-4),(32,41,1.06,-6)]:a+=fold(c,x,y,s,t)
    if p=='✊':return T(a+T(across(c),50,51,.93,6),45,39,1.15,-7)
    a+=T(across(c),51,50,.92,-6)
    return T(a,40 if p=='🤛' else 60,49,1.14,-90 if p=='🤛' else 90,mirror=p=='🤜')

def side(p,c):
    if p=='🫴':
        from touchup import offered
        return offered(c)
    e,b,m,l,h,n=colors(c)
    if p in '🫷🫸':
        a=[]
        for j,(x,y) in enumerate([(30,26),(43,13),(56,10),(70,15)]):
            a+=digit(c,(x+6,53),(x,y),8,-1)
        a+=P(e,'M36 50Q48 40 76 47L91 36C98 33 104 44 95 54Q84 65 82 75L75 85Q59 95 5 90Q1 88 4 60L22 61Z')
        a+=P(m,'M36 51Q56 42 76 49L91 38Q104 34 94 52Q86 59 80 74Q73 93 9 89L5 62L26 62Z')
        a+=P(c,'M36 48L78 47L92 38Q103 36 92 50Q84 57 77 73Q69 88 6 86L5 62Q30 66 36 48Z')
        a+=P(l,'M7 64Q28 67 34 57Q31 70 7 68Z M69 82Q77 75 82 60Q83 72 69 82Z M59 65Q74 58 91 40Q97 37 97 41Q91 41 77 58Z')
        a+=P(b,'M47 48Q49 58 70 60Q53 60 47 48ZM48 79Q51 57 75 51Q54 61 48 79ZM23 65Q28 75 24 84Q25 72 23 65Z')
        return T(a,mirror=p=='🫷')
    if p in '🫱🫲':
        a=[]
        for j,(x,y) in enumerate([(77,76),(87,65),(92,52),(85,39)]):a+=digit(c,(45,69-9*j),(x,y),[6.4,7.2,7.8,7.7][j],.9)
        a+=P(e,'M4 35Q19 37 40 16Q51 7 63 17C76 32 55 28 50 26L44 34L56 35L51 78Q35 77 24 74L3 75Z')
        a+=P(m,'M5 37Q20 38 41 17Q55 9 65 22Q66 29 51 24L41 35L56 34L51 77Q26 73 4 73Z')
        a+=P(c,'M5 37Q21 38 43 17Q55 11 63 21Q64 25 49 23L40 35Q41 37 57 34L60 44L55 52L58 65L52 75Q29 70 5 71Z')
        a+=P(c,'M29 40L42 34L56 34L58 40L39 49Z M26 70L56 72L55 77L35 75Z')+P(l,'M6 40Q23 39 40 22Q29 40 9 43ZM24 48Q37 44 45 33Q41 49 24 48Z')
        a+=P(b,'M21 39Q29 53 24 68Q25 53 21 39Z M44 48Q56 49 61 46L56 49ZM29 41Q44 48 42 68Q40 51 29 41ZM38 38Q51 51 46 67Q46 51 38 38Z')
        return T(a,mirror=p=='🫲')
    a=P(e,'M4 23Q30 24 48 28L68 32L94 45C102 50 96 60 88 57L82 55L89 59C96 66 89 74 81 70L69 63L77 70C83 77 76 84 68 80L55 70L59 75C63 84 54 88 48 82L29 59Q24 54 4 55Z')
    a+=P(m,'M5 25Q36 25 68 34L94 47Q102 58 89 56L69 48L89 61Q94 72 82 69L58 55L76 72Q81 81 69 79L48 62L58 77Q58 87 49 81L29 58Q23 53 5 53Z')
    a+=P(c,'M5 25Q29 25 67 34L94 47Q101 56 89 54L61 43L88 61Q92 69 82 67L51 50L75 72Q79 80 68 76L42 55L56 77Q57 84 50 79L31 57Q19 50 5 51Z')
    a+=P(l,'M7 27Q45 28 68 36L92 48Q74 37 44 36L7 31ZM58 48L84 62Q74 59 58 48Z M52 56L73 73Q62 67 52 56Z')
    a+=P(b,'M25 29Q20 36 21 49Q17 36 25 29ZM63 45L83 55L70 50ZM54 53L72 63L63 59ZM45 60L56 70L50 66Z')
    a+=P(e,'M24 53Q25 61 19 70C14 79 25 85 34 74L45 56Z')
    a+=P(m,'M23 51Q29 60 20 71Q17 83 33 73L45 53Z')
    a+=P(c,'M20 48Q31 57 21 71Q19 79 31 73L44 53Z')
    a+=P(b,'M32 73Q37 60 41 52Q44 60 32 73Z')+P(l,'M22 73Q29 65 29 59Q31 69 22 73Z')
    a+=P(b,'M68 35Q65 39 65 42L67 37Z M52 42Q59 39 64 43Q54 42 46 45Z M47 51Q55 48 59 53Q52 51 47 51Z M40 56L44 54L42 57Z')
    return T(a,51,48,1,7)
def precise(p,c):
    from touchup import pinched,small_gap
    if p=='🤌':return pinched(c)
    if p=='🤏':return small_gap(c)
    e,b,m,l,h,n=colors(c)
    if p=='👌':
        a=digit(c,(74,58),(90,26),7.4,1)+digit(c,(63,47),(71,12),8.2,1)+digit(c,(52,35),(48,9),8.4,-1)
        a+=P(e,'M13 44C26 22 37 17 52 33Q66 48 81 49Q84 70 66 83L65 95Q50 98 30 91L33 79Q27 72 12 61C2 55 5 49 13 44Z M24 49C41 66 56 60 44 43C39 36 33 38 24 49Z')
        a+=P(m,'M14 45Q35 14 53 36L81 48Q81 69 64 81L64 94L32 90L34 79L8 56Q4 50 14 45Z M22 48C42 69 57 60 45 42C39 36 34 34 22 48Z')
        a+=P(c,'M13 46C34 16 43 29 55 36L79 48Q79 67 60 80L59 92L33 89L36 79Q28 70 9 55Q6 48 13 46Z M20 48C43 71 58 61 46 41C41 34 31 33 20 48Z')
        a+=P(b,'M10 47Q19 41 27 52Q18 47 10 47ZM32 63Q44 67 46 78Q41 70 32 67Z M49 42Q58 53 72 52Q61 57 49 42Z M35 81Q49 87 60 81Q49 90 35 81Z')
        a+=P(l,'M14 45Q32 21 41 31Q31 28 19 44Z M11 51Q20 49 29 60Q16 52 11 54ZM59 74Q71 60 76 56Q74 67 59 74Z')
        return T(a,angle=10)
    a=T(palm(c),49,53,.94,9)+digit(c,(46,50),(24,25),8.6,1)
    for x,y,s in [(77,67,.85),(70,55,.98),(60,44,1.03)]:a+=fold(c,x,y,s,45)
    a+=P(e,'M22 76Q10 61 27 44L51 21C62 12 72 24 59 36L42 54L41 71Z')
    a+=P(m,'M23 75Q11 61 27 46L53 21Q69 14 59 34L40 54L39 75Z')
    a+=P(c,'M30 81Q9 63 28 46L54 21Q67 17 56 34Q33 49 39 68L38 78Z')
    a+=P(l,'M22 59Q21 51 49 28Q31 49 22 59Z')+joint(c,56,27,.72,47)
    return a+T(heart(),25,12,.26,-9)

# Keep the layer count within the COLR v0 limit. Only combine matching
# fills if every intervening contour is outside their padded bounds.
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
@lru_cache(maxsize=24000)
def extent(d,m):
    pen=ControlBoundsPen(None)
    parse_path(d,TransformPen(pen,m))
    return pen.bounds

def pack(a):
    # Stable topological order, with priority for the current colour.
    bounds=[extent(d,m) for _,d,m in a]
    left={}
    for i,(x,y,u,v) in enumerate(bounds):
        left[i]={j for j,(X,Y,U,V) in enumerate(bounds[:i])
                 if not (X>u+1 or Y>v+1 or U<x-1 or V<y-1)}
    out=[]
    while left:
        ready=[i for i in left if not left[i]]
        color=a[ready[0]][0]
        if out and any(a[i][0]==out[-1][0] for i in ready):color=out[-1][0]
        batch=[i for i in ready if a[i][0]==color]
        for i in batch:
            out.append(a[i]);del left[i]
        for pending in left.values():pending.difference_update(batch)
    return out

