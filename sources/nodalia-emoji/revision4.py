# SPDX-License-Identifier: OFL-1.1
"""Nodalia 0.999 R4. Vector masters in the original 100-unit design space."""
from art import layer as P, put as T, dot as D, box as B, star, heart, mix, shade, stroke, ink, cyan, teal, sky, blue, snow, mist, gold, coral, red, rose, mint, plum, coal, skins
from inventory import rows,tones
from edition999 import tones as ramps
from math import sin,cos,pi
ids={k.replace('\ufe0f',''):i for i,k in enumerate(rows,1)}
edits={}
notes={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes
            notes[i]=why
            edits[i]=f
        return f

    return register

from revision3 import both,skin,rim,navy,ice,dark,honey,extra as previous_extra
def revise(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    return previous_extra(k,a)

def open_hand(j,shape='loose',back=False,tiny=False):
    """One silhouette from the wrist to the little finger. The thumb faces left."""
    e,b,m,c,l,w=ramps[j]
    # Radial side, then index, middle, ring and little finger.
    body='M36 95C34 85 25 80 20 69C16 60 14 56 8 49C2 42 10 34 19 41Q25 45 30 53'
    inner='M38 93C36 83 26 78 22 68C18 59 17 56 10 48C5 42 12 38 18 43Q25 49 29 56Q33 59 32 51'
    if shape=='loose':
        body+='L20 21C17 10 31 7 34 17L43 41L42 11C42 -1 57 -1 57 11L57 39L65 14C69 3 82 8 79 19L72 45L83 28C89 20 99 27 94 36L83 59'
        inner+='L22 20C20 12 30 10 32 18L41 43Q44 48 45 41L44 11C44 2 55 2 55 11L55 41Q56 47 59 40L67 14C70 6 79 10 77 18L69 46Q69 52 73 47L85 29C89 23 96 28 92 35L81 59'
        shine='M23 23Q19 12 29 14Q23 15 26 24L31 43Z M46 35L45 11Q46 4 51 6Q47 6 48 15Z M61 39L68 14Q70 9 74 11Q70 12 69 18Z M75 46L86 29Q88 26 91 28Z'
        crease='M26 31L34 28Q29 28 26 31Z M46 25Q50 23 54 25Z M65 25L73 27Q68 24 65 25Z M80 40L86 44L84 41Z'
    elif shape=='v':
        body+='L19 21C16 11 28 5 33 16L36 24L33 13C30 3 43 -2 47 8L57 37L67 12C71 2 84 8 81 18L76 32L83 22C89 14 99 22 95 30L83 59'
        inner+='L21 20C18 13 28 9 31 17L41 43Q44 47 44 43L35 12C33 5 42 1 45 9L55 39Q57 44 60 38L69 13C72 6 81 9 79 18L70 43Q70 48 73 45L85 23C89 17 96 22 93 29L81 59'
        shine='M22 22Q18 14 27 14Q22 15 25 24L31 42Z M44 36L36 12Q35 6 41 6Q37 8 41 17Z M62 40L70 14Q72 9 75 11Q72 12 71 17Z M77 40L86 24Q88 20 91 22Z'
        crease='M26 31Q29 28 33 29Z M40 24Q44 21 47 22Z M65 29L73 31Q68 28 65 29Z M79 38L86 41Q83 38 79 38Z'
    else:
        body+='L27 17C26 7 39 5 42 14L42 10C42 0 56 -2 58 11Q69 3 73 16L73 27C79 21 89 24 88 34L83 59'
        inner+='L29 17C29 10 38 9 39 17L42 46Q44 49 44 44V10C44 2 55 2 55 11L56 43Q57 47 59 44L59 16C59 8 71 9 71 17L70 48Q71 51 73 47L75 31C76 24 86 25 86 34L81 59'
        shine='M33 42L30 17Q30 11 35 13Q32 14 33 20Z M45 36V11Q45 5 50 6Q47 7 48 16Z M60 37L60 17Q61 10 66 13Q62 14 63 18Z M74 48L76 31Q77 26 81 28L78 33Z'
        crease='M32 30Q35 28 39 30Z M46 26Q50 24 54 26Z M61 29Q65 27 69 29Z M76 40Q79 39 83 41Z'
    body+='C82 74 73 80 73 94Q58 101 36 95Z'
    inner+='C80 74 71 80 71 93Q54 98 38 93Z'
    a=P(e,body)+P(c,inner)
    a+=P(m,'M21 63Q44 89 67 77Q78 69 82 52C82 71 70 84 71 93Q56 97 38 93Q35 85 28 79Z')
    if back:
        a+=P(b,'M30 56Q34 61 36 70Q35 61 30 56Z M43 49L50 69Q46 61 43 49Z M56 49L55 70L54 54Z M71 54L62 75Q69 61 71 54Z')
        a+=P(l,'M12 43Q19 42 26 54Q15 46 12 43Z M37 51L41 53L40 58Z M50 46Q53 41 55 46Z M61 48Q66 45 68 50Z M36 84Q53 93 69 85Q54 95 36 84Z')
        if not tiny:
            for x,y,angle,s in [(35,18,-6,1),(50,12,-2,1.05),(65,18,3,.97),(81,33,8,.82),(15,46,-46,.89)]:
                nail=P(b,'M45 52L46 46Q50 42 54 46L55 52Q50 57 45 52Z')+P(mix(c,w,.65),'M46 51L47 46Q50 44 53 46L54 51Q50 54 46 51Z')
                a+=T(nail,x,y,s,angle)
    else:
        a+=P(b,'M30 54Q45 50 49 76Q46 60 30 54Z M36 50Q47 54 64 46Q53 56 36 50Z M51 58Q65 60 76 51Q69 61 51 58Z M43 84Q57 90 68 83Q58 93 43 84Z'+('' if tiny else ' '+crease))
        a+=P(l,'M10 44Q14 39 24 51Q18 46 10 44Z M24 59Q46 71 39 79Q27 76 24 59Z M46 56Q52 53 61 54Z M60 78Q77 68 77 58Q80 69 60 78Z')
    if not tiny:a+=P(l,shine)
    return a

@change(179,184,'Dorso anatómico, largos de dedos escalonados, uñas cortas y pulgar exterior')
@change(185,190,'Dedos abiertos con membranas redondeadas y base del pulgar')
@change(191,196,'Palma con dedos juntos, marcas de flexión y muñeca más estrecha')
@change(197,202,'Saludo vulcano con dos parejas de dedos y hueco central')
@change(383,388,'Aplauso de perfil con dos manos superpuestas y muñecas separadas')
@change(389,394,'Dos palmas alzadas, pulgares enfrentados y líneas de movimiento')
@change(401,406,'Manos abiertas con pulgares interiores y dedos en abanico')
def raised(i,k,a):
    j=skin(k)
    if i<203:
        return rim(open_hand(j,'closed' if i<185 or 191<=i<197 else 'v' if i>=197 else 'loose',i<185),j)
    if i<389:
        rear=T(open_hand(j,'closed',tiny=True),60,46,.84,20,True)
        rear=[(shade(c,.17),d,m) for c,d,m in rear]
        front=T(open_hand(j,'closed',True,True),42,58,.92,-43,True)
        return rear+front+P(blue,'M24 24L14 12L19 9L27 22Z M33 20L30 4L36 4L36 20Z M16 32L3 28L5 22L17 29Z')
    if i<395:
        return both(T(open_hand(j,'closed',tiny=True),77,59,.59,4))+P(blue,'M25 14L17 6L20 2L29 12Z M47 11L47 1H53L52 11Z M71 11L79 2L83 6L75 14Z')
    return both(T(open_hand(j,'loose',tiny=True),75,54,.575,33))

@change(335,340,'Pulgar arriba con eminencia tenar, pliegue de oposición y nudillos escalonados')
@change(341,346,'Pulgar abajo, giro de muñeca y falanges recogidas en perspectiva')
def thumb(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    x=P(e,'M5 45C14 47 26 44 34 34Q45 22 46 11C47 -2 63 1 65 15Q67 27 60 36C73 35 86 35 90 40Q96 47 91 54C98 58 98 67 92 71Q97 80 88 85Q90 97 74 97H51Q39 97 28 91Q16 86 5 89Z')
    x+=P(m,'M7 48Q20 49 33 39Q47 24 48 11C51 -2 72 10 57 37Q83 36 89 42Q94 47 87 55Q99 59 89 70Q96 80 85 83Q90 95 72 95Q45 97 29 89Q18 84 7 86Z')
    x+=P(c,'M7 49Q25 51 36 35Q49 21 49 11Q50 2 57 7C66 12 62 29 53 39Q46 50 58 57Q45 74 55 90Q27 75 7 81Z')
    x+=P(l,'M8 50Q33 53 47 22C37 52 24 53 8 56Z M50 16Q50 2 57 9Q53 7 50 16Z M32 48Q48 52 42 66Q41 55 32 48Z')
    x+=P(b,'M23 57Q20 66 25 79Q18 73 23 57Z M37 42Q46 43 48 48Q40 44 37 42Z M50 21L59 23Q53 23 50 21Z M29 75Q40 84 46 84Z')
    x+=P(e,'M59 37C46 35 41 49 51 55C42 58 43 69 50 72C44 76 49 84 54 85C50 91 57 96 64 96L80 96L86 83L91 70L92 48L86 39Z')
    for xx,yy,z,r in [(70,89,.70,-1),(70,78,.92,-4),(70,64,1.06,-2),(69,46,1.02,3)]:
        roll=P(e,'M28 52Q25 40 40 40H62C76 40 76 58 65 59L40 60Q29 60 28 52Z')
        roll+=P(m,'M30 52Q27 42 41 42H63C73 42 73 57 64 57L39 58Q32 58 30 52Z')
        roll+=P(c,'M30 50C30 37 76 40 69 50Q66 56 38 54Q30 54 30 50Z')+P(l,'M32 50Q33 40 59 44Q38 44 32 50Z')
        roll+=P(b,'M48 44Q46 48 49 52Q45 49 48 44Z')
        x+=T(roll,xx,yy,z,r)
    return rim(T(x,angle=180,mirror=True) if i>=341 else x,j)


def sleeve(col,d,fold,edge):
    return P(shade(col,.28),d)+P(col,fold)+P(mix(col,snow,.36),edge)

@change(751,768,'Mano de perfil con la palma horizontal, pulgar recogido y manga doblada')
@change(841,858,'Dos palmas hacia arriba a los lados del rostro, con puños y codos articulados')
def upturned(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    shrug=i>800
    n=12 if shrug else 6
    col=a[-n][0]
    base=T(a[:-n],50 if shrug else 42,52,.91 if shrug else .96)
    # From the elbow to the thenar mound and the edge of the fingertips.
    arms=P(e,'M80 66L80 57C75 55 74 50 71 48C68 44 72 41 76 44L81 48Q84 47 89 44L96 39Q101 37 100 42C104 43 102 48 98 50L93 55Q89 57 89 60L89 67Z')
    arms+=P(c,'M81 65L81 56C75 53 77 51 72 47C70 44 73 43 76 46L81 50Q89 48 96 41Q100 39 98 43L89 50L99 44C102 43 100 47 97 49L91 54Q87 56 87 59V65Z')
    arms+=P(m,'M80 51Q85 54 94 49Q88 55 86 57Q83 56 81 54Z M81 56L87 59V64H81Z')
    arms+=P(l,'M73 45Q76 45 80 51Q77 50 73 45Z M81 50Q90 48 96 42Q93 48 81 52Z')
    arms+=sleeve(col,'M62 67Q71 66 77 75L78 62Q85 59 92 62C92 79 96 94 85 94Q78 95 69 83L63 82Z',
        'M63 68Q71 66 78 79L79 63Q84 61 91 63C90 76 94 91 85 92Q79 92 71 81L64 80Z',
        'M80 67Q84 65 90 66Q85 64 80 65Z M80 69Q83 85 82 88Q77 82 80 69Z M67 68Q75 71 76 78Q70 72 67 68Z')
    arms=T(arms,55,47,.90)
    return base+(both(arms) if shrug else arms)

@change(769,786,'Brazo levantado con manga continua, muñeca estrecha y dedos en abanico')
def volunteer(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    n=13+int(j>=4)
    col=a[-n][0]
    base=T(a[:-n],44,55,.93)
    hand=T(open_hand(j,'loose',tiny=True),86,18,.356,7)
    fore=P(e,'M78 42L80 29L93 28L91 43Z')+P(c,'M80 42L81 27L91 27L90 42Z')
    arm=sleeve(col,'M57 69Q72 64 74 55L77 36Q84 38 93 36Q93 61 85 73Q80 82 70 85L63 86Z',
        'M58 70Q73 65 75 54L78 38Q84 40 92 38Q91 62 82 74L72 81L64 84Z',
        'M77 42Q84 44 90 42Q84 41 77 40Z M65 70Q78 66 80 46L84 47Q80 68 65 70Z')
    return base+hand+fore+arm

@change(805,822,'Reverencia con dedos separados apoyados en el suelo y puños simétricos')
def bow(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    cuff=sleeve(a[-10][0],'M3 83Q6 74 22 71L33 79L21 92L4 90Z','M4 82Q10 74 23 73L31 79L16 89L4 87Z','M5 82Q11 75 19 75Q10 80 9 84Z')
    hand=P(e,'M9 85Q16 75 24 78Q30 78 44 85C50 88 47 93 41 91C44 96 38 99 34 95Q30 101 25 96Q20 100 16 95C10 98 3 92 9 85Z')
    hand+=P(c,'M10 85Q17 77 24 79Q30 79 44 87C48 89 45 91 41 89L34 86L39 92Q41 97 35 94L27 85L32 94Q30 99 26 94L21 86L23 95Q19 98 17 93L15 86L15 93Q6 96 10 85Z')
    hand+=P(l,'M11 88Q14 79 24 80Q32 81 36 85Q25 81 17 85Z')
    return a[:-10]+both(cuff+hand)

@change(1509,1526,'Dos manos de masaje apoyadas en las sienes con pulgares detrás de las orejas')
def massage(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    hand=P(e,'M7 39Q1 13 14 6Q23 0 42 13Q46 18 40 20L45 25Q48 32 41 32Q39 38 33 35C34 40 30 43 26 40L16 31C16 44 9 47 7 39Z')
    hand+=P(c,'M9 39Q3 14 15 8Q23 3 40 14Q44 18 39 18L27 13L43 26Q46 31 40 30L23 17L38 30Q41 36 34 33L18 21L31 35Q32 42 26 38L14 26Q15 42 9 39Z')
    hand+=P(m,'M10 39Q8 31 10 25Q12 33 15 25L14 34Z M19 30L30 38Q28 40 24 36Z M23 23L38 33Q35 35 31 32Z')
    hand+=P(l,'M9 23Q10 6 25 9Q13 12 9 23Z M19 18Q27 20 30 26L21 20Z M16 22Q20 24 23 29Z')
    return a[:17]+both(rim(hand,j))


@change(1803,1880,'Pareja de baile con manos enlazadas, rodillas separadas, talones levantados y zapatos de escenario')
def duo(i,k,a):
    def one(person):
        col=person[0][0]
        sh=shade(col,.25)
        # Separate the supporting leg from the calf lifted towards the other dancer.
        legs=P('263250','M17 61L34 60Q36 66 40 77L44 70L48 73Q44 91 39 88Q37 87 27 73Q23 77 19 92L12 91L16 76Z')
        legs+=P('53647F','M18 62H33Q38 74 39 80L45 72L47 73Q42 87 39 86L27 70Q22 76 18 90L14 89L17 78Z')
        legs+=P('798BA7','M16 85L19 67L25 68L20 74Z M31 68L34 68L39 84Z')
        legs+=P('23253C','M12 87L20 89L19 96Q18 99 4 98Q0 96 4 93Q11 91 12 87Z M42 72L43 64C43 60 47 60 48 64Q50 68 48 76Z')
        legs+=P(ice,'M4 96Q11 97 19 94Q20 97 5 97Z M43 70Q47 67 48 70L48 72Z')
        arms=P(col,'M17 40C12 39 1 43 2 49Q4 54 16 58L19 54L9 48L19 47Z M33 40Q39 40 46 45Q48 42 51 45Q54 51 48 52Q43 51 34 47Z')
        front=P(sh,'M4 49Q9 54 16 54Q19 50 21 55Q19 61 14 58Q4 54 4 49Z M39 48Q45 50 50 48L50 51Q45 53 39 48Z')
        front+=P(col,'M12 53Q16 54 18 52Q21 54 17 57L13 56Z')
        return arms+legs+person[4:8]+front+person[8:]
    n=len(a)//2
    return one(a[:n])+T(one(T(a[n:],mirror=True)),mirror=True)

@change(715,732,'Antebrazos en aspa, mangas hasta la muñeca y palmas con dedos separados')
def crossed(i,k,a):
    j=skin(k)
    shirt=a[0][0]
    base=T(a[:-16],50,48,.94)
    # Left elbow to right wrist
    palm=T(open_hand(j,'closed',tiny=True),82,45,.37,46)
    arm=sleeve(shirt,'M26 65Q15 65 6 80C-2 94 9 104 22 99Q47 87 81 62Q78 53 69 48L33 69Z',
        'M27 67Q14 68 7 82C1 93 9 101 21 97Q51 82 79 61Q75 53 69 50L29 74Z',
        'M9 85Q16 69 28 70Q19 73 9 85Z M17 86L65 55Q65 59 17 86Z M65 54Q72 57 75 64L72 66Z')
    return base+both(palm+arm)


@change(31,31,'Abrazo de frente con dos palmas abiertas y la sonrisa descubierta')
@change(97,97,'Manos largas y asimetría de los dedos al apoyarse en las mejillas')
def hug(i,k,a):
    if i==31:
        return a[:15]+both(T(open_hand(0,'loose',tiny=True),21,77,.49,-39,True))
    # Seen edge-on against the cheek. The thumb curls underneath the jaw.
    hand=P('A64B25','M12 95Q9 84 4 73C1 64 -2 43 5 45L7 48C5 32 14 31 16 42C16 33 23 32 25 43Q29 36 32 44L33 69Q33 74 37 78Q41 81 37 98Q20 102 12 95Z')
    hand+=P('FFBF35','M14 94Q9 80 6 72Q0 45 5 48L11 66Q6 38 11 38Q13 37 14 45L18 60L18 40Q21 34 23 43L25 61Q26 38 30 44L31 69Q31 75 36 80Q39 83 35 97Q23 100 14 94Z')
    hand+=P('EB8A26','M7 68Q18 89 36 80L35 96Q20 100 14 93Z M28 50Q28 61 24 65L25 55Z M28 66Q23 69 24 81Q20 69 28 66Z')
    hand+=P('FFE98C','M13 68Q21 62 29 62Q20 66 20 80Z M11 41L15 61Q10 51 11 41Z M19 40L22 57Q19 50 19 40Z M30 75Q35 80 35 89Z')
    return a[:22]+both(hand)

@change(37,37,'Saludo militar, dedos juntos en la sien y muñeca en continuidad con el antebrazo')
def salute(i,k,a):
    e,b,m,c,l,w=ramps[0]
    hand=P(e,'M100 58C89 54 80 40 73 33Q66 29 58 34C54 37 49 34 52 31C44 34 39 29 44 24Q52 19 63 13Q75 6 81 11Q92 20 101 32Z')
    hand+=P(c,'M99 55Q89 48 78 35Q71 26 58 32Q53 35 55 31L68 24L52 30Q44 32 46 28L63 19L45 26Q55 19 68 13Q76 9 81 13L99 33Z')
    hand+=P(m,'M48 30L73 19Q83 24 87 36L99 46V55Q90 50 81 37Q74 27 68 29L58 32L73 23Z')
    hand+=P(b,'M70 18Q82 20 83 31Q77 21 70 18Z M56 31Q65 26 74 24Q68 24 56 31Z')
    hand+=P(l,'M49 24Q72 9 78 13Q91 22 96 31L78 16Q73 13 49 24Z M71 27Q83 29 89 42Z')
    return a[:15]+hand

@change(34,34,'Un único ojo entre los dedos, pulgares enfrentados y dorso de las manos')
def peek(i,k,a):
    e,b,m,c,l,w=ramps[0]
    left=P(e,'M14 91Q4 84 2 55L1 36Q1 28 7 30Q5 16 13 19L15 22Q12 4 21 9Q25 11 23 23L19 56L47 20C54 11 61 19 56 26L39 54L44 45Q51 38 54 46L49 66L41 95Q25 100 14 91Z')
    left+=P(c,'M16 90Q5 82 4 53L3 36Q3 31 6 33L10 53L9 24Q10 17 14 25L16 50L16 16Q18 7 22 15L17 56Q17 63 24 53L49 21Q59 13 54 26L37 56Q33 63 39 54L47 45Q54 41 50 53L43 72L40 93Q25 98 16 90Z')
    left+=P(m,'M6 62Q14 87 41 73L48 60L40 93Q12 103 6 62Z M23 57L29 69Q24 65 23 57Z')
    left+=P(l,'M10 60Q21 65 36 56Q27 64 10 60Z M17 37L17 18Q17 14 20 13Z M26 55Q48 20 54 19Z M7 71Q18 88 37 84Q14 90 7 71Z')
    return a[:10]+T(a[10:17],36,46,.76)+a[17:24]+T(a[24:25],50,62,.64)+T(left,47,50,.99)+T(open_hand(0,'closed',True,True),70,57,.837,8)

@change(130,132,'Manos de los tres monos ajustadas a ojos, orejas y boca, con muñecas visibles')
def monkeys(i,k,a):
    hand=open_hand(0,'closed',True,True)
    cocoa=['613039','965033','BD7047','8D4934','ED995A']
    hand=[(u,d,t) for u,(_,d,t) in zip(cocoa,hand)]
    x,y,z,ang=(25,57,.68,33) if i==130 else (15,61,.48,6) if i==131 else (32,78,.56,55)
    return a[:18]+both(T(hand,x,y,z,ang))


@change(251,256,'Pellizco de perfil con un espacio de aire entre índice y pulgar, tres dedos plegados y antebrazo oblicuo')
def pinch(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    h=P(e,'M94 61Q86 55 76 41Q65 26 53 24C41 21 24 22 13 24C1 26 2 38 14 38L41 40L49 50Q39 50 17 47C5 45 4 57 15 61L46 71Q61 77 73 91Q78 96 87 84Q103 65 94 61Z')
    h+=P(c,'M93 63Q81 53 74 42Q62 28 52 26Q36 23 14 26C4 27 6 36 15 36L43 38Q55 47 51 53L16 49C8 48 7 56 18 59L45 68Q60 74 74 89Q79 94 88 80Q98 67 93 63Z')
    h+=P(m,'M13 34Q47 31 63 36L47 41L41 38Z M12 56Q24 59 43 57Q59 56 64 66L88 80Q79 95 74 89Q54 69 36 65Z')
    h+=P(b,'M36 40C29 32 42 30 55 31Q69 33 65 45Q76 46 72 56Q74 66 64 65Q51 66 47 59L46 55Q38 51 40 44Z')
    h+=P(c,'M39 39Q32 33 49 33Q66 31 64 41L48 42Q41 43 39 39Z M42 47Q42 44 58 44Q72 44 70 52Q66 56 48 53Q41 52 42 47Z M50 56Q64 57 70 54Q72 63 61 63Q50 63 50 56Z')
    h+=P(l,'M10 31Q12 25 46 26L26 28Z M15 50L37 53L20 54Q9 54 15 50Z M39 36Q47 32 58 35Q45 35 40 38Z M44 47Q51 44 62 47Q52 46 45 49Z M52 57L65 58Q57 61 52 57Z M70 39Q77 50 90 61Q76 56 70 39Z')
    h+=P(m,'M24 28L24 35Q22 32 24 28Z M30 53L29 58L27 57Z M52 35Q54 39 52 41Z M55 47L56 52L54 50Z M67 66Q79 64 86 69Q79 66 67 66Z')
    return rim(h,j)

@change(245,250,'Dedos juntos en perfil de tres cuartos, pulgar en contacto con el índice y hueco central')
def gathered(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    h=P(e,'M13 72Q24 65 30 52L41 16C44 5 49 4 54 8Q62 4 66 12L78 23C86 31 93 55 84 68Q72 83 49 88L29 99Q20 96 13 72Z M53 25L47 50Q47 59 58 54Q68 49 62 37Z')
    h+=P(m,'M15 73Q25 67 32 52L43 15Q48 4 54 12L62 11Q84 25 86 46Q92 74 51 85L30 97Q19 89 15 73Z M53 25L47 50Q47 59 58 54Q68 49 62 37Z')
    h+=P(c,'M16 73Q27 64 33 52L43 17Q48 4 53 10L45 51Q45 60 51 59Q63 59 67 50L65 31L53 17Q48 8 59 9C64 8 80 25 83 37Q89 61 72 69Q60 78 48 76L22 87Z')
    h+=P(b,'M54 12Q58 27 48 40L42 56Q41 36 50 26Z M60 14Q77 24 79 46Q72 28 60 18Z M56 21Q73 35 69 48L66 34Z M72 17Q87 30 84 47L79 29Z M35 54Q40 52 43 64Q41 57 35 54Z M51 62Q73 59 78 50Q70 64 51 62Z M31 72Q44 77 54 72Q45 81 31 72Z')
    h+=P(l,'M19 74Q30 68 35 48L44 20Q46 10 50 11L43 34L38 53Q35 70 19 74Z M56 11Q69 13 77 31L64 17Z M42 67Q53 74 76 60Q62 75 42 67Z')
    # The opening must be transparent, including the flat edition.
    return rim(h,j)


def shoe(x,y,scale,turn=0,col='495C7A',mirror=False):
    foot=P('202B44','M23 56Q21 48 32 47Q42 46 48 37Q50 34 56 39Q60 43 68 39Q75 40 77 57Q75 64 66 64L31 63Q23 63 23 56Z')
    foot+=P(col,'M26 56C26 46 43 51 49 39Q56 45 69 42Q74 45 74 55L53 54L41 57Z')
    foot+=P(ice,'M25 57C40 60 49 52 73 56V60L30 60Z M41 46L45 51L48 50L44 45Z M46 43L50 48L53 46L49 41Z')
    return T(foot,x,y,scale,turn,mirror)
def turnbody(body,a,n,k):
    return (T(body,mirror=True) if '➡' in k else body)+a[n:]

@change(1545,1580,'Paso de perfil con peso en el talón, rodilla en flexión y dedos curvados')
@change(1581,1598,'Postura de pie con hombros relajados, manos con pulgar y zapatos separados')
@change(1599,1634,'Rodilla apoyada, empeine del pie de atrás, mano descansando sobre el muslo')
def walking(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    col=a[8][0]
    c=skins[j]
    if i<1581:
        body=P(shade(c,.19),'M52 32Q61 31 64 42L74 53Q82 55 80 61Q80 66 75 63L72 61L72 64Q68 63 68 58L54 46Z')
        body+=P('364B69','M43 52Q50 44 61 47C68 67 72 76 85 81L80 90Q65 86 55 74Z')
        body+=P('506889','M51 53L61 52L67 69Q72 79 82 82L78 86L59 71Z')
        body+=shoe(80,87,.415,53)
        body+=P('394E70','M40 47Q32 59 30 64L22 87L32 90Q38 73 50 68Q60 63 63 52Z')
        body+=P('526E91','M41 49L61 54Q59 62 45 69Q36 75 32 87L24 85Q30 64 41 49Z')
        body+=P('789ABA','M27 81L33 66L41 56L50 57Q35 65 27 81Z')
        body+=shoe(23,90,.47,8)
        body+=a[8:10] if i<1563 else T(a[8:10],mirror=True)
        body+=P(c,'M47 35Q52 32 55 39L44 54L28 60Q23 64 19 61L17 58Q16 54 22 53L22 51Q24 49 28 52Q40 49 47 35Z')
        body+=P(shade(c,.22),'M18 57Q21 62 28 58L44 52L28 61Q19 65 18 57Z M21 56L24 55L21 54Z')
        body+=P(shade(col,.2),'M43 31Q56 26 58 38Q57 42 51 48L38 39Z')+P(col,'M44 31Q55 29 56 36L51 45L40 39Z')
        body+=P(a[9][0],'M41 37Q46 29 52 32Q45 33 43 38Z')
        return turnbody(body,a,14,k)
    if i<1599:
        palm=P(shade(c,.25),'M32 40Q28 48 28 57Q25 68 32 68L36 66L38 60L37 57L42 43Z')
        palm+=P(c,'M33 40Q30 50 29 58Q26 65 32 67L34 62L34 64Q37 65 35 58L41 43Z')
        body=both(palm+shoe(34,92,.42,-3))
        body+=P('354C69','M35 48Q31 67 34 89L45 90L50 66L55 90L66 89Q69 67 65 48Z')
        body+=both(P('536D92','M36 51H50V62L44 88H35Q32 65 36 51Z')+P('7A99BE','M37 53L40 56L36 83Q33 69 37 53Z M42 67L46 65L45 67Z'))
        body+=P(shade(col,.22),'M26 44Q27 23 50 24Q73 23 74 44L66 47L67 56Q49 59 33 56L34 47Z')
        body+=P(col,'M27 43Q29 23 50 25Q71 24 73 43L65 45V54Q49 57 35 54V45Z')
        body+=P(a[9][0],'M30 40Q34 25 50 29L42 33Q36 36 36 51L34 40Z M48 51L63 47L64 50Z')
        return body+a[10:]
    col=a[5][0]
    body=shoe(83,83,.47,-79)
    body+=P('374A69','M43 59L62 56Q58 72 56 81L79 80L81 91C57 94 46 96 43 91Q38 80 43 59Z')
    body+=P('557096','M48 61L59 59Q53 73 55 82Q65 81 78 82L79 89L50 90Z')
    body+=P('374A69','M43 56Q15 54 13 65L13 89L24 89Q28 75 28 72C53 77 62 69 63 58Z')
    body+=P('557096','M45 58Q16 55 15 66L15 88H23L26 70Q55 75 60 61Z')
    body+=P('83A4C4','M17 85Q13 63 21 63L37 62L21 67Z M55 84L75 83L68 85Z')
    body+=shoe(16,91,.44)
    body+=P(col,'M37 58Q38 33 50 29Q66 27 64 46L65 62Q48 62 37 58Z')
    body+=P(c,'M46 41L36 53Q29 57 20 57Q12 56 10 64Q12 67 16 65L22 63L39 61Q43 60 55 47Z')
    body+=P(shade(c,.24),'M11 64Q15 64 19 61L39 60L20 64Q14 67 11 64Z M17 59Q13 59 13 62Z')
    body+=P(shade(col,.21),'M41 42Q47 27 56 34Q64 39 52 53Z')+P(col,'M42 41Q48 29 56 35Q61 40 52 50Z')
    body+=P(a[8][0],'M44 41Q48 33 55 35Q50 36 46 43Z')
    return turnbody(body,a,9,k)


def flat_master(k,a):
    """Use the flat palette for highlights below 1 px at chat size. Keep the
    full modelling in the continuous-light master. Never remove an outline."""
    i=ids.get(k.replace('\ufe0f',''))
    if i not in notes:return a
    glossy=('M16 85L19 67','M4 96Q11 97','M4 49Q9 54','M27 81L33 66','M17 85Q13 63',
            'M41 37Q46 29','M44 41Q48 33','M37 53L40 56','M80 67Q84 65','M77 42Q84 44',
            'M9 85Q16 69','M73 45Q76','M9 23Q10','M5 82Q11','M30 40Q34')
    return [(u,d,t) for u,d,t in a if not d.startswith(glossy)]

@change(1743,1778,'Carrera con fase de vuelo, talón trasero elevado, puños recogidos y zapatillas con cordones')
def running(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    col=a[19][0]
    legs=P('344461','M40 54Q46 45 58 47L73 68L83 58L90 64C82 75 78 87 70 82Q56 74 40 54Z')
    legs+=P('526B8F','M41 54L55 50L72 72L84 59L88 64Q76 86 69 79Z')
    legs+=P('7898BE','M48 54L57 53L70 74Q57 59 48 54Z M74 75L85 61L82 69Z')
    legs+=shoe(90,61,.472,66,col)
    legs+=P('263C60','M42 49L57 54Q59 62 47 64L33 66L21 88L12 86Q21 54 26 54Z')
    legs+=P('57779D','M41 51L55 54Q54 62 45 62L32 64L20 86L14 84Q20 59 28 56Z')
    legs+=P('80A3C6','M16 79Q20 60 27 57L39 54L41 58L27 61Z')
    legs+=shoe(14,89,.49,-11,col)
    far=P(b,'M48 32C59 28 68 23 72 27L86 43C94 43 94 52 89 54Q82 55 80 46L67 36L55 43Z')
    far+=P(c,'M51 33C60 30 68 25 71 28L85 44Q94 45 89 52Q84 54 81 45L67 34L56 40Z')
    front=P(e,'M39 32Q33 33 23 41L16 32Q16 25 10 26Q3 26 3 33L6 39L17 51Q23 58 43 41Z')
    front+=P(c,'M38 33L23 43L14 33Q14 26 9 28Q2 30 6 36L20 51Q24 53 41 39Z')
    front+=P(l,'M6 33Q5 29 11 29L15 36L10 32Z M13 37L21 45L18 45Z')
    front+=P(b,'M7 36Q13 35 14 31Q15 36 7 36Z M8 31L8 34L10 31Z M21 44L25 43L24 45Z')
    return turnbody(legs+T(far,51,43,.96,-5)+front,a,18,k)

@change(2075,2092,'Rueda lateral con una pierna adelantada, caderas en giro y apoyo diferenciado de las manos')
def wheel(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    c=skins[skin(k)]
    col=a[19][0]
    legs=P('324762','M38 44Q27 28 12 20L19 10L45 23L52 26L75 1L83 9Q76 19 63 42Z')
    legs+=P('516D91','M39 42Q28 27 14 19L19 12L49 28L52 34L76 3L81 8Q69 25 61 39Z')
    legs+=P('819DC0','M20 14L38 23L43 32Z M58 29L76 6L65 23Z')
    legs+=shoe(13,15,.393,122,col)+shoe(80,7,.382,-144,col)
    arm=P(b,'M39 52Q19 54 15 85Q15 89 5 92Q0 98 18 98L24 97Q27 95 23 92Q20 86 30 73L45 64Z')
    arm+=P(c,'M39 53Q22 56 16 86Q15 91 6 93Q3 96 16 96H23Q26 94 21 93Q19 88 28 72L44 62Z')
    arm+=P(l,'M17 86Q22 60 34 58Q23 67 17 86Z M7 94L15 91L13 94Z')
    arm+=P(b,'M7 94L15 93L13 94Z M10 96L17 94L13 96Z')
    shirt=P(shade(col,.3),'M27 58Q31 54 37 52L34 36Q46 39 61 30L63 50L72 54L67 67Q46 64 34 69Z')
    shirt+=P(col,'M29 58Q34 54 39 53L36 38Q48 40 60 33L61 51L70 55L65 65L35 67Z')
    shirt+=P(mix(col,snow,.36),'M38 41Q52 42 58 37Q50 45 39 45Z M33 58Q42 55 45 56L36 62Z')
    return legs+both(arm)+shirt+T(a[21:],51,50,1,7)

@change(2171,2188,'Lanzamiento de waterpolo con dedos rodeando el balón, codo en alto y brazo de equilibrio')
def waterpolo(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    c=skins[skin(k)]
    arms=P(shade(c,.28),'M29 40Q24 45 15 42L7 35Q-2 34 4 43Q15 58 34 49Z M55 37L76 35L81 23L92 19Q86 45 81 46Q65 50 56 49Z')
    arms+=P(c,'M29 40Q22 44 15 40L9 34L8 36Q2 32 3 39Q13 55 32 47Z M54 37Q65 34 77 35L82 22L91 18Q85 43 80 44Q66 48 57 47Z')
    arms+=P(l,'M6 37Q13 44 24 43Q15 48 6 37Z M62 37L78 36L79 38Z M79 35L83 27L84 30Z')
    fingers=P(b,'M78 32Q70 29 74 26L80 27Q85 24 85 17Q87 13 89 17Q93 10 95 15L93 23Q90 31 85 33Z')
    fingers+=P(c,'M79 32L74 28Q76 27 80 29Q87 23 86 18Q87 16 88 18L87 25L92 15Q95 13 93 19L91 25Q85 34 79 32Z')
    return a[:2]+arms+a[14:-6]+fingers+a[-6:-2]+T(a[-2:-1],49,41)+a[-1:]


@change(2615,2615,'Orangután sentado de cuerpo entero, brazos largos y pies prensiles')
def orang(i,k,a):
    side=P('6B3032','M49 32C11 21 3 46 3 69L7 65C8 85 23 90 43 90L51 74Z')
    side+=P('B94E25','M43 32C18 27 6 46 6 63L10 59Q7 76 27 84L42 73Z')
    side+=P('EE8335','M9 55Q17 28 38 35Q21 39 15 53L16 47Z M11 62Q13 75 28 79L19 72L20 74Z')
    side+=P('8A3B22','M21 71Q18 59 29 47L26 57Q31 51 39 50L48 74L28 82Z')
    side+=P('5B2B28','M49 73C29 51 19 70 28 82L42 96L51 89Z')
    side+=P('C06431','M46 69Q27 57 29 77Q35 68 46 69Z')
    side+=P('572932','M42 84Q39 77 30 81Q24 77 16 81C10 84 19 100 30 98L45 95Z')
    side+=P('A05B42','M41 88Q37 79 31 84Q28 90 27 83Q19 78 17 85Q21 99 32 96L42 93Z')
    side+=P('F59758','M19 84Q23 79 26 86L27 90L24 86L22 87Z M33 85Q38 81 39 88Z')
    side+=P('683532','M20 85L25 90L21 88Z M23 83L27 89L24 87Z M30 91Q36 86 37 92L34 90Z')
    body=both(side)+D('753220',50,66,18,22)+D('AB5133',50,65,16,19)
    body+=both(P('703326','M34 59Q46 56 50 61Q41 58 34 59Z M35 70Q42 74 50 73L44 75Z'))
    body+=both(P('582834','M17 72Q24 67 34 67Q46 68 46 77Q44 82 35 81L27 79Z')+P('BA7352','M21 71Q32 65 41 71L44 77Q43 80 38 76L36 73Q38 80 36 79L30 74L31 78Z'))
    return body+T(a,50,29,.564)

@change(2675,2675,'Canguro con dos patas delanteras, orejas interiores, garras y cola afinada')
def roo(i,k,a):
    rear=P('834227','M70 40Q73 48 81 51Q88 52 89 58L87 61L82 57Q70 55 65 48Z')
    arm=P('A1542E','M62 43Q66 37 70 44L71 53L78 62Q79 67 75 68Q60 60 62 43Z')
    arm+=P('E8934A','M62 44Q67 38 69 45Q68 54 77 63Q76 70 66 57Z')
    arm+=P('FFD083','M63 45Q66 40 68 44Q65 44 66 49Z M67 12L70 20L65 14Z M75 16L80 6L77 17Z')
    arm+=P('69322F','M73 62L77 64L76 68L73 67Z M83 56L88 58L88 62L85 60Z M61 92L68 93L65 94Z M81 88L87 89L84 90Z')
    base=[(c,d.split(' M')[0]+'Z' if not d.split(' M')[0].endswith('Z') else d.split(' M')[0],t) for c,d,t in a[4:6]]
    return a[:1]+rear+a[1:4]+base+a[6:]+arm

@change(2708,2708,'Tiranosaurio con manos de dos garras, dientes separados y patas de apoyo')
def rex(i,k,a):
    def trim(x):
        return [(c,d.split(' M')[0],t) for c,d,t in x]
    body=[a[0]]+trim(a[15:16])+a[16:21]+trim(a[21:23])+a[23:24]+a[25:]
    body+=P('15634F','M57 47Q64 51 62 57Q70 52 74 58L77 65L70 61L65 62Q53 68 54 51Z')
    body+=P('47B553','M56 49Q63 52 60 59Q69 55 73 59Q54 69 56 49Z')
    body+=P('DCF882','M55 49L59 52L57 57Z M32 66L35 76L32 72Z M43 37L38 44L45 41Z')
    body+=P('FCF2D1','M69 58L73 58L74 63Z M73 58Q79 59 78 65Z M41 94Q44 88 47 94Z M46 94Q49 87 53 94Z M67 90Q70 85 73 90Z M72 90Q75 86 79 90Z')
    return body


@change(1309,1326,'Vientre integrado en el torso, una mano arriba y otra debajo, manga y pliegues de tela')
def expecting(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    color=a[0][0]
    bod=P(shade(color,.26),'M17 56Q24 38 55 41C74 41 66 49 75 55C91 66 92 87 70 95Q48 102 23 92Q14 79 17 56Z')
    bod+=P(color,'M18 57Q23 39 55 43Q66 44 69 53C91 64 91 89 65 93Q39 98 24 90Z')
    bod+=P(mix(color,snow,.36),'M37 69Q51 49 72 60Q55 58 37 69Z M52 91Q78 90 83 77Q80 91 52 91Z')
    hand=P(b,'M61 49Q77 46 79 56L75 61Q65 55 54 55L53 52Z')
    hand+=P(c,'M61 50Q77 47 78 55L75 59Q63 52 55 54L59 52L67 52Z')
    garment=P(shade(color,.2),'M15 66Q12 51 24 51Q31 51 33 65L19 70Z')
    garment+=P(color,'M16 65Q13 53 24 52Q29 52 32 64L20 68Z')
    return bod+a[2:-7]+hand+T(a[-4:],50,52)+garment

@change(1327,1350,'Cuerpo del bebé acunado sobre un antebrazo continuo y dedos sobre la manta o alrededor del biberón')
def baby(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    c=skins[skin(k)]
    n=next(n for n,(_,d,t) in enumerate(a) if d.startswith('M8 80Q30'))
    support=P(b,'M10 73Q20 88 37 87L53 83Q61 83 56 93C38 102 7 94 7 79Z')
    support+=P(c,'M10 76Q21 89 37 88L53 84Q57 83 56 86L49 89L56 88L55 91Q24 104 8 81Z')
    support+=P(l,'M12 81Q24 91 39 89Q23 94 12 81Z')
    if i<1333:
        arm=P(b,'M77 67Q86 58 90 68C91 85 77 94 60 95Q49 95 50 86L64 81Z')
        arm+=P(c,'M79 67Q87 61 88 69Q87 89 60 93Q50 93 51 89L64 88L52 87L54 85L66 82Z')
        arm+=P(l,'M55 86L71 81Q68 86 55 86Z M80 69Q83 64 86 66L79 74Z')
        return a[:n+1]+support+arm
    grip=P(b,'M77 68Q91 69 87 82L78 91Q70 97 64 87L64 81L71 75Z')
    grip+=P(c,'M77 69Q90 71 85 82L77 90Q70 95 66 86L66 82L74 79L68 78L71 76L79 75Z')
    grip+=P(l,'M68 82L77 79L72 82Z M70 86L78 83L73 86Z')
    return a[:n+1]+support+P('F49C72','M29 73Q27 69 34 70L45 68L45 77L34 73Z')+T(a[-7:-1],62,49,.92,-5,True)+T(grip,46,49)


@change(3119,3120,'Ramas nacidas en el cuerpo de nieve, bufanda con franjas, sonrisa y cinta del sombrero')
def snowman(i,k,a):
    branches=both(P('8A402A','M27 67Q18 59 12 53L3 51Q1 48 4 47L10 48L6 40Q7 36 10 39L15 47L16 42Q18 39 19 43L18 51L30 62Z')+P('D58B55','M9 41L16 52L26 61L16 49Z M4 48L11 49L9 50Z'))
    head=a[23:37] if i==3119 else a[20:34]
    hat=P('669BCD','M36 8H64V11H36Z M30 12H54L34 14Z')
    nose=P('FFD47A','M49 33L63 37L50 35Z')
    scarf=P('FFCC56','M35 46L40 46L39 55H34Z M49 46L54 46L53 55H48Z M60 56H69V60H60Z M60 65H69V69H60Z')
    scarf+=P('BA2E51','M60 54Q71 58 71 50Q69 53 60 52Z M60 69L62 70V74H60Z M64 70H66V75H64Z M68 69H69V73H68Z')
    face=D(coal,41,39,1.3,1.3)+D(coal,46,42,1.55,1.55)+D(coal,52,43,1.55,1.55)+D(coal,57,42,1.45,1.45)
    return branches+a[:14]+head+hat+nose+scarf+face+(a[43:46] if i==3119 else [])

@change(3046,3046,'Maleta con una sola etiqueta de equipaje y correa unida al asa')
def case(i,k,a):
    return a[:35]+a[38:44]+P('633C32','M50 5C41 3 44 30 54 41L56 40C51 32 43 9 50 5Z')+a[44:46]+D('9F5B28',55,40,1.75,1.75)

@change(3303,3303,'Ratón de bola con esfera encajada en una carcasa curva, dos botones y rueda')
def ball(i,k,a):
    body=P('22324C','M12 43C15 4 75 -5 87 36L92 76Q93 95 52 98C13 99 5 88 8 74Z')
    body+=P('566A86','M14 42C16 9 75 -2 85 36L90 73Q91 91 51 94Q7 93 10 73Z')
    body+=P('93A8C2','M12 70L16 40C25 12 68 8 81 37L88 65Q83 77 53 77Q26 77 12 70Z')
    body+=P('334763','M14 50Q45 74 87 50L87 56Q54 78 13 55Z M42 68L38 78L41 78L46 66Z M57 67L62 79L65 78L62 65Z')
    body+=D('1F2D45',50,41,31,29)+D('5A172D',50,39,27,26)+D('EE3845',50,36,25,24)
    body+=P('B91B43','M30 50Q64 63 72 26Q83 48 60 59Q43 65 30 50Z')
    body+=D('FF7364',44,30,15,12)+D('FFD1B5',39,25,7,4.6)+D(snow,37,24,3,2)
    body+=B('25354F',45,69,11,16,5)+B('5D7593',47,70,7,13,3)
    body+=P(ice,'M47 72H54V73H47Z M47 76H54V77H47Z M47 80H54V81H47Z M14 57Q16 66 27 73Q11 69 14 57Z')
    return body

@change(3454,3454,'Cabezal de ducha con salidas alineadas, arco del tubo y chorros de agua en gotas')
def shower(i,k,a):
    tube=P(navy,'M30 23Q29 2 54 2H75Q96 2 96 24V91Q91 101 82 92V25Q82 16 73 16H53Q43 16 43 25Z')
    tube+=P('9CAFC5','M32 22Q32 5 54 5H75Q94 5 94 24V91Q88 95 84 91V25Q84 14 73 14H53Q41 14 41 24Z')
    tube+=P(ice,'M35 17Q39 6 54 6H74Q88 6 90 18Q82 9 74 9H54Q43 9 35 17Z M86 22Q91 54 87 85Z')
    cap=P('334F6D','M5 48Q6 21 36 17Q66 19 67 48Q46 58 5 48Z')
    cap+=P('7898B8','M8 45Q8 23 35 20Q61 20 64 44Z')
    cap+=P('DBF4FF','M10 41Q14 24 33 23Q16 30 17 42Z')
    cap+=D('344660',36,46,34,10)+D('CBD9EA',36,45,33,8)+D('7085A0',36,46,29,6)
    for x in range(12,65,8):
        cap+=D('253653',x,46,1.65,1.25)
    for x,y,z in [(18,66,.69),(23,80,1),(34,71,.97),(45,86,1.18),(55,68,.79),(64,78,.97),(34,94,.53),(22,92,.59)]:
        drop=P('2288D1','M49 37Q59 51 54 57Q50 62 46 58Q42 54 49 37Z')+P('64DBFF','M49 40Q55 53 50 56Q44 56 49 40Z')+P(ice,'M49 45Q50 53 47 54Z')
        cap+=T(drop,x,y,z)
    return tube+T(cap,38,47,.929,17)

