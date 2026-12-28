# SPDX-License-Identifier: OFL-1.1
"""Masters for Nodalia Emoji 0.600."""
from signature import paths, disc, line, rect, mirror, dots, lens, sparkle
from art import *
from contour import eye
from scene_symbols import label
from studio import C

plates={}
def register(k,a):
    assert a and k not in plates
    plates[k]=a

# Eye lines, mouth and prop have separate silhouettes at small sizes.
register('😪',orb(gold)+put(eyes('shut'),48,49,1,7)+dot(mouth,39,71,7,9)+paths("""
5678AB M53 53C65 68 87 49 90 66C94 89 58 92 53 53Z
9FE4FF M55 56C65 67 86 53 88 67C90 86 60 89 55 56Z
E7FCFF M62 63Q81 58 84 66Q79 64 67 67Z
""")+disc("w",81,72,3))
register('🤤',orb(gold)+eyes('shut')+paths("""
572039 M27 60Q48 70 73 58Q71 77 51 79Q32 78 27 60Z
F17D83 M36 73Q47 64 61 74Q50 81 36 73Z
418ADC M56 72Q64 68 69 70Q74 73 70 83C79 98 57 101 60 84Q66 76 56 72Z
85DAFF M58 72Q74 66 68 83C76 95 60 99 62 84Q68 75 58 72Z
""")+disc('w',65,87,1.8,3.8))
register('🤧',orb(gold)+put(eyes("squint"),50,42,.96)+paths("""
A65B29 M13 30Q29 36 40 22Q35 36 13 30Z M60 22Q71 36 87 30Q65 36 60 22Z
9AB3D4 M8 78L47 45L57 47L94 78L67 94L41 87L29 98Z
F5FBFF M10 76L47 44L56 46L91 77L66 90L41 85L28 95Z
C8D9EE M49 50L29 90L40 82L58 86L50 64L66 84L83 79Z
FFFFFF M51 57L68 78L83 76L55 52Z
C87820 M9 76Q21 60 33 60Q45 57 44 66L30 81Q24 91 12 86Z
FFBD35 M9 75Q20 59 34 60Q42 60 41 65L27 80Q17 91 9 75Z
D57B28 M16 79Q24 66 37 63Q27 67 16 82Z
""")+line("a",3,(80,56),(92,59))+line("b",3,(82,50),(88,49)))
register('😭',orb(gold)+mirror(paths("""
753319 M14 33Q24 36 41 23Q42 36 14 33Z
247FC9 M18 45Q28 54 37 47L33 89Q31 98 17 89Z
62D5FF M20 46Q28 55 35 48L31 89Q28 96 19 89Z
E9FFFF M22 52L26 53L24 87L21 82Z
382335 M14 38Q30 49 41 38Q36 56 19 48Z
"""))+disc('d',50,70,13,19)+disc('i',50,81,9,6)+paths('w M42 56Q50 50 58 56L57 61H43Z'))
register('🤥',orb(gold)+eyes('open')+put(lips('slant'),46,55,.8)+paths("""
A76426 M40 53Q41 48 52 49L90 47Q99 49 97 57L93 62L46 61Q39 60 40 53Z
ECAE59 M42 52L91 48L93 59H46Z
FFE5AD M44 52L90 49L87 52L46 54Z
AC6233 M55 53Q73 52 78 57Q59 54 55 57Z M80 49L83 39L86 39L84 49Z
""")+disc('f',92,54,4,6)+disc('j',92,54,2.4,4)+paths('g M83 42Q83 31 95 32Q93 41 83 42Z'))
register('🫡',orb(gold)+eyes('open')+lips('flat')+paths("""
AF591B M49 29Q45 23 54 20L79 13Q85 12 91 21L99 31V56L84 43L77 31L56 33Z
FFB733 M50 27Q48 23 55 21L79 15Q84 13 90 22L98 32V52L86 41L78 29L56 31Z
C16B17 M55 26L78 20L84 23L77 22Z M58 30L80 25L88 31L80 27Z M85 36L95 45L90 36Z
FFEEAD M51 24L80 16L74 20Z
"""))
register('🤐',orb(gold)+eyes('open')+rect("d",21,61,58,11,5)+sum((rect("m",x,62,3,5,1)+rect("m",x+3,66,3,5,1) for x in range(25,70,6)),[])+rect("n",67,59,13,14,4)+rect("s",69,60,10,10,3)+put(rect("d",43,40,14,21,4)+rect("m",45,42,10,17,3)+rect('n',47,48,6,9,2),78,77,.9,-21))
register('🤯',put(orb(gold)+eyes('big')+lips('gasp'),50,63,.74)+paths("""
A52A29 M9 40L28 20L32 32L46 15L55 28L79 13L74 29L94 36L68 41Z
FF6230 M18 38L29 28L37 34L49 22L58 32L76 23L67 35L82 38Z
FFF1A3 M27 38L45 31L54 37L66 30L60 42Z
""")+dots('h',(27,19,12),(69,16,11),(49,13,14),(51,22,10))+dots('o',(48,13,11),(24,17,8),(68,13,9))+dots('u',(43,9,5),(21,15,3),(66,10,4))+sparkle(87,14,7)+star(coral,10,26,6,4))
register('😤',orb(gold)+put(eyes("angry"),50,47,1)+lips("sad")+mirror(paths("""
9BACBF M42 58L24 78L11 77L16 64Z
EFF7FF M43 56L23 73L13 69Z
""")+dots("s",(11,74,9),(22,74,11),(16,66,9))+dots("w",(11,72,8),(22,72,10),(16,65,8))))
# A knife-edge notch should be visible between each of the lobes.
register('♠',paths("""
1F2033 M49 4C40 19 6 36 6 55C6 76 30 80 46 65Q44 82 32 91H68Q56 82 54 65C69 80 94 76 94 55C94 35 60 19 49 4Z
505875 M14 54Q13 42 46 19Q28 40 24 54Q21 65 14 54Z
"""))
register('♣',disc('k',50,27,22)+disc('k',27,56,22)+disc('k',73,56,22)+paths('k M47 38H53Q53 79 70 92H30Q47 81 47 38Z')+dots('s',(43,17,6,3),(19,47,5,3),(67,46,5,3)))
# Simple open-path details in clock and route signs.
register('🔀',tile("FA852C")+paths("""
FFFFFF M16 27H30C47 27 56 64 67 64H71V55L87 69L71 83V74H67C49 74 40 37 30 37H16Z M16 64H28Q34 64 40 55L46 64Q37 74 29 74H16Z M52 36Q59 27 67 27H71V18L87 32L71 46V37H67Q64 37 58 45Z
"""))

# Four-legged animals use rear legs, body, near legs and a distinct neck.
def legs(col,far=False,foot=False):
    a=layer(col,"M18 53L32 54Q31 67 24 74L26 86L31 90L30 93H17L14 72Z M54 51L66 52L63 86L69 89V93H55L53 79Z")
    a+=layer("483343" if not foot else mix(col,snow,.36),"M16 87H25L32 90L31 94H17Z M55 87H64L70 90V94H55Z")
    return put(a,58,47,.95) if far else a

def dog(k):
    cat=k in ("🐈","🐈‍⬛")
    dark=k=="🐈‍⬛"
    coat="37374B" if dark else "FF8E35" if cat else "E0A558" if k!="🐩" else "E4EBF7"
    low=mix(coat,"1A132A",.33)
    rim=mix(coat,snow,.38)
    cream="808396" if dark else "FFF2D3" if k!="🐩" else snow
    tail=("M25 51C-3 53 24 12 9 10C-2 8 3 22 3 28C3 52 4 63 23 62Z" if cat
          else "M23 52Q14 45 14 29C15 16 6 14 5 28Q2 54 21 62Z")
    a=layer(low,tail)+layer(coat,"M20 53Q7 48 11 26Q3 45 19 58Z")
    a+=legs(low,True,True)
    a+=layer(low,"M13 57Q15 34 39 40Q56 42 61 24L80 35Q80 66 66 71Q48 68 30 71L17 80Z")
    a+=layer(coat,"M14 54Q18 37 40 42Q59 41 63 25L79 33Q77 64 66 68L29 65L16 73Z")
    a+=legs(coat,foot=True)
    a+=layer(rim,"M18 58Q21 39 44 45Q23 45 18 58Z M17 71Q20 61 25 61L19 72L21 82Z")
    a+=layer(cream,"M63 40Q69 49 78 38Q76 58 68 64L61 51Z")
    if cat:
        a+=layer(low,"M25 43L30 42L30 56Z M34 41L41 42L38 53Z M43 41L48 39L47 50Z")
        a+=layer(low,"M54 26L56 4Q64 6 70 15L80 14Q86 5 94 5L93 30Q87 44 74 44Q56 43 54 26Z")
        a+=layer(coat,"M56 27L57 6L68 16Q73 13 81 16L93 7L91 30Q86 40 74 42Q59 40 56 27Z")
        a+=layer(rose,"M59 18L59 10L66 17Z M83 18L91 10L90 20Z")
        a+=layer(low,"M67 16L71 22L71 15Z M75 14L77 22L80 15Z")
        a+=dots('y' if dark else 'z',(65,26,4),(84,26,4))
        a+=eye(65,26,2.6)+eye(84,26,2.6)+disc(cream,74,34,8,4)+disc('i' if dark else 'f',74,31,3,2)
        a+=layer("BABDD3" if dark else coal,"M62 32L49 29L61 33Z M62 35L49 38L62 36Z M86 32L99 29L87 33Z M86 35L98 38L86 36Z")
    else:
        a+=rect('r',56,36,23,6,3)+disc('y',74,43,4)
        a+=layer(low,"M55 32Q53 6 74 8Q87 8 90 23L98 26Q98 41 82 40L68 37Z")
        a+=disc(coat,73,23,15,14)+disc(cream,85,31,12,8)
        a+=layer('784430',"M68 14Q57 3 49 26C46 43 63 45 66 30Z")
        a+=layer('B97243',"M64 14Q52 12 52 32L58 21Z")
        a+=eye(79,20,3.8)+eye(94,27,4)+paths('d M76 31Q82 36 90 32Q84 39 76 31Z')
        if k=='🐩':
            for x,y,r in [(8,19,8),(22,74,10),(59,77,10),(56,44,12),(67,49,10),(49,55,14),(70,10,9),(79,12,8)]:
                a+=disc("A1B2CD",x,y,r)+disc("F2F4FF",x,y-1,r-1)
            a+=rect("p",59,14,12,4,2)
        if k=='🦮':
            a+=rect("e",22,39,33,13,3)+rect('y',22,37,32,12,3)+rect('w',25,41,26,3,1)
            a+=line("d",4,(25,37),(31,20),(46,20),(50,37))
        if k=='🐕‍🦺':
            a+=rect("d",25,38,33,28,5)+rect("r",25,36,32,27,5)+rect('w',29,41,23,5,2)+rect('y',38,49,6,12,2)+rect('y',35,52,12,6,2)
    return a
for k in ('🐕','🐩','🦮','🐕‍🦺','🐈','🐈‍⬛'):register(k,dog(k))

def herd(k):
    ram=k=='🐏'
    fleece=k in '🐑🐏'
    pig=k=='🐖'
    c={'🐂':'AA5F3C','🐃':'606E80','🐄':'F2F0E9','🐏':'F6D68C','🐑':'F6F5ED','🐖':'FF97A8'}[k]
    b=shade(c,.36)
    a=legs(b,True)+line(b,3,(22,42),(8,52),(7,74))+disc("d",7,73,3,6)
    if pig:a=legs(b,True)+line('p',3,(17,53),(5,47),(8,41),(14,43),(11,49),(4,50))
    a+=rect(b,12,35,63,38,17)+rect(c,13,34,60,35,16)+legs(c)
    a+=layer(mix(snow,c,.52),"M18 52Q20 34 43 39Q27 40 18 52Z M17 74L21 64L19 83Z")
    if k=='🐄':
        a+=dots('k',(28,45,11,10),(21,50,8),(48,57,9),(55,53,6))
        a+=disc("i",39,70,10,5)+rect('p',35,72,3,6)+rect('p',41,72,3,6)
    if fleece:
        for x,y,r in [(15,51,11),(24,38,12),(39,37,14),(53,38,11),(61,48,13),(56,60,12),(41,61,13),(29,63,11),(17,60,10)]:
            a+=disc(b,x,y+1,r)+disc(c,x,y,r-.7)
        a+=disc(c,37,49,19,16)+dots('w',(19,40,4,2),(33,33,5,3),(46,52,4,3))
    if k in '🐂🐃🐄':
        a+=layer("322A39" if k=="🐃" else "DCA669","M72 24Q49 28 45 8Q38 32 67 34L82 31Q100 30 97 6Q90 26 72 24Z")
        a+=rect('r',57,45,15,8,2)+disc('y',70,54,6)
    a+=layer(b,"M60 32Q48 35 46 23L60 23Q76 9 88 23L99 20Q99 32 90 32L86 48Q74 61 59 47Z")
    face="8B644D" if fleece else c
    a+=disc(face,74,35,17,18)+disc('i' if pig or k=='🐄' else 'j',75,46,15,9)
    if pig:a+=paths("p M58 29L54 13Q69 12 70 21Z M80 21L94 13L90 29Z")
    if k=='🐄':a+=disc('k',65,31,9)
    a+=eye(66,33,3.7)+eye(82,33,3.7)+dots('d',(69,45,2,2.5),(80,45,2,2.5))
    if fleece:
        a+=dots(c,(63,21,6),(72,20,8),(82,21,6))
        if ram:
            for x in [57,91]:
                a+=disc("f",x,28,10)+disc("j",x,28,8)+disc('f',x,29,5)+disc('u',x,30,3)
    return a
for k in '🐂🐃🐄🐑🐏🐖':register(k,herd(k))
for k in '🦛🦏':
    rh=k=='🦏'
    c="8A9CB7" if rh else "A898B8"
    a=legs('58637A',True)+line('n',3,(18,43),(6,54),(6,70))
    a+=disc("59637D",40,55,34,26)+disc(c,40,52,33,25)+legs(c)
    a+=layer('D5D5E4','M14 46Q22 26 44 31Q26 32 14 46Z')
    if rh:
        a+=paths("""
536889 M31 30Q46 40 36 70Q51 46 37 28Z M47 28Q58 40 53 60Q64 40 54 27Z
7387A2 M49 50Q47 15 71 26L85 42L95 44Q98 68 73 65L59 58Z
B0BDD4 M54 41Q57 19 74 33L88 46L95 47L91 57H74Z
586781 M51 33L48 15Q62 14 63 27Z M67 27L69 13L75 18L74 28Z
817766 M79 45Q91 32 96 14L96 44Q94 51 79 45Z
FFF1C6 M81 43L95 18L93 43Z M73 38L79 26L82 43Z
""")+eye(66,39,4)+disc("k",89,51,2.5)
    else:
        a+=dots('n',(55,29,7),(84,29,7))+dots('i',(55,28,4),(84,28,4))
        a+=disc(c,70,43,22,18)+disc("685879",75,56,23,15)+disc("C698AC",76,53,22,13)
        a+=eye(60,37,4.2)+eye(79,36,4.2)+dots('d',(69,51,3),(89,50,3))+paths('z M60 61L67 64L66 71L61 70Z M86 63L93 59L91 69L87 70Z')
    register(k,a)

register('🦭',paths("""
526282 M5 74L23 61Q41 55 47 43L59 18Q82 8 84 39Q85 61 69 75Q42 91 19 71L4 84L8 73Z
A3B4D2 M7 71L22 63Q44 58 48 45L61 20Q82 16 81 43Q78 75 54 77L23 68L7 80L12 72Z
DDE9FB M36 70Q67 65 67 43L78 43Q78 76 36 70Z
5B719A M46 57Q33 74 28 86Q51 86 55 60Z
""")+disc("s",69,31,21)+disc('m',70,30,19)+eye(61,28,4)+eye(80,27,4)+disc('w',73,36,13,7)+disc('k',73,34,5,3)+paths("n M64 36L44 33L64 38L43 41L64 40Z M82 36L99 32L82 38L98 41L82 40Z"))
a=[]
for i in range(-3,4):
    a+=put(disc('d',50,29,10,28)+disc('j' if i%2 else 'o',50,27,9,25)+disc('f',50,39,7,17)+disc('u',50,11,6,3),45,53,.95,i*26)
a+=line('o',4,(41,73),(41,91),(35,92))+line('o',4,(56,72),(56,91),(63,92))
a+=disc("d",47,60,28,23)+disc('f',47,57,26,22)+disc('j',39,57,17,12)+paths("f M23 55Q36 69 50 56Q40 76 23 55Z")
a+=line('t',14,(62,58),(71,31))+disc('c',74,27,13)+disc("r",80,40,5,12)+paths('y M81 26L97 33L82 36Z')+eye(76,24,4)
register('🦃',a)
register('🪳',mirror(line('d',2.8,(43,30),(30,14),(7,5))+line('d',4,(34,45),(21,33),(12,44))+line('d',4,(34,56),(16,55),(7,68))+line('d',4,(37,67),(23,78),(19,95)))+disc('k',50,32,15)+disc('d',50,59,23,34)+disc('f',50,58,20,32)+disc('j',50,37,17,10)+disc('f',50,36,14,8)+paths('d M30 43L50 49L70 43L52 54L50 89L47 54Z')+dots('j',(37,62,2,12),(56,34,5,2))+dots('w',(43,26,1.8),(57,26,1.8)))
register('🦋',mirror(paths("""
402657 M48 40C27 3 -2 1 4 28Q5 44 18 52C-4 84 29 107 49 66Z
9854D6 M45 42Q5 -3 8 25Q10 51 42 50Z
F275AC M43 56Q8 50 17 76Q30 99 45 63Z
62CBEF M14 23Q29 19 40 43Q16 36 14 23Z M21 68L39 61L29 78Z
54295D M44 52L14 33L31 41L29 27L35 43Z M43 57L20 66L30 64L28 77L34 64Z
""")+dots('z',(11,16,2.5),(19,17,2),(15,39,3),(21,79,2.5))+line('k',2.7,(49,40),(39,23)))+disc('k',50,52,5,22)+disc('d',50,38,6))

# Lighting, trim and suspension share a scale across the vehicles.
def tyres(centres,y,r):
    a=[]
    for x in centres:
        a+=disc("k",x,y,r)+disc("s",x,y,r*.67)+disc("m",x,y-1,r*.48)+disc("n",x,y,r*.26)
    return a
def lightbar(x=50,y=20):
    return rect('k',x-17,y+2,34,6)+rect('r',x-15,y-4,15,9,3)+rect('b',x,y-4,15,9,3)+rect('w',x-12,y-3,9,2,1)+rect('a',x+2,y-3,9,2,1)

for k,paint in zip('🚓🚕🚗🚙','myrb'):
    c=C[paint]
    patrol,taxi,suv=k=='🚓',k=='🚕',k=='🚙'
    a=paths('k M5 69L4 53L13 43L20 30H62L76 45L93 50L97 73Q62 78 8 74Z')
    if suv:
        a+=layer(c,"M5 69L4 37L9 22Q43 18 61 24L76 43L92 49Q98 52 96 69Z")
        a+=paths("k M12 42V27H59L73 44Z")+rect("s",19,17,40,5)
    else:
        a+=layer(c,"M4 69L4 53Q4 47 15 45L26 27Q33 21 59 25L77 44L91 48Q97 51 96 69Z")
        a+=paths("k M20 45L30 29H59L73 45Z")
    a+=paths("""
476381 M31 30H42V43H23Z M46 30H58L69 43H46Z
86C8E6 M32 31H39L27 42H24Z M48 31H55L47 40Z
""")
    if suv:a+=rect('n',15,30,10,12)
    a+=layer(shade(c),"M7 64L95 61V71H7Z M44 46H46V69H44Z")
    a+=rect('z',84,50,12,6)+rect('r',4,50,7,9)+rect('s',3,67,94,5)
    if patrol:
        a+=rect('n',4,55,92,6)+star(gold,54,57,9)+lightbar(42,19)
    if taxi:
        a+=rect('k',32,16,24,10)+rect('y',35,17,18,6)
        for i in range(10):a+=rect('k',23+i*5,51+(i%2)*5,5,5,0)
    if not patrol and not taxi:a+=rect("k",33,49,6,2,1)+rect("k",48,49,6,2,1)
    register(k,a+tyres([24,75],72,13))
for k,paint in zip("🚔🚖🚘🚍","myrb"):
    c=C[paint]
    bus=k=='🚍'
    a=rect("k",12,65,16,27,6)+rect("k",72,65,16,27,6)
    if bus:
        a+=rect('n',13,4,74,78,10)+rect(paint,15,5,70,72,8)+rect('k',19,10,62,47,5)+rect('a',23,20,54,31)
        a+=rect('y',32,12,36,5)+rect('n',48,20,4,31)+rect('k',8,20,8,19)+rect('k',84,20,8,19)
    else:
        a+=layer(shade(c),"M9 73L10 51L17 43L22 24Q24 17 31 17H69Q78 17 79 24L84 43L91 53L92 73Z")
        a+=rect(paint,8,45,84,34,10)+paths("""
243455 M19 45L25 25Q27 21 33 21H67Q75 21 76 25L81 45Z
5B94C3 M23 42L29 25H71L77 42Z
A7E9FF M32 25H44L30 42H25Z M50 25H55L41 42H36Z
""")+rect('k',5,39,14,7,3)+rect('k',81,39,14,7,3)
    a+=rect("k",32,59,36,15,5)+rect("s",35,62,30,2,1)+rect("s",35,67,30,2,1)+rect('n',10,75,80,7,3)+rect('m',40,74,20,8)
    for x in (21,79):
        a+=disc('n',x,62,9)+disc('u',x,62,7)+disc('w',x-1,61,4)
    if k=='🚔':a+=rect('n',12,47,76,8,3)+star(gold,50,50,7)+lightbar(50,12)
    if k=='🚖':
        a+=rect('k',34,7,32,12)+rect('y',38,9,24,7)
        a+=sum((rect('k',20+i*6,46+i%2*5,6,5,0) for i in range(10)),[])
    register(k,a)
register('🚨',paths("""
91233F M16 79L21 43C25 12 75 12 79 43L84 79Z
FC2746 M20 75L24 42C28 17 72 17 76 42L80 75Z
FF805C M29 69L31 43Q38 22 56 33L43 50L62 66Z
FFE3AA M37 50L68 38L59 60Z
""")+rect("d",44,42,12,30,5)+disc("u",50,50,10)+disc("w",48,47,5)+rect('k',9,72,82,17,6)+rect('s',14,75,71,4)+mirror(line('r',5,(19,22),(11,12))+line("h",5,(11,42),(3,39)))+line("r",5,(50,11),(50,3)))
for k,tone in zip("🚟🚠🚡","bry"):
    a=line('n',4,(2,24),(98,5))+line('k',5,(38,17),(45,32),(63,33),(57,13))
    a+=disc('s',40,16,6)+disc('s',57,13,6)+disc('k',40,16,3)+disc('k',57,13,3)
    a+=rect("k",33,30,38,10,4)+rect('n',10,36,80,53,14)+rect(tone,10,34,80,50,14)
    a+=rect('k',14,41,72,29,8)+rect('a',16,43,68,24,6)+paths("w M26 44H36L20 64H17V57Z M42 44H47L30 66H25Z")
    if k=='🚟':
        a=a[12:];a=line('n',6,(35,14),(37,32),(62,32),(65,14))+a; a+=rect('n',31,40,4,32)+rect('n',65,40,4,32)+rect('n',6,12,88,7)+rect('s',5,10,90,4)+rect("w",16,75,68,4)
    if k=='🚠':a+=rect('n',48,41,4,43)+rect('w',20,73,23,4)+rect('w',57,73,23,4)
    if k=='🚡':a+=rect('o',27,81,46,6)+rect('z',38,74,24,3)
    register(k,a)
register('⛵',paths("""
314973 M47 8H52V79H47Z
E8354B M47 8H22L28 14L22 20H47Z
C62944 M44 22L5 67H44Z
FF675F M40 31L15 63H40Z
419FC5 M55 14Q76 29 94 67H55Z
E9F8FF M57 21Q73 35 89 64H57Z
86E7F5 M57 40Q72 44 81 49L84 55L57 49Z
263C63 M4 70H96L82 87H21Z
F09947 M4 69H96L92 76H9Z
2785BC M3 85Q15 78 31 84T62 85Q79 80 96 86Q89 96 68 92T35 92T3 85Z
""")+dots('w',(32,80,2),(47,80,2),(62,80,2)))
register('🛢',rect("d",17,12,66,79,6)+rect("r",20,11,60,79)+disc('d',50,89,33,7)+disc("r",50,85,31,7)+line('i',5,(28,19),(28,84))+disc('k',50,13,34,9)+disc('s',50,12,31,7)+disc('d',65,11,6,4)+rect('d',15,32,70,7)+rect('d',15,66,70,7)+rect('i',18,32,64,2)+rect('i',18,66,64,2)+put(drop(ink),50,52,.34))
register('🌡',rect('n',39,4,22,72,11)+rect('m',42,7,16,68,8)+disc('n',50,77,18)+disc('m',50,77,15)+rect('r',46,33,8,48,4)+disc('r',50,77,12)+disc('w',46,73,3)+sum((rect("n",59,12+i*8,13 if i%2==0 else 8,3,1) for i in range(7)),[]))
register('🌂',paths("""
553675 M45 9L50 2L55 9L73 67L51 75L26 66Z
9852D4 M49 11L69 66L54 69L50 14L45 68L29 64Z
D59EFF M48 18L42 61L35 62Z
""")+rect('k',46,68,8,20)+paths("k M54 83Q55 98 41 98Q28 98 29 86H36Q37 91 41 91Q46 91 46 83Z")+rect('q',33,44,33,8)+disc('y',59,48,2.4))
register('⛲',disc('n',50,86,45,10)+disc('s',50,82,46,10)+disc('a',50,81,40,6)+rect('n',43,40,14,43)+paths("""
7F9EBC M17 51H83Q80 66 50 66Q20 66 17 51Z
9CE4F3 M24 53H76Q73 58 51 59Q28 58 24 53Z
""")+mirror(paths("""
298DC8 M48 49C45 14 12 22 14 69C3 23 30 4 46 27Q34 7 24 15Q37 2 50 17V49Z
8CEBFE M46 49Q36 23 21 43Q35 15 46 39Z
""")+disc("b",14,72,3,5)+disc("c",23,18,2,4))+rect("a",47,6,6,45,3)+rect("n",15,49,70,5))
register('🏛',rect('n',6,82,88,9)+rect('s',11,76,78,7)+sum(((rect('s',x,34,12,44,1)+rect('m',x+1,36,8,41,1)+rect('z',x+2,39,2,33,1)+rect('n',x-2,33,16,6)+rect('s',x-2,73,16,5)) for x in [15,34,54,73]),[])+paths("n M3 33L50 8L97 33V37H3Z\nm M9 32L50 11L91 32Z\ns M23 29L50 16L77 29Z")+disc("z",50,24,4))

# Product pictograms. Screens use actual bezels, highlights stay inside.
def screen(x,y,w,h):
    a=rect("k",x,y,w,h,4)+rect("n",x+3,y+3,w-6,h-6,2)
    a+=put(paths("""
2665CF M6 58Q35 18 94 13V90H6Z
10AEBB M6 72Q55 95 94 44V92H6Z
71E6C6 M34 92Q81 85 94 57V90Z
"""),x+w/2,y+h/2,min(w,h)/100) if w==h else layer("2D70CF",f"M{x+4} {y+h*.67}Q{x+w*.53} {y+h*.15} {x+w-4} {y+h*.2}V{y+h-4}H{x+4}Z")+layer("11B7A8",f"M{x+4} {y+h*.7}Q{x+w*.5} {y+h*.99} {x+w-4} {y+h*.39}V{y+h-4}H{x+4}Z")
    return a
phone=rect('s',23,2,54,96,10)+rect('k',24,2,52,94,10)+screen(24,7,52,84)
for j in range(3):
    for i,c in enumerate(('i','g','u')):
        phone+=rect(('h','c','z','v','l','y','b','r','w')[3*j+i],32+i*13,20+j*13,9,9,2.4)
phone+=rect('k',41,8,18,6,3)+disc('s',55,11,1.3)+rect('w',40,86,20,2,1)+rect('m',30,69,40,13,5)
for i,col in enumerate(('g','b','v')):phone+=disc(col,37+i*13,75,4)
register('📱',phone)
register('📲',put(phone,68,50,.94)+paths("""
194989 M1 43H31V30L58 52L31 74V61H1Z
57DAFC M2 45H34V36L54 52L34 68V58H2Z
"""))
register('🖥',rect('n',41,60,18,29)+rect('s',43,62,14,26)+rect('s',26,87,48,6)+rect('k',4,10,92,65,6)+screen(5,11,90,60)+rect('m',5,68,90,8,3)+disc('k',50,72,2.4))
register('💻',screen(10,12,80,54)+line('w',4,(24,29),(34,38),(24,47))+line('w',3,(39,47),(54,47))+paths("""
435476 M10 65H90L98 84L94 90H6L2 84Z
B0C2D8 M10 65H90L98 84H2Z
526886 M14 68H86L90 77H10Z
8293AC M39 78H61V82H39Z
""")+sum((rect('m',x,69,2,6,.5) for x in range(20,86,7)),[])+rect("s",12,71,76,2,0))
keys=rect("n",3,24,94,56,7)+rect("s",3,21,94,55,7)+rect("m",5,22,90,51,6)
for i in range(3):
    keys+=sum((rect("n",10+j*10,27+i*11,8,8,1.5) for j in range(8)),[])
keys+=rect('n',10,60,13,8)+rect('n',26,60,47,8)+rect('n',76,60,12,8)
register('⌨',keys)
register('🖨',rect("n",17,11,66,53,4)+rect("s",21,8,58,50)+rect("w",23,5,54,41)+rect("k",5,35,90,46,9)+rect("s",5,31,90,37,8)+rect("m",8,33,84,20,7)+rect("n",22,59,56,21,3)+rect("k",18,64,64,10)+disc('g',83,42,4)+rect('n',15,40,28,5)+paths("s M25 67H75L82 96H18Z\nw M25 66H75L80 93H20Z")+rect("b",30,71,25,4)+rect("t",30,78,40,3)+rect('s',30,85,32,2))
register('📠',rect("k",6,32,88,54,7)+rect('n',28,27,64,54,6)+rect('s',31,28,59,47,4)+rect('k',39,21,44,13,2)+rect('m',41,7,40,21)+rect('w',43,6,36,22)+rect('n',47,10,20,3)+rect('s',47,16,27,2)+rect('s',47,21,27,2)+rect('a',39,36,43,9)+sum((rect('k',39+i*9,49+j*8,6,5,1) for i in range(4) for j in range(3)),[])+rect('g',76,57,7,13)+rect('k',6,16,22,71,9)+rect('n',8,20,18,18,6)+rect("n",8,65,18,18,6)+rect('s',10,19,12,4))
register('📟',rect("k",4,18,92,65,11)+rect('n',9,23,82,52,9)+rect('k',13,27,74,32,5)+rect('l',16,29,68,27,3)+label('01234',ink,50,42,56,18)+disc('r',22,67,5)+rect('m',51,63,13,7)+rect('m',68,63,13,7))
register('📻',line("s",4,(24,41),(90,6))+disc("n",89,6,4)+rect("k",4,33,92,58,9)+rect("n",4,29,92,58,9)+rect("c",8,30,84,9)+disc('k',33,62,22)+disc('s',33,62,18)+disc('k',33,62,16)+disc('n',33,62,11)+disc('s',33,61,6)+rect('a',59,45,31,11)+rect('r',71,44,3,14)+disc('k',68,71,9)+disc('m',68,70,6)+disc('r',85,71,5)+sum((rect('k',x,32,1.7,5,.5) for x in range(13,91,5)),[]))
camera=rect("k",4,32,92,52,8)+rect("s",4,29,92,18,5)+rect('k',32,19,36,16,5)+rect("a",39,23,22,7)+rect('r',12,24,13,6)+rect('m',76,35,14,7)+disc('s',50,56,26)+disc('k',50,56,23)+disc('n',50,56,18)+disc('b',50,56,14)+disc('k',50,56,9)+disc("w",44,49,5)+disc("a",57,62,2.7)
register("📷",camera)
register("📸",put(camera,50,57,.95)+star("F28A14",79,24,22,6,.51)+star("FFDB44",79,23,19,6,.51)+sparkle(79,23,12))
projector=rect("n",6,42,66,39,7)+rect("s",10,47,58,28,4)+rect("k",10,78,15,9)+rect("k",55,78,15,9)+paths("n M65 57L91 41V81L65 67Z")+rect("a",89,41,7,40,3)+rect("m",15,54,28,4)+rect('k',15,62,28,4)+disc("r",57,59,5)
for x in [22,55]:
    projector+=disc("k",x,28,17)+disc('m',x,28,14)+disc('k',x,28,3)
    projector+=sum((put(disc("n",50,41,3.3),x,28,1,j*72) for j in range(5)),[])
register("📽",projector)
register("📹",rect("n",4,29,68,49,8)+rect("s",4,30,65,16,6)+rect("k",15,14,30,16,4)+rect("m",16,17,26,6)+rect("a",12,36,48,30)+rect("n",14,38,44,26)+disc("r",23,46,4)+paths('k M64 41L91 29V76L64 63Z')+rect("s",88,29,8,47,4)+rect("c",90,34,4,36,2))
register("🖊",put(rect('k',41,9,18,67,5)+rect('b',43,12,14,63,3)+rect('a',44,16,3,53)+rect('k',44,2,12,9)+rect('s',41,10,18,5)+rect("m",55,10,8,4)+rect('s',60,10,4,30)+paths('s M41 72H59L50 95Z\nk M47 88H53L50 99Z'),angle=42))
register("🩺",paths("""
16546A M12 14H20V36C20 66 54 66 54 36V14H62V38C62 74 12 74 12 38Z
28A7B2 M12 26H18V38C18 67 55 67 55 38V26H61V38C61 72 12 72 12 38Z
0D7584 M32 61H41V73C41 96 81 94 81 71V51H89V72C89 104 32 105 32 73Z
""")+rect('s',12,10,13,7)+rect('s',50,10,12,7)+rect("k",21,6,8,16,4)+rect("k",45,6,8,16,4)+disc('n',83,43,15)+disc('s',83,43,12)+disc('m',83,42,9)+disc('w',80,39,4))
register('🗜',paths("""
2B466D M76 8H34Q10 10 10 32V59Q11 75 28 75H72V61H33Q26 61 26 52V33Q26 24 37 24H76Z
5884AD M67 12H34Q15 13 14 31V56Q16 67 27 68L23 53V31Q23 19 34 19H67Z
""")+rect("k",52,18,27,10)+rect("s",61,46,9,48)+rect("k",49,41,32,9)+rect("s",51,39,28,6)+rect("d",44,86,43,6)+disc("r",44,89,6)+disc("r",87,89,6)+sum((line('m',2,(61,y),(70,y-4)) for y in range(55,83,6)),[]))
register("👒",disc("f",50,65,47,18)+disc("y",50,62,47,17)+disc('u',49,60,43,13)+paths("j M22 59Q22 19 50 21Q78 20 78 59Q48 70 22 59Z\ny M25 54Q26 24 49 23Q68 23 71 54Z\nr M23 46Q49 54 76 46L78 59Q52 69 22 59Z\nu M30 44Q31 28 46 28Q35 31 34 44Z")+sum((put(disc("p",50,43,6),68,52,1,72*i) for i in range(5)),[])+disc("z",68,52,5))

# Dining. Keep steam separate from utensil handles and anchor roots to the bulb.
register("🧄",paths("""
AD7951 M35 78L23 91L41 85L37 96L48 88L51 97L56 88L66 95L63 85L77 91L66 78Z
BFA284 M48 4L62 8C53 34 85 24 90 55Q94 91 57 87L42 87C2 91 3 42 32 31Q45 26 48 4Z
F5DEB5 M49 5L60 8Q55 22 70 35Q87 44 87 62Q85 86 55 84L36 83C9 85 4 46 34 32Q46 27 49 5Z
FFFAEA M36 32Q11 55 30 80C10 76 9 44 36 32Z M62 32Q88 41 86 63Q81 78 71 79Q81 51 62 32Z M49 21Q59 35 48 61Q47 75 55 84Q14 78 42 37Z
FFF5D6 M56 31C72 37 81 85 60 84Q46 82 54 53Z
DAB88F M35 40Q22 63 42 84Q17 77 35 40Z M60 28Q79 47 71 64Q72 45 60 28Z
"""))
handles=mirror(rect('k',3,41,20,12,5)+rect('s',4,41,16,5))
register("🍲",handles+paths("""
354C80 M14 41H86L83 74Q81 89 50 89T17 74Z
DB344B M15 42H85L82 72C80 86 20 86 18 72Z
FF6260 M17 43L20 70Q23 78 45 79L48 45Z
FFD9C1 M22 52L24 69L27 71L26 53Z
""")+disc("s",50,42,37,17)+disc("m",50,40,37,16)+disc("f",50,40,33,13)+disc("o",50,43,32,10)+line("n",7,(60,42),(80,10))+line("s",5,(60,41),(80,9))+disc('s',57,43,10,5)+disc('n',57,44,8,3)+disc('y',56,46,8,2)+disc("r",31,41,6)+rect("u",40,34,10,10)+rect("g",36,46,10,5)+disc("l",68,42,4)+paths("m M29 24C39 17 20 15 34 5C28 15 44 14 29 24Z M45 21C52 14 40 11 51 4C47 12 59 12 45 21Z"))
register("🥐",paths("""
803521 M7 81C-3 56 12 16 50 16C88 16 103 56 93 81L71 67Q50 43 29 67Z
F6902C M7 76Q0 49 22 32L35 53Q25 54 7 76Z M93 76Q100 49 78 32L65 53Q75 54 93 76Z
""")+mirror(paths("""
A34112 M10 46Q12 28 31 22L39 59L22 68Z
FA9B32 M10 43Q16 28 30 23L41 54L23 64Z
FFE3A0 M14 41Q17 31 28 30Q19 37 19 47Z M23 58L34 50L26 60Z M7 67L10 51L14 56Z
CA5917 M12 46L25 61L20 57Z M17 44L25 56L20 52Z
"""))+paths("""
AE4714 M23 22Q50 9 77 22L63 59Q50 55 37 59Z
FFA331 M24 21Q50 5 76 21L62 55Q50 51 38 55Z
FFCD5D M29 21Q50 11 67 19L57 47L41 50Z
FFEFC1 M32 23Q44 15 61 19L59 24Q44 21 34 29Z M37 34L49 29L39 37Z
E86518 M35 48Q49 41 66 44L64 47Q47 44 35 48Z
"""))
register("🍺",paths('8C9AB3 M64 32H76Q96 32 96 53Q96 76 72 76H64V66H74Q86 66 86 53Q86 42 74 42H64Z\nm M65 30H77Q96 31 96 51Q96 71 74 72H65V65H76Q89 65 89 51Q89 38 76 38H65Z')+rect('n',17,24,57,69,9)+rect('m',16,22,57,68,8)+rect('o',20,29,49,54,6)+rect('y',22,28,40,51,6)+rect('u',26,37,5,39)+rect('u',46,35,6,40)+dots('u',*[(37,47,3),(54,62,2),(39,68,2)])+rect('m',10,20,68,17,8)+rect('w',11,17,66,17,8)+disc('w',26,19,12)+disc('w',44,16,13)+disc('w',60,19,11)+rect('w',16,26,10,24,5)+rect('w',34,25,9,16,5))
