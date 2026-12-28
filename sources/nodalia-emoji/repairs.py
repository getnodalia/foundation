# SPDX-License-Identifier: OFL-1.1
"""Optical corrections on the 100-unit grid. Keep geometry independent of tone."""
from art import layer as P, dot as D, stroke as L, box as B, put as T, star, mix, shade
from art import skins, gold, snow, teal, red, hair, plum, blue, mist, heart, ink
from signature import dots as S, paths as spec, sparkle
from scene_symbols import curve
from inventory import rows,tones
from math import sin,cos,pi

fixes={}
notes={}
def add(k,title,layers):
    assert k not in fixes and layers
    fixes[k]=layers
    notes[k]=title

navy='34425E'; shadow='4A5874'; steel='8098B7'; pearl='DBEBF6'
sea='299BAE'; leaf='51AC46'; pine='1C7248'; yellow='FFCA3E'; amber='EE8129'
walnut='693F34'; tan='BD7844'; cream='FFEDC4'; coral='F55D59'; wine='A5294E'

def loop(c,x,y,rx,ry,r,h):
    return P(c,f'M{x-rx} {y}a{rx} {ry} 0 1 1 {rx*2} 0a{rx} {ry} 0 1 1 {-rx*2} 0Z M{x-r} {y}a{r} {h} 0 1 0 {2*r} 0a{r} {h} 0 1 0 {-2*r} 0Z')
def both(a):
    return a+T(a,mirror=True)

def miniature(p,c,kiss=False):
    """Hair, ears, cheeks and expression for heads drawn below 60% scale."""
    tone=shade(c,.29)
    girl=p in '👩👧'
    child=p in '🧒👧👦'
    locks='503448' if not child else '613D37'
    a=B(locks,9,7,82,73,28) if girl else []
    if p=='👧':a+=D(locks,13,35,13)+D(locks,87,35,13)
    a+=D(tone,50,45,35,37)+D(tone,14,47,8,11)+D(tone,86,47,8,11)
    a+=P(c,'M16 40C16 -5 85 -5 84 40L82 57Q74 78 50 79Q27 78 18 57Z')
    if girl:
        fringe='M14 48Q3 4 49 4Q91 3 86 51Q68 41 59 20Q49 36 22 37L17 49Z'
    elif p in '👨👦':
        fringe='M15 47Q3 3 40 7L69 1L66 8Q90 9 84 46L73 28Q55 34 27 26L20 45Z'
    else:
        fringe='M16 47C5 8 34 -5 65 6Q78 10 87 5Q91 19 82 25Q86 35 84 47Q78 43 72 26Q44 39 29 24Q22 40 16 47Z'
    a+=P(locks,fringe)
    a+=P('996F70','M20 27Q25 9 53 11L39 16L45 16Z M68 16Q80 16 81 30Z')
    dark='261826'
    if kiss:
        a+=both(P(dark,'M25 42Q35 51 44 42Q40 59 25 46Z'))
        a+=P(dark,'M44 58Q65 54 57 64Q64 73 43 70Q56 65 47 64Q55 61 44 58Z')
    else:
        a+=D(dark,35,46,5.5,7)+D(dark,65,46,5.5,7)
        a+=P(dark,'M35 60Q50 70 65 60Q53 81 35 60Z')
        a+=D('FFF6EB',33,44,2.1)+D('FFF6EB',63,44,2.1)
    if child:a+=D(mix(c,red,.41),27,56,6,3)+D(mix(c,red,.41),73,56,6,3)
    return a

def couple(pair,colors,kiss,love):
    l,r=colors[0],colors[-1]
    if love:
        a=both(P(shadow,'M2 91Q2 68 27 68Q47 68 51 92Z'))
        a+=P(teal,'M3 88Q3 67 25 67Q46 67 51 89Z')
        a+=P(plum,'M97 88Q97 67 75 67Q54 67 49 89Z')
        a+=T(miniature(pair[0],l,kiss),26,56,.555,10 if kiss else 3)
        a+=T(miniature(pair[1],r,kiss),74,56,.555,-10 if kiss else -3,True)
        a+=T(heart(),50,17,.385)
        if kiss:
            a+=T(heart(),50,66,.153)
        return a
    # Leave an open arch between arms. Hands meet below the two shoulders.
    a=both(P('4A6386','M12 63Q23 60 37 63Q39 72 38 93H29L26 78Q25 74 24 79L21 93H11Q10 76 12 63Z'))
    a+=both(P('8299B0','M10 89Q16 88 21 90L21 96Q6 98 4 95Q3 92 10 89Z M29 90Q33 88 39 89Q45 92 43 96Q36 98 29 96Z'))
    for i,(p,c,kit) in enumerate(zip(pair,(l,r),(teal,plum))):
        body=L(c,7,(14,47),(6,68))+L(c,7,(35,48),(42,61),(49,66))
        body+=P(kit,'M6 53Q8 38 24 38Q39 38 44 53Q43 56 37 57L36 67Q23 70 12 67L13 57Q7 56 6 53Z')
        body+=P(mix(kit,snow,.36),'M10 50Q14 38 34 41Q24 54 17 45L15 51Z')
        body+=T(miniature(p,c),24,24,.485)
        a+=T(body,mirror=bool(i))
    return a+D(shade(l),49,67,7,6)+D(l,48,66,6,5)+L(r,6,(56,63),(50,69))+D(mix(r,snow,.42),51,66,2.5,1.3)

def sauna(gender,c,style):
    from art import portrait
    a=T(portrait(gender,c,mood='relax',shirt=style),50,55,.87)
    a+=P('77B1CE','M14 28Q9 12 35 6Q53 -1 75 10L87 24Q89 40 77 41Q51 26 21 42Z')
    a+=P('C2E8ED','M14 29Q13 10 39 6Q69 0 84 23L80 35Q42 22 17 38Z')
    a+=P(snow,'M15 28Q12 10 44 6L64 9Q29 11 15 28ZM20 33Q50 11 75 15Q62 20 50 31Z')
    a+=P('73B1C6','M24 33Q40 24 63 22L49 30Q38 28 24 33Z')
    a+=P(pearl,'M13 94L27 79Q50 96 73 79L87 94Q54 100 13 94Z')
    a+=both(P('78CEE5','M8 73C-6 59 13 54 6 40C24 53 2 61 8 73Z'))
    return a

# Dotted contour needs a light keyline under the expression on dark paper.
add('🫥','Cara con línea de puntos',
    sum((T(B('E8A637',45,4,10,5,2.5),angle=i*18) for i in range(20)),[])
    +S(cream,(33,42,8,10),(67,42,8,10))+B(cream,32,63,36,10,5)
    +S('45273A',(33,42,5.8,8),(67,42,5.8,8))+B('45273A',34,65,32,6,3)
    +S(snow,(31,39,2),(65,39,2)))
add('🗨','Bocadillo de diálogo',P(shadow,'M9 96L20 74C-15 48 10 6 49 6C110 5 113 85 51 85L37 84Z')+
    P(pearl,'M13 89L24 72C-10 48 14 9 49 9C105 9 109 81 49 81L35 79Z')+
    P(snow,'M10 47C10 9 74 1 85 34Q45 13 10 47Z'))
add('🗯','Bocadillo de enfado',P(shadow,'M7 64L13 50L1 39L18 33L14 12L33 17L45 2L58 17L79 8L80 27L98 31L89 47L99 60L81 66L94 97L61 80L49 92L38 78L15 84L18 68Z')+
    P('EFF4FA','M13 61L19 48L9 40L23 36L20 18L35 23L45 9L56 22L75 15L75 30L91 34L84 47L92 57L76 63L86 87L60 74L49 85L39 73L21 78L24 65Z')+
    P(snow,'M26 30L38 30L45 16L52 28L69 23L69 35L27 52Z'))
add('💭','Pensamiento',S('8195AF',(12,88,7),(26,74,9),(22,46,20),(43,32,26),(67,36,23),(79,49,19),(53,49,25))+
    S('F5FAFF',(12,87,5),(26,73,6),(22,45,17),(43,31,23),(67,35,20),(79,48,16),(53,48,22))+
    P('CDDFEE','M30 55Q59 69 89 47Q89 62 70 60Q49 78 30 55Z'))


# Palm up needs a curved palm edge and a turned thumb. A push exposes the wrist.
def gesture_profile(p,c):
    from hands import palette
    b,l,n=palette(c)
    if p=='🫴':
        a=P(b,'M4 57L31 43Q53 28 70 40L93 27Q102 27 96 39L90 47Q99 49 90 58Q76 73 54 75L18 92Z')
        a+=P(c,'M4 56L31 43Q53 28 70 42L93 28Q100 30 88 43L68 58L93 48Q103 54 76 65L51 72L18 88Z')
        a+=P(l,'M6 57L44 39L36 47L12 63ZM64 52L92 31Q77 49 64 52Z')
        a+=P(b,'M68 58Q76 43 90 41L91 46ZM55 66Q65 58 79 56L64 63ZM30 65Q26 57 34 48Q29 59 35 65Z')
        a+=P(b,'M29 47Q33 41 36 29L39 15C49 6 55 27 48 36Q72 31 77 41Q80 52 63 54L41 58Z')
        a+=P(c,'M22 51Q36 42 38 23Q39 9 46 16Q51 22 45 38L67 37Q83 40 70 49L40 57L31 66Z')
        a+=P(l,'M34 45Q39 37 40 19Q47 15 43 29Z M47 41Q65 36 72 42L48 45Z')
        return a+D(n,43,21,3,5)+D(n,70,43,5,4)
    if p=='🫳':
        a=P(b,'M4 13L27 17Q48 15 62 25L93 49Q100 60 90 62L82 57Q89 71 77 73Q76 83 65 82L58 80Q49 91 40 77L32 62L26 47L2 42Z')
        a+=P(c,'M4 13L28 18Q44 15 61 26L92 49Q100 58 90 59L66 43L83 62Q85 72 76 69L55 52L72 72Q76 82 66 78L46 58L57 75Q56 85 48 80L34 62L25 44L3 40Z')
        a+=P(b,'M27 50Q17 65 8 63Q0 57 12 51L19 39L31 39Z')
        a+=P(c,'M27 43Q14 65 7 59L19 39L21 30L42 34Z')
        a+=P(l,'M9 18Q47 15 61 29Q39 21 9 23Z M37 26L75 51Q55 30 37 26Z')
        return a+S(n,(90,54,4,3),(79,65,4,3),(68,75,4,3),(52,76,3,3))+P(b,'M32 44L47 57L38 44ZM42 39L56 51L47 39ZM52 34L67 43L58 34Z')
    if p in '🫷🫸':
        a=P(b,'M4 58L27 55Q34 51 35 40L42 15Q49 3 55 14Q65 -3 70 11Q82 5 82 20Q97 16 92 32L81 69Q78 83 64 88L5 92Z')
        a+=P(c,'M4 57L27 55L36 46L43 16Q52 4 52 18L47 39L56 11Q65 -1 67 11L58 43L70 12Q83 5 79 21L69 48L82 23Q94 15 89 32L78 69Q71 85 60 84L4 88Z')
        a+=P(l,'M7 60L36 53L40 37L43 51L37 60L8 65Z M59 32L64 13L60 13L56 33Z M72 38L76 20L73 20L68 38Z')
        a+=P(b,'M31 68Q65 60 68 83L63 83Q58 67 31 68Z M21 60L21 82Q17 76 21 60Z')
        a+=P(b,'M31 55C20 39 15 18 30 26L47 47Q60 51 61 66Z')
        a+=P(c,'M29 61C28 42 15 28 27 28Q37 35 42 48Q57 55 56 73Z')
        a+=P(l,'M29 54L24 32Q28 29 33 46Z')
        return T(a+S(n,(27,34,4,5),(48,18,3,5),(62,12,3,5),(75,17,3,5),(86,29,3,4)),mirror=p=='🫷')
    return None

from art import orb,eyes,lips
from handforms import open_hand as spread
add('😱','Grito de miedo',orb(gold)+P('4285DB','M5 42C12 -9 88 -10 95 43Q75 32 50 46Q21 32 5 42Z')+
    P('84DDE9','M16 25Q31 3 63 10Q30 11 16 25Z')+
    S('F9FFFF',(31,41,12,16),(69,41,12,16))+D('78313B',50,70,12,19)+D('421E36',50,70,9,16)+D('E75465',50,82,6,3)+
    both(T(spread('✋',gold),19,72,.42,-15)))
add('🤡','Payaso',S('B51C42',(16,45,15,28),(84,45,15,28))+S(red,(15,35,15),(85,35,15),(13,56,12),(87,56,12))+
    D('AEB6CE',50,49,39,45)+D('FFF6F0',50,47,38,44)+both(P('3385BF','M20 38Q28 16 41 26L33 27Z M27 47L38 51L29 58Z'))+
    S('39293B',(34,39,5,7),(66,39,5,7))+S(snow,(32,37,2),(64,37,2))+
    P('BE2143','M22 60Q23 54 31 59Q49 75 69 59Q79 55 78 62Q68 83 50 84Q31 83 22 60Z')+
    P(snow,'M32 65Q48 75 68 65Q56 82 32 65Z')+D(wine,50,51,13)+D(red,50,49,12)+D('FFBBA6',46,44,4,3))
add('🥳','Cara de fiesta',T(orb(gold)+eyes('shut')+D('833438',50,69,8,7),44,56,.86,-9)+
    P('7838B8','M45 25L83 1L83 42Z')+P('BF7DF7','M44 25L83 2L73 28Z')+P(yellow,'M57 18L67 12L75 36L64 32Z')+D(red,83,6,6)+
    L('1B6E86',9,(49,71),(80,83),(90,72))+L('2DD7C3',6,(49,69),(81,80),(89,71))+L('F53E67',5,(88,72),(92,77))+
    star(red,9,23,9,5)+star(sea,89,52,9,4)+B(yellow,24,7,5,10)+L(plum,4,(6,73),(3,81)))
add('❤‍🔥','Corazón en llamas',
    P('E94A1E','M48 98Q-6 79 5 27Q14 44 24 43Q17 24 40 2Q37 19 54 27Q72 20 72 5Q91 22 83 43L96 33Q101 76 48 98Z')+
    P('FFA91A','M49 97Q9 75 11 46L26 54Q31 26 37 23L52 43L73 25L79 54L91 44Q86 82 49 97Z')+
    P('FFE869','M48 94L15 58L35 61L39 32L52 51L73 37L70 58L87 56Z')+T(heart(),50,65,.68))
add('🦾','Brazo mecánico',P(shadow,'M7 72L20 21L40 25L33 58Q54 28 88 53L96 71L76 88H22Z')+
    P(pearl,'M11 70L23 24L37 28L27 64L47 51Q82 32 91 70L73 82H25Z')+
    P(steel,'M31 74L72 69L85 59L90 71L73 83H23Z M12 56L16 43L29 47L26 56Z')+
    P(navy,'M17 25L21 11L42 6L58 16L55 33L42 39L32 32Z')+P(pearl,'M20 22L24 13L41 10L55 17L50 31L42 35L33 28Z')+
    P(steel,'M30 17L48 21L44 33L38 28L40 24L28 23Z')+
    D(navy,23,71,16)+D(sea,23,71,12)+D(pearl,23,71,7)+D(shadow,23,71,4)+B(navy,52,58,27,6,3)+B('39E2E9',55,59,15,3))


# Animals. Far legs have a separate value, bent hocks and continuous hoof lines.
def eye(x,y,r=3):
    return D('261A29',x,y,r)+D(snow,x-r*.28,y-r*.38,r*.36)
def hooves(c):
    dark=mix(c,'412B35',.39)
    return (P(dark,'M26 51L36 54L41 70L32 92H26L33 71L23 62Z M47 51H56L55 70L50 91H43L46 67Z')
            +P(c,'M13 46H28L20 70L24 92H16L11 72Z M54 47H67L64 68L70 93H62L56 73Z')
            +P(walnut,'M15 88H24L27 94H15Z M27 87H34L36 92H26Z M44 87H51L53 92H43Z M61 88H70L73 94H61Z'))
def steed(c,h,base):
    return (P(walnut,'M17 44Q6 34 6 55L2 72Q9 72 12 60L12 49Z')+hooves(c)
            +P(c,base)+P(mix(c,walnut,.37),'M18 56Q48 62 61 47L66 59Q37 70 18 56Z')
            +P(c,'M50 42Q66 40 66 23Q68 10 84 17L96 23Q101 33 91 35L79 33Q80 49 63 59L52 56Z')
            +P(h,'M60 56Q76 40 74 28Q93 25 97 29Q97 35 89 34L79 33Q78 50 62 58Z')
            +P(c,'M70 24L61 10Q72 9 77 19Z')+P(walnut,'M69 20L65 14L74 19Z M89 31H97L93 36Z')
            +eye(81,22,2.7))
for k,base in [('🐪','M12 52C11 9 38 1 50 31Q59 39 67 34L62 60Q9 71 12 52Z'),
               ('🐫','M12 52C6 26 24 0 34 29C43 4 54 8 60 34L63 60Q7 71 12 52Z')]:
    a=steed('C98140','FFD890',base)
    a+=P('EBAD61','M11 45Q14 17 26 17Q35 15 38 27L57 34L66 27L55 44L38 49Z' if k=='🐪' else 'M12 42Q21 5 34 32Q48 8 56 34L49 42Z')
    add(k,'Camello de dos jorobas' if k=='🐫' else 'Dromedario',a+P(cream,'M14 48Q40 52 57 42Q44 57 14 48Z'))
add('🦌','Ciervo',T(steed('BF743E','FFDCA3','M12 41Q12 30 33 34Q54 41 61 28L65 55Q53 64 38 55Q24 47 15 57Z')+P(cream,'M10 44Q0 41 2 32Q16 32 17 40Z')+S(cream,(25,42,2),(34,46,2),(43,42,2),(20,48,2),(30,51,2))+
    L(walnut,4,(76,17),(60,4),(55,-10))+L(walnut,4,(62,5),(65,-7))+L(walnut,4,(73,14),(80,-7),(89,-13))+L(walnut,3,(78,-2),(75,-12)),50,55,.89))
add('🦙','Llama',hooves('D1B89E')+P('EAD9C0','M11 56Q6 35 23 35H52Q58 35 59 12L65 6L68 16L79 6L78 21L92 28Q95 37 78 35L71 32L67 61Q47 67 19 59Z')+
    S('FDF4DE',(19,40,9),(30,39,9),(45,39,10),(56,36,9),(65,25,11),(64,40,9),(65,52,9),(23,52,8),(39,53,10),(52,54,10),(9,34,6))+
    P(tan,'M59 9L63 20L65 18ZM75 12L72 20L75 20Z M85 28L93 28L90 32Z')+eye(76,25)+L('EC4957',4,(59,38),(71,41))+D(gold,65,46,4))
add('🦒','Jirafa',hooves('E39A37')+P(gold,'M10 49Q8 31 51 35L67 8L81 12L95 20Q101 31 76 25L66 55Q59 68 18 59Z')+
    P(tan,'M45 37L62 8L69 8L54 40L42 45Z M15 44L22 38L29 43L24 51H14Z M30 38L40 37L43 47L33 50Z M39 53L50 47L55 57L46 61Z M55 38L65 38L64 46H54Z M65 21L72 23L68 32L60 30Z M25 54L37 53L34 61H27Z')+
    L(tan,4,(71,13),(69,3))+L(tan,4,(79,14),(80,4))+D(cream,89,22,8,5)+eye(81,16)+L(walnut,3,(15,42),(6,51),(5,63))+D(walnut,5,65,3,5))
add('🐇','Conejo',D(steel,14,66,12)+D(snow,13,64,11)+P('A3B5D0','M13 71Q18 35 52 44Q28 3 48 6Q60 8 66 33Q66 0 78 4Q89 8 78 38Q104 56 76 64L66 75L85 86L80 92H31Q11 91 13 71Z')+
    P('FAFCFA','M16 65Q30 34 57 47L64 38Q36 5 46 7Q56 7 67 36Q70 1 78 5Q85 11 75 40Q99 54 76 61L63 73L79 87H29Q10 86 16 65Z')+
    P('F69BA3','M47 13Q54 15 61 33ZM75 11Q80 21 73 35Z')+P('CBD9EA','M22 70Q39 42 53 65Q59 77 43 82H56L62 88H28Q50 79 46 68Q41 58 22 70Z')+eye(75,47,3.8)+D(wine,87,56,3,2))
add('🦘','Canguro',P('824234','M45 56L66 30L79 32L73 49L84 59L79 62L66 55L54 64L60 88L79 93L52 94L41 66Z')+
    P('C7793D','M1 83Q28 80 37 57Q42 45 58 39L67 22L57 5Q68 4 76 17L84 4L83 20L97 29Q94 38 78 33Q70 59 55 65L40 85L62 94H27L35 69Q17 86 1 83Z')+
    P(cream,'M51 58Q72 43 73 28L80 34Q68 61 51 64Z')+P('DE9858','M42 54Q48 44 59 51Q68 63 43 75Q57 54 42 54Z')+L(tan,6,(63,42),(66,57),(75,64))+D(walnut,76,65,4,3)+eye(81,24)+D(ink,94,30,3))
add('🐿','Ardilla',P(walnut,'M52 67C5 101 -12 23 21 9C64 -7 63 59 29 44Q62 53 52 67Z')+P('CD7838','M47 66Q6 73 4 37C0 13 35 -7 47 20C49 40 28 45 20 24Q15 54 47 55Z')+
    P('F3AD57','M8 41Q6 2 39 16Q12 14 8 41Z')+P(tan,'M42 79Q28 66 54 47L55 24L66 30L79 22L78 38Q99 46 79 56L72 81H85L82 91H41Z')+
    D(cream,66,65,10,16)+D('AB5E34',47,73,16)+D(amber,84,66,8,11)+B(walnut,75,56,18,8,3)+L(tan,6,(64,59),(78,69))+eye(74,42))
add('🦨','Mofeta',P(navy,'M49 53Q-4 58 9 14C44 1 31 36 56 39Q80 33 97 64L85 73L70 69L64 87H54L55 69L34 70L25 87H15L20 54Z')+
    P('53607C','M8 25Q21 1 31 23Q24 38 51 44Q65 39 78 48L95 63Q81 70 70 62Q43 73 21 57Q6 43 8 25Z')+P(snow,'M8 14Q23 3 34 18C47 43 57 31 74 43L88 58Q68 44 58 49Q8 45 8 14Z')+
    P('BAD2DE','M7 25Q14 45 41 48Q10 53 7 25Z')+D(navy,69,46,8)+D(steel,69,46,4)+eye(82,56,3.6)+D(ink,94,64,4,3))
add('🦡','Tejón',P(navy,'M17 44L16 11L39 26Q50 19 61 26L84 11L83 44Q102 70 50 94Q-2 70 17 44Z')+S(steel,(23,28,8),(77,28,8))+
    P('E1E9EB','M12 52Q28 12 50 22Q72 12 88 52Q91 74 50 91Q9 74 12 52Z')+
    both(P(navy,'M24 28Q39 22 47 71L32 77Q2 54 24 28Z')+D(ink,30,49,7)+D(snow,28,47,2.8))+
    D(cream,50,73,20,13)+D(ink,50,69,11,7)+D(steel,47,67,4,2))
add('🐾','Huellas',sum((T(D('42516D',50,60,21,15)+D('42516D',50,52,16)+S('506584',(27,40,6,9),(41,30,7,10),(58,30,7,10),(73,40,6,9)),x,y,1,angle) for x,y,angle in [(26,66,-16),(73,29,18)]),[]))
add('🐞','Mariquita',both(L(navy,5,(42,31),(28,12),(21,10))+D(shadow,21,10,4)+L(shadow,6,(25,38),(12,30),(6,32))+L(shadow,6,(23,55),(6,53))+L(shadow,6,(29,72),(14,79),(13,85)))+
    D(navy,50,30,22,21)+S(pearl,(41,20,3.6),(59,20,3.6))+D(wine,50,60,36,36)+D('F73645',50,57,35,34)+
    P('321E30','M47 24H53L52 91L48 91Z')+both(S('2B253A',(33,41,7),(26,60,6),(37,77,6)))+P('FFA385','M17 53Q21 30 44 29L27 37Z'))
add('🦗','Grillo',L(shadow,2.7,(77,44),(86,16),(96,9))+L(shadow,2.7,(76,43),(66,15),(60,10))+
    L(pine,5,(69,52),(74,75),(88,82))+L(leaf,5,(54,53),(51,77),(58,81))+P(pine,'M2 63L42 39L71 43L78 33L89 40L88 54L59 64Z')+
    P('80BF39','M3 62L42 41L72 44L67 52Z')+P('BADD3C','M5 61L47 43L68 45Z')+D(leaf,81,44,12)+eye(85,40)+
    L('477537',7,(55,57),(37,26),(21,79),(33,81))+L('97CB44',4,(55,56),(37,25),(23,69)))
add('🕷','Araña',both(sum((L('647693',5,(39,47),p,q) for p,q in [((20,24),(24,9)),((13,32),(4,21)),((13,52),(3,72)),((21,67),(18,88))]),[]))+
    D(navy,50,38,23,27)+D('293245',51,38,21,24)+P(red,'M40 23L60 23L50 35L58 46H42L50 35Z')+D(shadow,50,63,18)+D(navy,50,66,16)+S(snow,(44,64,4),(56,64,4))+both(L(steel,4,(43,75),(44,84),(48,86))))


# Botany. A bloom is built from overlapping petal rings, anther and pollen.
def bloom(c,num,far=28,wide=12,mid=amber):
    d=mix(c,'682244',.32)
    light=mix(c,snow,.52)
    petal=P(c,f'M50 51C{50-2*wide} 33 {50-wide} 1 50 {50-far-16}C{50+wide} 1 {50+2*wide} 33 50 51Z')
    petal+=P(light,'M44 28Q40 14 49 10Q44 18 47 29Z')
    petal+=P(d,'M47 22L50 48L54 25L54 40L50 50Z')
    a=sum((T(D(d,50,53-far,wide+1,19),angle=i*360/num) for i in range(num)),[])
    for c0 in (c,light,d):
        a+=sum((T([p for p in petal if p[0]==c0],angle=i*360/num) for i in range(num)),[])
    return a+D(mix(mid,walnut,.38),50,50,17)+D(mid,50,48,15)+S(cream,(46,43,3),(56,46,2.4),(50,53,2.1),(43,51,2))
def sprout(x,y,s,r,c=leaf):
    return T(P(pine,'M13 68Q22 26 88 23Q79 67 13 68Z')+P(c,'M13 68Q22 26 88 23L40 53Z')+
             P('CDE672','M13 68L45 47L44 36L49 45L70 33L50 49L66 48L45 52Z'),x,y,s,r)
add('🥀','Flor marchita',curve('M21 94C39 60 15 -2 58 13C72 17 75 29 73 38',pine,7)+
    curve('M20 92C37 62 12 4 51 10',leaf,3)+sprout(18,58,.55,87)+sprout(43,54,.43,-10)+
    P(pine,'M69 30L83 30L78 37L89 47L65 45L56 52Z')+P(wine,'M74 34C86 33 99 58 75 73L72 63L61 71L60 61L49 63Q44 39 74 34Z')+
    P(red,'M72 36Q87 44 77 63L73 50L61 62L64 47L52 58Q48 37 72 36Z')+
    P('FF9D8F','M54 50Q56 37 72 38L62 42Z')+P(red,'M72 89Q79 77 95 78Q92 94 72 89Z'))
add('🌼','Flor blanca',bloom('FAF8EB',10,29,9,gold))
add('🌸','Flor de cerezo',bloom('FF95BB',5,26,17,'F45787')+S(yellow,(43,47,3),(57,47,3),(50,56,3)))
add('💮','Flor de sello',bloom('FFF9F2',6,27,15,'F13455')+star('FFF6E6',50,49,12,5,.6))
add('🏵','Roseta',bloom('ED7925',10,28,10)+T(bloom(gold,8,28,10,'BD4818'),50,50,.67,23))
add('🌺','Hibisco',sprout(78,83,.57,61)+T(bloom('F92C61',5,27,18,'A11447'),45,54,.88,20)+L(gold,4,(45,54),(70,25))+S('FFE471',(65,22,4),(76,26,4),(72,16,4)))
add('🌻','Girasol',sprout(33,81,.57,56)+sprout(70,80,.54,0)+T(bloom(gold,14,30,8),50,43,.9)+D('693321',50,43,21)+
    S('BB6934',*((50+12*sin(i*pi/4),43+12*cos(i*pi/4),3.7) for i in range(8)))+D('874226',50,43,6))
add('🌹','Rosa',L(pine,6,(51,49),(39,95))+sprout(29,70,.6,63)+sprout(69,64,.61,-8)+P(pine,'M17 37L40 47L82 32L67 54L50 64Z')+
    P('AC153A','M14 20Q21 -1 52 7Q76 0 86 21C84 73 16 72 14 20Z')+
    P('FA324F','M15 20Q44 -1 64 16Q35 18 29 36Z M17 33Q24 52 50 54Q46 27 85 17Q48 15 34 39Z')+
    P('FF8379','M20 17Q39 9 54 13Q34 13 25 22Z M42 37Q64 16 86 21L72 25Q62 24 42 37Z'))
add('💐','Ramo de flores',P(pine,'M8 32L43 92L64 89L96 20L40 49Z')+sprout(69,56,.79,-12)+sprout(26,60,.75,73)+
    T(bloom('A456D7',6),24,32,.48)+T(bloom('FFD336',9),74,32,.51)+T(bloom('FA4774',5),49,21,.48)+T(bloom('FF91C4',6),48,48,.5)+
    P('FFA979','M46 68L60 69L64 97H43Z')+P(wine,'M25 67L51 75L76 65L70 85L50 81L28 87Z')+D(red,50,78,8))
add('🌵','Cactus',L(pine,20,(47,86),(47,14))+L(pine,17,(46,66),(23,63),(15,53),(15,40))+L(pine,18,(48,54),(74,51),(82,41),(82,23))+
    L(leaf,15,(45,86),(45,14))+L(leaf,12,(46,63),(23,60),(14,51),(14,40))+L(leaf,13,(46,51),(73,48),(80,40),(80,23))+
    L('AADE52',4,(43,14),(43,80))+P(cream,'M49 32L56 25L52 33L58 35ZM7 42L2 36L10 40ZM82 33L92 29L84 36ZM41 53L32 46L41 49ZM48 73L56 68L51 75Z')+T(bloom(red,5),48,11,.27))
add('🌾','Espiga de arroz',curve('M22 95C23 56 24 9 64 22',pine,4)+P(leaf,'M24 91Q26 48 62 42Q28 68 24 91ZM22 81Q20 57 3 39Q22 44 22 81Z')+
    sum((T(P('C68024','M50 72Q23 50 50 24Q73 48 50 72Z')+P(gold,'M47 68Q31 45 50 24Q60 51 47 68Z')+L(yellow,2,(50,65),(56,83)),x,y,.45,r) for x,y,r in [(40,22,19),(51,13,51),(55,32,8),(68,19,80),(70,40,2),(84,32,92),(82,54,-7)]),[]))
add('🌿','Rama de hojas',curve('M12 93C44 61 48 45 82 12',pine,5)+sprout(20,54,.66,99)+sprout(43,31,.6,103)+sprout(74,21,.68,-12)+sprout(67,51,.7,24)+sprout(45,76,.6,38))
for k,count in [('☘',3),('🍀',4)]:
    a=curve('M45 45C55 63 44 82 61 95',pine,5)
    petal=P(pine,'M50 48Q9 24 31 8Q43 1 50 11Q69 -7 75 19Q76 35 50 48Z')+P('75C835','M50 46Q8 15 36 7Q48 5 50 18Z')+P('B7E959','M46 40L27 17L45 30Z')
    for i in range(count):a+=T(petal,50,45,.93,360*i/count+(0 if count==3 else 37))
    add(k,'Trébol' if count==3 else 'Trébol de cuatro hojas',a+D('C3DE48',50,45,5))
def autumn(c):
    return P(mix(c,walnut,.38),'M18 77L23 61L14 64L24 45L18 47Q28 16 80 7L78 36L85 28L74 57L82 52Q64 86 18 77Z')+P(c,'M18 77L23 61L14 64L24 45L18 47Q28 16 80 7Q68 55 18 77Z')+P(cream,'M9 96L30 60L30 37L34 56L47 44L49 24L52 40L72 14L52 47L70 43L46 53L35 64L56 62L30 69Z')
add('🍂','Hojas caídas',T(autumn('DF6231'),30,46,.76,-63)+T(autumn('FFB034'),68,62,.73,3))
add('🍃','Hojas al viento',curve('M2 41C7 17 54 34 58 9',steel,4)+curve('M36 94C55 75 90 91 96 63',steel,4)+T(autumn('65B842'),35,55,.69,5)+T(autumn('ABCF32'),72,33,.52,79))
for k,count in [('🪹',0),('🪺',3)]:
    nest=D(walnut,50,57,45,26)+D('49302D',50,52,43,17)
    if count:nest+=T(D('89C6DB',50,46,15,22),35,43,1,-17)+D(cream,62,35,15,23)+D(pearl,52,51,16,21)
    nest+=P(tan,'M4 51Q41 71 95 50L88 71Q61 94 20 80Z')+P(walnut,'M1 53Q38 77 90 81Q32 82 1 53Z M16 90Q78 65 96 53Q71 77 16 90Z')+P('E7AE63','M4 50L76 68L46 67ZM26 79L93 59L62 72Z M18 66L61 83L36 79Z')
    add(k,'Nido con huevos' if count else 'Nido vacío',nest)


# Distinctive architecture and vehicles
a=B(shadow,10,31,80,56,2)+B(steel,14,35,72,48,1)
for x in (13,34,55,76):
    a+=B(pearl,x,39,11,40,1)+B(snow,x,40,4,36,1)+B(cream,x-2,36,15,7,2)+B(pearl,x-2,76,15,6,1)
add('🏦','Banco',a+P(navy,'M3 31L50 5L97 31V37H3Z')+P(steel,'M13 30L50 10L87 30Z')+B(pearl,4,32,92,5,1)+D(amber,50,24,14)+D(yellow,50,22,12)+L(walnut,3,(54,17),(46,17),(46,21),(54,23),(54,27),(46,27))+L(walnut,2,(50,14),(50,30))+B(steel,7,81,86,8,2)+B(pearl,3,87,94,6,2))
a=L(tan,5,(50,3),(50,19))+L(tan,5,(44,9),(56,9))+B(tan,35,34,30,34,2)+B(cream,38,34,21,30,1)+P(wine,'M29 36L50 14L71 36Z')+P(coral,'M33 33L50 14L53 33Z')+B(walnut,45,38,10,14,5)+D(yellow,50,46,3)
a+=P(tan,'M14 68L50 44L86 68V94H14Z')+P(cream,'M19 66L50 46L78 66V92H19Z')+L(wine,7,(8,69),(50,43),(92,69))+L(coral,3,(8,67),(50,41),(90,65))
a+=D(walnut,50,60,8)+D(sea,50,60,6)+sparkle(50,60,7)+both(B(walnut,23,70,10,16,5)+B(sea,25,72,6,12,3))+B(tan,37,70,26,29,13)+B(walnut,40,73,20,27,10)+L(tan,2,(50,74),(50,94))+B(steel,12,92,76,5,2)
add('⛪','Iglesia',a)
for emergency in (False,True):
    paint=red if emergency else pearl
    a=B(navy,6,58,89,20,4)+B(paint,36,27,60,44,5)+P(paint,'M4 68V51L16 34Q18 32 22 32H38V69Z')+P(navy,'M8 52L19 36H32V52Z')+P('7DD0E7','M12 50L20 38H29V50Z')+P(snow,'M16 50L23 38H27L20 50Z')
    a+=B(blue,20,24,12,8,3)+B('78EDFF',22,25,4,5,1)+B(wine,19,30,15,3,1)+B(red,35,21,11,7,2)+B(coral,37,22,4,4,1)+B(navy,26,55,6,3,1)+B(yellow,4,57,7,6,1)+B(steel,1,67,13,6,2)
    if emergency:
        a+=B(wine,39,31,56,37,3)+B(steel,42,35,22,30,1)+sum((B(pearl,42,y,22,3,1) for y in range(37,65,6)),[])+D(navy,80,49,13)+loop(cream,80,49,11,11,8,8)+loop(yellow,80,49,6,6,3,3)+L(yellow,3,(90,49),(90,63),(86,63))
        a+=sum((L(steel,3,(x,13),(x,24)) for x in range(49,92,8)),[])+B(navy,44,11,50,4,1)+B(steel,42,22,53,4,1)+B(snow,44,12,49,1.4,0)+B(cream,6,60,31,4,1)
    else:
        a+=B(snow,39,29,54,30,2)+B(coral,5,61,91,5,1)+B(red,62,32,9,24,1)+B(red,54,40,25,9,1)+B(blue,42,33,8,14,2)
    for x in [22,77]:
        a+=D(navy,x,73,12)+D(steel,x,73,7)+D(pearl,x-1,72,4)
    add('🚒' if emergency else '🚑','Coche de bomberos' if emergency else 'Ambulancia',a)
a=L(steel,6,(20,67),(16,78),(82,78),(82,72))+B(coral,7,74,13,11,4)
for x in (34,72):a+=D(wine,x,83,12)+D(coral,x,81,10)+D(cream,x,82,5)+D(navy,x,82,2)
a+=P(wine,'M13 70Q10 51 24 48Q40 44 45 12H84V73H60L57 69Z')+P('24ACAD','M14 64Q14 52 27 50Q44 44 47 12H81V65Z')+B(navy,43,9,41,12,5)+B('72DED8',44,9,37,7,3)+P(cream,'M15 61Q33 60 41 48L48 62H80V68H15Z')+P(blue,'M57 55L65 24H77L68 55Z')+star(yellow,69,41,10,5,.5)
for x,y in [(46,26),(43,34),(39,42),(33,49)]:a+=L(snow,4,(x-3,y),(x+8,y+3))+D(navy,x+9,y+3,2)
add('🛼','Patín de ruedas',a)
wake=P('32A5CD','M1 82Q13 75 26 81T51 81T76 81T99 80Q89 95 71 89T44 90T19 88Z')+P('96F0EA','M6 82Q14 77 25 81T48 82Q39 87 27 84T6 82Z')
a=P(navy,'M26 56L47 33H61L73 56Z')+P('72CBE8','M33 54L48 37H56L64 54Z')+B(wine,76,43,14,18,3)+P(steel,'M2 57L95 48L85 80H36Q15 72 2 57Z')+P(pearl,'M3 54L95 48L87 66L19 68Z')+P(red,'M10 62L92 53L88 61L19 68Z')+P(navy,'M21 70L88 64L85 78H36Z')+L(coral,4,(25,34),(7,37))+L(steel,3,(18,43),(5,45))
add('🚤','Lancha rápida',a+wake)
for k,label in [('🛳','Buque de pasajeros'),('⛴','Transbordador'),('🛥','Yate a motor'),('🚢','Barco')]:
    a=L(navy,3,(48,17),(48,41))+P(coral,'M49 16L64 20L49 25Z')
    if k=='🚢':
        a+=both(B(red,26,22,13,26,1)+B(navy,26,21,13,7,1))+B(steel,19,37,62,24,3)+B(pearl,21,38,58,18,1)+B(cream,27,31,46,7,2)
        a+=sum((B(blue,x,41,7,6,1) for x in range(24,78,11)),[])+P(navy,'M8 62L50 48L92 62L77 84H23Z')+P('486898','M9 62L50 48V85H23Z')+P(red,'M18 76L50 67L82 76L77 84H23Z')+both(D(cream,34,62,3))
    else:
        if k=='🛥':
            a+=P(steel,'M21 63L49 32H74L86 61Z')+P(snow,'M18 63L47 31H69L83 61Z')+P(blue,'M34 50L49 35H58L52 50Z M57 50L63 35H67L74 50Z')+L(navy,3,(43,30),(78,30))
        else:
            a+=B(red,63,20,14,21,2)+B(navy,63,20,14,6,1)
            for x,y,w in ([(30,26,29),(18,37,65),(12,48,77)] if k=='🛳' else [(25,33,50),(15,45,70)]):
                a+=B(pearl,x,y,w,13,2)+B(steel,x-2,y,w+4,3,1)+sum((B(blue,t,y+5,5,5,1) for t in range(x+4,x+w-5,9)),[])
            if k=='⛴':a+=B(navy,15,47,70,15,1)+sum((B(cream,t,47,5,14,1) for t in range(15,86,16)),[])+L(steel,4,(18,61),(3,50))
        a+=P(sea if k=='⛴' else navy,'M2 55L94 59L86 80H25Q13 76 2 55Z')+P(pearl if k=='🛥' else coral,'M4 56L94 59L93 64L10 62Z')+sum((D(cream,t,70,3) for t in range(27,83,12)),[])
        if k=='⛴':a+=loop(red,66,54,9,9,4,4)+B(snow,63,45,6,5,1)+B(snow,63,58,6,5,1)
    add(k,label,a+wake)
add('💺','Asiento',B(navy,31,72,38,19,4)+B(steel,21,87,58,7,3)+B(navy,18,7,64,70,15)+B(blue,21,8,58,60,12)+B(sea,28,14,44,45,10)+B(steel,29,9,42,21,6)+B(pearl,29,8,42,17,5)+B(blue,13,59,74,23,8)+B('65C5E5',18,59,64,15,7)+L(navy,6,(24,53),(48,65),(75,54))+B(cream,41,59,15,10,2)+B(coral,44,61,9,5,1)+both(B(navy,6,47,15,28,5)+B(steel,6,46,15,13,4)+B(pearl,7,46,12,6,3)))
add('🛎','Timbre de recepción',B(walnut,4,75,92,14,6)+B(navy,8,70,84,12,4)+B(tan,12,78,76,4,2)+B(walnut,46,18,8,21,2)+B(amber,36,12,28,11,5)+B(yellow,36,12,25,7,3)+P(tan,'M10 71Q11 28 50 28Q89 28 90 71Z')+P(amber,'M11 68Q11 28 50 28Q85 28 85 68Z')+P(yellow,'M12 64Q16 28 51 28Q72 31 73 64Z')+P(cream,'M20 56Q24 35 46 33Q31 40 29 56Z')+B(tan,6,64,88,9,4)+B(yellow,6,64,86,5,2)+sparkle(79,24,12))


# Festival greenery and small ornaments
a=L(pine,6,(28,95),(41,47),(53,8))+L(leaf,3,(29,93),(43,46),(54,8))+L(pine,4,(42,49),(67,32),(89,31))+L(pine,4,(35,71),(22,49),(16,24))
for x,y,t in [(54,16,-24),(50,26,-100),(72,32,14),(65,31,-31),(26,54,-75),(20,38,-30),(40,53,-110),(40,58,50),(88,31,90)]:
    a+=T(P(leaf,'M50 50Q39 34 50 18Q57 33 50 50Z')+P(pine,'M50 50Q46 30 50 18Q59 35 50 50Z'),x,y,.9,t)
for x,y,c,t in [(24,29,coral,14),(57,46,yellow,9),(80,34,blue,-12),(40,64,'E6659E',-6)]:
    a+=T(L(tan,1.8,(50,50),(50,61))+B(c,43,59,14,30,1)+D(cream,50,62,1.6)+B(snow,49,66,2,15,1),x,y,.94,t)
add('🎋','Árbol de Tanabata',a)
a=both(P(pine,'M40 78L8 60L19 60L5 45L17 48L12 26L26 40L30 26L42 61Z')+P(leaf,'M34 70L14 54L30 61L20 42Z'))
for x,y in [(50,12),(32,34),(68,27)]:
    a+=B(pine,x-10,y,20,76-y,2)+B(leaf,x-8,y,14,76-y,2)+B('A9CF55',x-6,y,4,70-y,2)+B(pine,x-10,y+16,20,3,1)+T(D(cream,50,50,10,7)+D('AB872A',50,50,6,4),x,y,1,-29)
a+=B(tan,19,65,62,30,4)+sum((B('EDB856',x,66,5,28,2) for x in range(22,79,7)),[])+B(red,18,74,64,6,2)+both(loop(coral,40,74,10,7,6,3)+L(red,4,(50,77),(39,88)))+D(yellow,50,76,6)
for x,y in [(20,56),(77,60)]:a+=S(red,*[(x+6*cos(t*2*pi/5),y+6*sin(t*2*pi/5),5) for t in range(5)])+D(yellow,x,y,4)
add('🎍','Adorno de Año Nuevo',a)
def ticket(c):
    return P(c,'M7 25H93V42C81 42 81 58 93 58V75H7V58C19 58 19 42 7 42Z')+B(cream,19,30,45,40,3)+sum((B(cream,68,y,3,5,1) for y in range(30,72,8)),[])+star(c,41,49,19,5,.47)+B(cream,76,34,4,30,1)
add('🎟','Entradas',T(ticket(plum),49,37,.91,-16)+T(ticket(coral),51,61,.96,12))
add('🏑','Hockey sobre hierba',T(P(navy,'M60 6H71V78C71 104 25 101 25 80C25 66 40 66 42 77Q43 84 54 81Q60 80 60 72Z')+B(steel,60,5,12,43,3)+B(sea,59,4,14,27,3)+sum((L(pearl,2,(60,y),(71,y+4)) for y in (8,15,22)),[])+B(amber,59,42,13,9,2)+P('607B9F','M28 76Q30 94 55 89Q34 102 26 84Z'),50,44,1,32)+D(steel,77,82,11)+D(snow,76,80,10)+D(pearl,80,82,4))
add('🧩','Pieza de puzle',T(P(pine,'M13 24H36C26 -3 67 -3 57 24H79V46C105 34 105 78 79 66V87H56C70 59 24 59 36 87H13V66C41 78 41 34 13 46Z')+P(leaf,'M13 19H37C27 -6 65 -6 55 19H78V43C101 32 102 72 78 61V82H58C65 56 26 54 34 82H13V68C44 77 44 31 13 43Z')+P('AADE79','M16 23H47L23 29L16 39Z M39 13Q39 1 50 6Z'),50,53,.9,18))
a=L(steel,3,(50,2),(50,20))+B(navy,42,10,16,10,3)+D(shadow,50,55,41)
for j in range(8):
    for i in range(8):
        def point(r,s):
            u=(r-4)*pi/8;v=(s-4)*pi/8
            return f'{50+40*cos(v)*sin(u):.3f} {55+40*sin(v):.3f}'
        c=['7292C7','B9E6FB','87C0D9','D7D1FF','92A0DE','DDDFFF','58B5BC','F9FFFF','BF91DC'][(i*3+j*5+i*j)%9]
        a+=P(c,'M'+'L'.join(point(i+r,j+s) for r,s in [(0,.05),(.89,.05),(.89,.92),(0,.92)])+'Z')
add('🪩','Bola de espejos',a+sparkle(76,24,17)+sparkle(28,48,13)+sparkle(59,76,8))
a=P(wine,'M50 3Q84 3 79 43C98 64 87 95 71 96H29C10 95 5 64 21 43Q16 3 50 3Z')+P(red,'M50 3Q82 3 76 43Q91 61 78 85H21Q8 62 24 43Q16 4 50 3Z')+D(yellow,50,32,25)+D(cream,50,32,22)+P(walnut,'M28 31Q28 9 50 10Q72 10 72 31Q58 27 52 17Q48 29 28 31Z')+both(D(ink,41,33,3,4)+D(coral,36,39,4,2))+P(wine,'M44 40Q50 44 56 40Q50 51 44 40Z')+B(wine,14,58,72,4,2)+both(P(pine,'M43 74Q23 77 23 64Q38 62 43 74Z M40 77Q31 88 24 80Q29 73 40 77Z')+P(cream,'M49 55L33 48L34 60Z'))+D(amber,50,55,5)
a+=S(cream,*[(50+9*cos(t*pi/3),73+9*sin(t*pi/3),5) for t in range(6)])+D(yellow,50,73,6)+B(yellow,25,87,50,4,2)
add('🪆','Matrioshka',a)
# Fastenings must be identifiable without relying on colour.
add('👛','Monedero',P(wine,'M23 33H77C101 60 99 90 76 91H24C1 90 0 59 23 33Z')+P('E14376','M26 34H73Q102 80 73 84H27Q0 80 26 34Z')+P('FF8CAA','M17 72Q13 48 32 36Q21 60 28 82Z')+both(P(wine,'M26 63L35 35H41Z')+L(tan,10,(13,45),(26,29),(47,29),(56,18))+L(yellow,6,(13,43),(26,28),(47,28),(56,16))+D(amber,58,16,8)+D(yellow,57,14,7)+D(cream,56,12,3))+D(wine,50,64,8)+D(coral,49,62,6))
add('👜','Bolso de mano',loop(walnut,50,34,25,31,18,23)+P(walnut,'M18 33H82L95 85Q96 94 81 94H19Q4 94 5 85Z')+P(tan,'M19 34H80L87 87H13Z')+P('DE9040','M20 33H80V51Q50 72 20 51Z')+both(B(walnut,25,29,10,59,2)+B(yellow,24,36,12,10,2)+B(walnut,27,38,6,5,1))+B(walnut,43,48,14,20,3)+B(yellow,45,55,10,9,2)+D(walnut,50,59,2))
add('👝','Cartera de mano',B(wine,5,23,90,58,8)+B('D2476D',8,25,84,51,5)+P(wine,'M6 30L50 68L94 30Z')+P('F58AA6','M6 28Q6 21 14 21H86Q94 21 94 28L50 59Z')+L(cream,2,(12,28),(50,55),(88,28))+D(tan,50,56,9)+D(yellow,50,54,8)+D(cream,48,52,3))
def bag(c,side):
    return loop(navy,50,26,20,23,15,17)+P(side,'M17 25H84L94 94H6Z')+P(c,'M17 25H73L80 94H6Z')+P(side,'M11 88H73L79 94H6Z')+D(side,28,37,4)+D(side,61,37,4)+L(cream,4,(28,37),(31,20),(37,13),(51,13),(58,20),(61,37))
add('🛍','Bolsas de compra',T(bag(sea,pine),39,46,.86,-9)+T(bag(coral,wine)+star(cream,44,64,16,5,.55),67,61,.73,10))
add('🎒','Mochila',loop(navy,50,16,15,14,9,8)+both(loop(shadow,24,57,22,32,14,24)+B(navy,6,60,19,28,4)+B(steel,6,62,17,5,2))+B(wine,16,12,68,84,24)+B(red,19,13,62,78,22)+B(wine,24,20,52,63,19)+B(coral,24,24,52,62,18)+B(navy,25,54,50,35,7)+B(red,25,52,50,32,7)+B(wine,26,59,48,4,2)+B(yellow,61,59,5,12,2)+B(yellow,70,30,5,13,2)+P(cream,'M50 29L61 38L50 47L39 38Z')+B(tan,47,35,5,7,1))


add('💄','Pintalabios',T(B(navy,27,59,46,36,4)+B(shadow,30,62,38,30,3)+B(steel,34,65,6,25,2)+P(wine,'M34 50V25Q36 10 54 4Q65 1 66 8V50Z')+P(red,'M34 46V23L58 10V46Z')+T(D('FF8595',50,50,18,6),50,15,1,-32)+B(tan,30,42,40,20,2)+B(yellow,30,42,34,18,2)+B(cream,34,43,8,16,1)+B(yellow,27,61,46,4,1),50,50,1,16))
add('🗳','Urna con papeleta',P(navy,'M7 56L21 36H79L93 56V93H7Z')+P(sea,'M7 56L21 36H79L93 56Z')+B(navy,21,45,58,6,3)+P(steel,'M24 13L69 3L79 48H32Z')+P(snow,'M24 13L66 3L75 48H32Z')+L(pine,6,(39,28),(48,34),(59,16))+B(blue,9,59,82,32,3)+B(pearl,34,66,32,17,2)+L(sea,4,(42,74),(48,79),(58,70)))
a=both(P(steel,'M20 6Q32 5 38 18L64 57L56 63L27 25Z')+P(pearl,'M20 6L34 16L57 51L50 54Z'))
a+=both(L(wine,10,(43,58),(37,63))+loop(wine,26,76,19,19,10,10)+loop(coral,26,74,18,18,11,11)+P(red,'M12 73Q12 60 27 59L20 64Z'))+D(navy,50,50,7)+D(snow,50,49,4)+L(steel,2,(48,51),(52,47))
add('✂','Tijeras',T(a,50,50,1,29))
a=P(steel,'M31 13H69V77C69 103 31 103 31 77Z')+P(pearl,'M35 14H65V77C65 96 35 96 35 77Z')+P(pine,'M35 48Q50 56 65 43V77C65 96 35 96 35 77Z')+P(leaf,'M35 48Q50 56 61 46V75Q61 91 45 89Q35 87 35 77Z')+D('95E152',50,48,15,4)+S(cream,(47,70,4),(56,60,2),(47,35,5),(56,26,3))+B(snow,37,17,4,48,2)+B(steel,25,6,50,13,6)+B(pearl,25,5,50,9,4)+D(navy,50,9,20,3)
add('🧪','Tubo de ensayo',T(a,50,51,1,36))
a=both(L(steel,7,(32,14),(33,41),(50,66))+L(pearl,3,(31,15),(32,41),(49,66)))+B(navy,22,4,56,16,7)+B(sea,21,3,58,11,5)+B(navy,29,33,42,10,4)+B(sea,29,32,42,7,3)+B(steel,45,59,10,33,3)+B(pearl,46,62,4,26,2)+B(navy,42,87,16,10,3)+B(sea,42,87,16,4,1)+S(shadow,(50,68,2),(50,76,2))
add('🩼','Muleta',T(a,50,50,1,35))
a=L(tan,5,(79,24),(79,87))+B(walnut,66,84,26,6,3)+D(yellow,79,34,9)+P(amber,'M68 8H90L99 36H59Z')+P(yellow,'M69 8H84L90 33H60Z')+P(cream,'M72 10L78 10L73 33H65Z')
a+=B(navy,11,75,10,17,2)+B(navy,53,75,10,17,2)+B(navy,7,35,60,50,9)+B(blue,8,35,58,43,8)
for x in [12,38]:a+=B(sea,x,40,24,24,5)+B('5BCBD7',x,59,24,15,5)+D(blue,x+12,49,2)
for x in [2,58]:a+=B(navy,x,54,14,30,5)+B(blue,x,53,14,26,5)+B('5BCBD7',x,53,14,10,4)
add('🛋','Sofá y lámpara',a)
a=loop(walnut,50,47,37,42,30,35)+loop(tan,50,46,36,42,32,38)+D(walnut,50,45,45,11)+P(tan,'M6 45H94L83 91H17Z')
for y in range(4):
    a+=B(walnut,10+y*2,53+9*y,80-y*4,5,1)
    for x in range(5):a+=B('F3B960',13+x*14+(y%2)*7+y,52+9*y,8,8,2)
a+=B(tan,3,39,94,12,5)+B('F5C372',4,39,91,6,3)+B(walnut,15,87,70,6,3)+both(D(walnut,16,45,4)+D(yellow,16,45,2))
add('🧺','Cesta',a)
add('🗿','Moái',P(shadow,'M14 93L24 75L18 60L24 13L64 4L82 17L85 65L74 79L90 93Z')+P(steel,'M22 30L25 14L64 6L66 30L57 61L63 76L47 84L20 76L16 57Z')+P(navy,'M20 31L61 29L55 43L20 43Z M63 48L78 33L68 64Z')+P(pearl,'M19 26L64 23L61 32L44 36L40 53L24 54L32 35L17 32Z')+P(shadow,'M39 54L45 37L52 54L44 58H24L25 54Z')+P(navy,'M20 66L30 61L50 63L49 68L29 66Z')+P(pearl,'M21 71L45 70L32 74Z')+P(steel,'M49 89L73 78L79 89Z'))
add('🛐','Lugar de culto',B('613CAE',5,5,90,90,19)+B('9461DF',6,5,87,85,18)+L(snow,6,(14,45),(50,15),(86,45))+L(snow,5,(19,43),(19,79))+L(snow,5,(81,43),(81,79))+D(snow,59,43,8)+L(snow,10,(50,52),(39,68),(57,76),(34,76))+L(snow,5,(48,54),(58,62),(68,53)))


# Optical treatment of dark silhouettes. Keep internal counters transparent.
SIGNS=set('🔙🔚🔛🔜🔝✖➕➖➗🟰♾〰✔➰➿©®™')
RIM=set('🖤🕳🦇🐜🐾🕷🕋🎱🪄🎮♠♣♟🎴👓🕶🎓🎼🎙🎹📟🎞📷📸📓🖋💣⚫⬛◼◾▪🔳')|{'🐈‍⬛','🐦‍⬛','🏴‍☠'}
def contrast(k,a):
    if k in SIGNS:
        return [('ACBDD1' if c=='8190A9' else '465675' if c in {ink,'262A35'} else c,d,m) for c,d,m in a]
    if len(k)==2 and k[1]==tones[-1] and k[0] in '🫱🫲🫳🫴🫷🫸🫰👈👉🫵👍👊✊👏🫶👐🤝👂':
        # A thin reflected edge highlights the profile without recolouring skin.
        from studio import fit
        edge=[('B37556',d,m) for _,d,m in a]
        return fit(sum((T(edge,50-dx if k[0]=='🫷' else 50+dx,50+dy) for dx,dy in ((-1.6,0),(1.6,0),(0,1.6),(0,-1.6))),[])+a)
    if k not in RIM:return a
    from studio import fit
    edge=[('9CAEC8',d,m) for c,d,m in a if c not in ('75809B','77859D','8190A9')]
    return fit(sum((T(edge,50+dx,50+dy) for dx,dy in ((-2.25,0),(2.25,0),(0,2.25),(0,-2.25))),[])+a)


# Field tests at 16 px. Space each hood apart and give it a lit and a shaded face.
for horiz in (True,False):
    a=B(steel,3,28,94,46,9) if horiz else B(steel,28,3,46,94,9)
    a+=(B(navy,5,30,90,42,7)+B(shadow,8,32,84,7,3) if horiz else B(navy,30,5,42,90,7)+B(shadow,32,8,7,84,3))
    for j,(c,h) in enumerate([(red,'FFAA99'),(yellow,'FFF2A4'),('31BD68','95F987')]):
        x,y=(22+j*28,51) if horiz else (51,22+j*28)
        a+=D(ink,x,y,13)+D(shade(c,.28),x,y+1,11)+D(c,x,y,10)+D(h,x-3,y-3,4,3)
    add('🚥' if horiz else '🚦','Semáforo horizontal' if horiz else 'Semáforo vertical',a)
a=P('432A3D','M6 80L9 37Q50 -11 91 37L94 80Q68 73 50 48Q40 73 6 80Z')
for x,y,t in [(16,60,-34),(84,60,44),(17,40,-23),(81,39,35),(30,28,4),(67,27,-11),(49,24,16),(35,46,17),(64,45,-7),(49,37,35)]:
    a+=D('432A3D',x,y,15)+T(P('825369','M38 52Q37 35 55 39Q68 43 57 54Q64 41 50 42Q43 41 38 52Z'),x,y,.97,t)
add('🦱','Pelo rizado',sum((T([('916D7C',d,m) for _,d,m in a],50+dx,50+dy) for dx,dy in ((0,-1.7),(1.7,0),(-1.7,0),(0,1.7))),[])+a)

