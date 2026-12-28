# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R11 · expressions and anatomy."""
import revision10 as prev
from revision9 import ident, P, T, D, B, skin, mix, heart, star
from revision10 import at, cheeks, round_base
from inventory import rows
notes={}
edits={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes and not 329<=i<=334 and i!=15
            notes[i]=why
            edits[i]=f
        return f
    return register

def revise(k,a):
    a=prev.revise(k,a)
    i=ident(k)
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    if ident(k)==97:return prev.extra(k,a)
    return a if ident(k) in edits else prev.extra(k,a)

def flat_master(k,a):
    i=ident(k)
    if i not in edits:return prev.flat_master(k,a)
    if 2359<=i<=2462:
        # Pair the left and right portraits by anatomical layer. The lips
        # form one shared top layer, just under the heart.
        x=prev.flat_master(k,a)
        heart=x[-3:]
        split=next(j for j,(_,p,t) in enumerate(x) if p.startswith('M45 63'))+1
        left,right=x[:split],x[split:-3]
        def slot(layer):
            p=layer[1]
            return next(j for j,part in enumerate(('M1 92','M3 90','M4 75','M9 55','M11 53','M12 53','M4 68','M8 63','M26 50','M45 63')) if p.startswith(part))
        return sorted(left+right,key=slot)+heart
    if 1803<=i<=1880:
        return prev.flat_master(k,a)
    if 2171<=i<=2224:return prev.flat_master(k,a)
    if i==3254:
        # Even and odd beads alternate in depth. Within each set, the
        # beads are disjoint so they can be filled by level.
        return a[:1]+[a[1+4*j+q] for r in range(2) for q in range(4) for j in range(r,18,2)]+a[73:]
    return a

ink='362033'
trim='A74B18'
shadow='E48821'
warm='FFB62E'
gold='FFCB43'
light='FFDA69'
gleam='FFF6C0'
def layers(*parts):
    return [layer for c,d in parts for layer in P(c,d)]

@change(35,35,'Labios fruncidos a ambos lados del índice. Los otros tres dedos se doblan en arco y el pulgar se recoge')
def hush(i,k,a):
    z=round_base()+cheeks(56,9,21)
    for x in (32,68):
        z+=D(ink,x,41,5.7,7.3)
        z+=D('FFFFEC',x-1.6,38.5,1.9)
    z+=D('A44427',50,65,12.6,9.3)+D('5A2133',50,64.7,10.6,7.6)
    z+=layers(
      ('DB6957','M41.7 69Q48 65 58.3 69Q50 76 41.7 69Z'),
      ('E7732A','M44 74L45 81Q49 87 54 86C46 95 35 89 35 81Q35 75 44 74Z'),
      (trim,'M42 75C43 66 42 56 43 46C43 36 56 35 57 45L56.5 65Q64 62 68 69Q75 67 78 75C88 75 86 88 81 94Q75 103 62 103Q49 103 43 95C37 88 33 82 36 78Q38 75 42 75Z'),
      (shadow,'M44 78C45 68 44 54 45 46C46 37 55 39 55 46L56 70Q63 64 67 72Q74 69 77 78C85 76 84 87 78 94C70 104 52 102 45 94C41 89 33 77 44 78Z'),
      (gold,'M44 81C45 72 44 57 45 46C46 39 54 39 55 46L56 73C59 65 66 68 66 74Q73 70 76 79Q81 77 82 82C83 89 73 97 63 97Q51 97 45 89Q41 85 40 79Q43 79 44 81Z'),
      ('F69D26','M52 42C55 44 54 56 55 66Q55 74 52 79Q56 77 57 71Q61 67 65 72Q61 65 56 70L55 46Z M66 72Q66 76 64 80Q68 77 68 73Q71 72 74 75Q71 71 66 72Z M76 77Q76 80 74 84Q77 82 78 79L80 79Z M43 78Q42 83 48 90Q44 87 42 85L39 79Z'),
      (light,'M45 68L45 46C46 39 54 40 54 46Q49 42 48 49Q47 64 45 68Z M57 73C58 68 64 68 65 73C62 71 60 72 57 73Z M68 76Q71 70 75 78Q71 75 68 76Z M77 81Q81 78 81 84Q79 81 77 81Z'),
      ('D97B24','M47 54Q50 52.4 53 54Q50 53.6 47 54Z M39 80Q42 77 44 82Q41 81 39 80Z M46 65Q49 63 53 65Q49 64.5 46 65Z M56 71Q56 76 54 78Q55 73 56 71Z M67 73Q67 77 65 79Q66 75 67 73Z M76 78Q77 81 75 83Z'),
      (gleam,'M46 47Q47 40 52 43Q48 43 46 47Z M58 71Q61 67 64 71Q61 69 58 71Z M69 74Q71 72 73 75Z'))
    return z

@change(104,104,'Bostezo con párpados relajados, boca abierta y mano oblicua que cubre solo la parte inferior')
def yawn(i,k,a):
    z=round_base()+cheeks(52,8.5,18.5)
    z+=layers(
      ('9F461D','M15 33Q17 24 33 24C39 24 40 29 34 29Q23 28 15 33Z M85 33Q83 24 67 24C61 24 60 29 66 29Q77 28 85 33Z'),
      (ink,'M16 38C23 43 32 44 40 38C40 49 20 53 16 38Z M60 38C68 44 77 43 84 38C80 53 60 49 60 38Z'))
    z+=D('AD481F',48,68,17.4,22.3)+D('512034',48,68.5,15.7,20.2)
    z+=layers(
      ('391D30','M33 69C33 42 61 41 63 65Q52 56 33 69Z'),
      ('AB374C','M34.3 78Q42 72 47 77Q55 72 62 78C56 93 41 92 34.3 78Z'),
      ('F3727D','M36 81Q42 76 47 78Q52 76 59 81C53 91 43 91 36 81Z'),
      (trim,'M59 92C52 87 47 80 43 75C39 70 42 66 47 66L44 62C41 55 47 52 52 55L56 58C54 52 60 49 64 53L70 60C70 55 75 54 78 58C84 67 89 76 88 85C87 93 86 98 80 100Q65 105 59 92Z'),
      (shadow,'M63 91C55 86 48 79 45 74Q41 67 49 68L51 69L46 61Q43 55 50 56L59 63L58 57C57 52 62 52 64 56L72 66C70 56 75 56 77 60C83 68 88 78 86 87Q85 97 76 99Q65 100 61 90Z'),
      (gold,'M64 89Q55 85 45 73C43 69 46 67 50 69L55 73L46 60C44 56 49 54 52 58L63 69L58 57C57 53 62 52 64 56L75 71L72 62Q72 55 77 60C84 71 88 82 82 92Q71 99 61 88Z'),
      ('F29725','M48 68Q56 75 64 79Q58 73 48 65Z M55 60Q59 68 69 75L59 60L60 65Z M70 64Q72 70 79 78L73 62L73 68Z M47 74L62 85Q68 90 74 89C70 92 64 91 60 88Z'),
      (light,'M45 72Q44 67 50 69Q54 72 56 76Q46 68 45 72Z M46 61Q44 55 50 56Q56 60 61 68Q47 55 46 61Z M58 58Q57 52 62 54Q65 56 71 68Q60 53 58 58Z M73 62Q72 56 77 61Q83 70 83 76Q75 57 73 62Z'),
      ('CB6C1D','M47 67L53 72L59 77Q54 71 48 66Z M55 60L65 71L61 64Z M68 61L76 72L73 65Z M60 86Q65 89 70 89Q66 90 60 86Z'),
      (gleam,'M46 60Q45 55 51 57Q47 57 46 60Z M58.5 57Q59 53 62 55Q59 55 58.5 57Z M73 61Q74 57 76 60Z M45 71Q45 68 49 69Z'))
    return z


from revision9 import ramps
from math import hypot

# A curved proximal and middle phalanx with a narrower, rounded fingertip.
# The pad and the side crease follow the finger axis in each pose.
def unit(x,y):
    r=hypot(x,y)
    return x/r,y/r

def digit(x,y,bx,by,X,Y,r,margin=0,mode=0):
    a,b=unit(bx-x,by-y)
    c,d=unit(X-bx,Y-by)
    j,h=unit(a+c,b+d)
    w=r-margin
    t=r*.83-margin
    def p(i,k):return f'{i:.2f} {k:.2f}'
    def root(n):return p(x-b*w*n,y+a*w*n)
    def joint(n):return p(bx-h*w*n,by+j*w*n)
    def tip(n,u=0):return p(X-d*t*n+c*t*u,Y+c*t*n+d*t*u)
    def end(u):return p(X+c*t*u,Y+d*t*u)
    if mode==1:
        return f'M{joint(.62)}Q{tip(.90,-1)} {tip(.72)}C{tip(.63,.65)} {tip(-.1,.96)} {tip(-.48,.45)}Q{tip(.50,.73)} {joint(.62)}Z'
    if mode==2:
        return f'M{root(-.7)}Q{joint(-1.05)} {tip(-1)}Q{joint(-.56)} {root(-.7)}Z'
    return f'M{root(-1)}Q{joint(-1.04)} {tip(-1)}C{tip(-1,.58)} {tip(-.56,1)} {end(1)}C{tip(.56,1)} {tip(1,.58)} {tip(1)}Q{joint(1.04)} {root(1)}Q{x} {y} {root(-1)}Z'

def gesture(contour,inside,digits,fold='',palm='',tone=0,border=1.5):
    edge,low,mid,base,hi,spec=ramps[tone]
    def group(offset,mode=0):
        return ''.join(digit(*d,offset,mode) for d in digits)
    # Keep the outline united even where the fingers meet the metacarpals.
    z=P(edge,contour)
    for d in digits:z+=P(edge,digit(*d))
    z+=P(mid,inside)
    for d in digits:z+=P(base,digit(*d,border))
    z+=P(base,palm or inside)
    z+=P(low,group(border,2)+(fold or ''))
    z+=P(hi,group(border,1))
    return z

def cover(tone=0):
    return gesture('M26 73Q25 61 39 55Q54 51 65 58C77 65 81 77 80 90C79 99 59 104 52 98C49 89 34 85 26 73Z',
        'M27.5 72Q30 60 41 56Q54 53 64 59C76 65 80 80 78 90C77 97 60 102 53.5 97C49 88 34 83 27.5 72Z',
        [(57,66,50,59,45,54,5.9),(49,68,39,58,32,55,5.9),(42,71,31,63,24,61,5.35),(37,76,29,71,24,70,4.7)],
        'M49 85Q53 88 55 93Q51 89 49 85Z M67 68Q72 74 72 80Q71 74 67 68Z',
        'M28 71Q31 61 48 59C57 54 68 62 73 73Q82 90 72 94Q63 99 56 94C49 84 36 83 28 71Z',tone)

@change(32,32,'Los dedos siguen la curva de la sonrisa y la muñeca se redondea debajo de la mejilla')
@change(33,33,'La mano queda bajo los ojos abiertos para que se lean completos los dos iris')
def quiet_gasp(i,k,a):
    return (a[:19]+T(a[19:21],44.5,46,1.08) if i==32 else a[:32])+T(cover(),59 if i==32 else 55,54 if i==32 else 53,.93,-13)

@change(36,36,'El mentón descansa sobre el índice curvado. El pulgar se acomoda a la mejilla')
def ponder(i,k,a):
    z=a[:22]
    z+=layers(
      (trim,'M25 85C23 77 15 71 17 65C18 59 24 60 28 64Q34 70 39 75Q55 74 70 68C80 64 84 74 76 79L60 86C63 90 60 94 56 95C57 104 34 105 27 94Z'),
      (shadow,'M26 84C24 76 16 67 20 64Q23 60 29 68L38 77Q58 75 72 69C79 67 81 74 74 78L56 86Q63 91 54 94Q54 102 39 100Q27 99 26 84Z'),
      (gold,'M27 81Q24 73 20 68C18 63 23 61 28 67L36 76L42 77Q60 74 72 69C77 67 81 73 75 76Q63 81 51 85C61 84 61 92 52 92C56 98 37 102 30 93Z'),
      ('EF9420','M30 71Q36 77 42 77Q35 77 33 82Q34 78 30 71Z M38 88Q46 83 58 83L52 86Q43 86 38 88Z M40 95Q44 91 53 91L54 93Q46 93 40 95Z'),
      (light,'M20 69Q18 61 25 65L32 74Q22 65 20 69Z M37 80C48 76 59 76 72 69Q76 68 77 72Q74 71 69 73Q52 80 37 80Z M44 88Q55 84 57 89Q52 87 44 88Z'),
      (gleam,'M66 72Q76 66 77 71Q74 69 66 72Z M20 67Q20 62 24 65Z'))
    return z

def hug():
    return gesture('M8 82Q9 71 24 61Q33 57 38 67C43 76 44 83 41 91C34 104 24 101 17 95Q9 89 8 82Z',
        'M10 82Q11 72 25 62Q31 59 36 67C42 78 43 84 39 91C33 102 25 100 19 94Q10 88 10 82Z',
        [(18,86,10,85,5,84,4.1),(19,79,10,75,3,72,4.55),(23,73,16,65,11,61,5.1),(29,70,25,61,21,56,5.2),(35,80,34,72,37,66,5.5)],
        'M23 90Q33 86 31 74Q36 87 23 90Z M17 80Q21 82 25 80Q22 83 17 80Z',
        'M10 80Q16 65 30 64L37 73Q42 85 36 93Q30 99 19 92Q11 87 10 80Z',border=1.35)
@change(31,31,'Dos palmas abiertas con dedos de distinta longitud. Los pulgares se apoyan a los lados de la sonrisa')
def happy(i,k,a):
    h=hug()
    return a[:22]+h+T(h,50,50,1,0,True)

def scream(tone=0):
    return gesture('M10 66Q6 48 24 45C29 47 30 56 31 63Q38 60 38 65Q37 73 32 80Q30 85 31 92C33 101 11 101 11 92Q14 79 10 66Z',
        'M12 65Q8 49 23 47Q28 47 29 65L35 64Q38 69 30 80Q28 85 29 92C30 98 13 98 13 92Q16 80 12 65Z',
        [(14,65,8,55,6,46,3.8),(17,61,11,46,11,37,4.5),(21,60,17,45,18,34,4.65),(25,59,24,47,26,40,4.4),(26,73,31,65,35,60,4.6)],
        'M24 80Q22 71 29 65Q23 75 24 80Z M16 87Q21 90 27 87Q21 91 16 87Z',
        'M11 57Q16 48 26 47L29 64L35 63L31 72Q24 84 27 93Q18 96 16 92Q18 79 11 57Z',tone,1.3)

@change(97,97,'Las manos se curvan sobre las mejillas. Las muñecas redondeadas sustituyen las esquinas del puño')
def fright(i,k,a):
    h=scream()
    return a[:22]+h+T(h,50,50,1,0,True)


@change(34,34,'Un ojo asoma entre dos dedos. La segunda mano tapa el otro ojo sin cruzar los pulgares')
def peep(i,k,a):
    z=a[:17]+T(a[17:21],51,48,.93)+a[21:22]
    z+=P('562838','M42 75C45 70 55 70 58 75Q52 74 42 75Z')
    def half(peek):
        digits=([(14,65,8,55,5,45,5),(21,60,14,44,12,32,5.55),
                 (30,60,37,43,41,28,5.8),(37,65,44,52,48,41,5.45),(36,78,43,69,46,61,5.5)] if peek else
                [(14,65,8,55,5,45,5),(20,60,15,44,14,32,5.55),
                 (27,59,25,42,26,26,5.9),(35,61,37,43,39,31,5.65),(37,75,43,64,46,54,5.6)])
        return gesture('M7 63C7 46 17 51 25 54Q40 48 43 62C49 71 42 81 36 90C25 103 10 92 9 81Z',
                  'M9 65C8 49 17 54 26 56Q39 50 42 64C47 73 38 84 34 90Q22 101 12 82Z',
                  digits,'M14 69Q28 78 39 66Q30 81 14 69Z M39 64Q34 73 36 77Q35 73 39 64Z',
                  'M9 62Q12 51 24 56Q40 51 42 64C41 75 37 84 31 88Q18 94 13 81Z')
    return z+half(True)+T(half(False),50,50,1,0,True)


@change(127,127,'Patas de gato redondeadas con tres dedos cortos sobre las mejillas')
def startled_cat(i,k,a):
    h=layers(
      ('99401F','M8 85C7 74 1 62 5 54Q7 50 11 51Q16 45 21 50C30 48 31 60 28 68Q25 78 28 84C31 96 10 99 8 85Z'),
      ('EF8D21','M10 85C9 74 4 62 7 55Q10 51 12 55Q15 46 21 52C30 49 29 62 26 68Q23 77 26 85C27 93 11 97 10 85Z'),
      ('FFCC54','M11 82L7 63C6 52 11 50 13 61C10 48 20 47 20 59C22 48 29 51 26 64Q21 77 25 85C23 92 11 92 11 82Z'),
      ('C46B1C','M12 53Q15 56 13 61Q14 57 12 53Z M21 51Q22 57 20 60Q21 56 21 51Z M11 75Q16 80 22 75Q17 82 11 75Z'),
      ('FFF1A4','M7 59Q7 53 10 54Q8 55 7 59Z M14 56Q13 49 18 52Q15 52 14 56Z M22 56Q24 49 27 55Q24 52 22 56Z'))
    return a[:41]+h+T(h,50,50,1,0,True)+a[49:]

@change(130,130,'Las manos cubren las dos pupilas con dedos curvos, sin cortes en las muñecas')
@change(131,131,'Manos ajustadas a la curvatura de las orejas, sin aristas en la base')
@change(132,132,'Dos manos con las puntas superpuestas sobre la boca. Se ven las dos mejillas')
def monkeys(i,k,a):
    if i==131:
        h=T(scream(4),44,44,.96)
    elif i==130:
        h=gesture('M6 65Q9 44 24 40C43 32 49 45 44 58Q38 77 25 87C10 90 2 80 6 65Z',
           'M8 65Q10 43 27 42C42 34 47 46 42 57Q36 77 24 85C11 88 5 78 8 65Z',
           [(14,61,10,49,9,39,5.3),(19,55,22,41,28,30,6),(26,54,31,38,38,30,6.6),
           (32,58,39,45,47,38,6.2),(34,68,42,57,47,51,5.6)],
           'M10 68Q15 78 26 77Q15 81 10 68Z','M9 65Q11 46 22 44Q31 33 43 46Q44 66 23 80Q7 79 9 65Z',4,1.7)
    else:
        h=gesture('M9 80Q11 67 22 61Q32 56 43 60C52 65 51 77 42 86Q35 93 21 95C12 95 8 87 9 80Z',
            'M11 80Q12 67 23 63Q31 59 42 61C52 68 47 78 40 85Q30 93 21 93Q11 92 11 80Z',
            [(17,75,17,64,19,57,4.4),(27,67,38,61,48,58,5.6),(32,72,43,66,52,66,5.5),
             (34,78,43,74,50,74,5.1),(32,84,40,82,46,82,4.6)],
           'M17 79Q18 84 26 85Q17 86 17 79Z','M12 76Q18 60 40 62Q48 63 45 80Q22 95 15 84Z',4,1.4)
    h=[({'562829':'562635','AF6543':'A65736','D99469':'DA8760'}.get(c,c),d,t) for c,d,t in h]
    return a[:18]+h+T(h,50,50,1,0,True)

@change(751,768,'La palma se une a la manga con un giro de muñeca y los dedos se extienden a distintas alturas')
@change(841,858,'Las dos manos de la persona que se encoge de hombros giran hacia arriba sobre las mangas')
def shrug(i,k,a):
    edge,low,mid,base,hi,spec=ramps[skin(k)]
    h=layers(
       (edge,'M79 65Q80 59 74 55C67 49 70 46 74 47L81 49Q86 48 91 41Q95 37 96 42Q101 41 98 47Q99 49 95 52Q88 57 89 65Z'),
       (mid,'M81 63Q82 59 75 54Q66 45 79 50Q85 51 94 41L94 45L97 43Q97 48 93 50Q87 54 87 63Z'),
       (base,'M82 61Q82 57 76 54Q68 46 78 50Q86 53 94 42Q93 46 89 49Q94 47 97 44C95 50 85 51 85 61Z'),
       (hi,'M72 49Q79 52 85 51Q78 54 72 49Z M84 53L96 45Q92 51 84 53Z'),
       (low,'M78 52Q82 55 85 53L82 56Z M90 47L95 43Q93 46 90 47Z'))
    starts=[j for j,(_,d,t) in enumerate(a) if d.startswith('M80 61Q')]
    assert len(starts)==(1 if i<=768 else 2)
    for j in starts:
        m=a[j][2]
        a[j:j+5]=[(c,d,m.transform(t)) for c,d,t in h]
    return a

@change(1509,1526,'Los dedos del masaje se arquean sobre las sienes y nacen de una palma redondeada')
def massage(i,k,a):
    h=gesture('M6 21C4 10 10 1 20 1C28 1 38 11 35 17C31 26 12 31 6 21Z',
        'M8 20C6 10 11 3 19 3C28 3 36 11 33 17C27 26 12 29 8 20Z',
        [(23,9,32,12,42,15,4.55),(22,13,31,20,35,27,4.75),(17,16,24,24,25,32,4.7),
         (12,17,15,26,15,31,4.1),(10,13,7,17,7,24,3.8)],
        'M10 9Q14 5 21 6Q15 4 10 9Z','M8 16C8 3 19 0 29 9Q30 16 24 20Q11 26 8 16Z',skin(k),1.25)
    h=T(h,53,56)
    return a[:17]+h+T(h,50,50,1,0,True)

@change(1803,1880,'Las parejas apoyan una zapatilla y levantan la otra. Se redondean tobillos, punteras y talones')
def dancers(i,k,a):
    assert a[2][1].startswith('M16 60')
    step=layers(
       ('222338','M15 60Q26 57 35 60C36 67 40 70 42 77Q42 83 45 89Q47 94 41 94Q36 89 34 81L25 72Q23 78 21 82L19 93Q13 97 10 92Q10 86 13 77Q15 72 15 60Z'),
       ('43587C','M16 63Q26 61 34 63Q36 70 40 76Q41 83 44 89L41 91Q36 83 36 79L25 68Q17 84 17 90L12 90Q14 83 15 77Z'),
       ('8395AC','M18 65Q20 64 22 66Q18 71 16 79Q16 71 18 65Z M29 66Q36 69 39 78Q32 70 29 66Z'),
       ('181A32','M10 89Q15 90 19 89Q21 94 19 97Q14 99 3 98C0 98 0 94 4 93Q8 92 10 89Z M39 89Q42 90 44 87C49 88 51 96 47 97Q41 98 39 89Z'),
       ('A6C2E8','M4 95Q9 92 12 92Q15 94 18 93L18 95Q8 97 4 95Z M42 92Q45 89 47 92L48 95Q45 95 42 92Z'))
    return a[:2]+step+T(step,50,50,1,0,True)+a[12:]


@change(245,250,'Las puntas se juntan con el pulgar en escorzo. La palma cierra el antiguo hueco triangular')
def pinch(i,k,a):
    e,s,m,b,h,g=ramps[skin(k)]
    z=layers(
      (e,'M12 72Q24 62 30 48L42 15Q45 5 54 7C59 3 65 6 68 11Q75 10 79 21Q87 21 89 34C95 62 76 77 57 84Q48 87 36 96C29 102 9 80 12 72Z'),
      (s,'M15 73Q25 64 32 49L45 15Q49 6 55 10Q61 4 67 14Q73 12 77 24C92 21 94 62 68 74Q56 82 34 94Q22 89 15 73Z'),
      (m,'M20 70Q31 54 35 46L55 12C62 3 70 15 70 24C71 14 77 23 79 31C89 15 96 62 64 75L47 82Q25 82 20 70Z'),
      (b,'M55 11C59 5 65 9 67 17Q76 35 72 49Q70 58 51 71Q61 55 62 46Q64 34 55 11Z M69 15C78 13 83 44 76 53Q77 29 69 15Z M80 25C89 22 91 45 84 54Q87 39 80 25Z'),
      (s,'M68 14Q79 43 71 52Q64 62 55 66Q74 53 73 38Q72 23 68 14Z M78 23Q87 44 77 56Q84 39 78 23Z M56 11Q65 33 63 45Q61 55 45 64L43 50Q56 32 51 14Z'),
      (e,'M23 60C32 48 36 20 44 11Q54 0 59 13C62 19 53 37 52 47C51 57 60 58 69 55Q59 62 43 63Z'),
      (m,'M18 72Q27 61 33 45L44 15C48 6 58 8 57 17Q56 25 51 38C45 56 50 62 68 58C69 69 51 79 34 90Q23 88 18 72Z'),
      (b,'M17 72Q34 52 38 32L44 16Q49 6 56 13Q58 16 53 26L44 49Q42 65 64 61Q60 69 45 70Q53 73 59 71L32 88Q21 84 17 72Z'),
      (h,'M26 61Q35 46 45 16C47 10 54 10 55 15Q49 13 46 25Q36 55 26 61Z M57 11Q60 4 66 15Q61 11 57 11Z M70 16Q75 13 78 25Q73 17 70 16Z M80 26Q85 22 87 34Q84 27 80 26Z M22 73Q36 68 47 74Q33 71 22 73Z'),
      (s,'M40 43Q43 40 49 43Q43 42 40 43Z M55 24Q49 21 46 24Q50 20 55 24Z M30 78Q35 82 42 82Q36 84 30 78Z M66 28Q69 25 72 26Q69 28 66 28Z'),
      (g,'M44 21Q46 10 53 12Q48 13 44 21Z M60 10Q61 8 64 11Z'))
    return z

@change(365,370,'Puño frontal con el pulgar recogido bajo los nudillos, pliegues y cuatro alturas distintas')
def punch(i,k,a):
    e,s,m,b,h,g=ramps[skin(k)]
    z=layers(
       (e,'M12 42C12 23 41 13 64 14C87 14 96 34 96 58Q96 88 76 88L58 85Q49 85 43 82Q29 83 26 76Q10 77 12 42Z'),
       (m,'M15 48C18 23 54 9 78 21Q92 29 93 58C94 85 78 90 54 81Q24 82 16 64Z'),
       (s,'M23 59Q63 69 84 45L82 61L72 78L34 71Z'),
       (e,'M84 55C76 57 62 58 54 63C42 69 50 84 62 83Q79 85 89 75Z'),
       (b,'M85 57Q75 60 59 64C46 68 53 81 63 80Q86 85 91 68Z'),
       (h,'M60 75Q70 80 83 75Q78 81 60 75Z M20 64Q16 61 14 58Z'))
    for x,y,r in [(16,33,11.8),(35,22,12.6),(56,15,13.2),(79,17,14.4)]:
        def knuckle(color,dx,dy,w,l):
            return at(P(color,'M-1 .04C-1 -.78 -.76 -1 0 -1C.69 -1 1 -.7 1 -.14Q1 .48 .85 .72C.66 1.15 -.62 1.07 -.83 .74Q-1 .56 -1 .04Z'),x+dx,y+21+dy,w,l,0,0)
        z+=knuckle(e,0,0,r,22)+knuckle(m,0,0,r-1.85,20.2)+knuckle(b,-.55,-2.5,r-2.45,17.4)
        z+=at(layers((h,'M-7 11Q-9 -4 5 4Q-4 3 -7 11Z'),
            (s,'M-7 21Q0 18 7 21Q1 20 -7 21Z M-5 23Q0 21 4 23Z'),(g,'M-5 6Q-3 1 4 4Q0 3 -5 6Z')),x,y,1,1,0,0)
    return z

@change(371,382,'Los puños laterales muestran el pulgar por debajo, con el índice curvado y una transición suave a la muñeca')
def side_fist(i,k,a):
    e,s,m,b,h,g=ramps[skin(k)]
    z=layers(
       (e,'M91 17C76 22 58 20 42 20Q9 18 6 32Q0 44 5 52Q3 66 14 68Q17 77 27 77Q35 88 52 78C66 78 74 61 93 60Q102 42 95 21Q94 17 91 17Z'),
       (s,'M92 20Q80 25 55 23C23 22 10 20 7 39Q4 47 8 52C6 66 15 64 22 67Q43 84 58 71Q76 60 92 57Q99 42 92 20Z'),
       (m,'M92 20C70 25 22 18 13 29Q4 41 8 51Q18 61 22 48Q24 61 42 61Q62 71 74 59L93 55Q98 35 92 20Z'),
       (b,'M87 22Q76 25 38 22C15 21 7 29 7 45Q7 56 18 53C25 51 15 37 35 40Q49 48 56 54Q74 59 91 50Q95 37 87 22Z'),
       (e,'M9 55C14 57 20 53 21 47Q19 37 33 40C27 42 25 42 25 48Q25 63 9 55Z M12 64Q31 67 31 52Q29 69 12 64Z M21 73Q34 75 40 62Q38 77 21 73Z'),
       (s,'M27 37Q37 45 49 42Q37 46 27 37Z M48 45Q62 58 83 48Q65 61 48 45Z M14 41Q12 43 15 49Q13 42 14 41Z'),
       (e,'M62 64Q53 64 43 56Q38 52 32 58C27 63 30 75 39 79Q46 86 55 78Q65 75 71 68Z'),
       (b,'M70 61Q52 64 42 58C31 51 28 70 42 77Q49 83 58 74Q68 70 74 61Z M16 57Q23 56 27 51Q29 62 21 63Q15 63 16 57Z M22 66Q27 65 29 62L29 69Q25 72 22 66Z'),
       (h,'M9 37C10 22 29 22 53 25Q21 25 15 34Q12 51 9 37Z M34 67Q31 52 43 59Q35 58 34 67Z M50 32Q71 33 88 26Q80 33 50 32Z M8 54Q13 60 19 57Q13 64 8 54Z'),
       (s,'M46 64Q44 70 42 70Q47 64 46 64Z M47 60Q63 67 72 61Q60 70 47 60Z'),
       (g,'M12 33Q17 24 31 26Q18 27 12 33Z M34 61Q36 55 42 59Z'))
    return T(z,50,50,1,0,i>=377)

@change(471,476,'Pierna flexionada con un contorno continuo entre la rodilla, la pantorrilla, el tobillo y el pie')
def leg(i,k,a):
    e,s,m,b,h,g=ramps[skin(k)]
    return layers(
      (e,'M9 16Q13 3 24 1C40 -2 58 20 64 34Q69 43 64 52Q64 65 60 76Q59 83 64 85L81 88Q94 88 92 95Q92 99 77 98L62 96Q52 96 46 97Q37 96 41 86L42 77Q40 67 37 61Q34 54 37 46C27 39 9 30 9 16Z'),
      (m,'M11 16Q15 4 26 3C41 2 54 22 62 34Q68 44 62 51Q62 64 58 76Q57 85 63 87L84 91Q92 91 89 95L68 95Q58 93 47 95Q40 96 43 87L44 75Q41 66 39 59Q37 51 40 45Q14 29 11 16Z'),
      (b,'M11 15C24 -13 46 14 60 36Q67 47 57 49Q43 48 30 36Q14 26 11 15Z M40 48Q46 53 60 51Q62 59 55 76Q51 86 60 88Q46 89 44 94Q47 81 43 70Q37 54 40 48Z M54 93L65 88L85 92Q79 95 54 93Z'),
      (s,'M35 42Q49 49 59 46Q55 51 42 47L40 53Q40 48 35 42Z M55 55Q55 67 49 74Q56 70 55 55Z M48 88Q46 84 51 83Q47 86 48 88Z M74 95L81 93Q87 92 88 94Z'),
      (h,'M14 13Q28 -10 52 26Q30 6 14 13Z M45 56Q41 55 48 76Q43 67 45 56Z M48 39Q58 38 62 44Q56 42 48 39Z M53 91Q60 87 67 91Z'),
      (g,'M17 10Q26 0 36 9Q26 5 17 10Z'))


@change(451,456,'La manicura se dibuja sobre una mano continua. El pincel toca la uña exterior y se distinguen los cuatro dedos')
def polish(i,k,a):
    e,s,m,b,h,g=ramps[skin(k)]
    z=layers(
      (e,'M10 55Q10 45 14 34C17 29 24 30 27 34L31 19Q35 13 43 20L47 14C53 7 62 12 62 20Q74 12 78 28L80 57Q81 78 69 92Q64 105 53 108Q29 107 21 99C17 91 8 77 10 55Z'),
      (m,'M12 57Q10 46 16 35Q21 29 28 39L33 21Q37 17 44 24Q49 6 59 16L61 24Q71 14 76 28L78 57Q80 78 67 91Q63 107 49 106Q24 103 22 96Q9 72 12 57Z'),
      (b,'M13 57C26 49 65 40 77 57C80 68 67 87 58 99Q39 105 25 95Q12 78 13 57Z'))
    for x,y,angle,scale in [(18,28,5,.82),(34,14,2,.98),(51,7,0,1.02),(68,17,-4,1)]:
        # The nail follows the distal phalanx. Only the dorsal side is visible.
        f=layers(
          (e,'M-9 40Q-11 24 -8 10C-6 2 6 2 8 11Q10 28 8 45Q6 58 0 57Q-8 55 -9 40Z'),
          (m,'M-8 42Q-9 24 -7 12Q0 1 7 12Q11 46 4 54Q-7 58 -8 42Z'),
          (b,'M-8 43L-6 12L6 12Q8 31 5 53Q3 64 -3 56Q-8 49 -8 43Z'),
          (h,'M-7 29L-3 29L-6 52Q-9 37 -7 29Z'),
          (s,'M-6 39Q-2 36 4 39Q-2 38 -6 39Z M-4 41Q0 39 4 41Q0 40 -4 41Z'),
          ('8D1C50','M-7.5 26Q-9 12 -7 1C-6 -4 6 -4 7 1C9 10 8 19 7.5 25C7 33 -6 34 -7.5 26Z'),
          ('D92271','M-6 25Q-8 13 -6 1Q0 -3 6 1Q8 12 6 25C5 32 -5 32 -6 25Z'),
          ('FF63A2','M-6 25Q-7 14 -5 1Q-1 -1 4 1C6 10 3 25 -6 25Z'),
          ('FFE5F4','M-4 17L-4 5Q-4 2 -1 2L-2 15Q-3 19 -4 17Z M-4 22Q-5 18 -2 19Q-1 22 -4 22Z M-3 29Q3 30 6 26Q4 31 -3 29Z'))
        z+=T(at(f,50,50,scale,scale,0,0),x,y,1,angle)
    z+=layers(
      (b,'M11 60Q18 64 25 61Q33 57 40 60Q52 55 60 59Q63 69 74 68Q78 77 65 90Q54 101 28 94Q15 86 11 60Z'),
      (m,'M26 50Q28 60 24 73Q25 64 26 50Z M42 47Q44 54 41 70Q42 55 42 47Z M59 51Q63 59 58 77Q60 64 59 51Z'),
      (h,'M15 66Q17 65 21 66Q16 66 16 72Z M29 64Q30 60 36 62Q32 62 29 64Z M46 62Q49 58 54 62Q50 60 46 62Z M64 72Q68 74 71 71Q68 76 64 72Z'))
    z=T(z,44.5,50,.93,32)
    return z+T(a[27:],43,41,1,7)


@change(2171,2188,'Mano de apoyo abierta sobre el agua y dedos curvos que sujetan el balón de waterpolo')
def polo(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M76 33'))
    a[8:11]=layers(
      (a[8][0],'M17 45Q10 51 3 39Q-1 35 1 32Q2 31 4 33Q1 28 4 27Q6 26 9 31Q9 28 11 29Q13 30 14 35Q18 32 19 36Q20 38 17 45Z'),
      (a[9][0],'M16 43C10 50 0 34 3 34L8 38C6 35 2 28 5 29Q8 31 11 36L10 31Q12 30 13 39Q17 33 18 37Z'),
      (a[10][0],'M5 36Q9 40 14 40Q9 42 5 36Z M9 33Q12 36 11 38Z'))
    a[j:j+3]=layers(
      (a[j][0],'M76 34C74 31 66 29 69 25Q70 23 78 27Q83 24 83 18Q84 12 88 16Q89 12 92 14Q96 14 95 19Q94 29 85 34Q82 37 76 34Z'),
      (a[j+1][0],'M77 34Q74 30 70 27Q69 24 78 29Q85 25 85 17Q87 15 86 24Q89 20 90 15Q93 14 90 23L93 17Q96 21 87 30Q83 35 77 34Z'),
      (a[j+2][0],'M74 27Q79 29 84 26Q81 31 74 27Z M86 30Q89 26 92 23Q91 28 86 30Z'))
    return a

@change(2189,2206,'Se redondean los codos y se separan el pulgar y los dedos que recogen el balón de balonmano')
def handball(i,k,a):
    a[10:12]=layers(
      (a[10][0],'M32 39Q27 41 23 45Q15 34 13 34Q8 27 6 30Q4 31 6 35Q0 31 0 36Q0 44 11 47L16 54Q19 60 24 58Q31 56 39 48Z M57 34Q63 34 68 36Q68 30 73 21L85 21Q82 31 81 42Q80 52 72 51Q65 50 56 46Z'),
      (a[11][0],'M32 41Q26 45 23 48L14 37Q8 30 7 32Q7 34 10 38L3 34Q1 35 8 41L2 38Q3 43 12 45L19 55Q22 60 36 48Z M59 35Q66 36 70 39Q70 32 75 23L82 23Q80 33 79 42Q78 50 73 49L59 45Z'))
    a[17:19]=layers(
      (a[17][0],'M73 27C72 24 68 19 70 17Q73 14 77 21Q83 20 85 15Q86 12 89 14Q90 10 93 12Q96 13 94 18Q91 25 82 29Z'),
      (a[18][0],'M75 26C72 23 70 17 72 18Q74 19 76 23Q82 23 87 16L86 20Q90 17 91 13Q94 12 91 19Q96 13 92 19Q88 25 81 27Z'))
    return a

@change(2207,2224,'Muñecas flexionadas, pulgares separados y palmas cóncavas bajo las pelotas de malabares')
def juggler(i,k,a):
    arm=['M36 62L27 71Q21 76 17 67L10 53Q5 51 3 46C0 42 2 38 4 39C3 34 7 34 9 38Q12 36 14 43Q18 39 19 44Q19 47 17 50L24 59L32 53Z',
      'M34 61Q25 72 22 70Q19 69 17 63L11 51Q5 48 4 41L9 46Q4 37 6 37Q7 36 12 44Q10 39 11 39Q13 40 14 46Q20 40 15 50Q18 56 24 62L32 55Z',
      'M8 44Q10 47 15 47L13 49Q10 49 8 44Z M15 53L24 65Q19 63 15 53Z']
    for start in (0,8):
        for j,d in enumerate(arm,start):
            a[j]=(a[j][0],d,a[j][2])
    return a

@change(2359,2462,'Perfiles de los besos con curva en los labios y contacto en el centro, sin la barra horizontal')
def kiss(i,k,a):
    pairs=[]
    for c,d,t in a:
        if d.startswith('M45 62'):
            d='M45 63Q48 62 49.5 61.5Q50.6 62 50 63.7Q48 66.3 45 63Z'
            c='A93A48'
        elif d.startswith('M9 55Q12 25'):
            d=d.replace('Q53 58 47 60Q50 64 45 68','Q52 57 49 59.6Q49 60 49.8 62Q51 64 48 66Q46 67 45 68')
        elif d.startswith('M11 53C15 32'):
            d=d.replace('Q50 57 45 59L46 64','Q50 57 47 59Q46 61 49 63')
        pairs.append((c,d,t))
    return pairs

@change(2592,2592,'El perfil tiene labios, mentón y cuello continuos. Las tres ondas de voz nacen frente a la boca')
def speak(i,k,a):
    return layers(
        ('274989','M3 92Q4 74 23 67L22 59C17 46 8 43 10 27C13 0 52 -6 63 19Q66 25 65 33L73 46Q75 49 66 51L66 54Q69 57 64 58Q68 60 65 63C66 72 61 73 49 71L48 76Q62 81 65 96Q28 103 3 92Z'),
        ('3F85E7','M6 90Q8 76 26 69L25 58C20 44 11 41 13 28C16 1 55 -2 61 21Q64 28 62 33L71 46L63 49L64 55Q63 56 57 57Q59 59 63 60L62 66Q61 71 46 67L45 78Q59 85 61 94Q33 98 6 90Z'),
        ('72B8FF','M11 88Q15 77 28 73L27 61Q35 72 32 77Q20 79 11 88Z M16 40C8 16 34 -3 53 13Q24 6 16 40Z'),
        ('C5ECFF','M20 20Q28 7 42 11Q29 11 20 20Z'),
        ('1BBCCD','M76 45L91 34C95 31 99 37 95 40L80 49C77 51 74 48 76 45Z M78 54L96 53Q102 57 96 60L78 59Q75 57 78 54Z M79 65L95 73C99 76 95 82 91 79L76 69Q74 64 79 65Z'))


@change(2731,2731,'Seis patas con articulaciones y dos antenas finas. Mandíbulas curvas y abdomen segmentado')
def ant(i,k,a):
    e='44263A'
    z=layers(
      ('80444A','M40 43C31 33 33 22 17 26Q8 30 5 35C14 31 16 28 25 29L38 53Z M51 40Q44 8 25 11L23 14Q39 13 45 45Z M61 41Q60 18 47 7C60 4 66 29 66 41Z'),
      (e,'M42 52Q34 53 24 68Q22 76 8 84Q20 86 31 70L47 56Z M50 50Q47 67 51 84L40 95Q51 94 56 85Q54 66 58 51Z M58 50Q70 72 76 71Q85 67 94 72Q92 66 78 66Q72 64 64 47Z'),
      ('B1695C','M16 79Q28 69 34 61L27 73Z M50 60Q50 77 54 84Q51 68 54 59Z M64 55L75 68Q70 66 64 55Z'),
      ('613042','M70 31Q65 15 54 14Q63 9 73 26Q78 4 91 8Q79 11 76 32Z M85 36Q96 33 98 43Q93 39 85 43Q85 49 95 50Q88 55 81 45Z'))
    for x,y,r,u,ang in [(24,56,22,17,-23),(50,47,14,12,-16),(75,36,14,13,12)]:
        part=D(e,50,50,r,u)+D('8D4741',50,49,r-2,u-2)+D('B86C58',48,45,r*.69,u*.55)
        if r>15:part+=P('613447','M39 36Q48 48 40 63Q44 49 35 38Z M54 34Q66 48 58 65Q61 48 51 34Z')
        part+=D('F4AF87',47,43,r*.31,u*.13)
        z+=T(part,x,y,1,ang)
    z+=D('FBD3A5',78,36,5.4)+D('301F32',78.6,36,4.6)+D('FFFFFF',79.7,34,1.7)
    return z

@change(2737,2737,'Ocho patas afiladas y articuladas. El brillo del abdomen separa la silueta del fondo oscuro')
def spider(i,k,a):
    leg=layers(
      ('677691','M42 48Q24 35 18 22Q20 13 29 3Q27 11 24 21Q34 33 46 37Z M42 52C27 52 13 42 10 38L4 13Q10 19 15 34L40 44Z M44 58Q31 55 15 60Q8 67 2 85Q1 73 11 56Q24 48 42 50Z M46 64Q34 66 25 79L23 98Q17 87 20 76Q30 62 41 56Z'),
      ('26304B','M40 45Q23 31 20 22L27 8L22 22L43 38Z M40 50Q25 50 12 37L7 24L15 36L41 46Z M40 56Q22 54 14 59L5 75L12 57L40 51Z M40 63Q27 70 24 78L22 90L21 77Q26 68 41 59Z'),
      ('ABB8D4','M23 23L37 35Q27 32 23 23Z M14 38L30 44Q20 43 14 38Z M16 56Q25 52 33 53Z M26 72L36 61Q26 68 26 72Z'))
    z=leg+T(leg,50,50,1,0,True)
    z+=D('73809D',50,37,24,28)+D('202337',50,37,22.4,26)
    z+=layers(('5B6682','M31 38C29 20 45 10 60 16Q36 14 31 38Z'),
      ('FF474C','M40 22Q50 25 60 22L53 34Q60 41 60 46Q50 44 40 46L47 34Z'),
      ('EE8191','M44 24Q49 26 55 25L47 28Z'),
      ('4C5878','M38 71Q29 88 47 92Q38 86 44 76Z M62 71Q71 88 53 92Q62 86 56 76Z'))
    z+=D('697694',50,64,18.5,17)+D('30364E',50,64,17,15.5)
    for x in (43,57):
        z+=D('EDF5FF',x,64,4.6)+D('121929',x,65,3.3)+D('FFFFFF',x-1,63,1.45)
    return z

@change(3139,3139,'Campanilla de vidrio con borde elíptico, badajo, hilo y tira de papel ondulada')
def chime(i,k,a):
    z=layers(
        ('343A62','M46 15C36 -4 64 -4 54 15H51C60 -1 40 -1 49 15Z'),
        ('226692','M17 48C12 -3 87 -5 83 48C81 64 21 65 17 48Z'),
        ('60C6EB','M19 48C17 -1 84 1 81 48Q52 58 19 48Z'),
        ('A6F0FB','M21 45C18 12 62 -2 73 27C65 13 33 19 35 47Z'))
    z+=D('256F94',50,48,33,10.6)+D('274569',50,49,29.8,7)
    z+=P('97F6FF','M18 45Q26 36 57 39Q32 39 18 48Z M20 51Q45 61 80 50C71 60 30 61 20 51Z')
    z+=P('DE3F52','M38 29Q44 21 52 28Q57 26 58 21Q65 25 60 32Q53 41 43 35L37 38L39 32L32 27Z')
    z+=D('FFFFFF',49,29,1.9)+D('402034',49,29,1)
    z+=P('FFFFFF','M24 37Q25 19 41 16Q31 20 28 35Z M60 15Q71 18 75 29Q68 18 60 15Z')
    z+=P('92354A','M48 44H52Q52 65 61 76L57 79Q47 66 48 44Z')
    z+=D('F07544',50,54,4.8,6)+D('FFD56C',49,52,2)
    z+=layers(('A52951','M42 66Q55 67 64 61Q63 78 80 90L56 100Q43 89 42 66Z'),
          ('FA5067','M44 68Q54 69 62 64Q63 79 77 89L56 98Q46 85 44 68Z'),
          ('FF8C96','M44 68L51 68Q52 83 69 92L56 98Q46 85 44 68Z'),
          ('FFE4B6','M55 69L59 68L63 79L60 79Z M61 81L64 80L69 86L66 87Z'))
    return z

@change(3254,3254,'Cuentas individuales con brillo y sombra, cordón visible y borla de seda')
def beads(i,k,a):
    from math import tau,cos,sin
    z=P('813A20','M17 42C17 -9 83 -9 83 42C83 94 17 94 17 42Z M20 42C20 89 80 89 80 42C80 -4 20 -4 20 42Z')
    for j in range(18):
        theta=tau*j/18
        x=50+32*sin(theta)
        y=42+36*cos(theta)
        z+=D('8E3F24',x,y,6.6,6.6)+D('CC6829' if j%3 else 'F29830',x,y-.45,5.6)
        z+=D('FFBB62',x-1,y-2,3.8,2.7)+D('FFF0BB',x-2,y-2.8,1.55,1.15)
    z+=layers(('9E234A','M47 80Q43 83 47 87L40 98Q50 102 60 98L53 87C58 82 53 79 53 79Z'),
              ('F5335A','M48 81L53 81L52 88L58 97L44 97L49 87Z'),('FFC353','M46 84H54V87H46Z M49 89L47 98H49Z M52 89V98L54 97Z'))
    return z

@change(3521,3525,'Más contraste entre el texto y la flecha en fondos oscuros y claros')
def arrow(i,k,a):
    from math import tau, cos, sin
    n=(len(a)-4 if i==3523 else len(a))//5
    main=[('536684',d,t) for c,d,t in a[4*n:5*n]]
    border=[('ABBFD7',d,t) for c,d,t in main]
    z=[]
    for j in range(12):
        z+=T(border,50+1.24*cos(tau*j/12),50+1.24*sin(tau*j/12))
    z+=main
    if i==3523:
        z+=[('ABBFD7' if c=='ACBDD1' else '536684',d,t) for c,d,t in a[-4:]]
    return z

@change(3598,3598,'Puntas curvadas y reflejos continuos en las tres púas del tridente')
def trident(i,k,a):
    z=layers(
      ('A15015','M50 0L64 26L56 22L56 52Q65 51 74 45L78 30L68 30L90 10L98 39L90 35Q88 57 82 59L56 69L55 93Q50 104 45 93L44 69L18 59Q12 57 10 35L2 39L10 10L32 30L22 30L26 45Q35 51 44 52L44 22L36 26Z'),
      ('F9AF20','M50 3L60 23L54 20L54 55Q71 51 76 46L80 28L72 28L89 14L96 36L88 32Q86 55 81 57L54 67L53 92Q50 99 47 92L46 67L19 57Q14 53 12 32L4 36L11 14L28 28L20 28L24 46Q33 54 46 55L46 20L40 23Z'),
      ('FFE576','M50 4V92L47 90V65L21 56Q17 54 13 30L6 34L11 16L18 46Q19 52 46 59L47 20L40 22Z M73 27L89 15L82 39L78 50L60 56Q78 49 80 28Z'),
      ('FFF6C1','M49 10V53H47Z M17 44L12 24Q14 43 17 44Z M83 26L88 18L83 36Z'))
    return z

@change(3887,3887,'La cruz del cantón de Niue incorpora las cuatro estrellas pequeñas alrededor de la central')
def niue(i,k,a):
    z=a[:]
    for x,y in [(15,33),(39,33),(27,22),(27,44)]:
        z+=star('FFE466',x,y,3.05,5,.44)
    return z

