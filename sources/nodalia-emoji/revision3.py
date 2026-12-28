# SPDX-License-Identifier: OFL-1.1
"""Nodalia 0.999 R3. Vector masters in the original 100-unit design space."""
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

def revise(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    return portraits(i,k,edits[i](i,k,a) if i in edits else a) if i else a

def both(a):return a+T(a,mirror=True)
navy='334562';ice='D2EEFF';dark='25283C';wine='A02449';honey='FFF0A3'
def skin(k):
    return next((tones.index(c)+1 for c in k if c in tones),0)
def rim(a,j):
    return [(ramps[j][4],d,m) for _,d,m in T(a[:1],50,50,1.033)]+a if j>3 else a

# Dorsal view. The contour follows the tops of the metacarpals.
# The up, down and lateral variants show neither the palm nor the fingertips of the fist.
@change(293,310,'Dorso continuo, pulgar de perfil y arco de los tres nudillos')
@change(317,322,'Índice hacia abajo y dorso en escorzo')
@change(311,316,'Dedo corazón extendido con el índice doblado hacia dentro')
def index(i,k,a):
    j=skin(k)
    e,b,m,c,l,w=ramps[j]
    if i<311 or i>=317:
        a=P(e,'M30 95C29 85 23 81 18 74Q12 65 11 55Q10 46 20 43L23 14C24 0 41 -1 42 13L43 36Q53 29 62 38Q73 35 80 46C94 46 94 58 89 71Q88 77 77 87L76 95Q51 101 30 95Z')
        a+=P(b,'M15 57Q11 46 27 44L33 69L32 83Q20 78 15 57Z')
        a+=P(m,'M13 54Q13 45 26 45L33 68L29 78Q18 75 13 54Z')
        a+=P(l,'M14 55Q12 48 22 46Q16 49 14 55Z')
        a+=P(b,'M23 51L25 14Q27 -1 38 8Q41 10 41 35L41 43Q47 31 56 37L61 43Q75 34 79 48Q95 48 86 73Q83 81 75 86L74 94Q53 98 32 94Q32 86 26 78Q16 66 23 51Z')
        a+=P(m,'M23 47L26 12Q28 3 35 6C41 7 39 22 40 31L40 44Q46 30 57 38L61 45Q69 33 78 48Q94 46 86 68C84 80 73 80 72 92Q54 97 33 93Q34 86 26 77Q16 66 23 47Z')
        a+=P(c,'M23 48L26 13C27 3 37 3 38 12Q38 38 40 46Q45 32 56 38L60 46Q67 35 76 48L78 51Q89 46 88 60Q86 73 76 80L69 89Q53 93 34 90Q34 85 27 76C19 67 19 58 23 48Z')
        a+=P(l,'M25 51Q25 23 27 12Q29 5 35 9Q29 9 30 24L28 42Z M23 55Q24 47 35 45Q26 50 24 65Z M42 47Q47 33 57 41Q49 39 42 47Z M61 47Q69 38 75 48Q67 44 61 47Z M77 53Q83 46 87 55Q83 52 77 55Z M30 75Q39 83 42 89Q35 86 30 75Z')
        a+=P(b,'M39 39Q42 35 46 35L40 44Z M59 39Q64 36 67 38L61 43Z M77 45L81 48L78 51Z M26 23Q30 21 34 23L28 23Z M25 34Q30 32 35 34L29 34Z')
        a+=P(m,'M30 50Q39 52 42 67L45 80Q40 59 30 50Z M51 51Q57 54 54 75L53 64Z M68 53Q70 58 61 74Z M81 58Q80 66 69 75Z M38 92Q55 94 68 90Q54 96 38 92Z')
        a+=P(w,'M28 13Q28 8 33 8Q29 10 28 13Z M45 42Q49 37 53 39Z')
        if i<=298:a=T(a,50,50,.99,-90,True)
        elif i<=304:a=T(a,50,50,.99,90)
        elif i>=317:a=T(a,50,50,1,180)
    else:
        a=P(e,'M30 95Q29 88 23 81C19 76 8 61 12 50L17 39C20 32 31 31 39 39L39 13C39 -1 58 -2 59 12L60 37Q73 33 79 44Q93 44 90 60Q89 74 77 87L77 95Q56 101 30 95Z')
        a+=P(m,'M32 94Q32 86 22 75C18 67 11 60 14 51L19 39Q28 30 40 43L41 12C42 1 57 1 57 12L58 41Q70 34 78 46Q91 45 88 60Q86 75 75 86L75 94Q51 98 32 94Z')
        a+=P(c,'M34 91C33 78 13 70 15 52Q20 27 36 41L41 46L42 11Q46 0 54 8Q56 12 56 30L58 45Q64 35 73 42L77 49Q88 43 86 59Q83 72 73 82L70 90Q48 94 34 91Z')
        a+=P(l,'M19 54Q20 32 35 42Q25 39 19 54Z M43 37L43 14Q43 4 51 7Q46 9 47 22Z M58 50Q64 35 74 46Q65 42 58 50Z M77 52Q82 44 85 52Q81 49 77 52Z M20 64L40 87Q30 83 20 64Z')
        a+=P(b,'M40 43L39 34Q41 36 41 45Z M57 42L57 34L60 38Z M76 44L79 46L77 50Z M43 20Q49 18 53 20Z M42 32Q49 30 55 32Z')
        a+=P(m,'M28 51Q38 54 43 77Z M48 45L52 76Q54 58 48 45Z M69 54L59 78Q65 71 69 54Z M83 57L68 78Q79 70 83 57Z')
    return rim(a,j)

@change(215,220,'Dorso inclinado, pulgar al fondo y dedos en distinto plano')
def reach(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    a=P(e,'M3 19C29 26 48 23 61 35L93 59C101 67 94 74 86 70Q88 82 75 79Q74 91 61 84Q57 91 50 85L31 66C24 78 11 73 20 62L23 54L2 50Z')
    a+=P(m,'M5 22Q43 24 58 36L92 61Q101 72 87 69L70 56L84 71Q89 84 72 75Q73 89 60 81Q58 92 44 78L31 63Q15 82 24 61L26 53L4 48Z')
    a+=P(b,'M20 70Q29 62 29 52L35 53Q27 72 20 70Z M46 46L80 70L50 54Z M39 49L72 75L45 56Z M32 52L62 81L37 60Z')
    a+=P(c,'M5 23C26 30 48 23 61 40L93 62Q97 69 89 67L60 48L82 69Q86 77 77 75L50 53L70 75Q74 85 65 82L42 60L57 79Q59 88 51 83L31 60L25 52L4 47Z')
    a+=P(l,'M6 24Q16 28 38 28Q57 28 69 46Q54 32 34 33Q17 33 6 29Z M56 42L90 63L64 45Z M47 47L77 70L56 52Z M38 52L64 78L49 59Z M30 57L51 79L39 65Z')
    a+=P(m,'M22 30Q17 43 24 50Q20 44 22 30Z M41 32L58 40L52 35Z M30 36L46 46L41 40Z M75 51L72 55L74 51Z M68 58L65 61L66 59Z M58 65L56 66L56 65Z')
    return rim(a,j)

@change(221,226,'Palma cóncava, puntas de los dedos separadas y base del pulgar')
def cup(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    a=P(e,'M4 61L22 56C31 51 31 24 44 21Q57 21 48 42L58 43L69 30Q74 24 80 29Q88 26 91 35Q102 36 96 48L80 66Q66 76 45 79Q20 81 13 89Z')
    a+=P(m,'M7 63L26 57Q32 49 37 30Q41 19 47 25Q50 29 44 44L58 45Q74 23 79 31Q91 27 89 38Q99 35 94 46L77 65Q61 75 40 77L14 86Z')
    a+=P(b,'M33 53Q44 38 63 48L78 29L82 34L59 57Z M75 50L91 35L91 42Z')
    a+=P(c,'M8 63Q34 62 36 36C41 14 55 23 43 44Q52 42 58 47L60 54Q72 44 82 33Q89 31 87 38L71 55L90 39Q97 36 94 44Q78 65 65 69L14 82Z')
    a+=P(l,'M10 64Q31 64 36 41Q37 26 45 25Q40 28 39 44Q34 65 13 68Z M44 45Q58 44 58 53Q53 46 44 45Z M58 57L84 35L67 54Z M74 55L93 41L83 52Z')
    a+=P(m,'M25 60Q24 70 31 76Q22 73 25 60Z M41 45C61 49 60 66 42 65C52 63 59 51 41 45Z M28 74L64 62L58 67Z')
    a+=P(b,'M43 69C71 65 68 58 85 51Q64 68 43 69Z M37 42Q41 43 44 41L41 44Z')
    return rim(a,j)

@change(251,256,'Pellizco de perfil, arco entre índice y pulgar, tres dedos recogidos')
def pinch(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    a=P(e,'M14 30C2 34 0 25 7 20C19 12 35 6 46 8C61 11 72 22 85 29C96 35 92 56 94 78L88 92Q76 98 52 95Q45 80 37 74Q23 63 9 58C0 55 2 44 14 44Q31 45 45 50L55 33L42 25Q30 24 14 30Z')
    a+=P(b,'M50 54Q26 46 12 46C2 47 4 54 12 57L39 73Q51 81 53 93Q73 96 87 90C93 72 92 41 86 33L57 16Q38 3 8 22L20 25L40 22Q47 24 55 31Z')
    a+=P(c,'M7 25Q9 20 24 15Q42 7 55 15Q65 21 79 29L69 40L42 23Q31 22 12 28Q5 30 7 25Z M8 54Q1 44 21 47Q47 52 67 65L86 67L86 88Q71 94 56 91C52 72 31 65 8 54Z')
    a+=P(l,'M9 24Q31 9 48 13Q36 12 9 24Z M8 50C10 45 30 49 43 54Q15 48 8 52Z M37 65Q52 70 61 85Q50 72 37 65Z')
    for x,y,scale,rot in [(71,72,.72,7),(67,56,.91,-7),(64,40,1,-17)]:
        f=P(e,'M28 52Q26 41 37 39L59 38C75 38 78 57 64 61Q33 66 28 52Z')
        f+=P(m,'M30 50C28 36 62 38 67 43Q74 55 63 59Q33 64 30 50Z')
        f+=P(c,'M31 49Q30 40 46 41C73 37 72 55 59 56Q31 62 31 49Z')
        f+=P(l,'M33 51Q29 40 59 42Q37 43 33 51Z')
        f+=P(b,'M48 43Q52 50 50 54L50 49Z M44 46L47 50L46 47Z')
        a+=T(f,x,y,scale,rot)
    return rim(a,j)

@change(323,328,'Pulgar cruzado frente al puño, sin punto blanco en la articulación')
def upright(i,k,a):
    a=[t for t in a if not t[1].startswith(('M44.7 47Q','M45.6 47Q','M46.5 47.6Q'))]
    return a

@change(471,476,'Gemelo, rótula, tendón de Aquiles, talón y dedos de perfil')
def leg(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    a=P(e,'M58 6C65 -1 86 9 86 18C86 23 63 42 57 48C55 58 59 62 55 70Q51 79 51 84Q57 94 49 97Q33 99 24 97L12 97C5 97 5 90 12 88C26 84 33 82 34 74Q34 61 30 50C26 43 31 39 36 32Z')
    a+=P(m,'M62 5Q76 7 84 18Q75 29 55 47Q53 51 54 57Q57 65 52 71Q48 80 49 85Q55 95 47 95Q24 96 11 94Q7 91 17 89Q39 83 36 70L32 50Q28 44 36 36Z')
    a+=P(c,'M62 6Q77 10 81 18C76 24 62 34 53 44L51 58Q54 65 49 72Q46 79 48 86Q53 93 45 93L11 93Q10 91 20 89Q40 82 36 69L32 49Q29 43 36 36Z')
    a+=P(l,'M63 7Q76 11 79 16Q71 13 61 13Q53 25 35 39Z M33 44Q36 40 44 43Q36 46 36 52Z M37 54Q41 58 40 75L30 86Q43 82 43 68Z M17 90L38 85Q28 91 17 90Z')
    a+=P(b,'M41 49Q48 47 54 41Q50 48 41 49Z M47 76Q51 61 51 54Q56 66 47 76Z M42 80Q43 84 47 83Q44 87 42 80Z M11 90Q17 90 17 94Q17 91 11 90Z')
    return rim(a,j)

@change(477,482,'Planta del pie con arco, almohadilla y dedos escalonados')
def sole(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    a=P(e,'M21 43C15 30 30 25 46 24C67 21 79 26 78 40Q77 48 71 55Q64 63 68 75C73 99 43 107 34 88Q31 81 33 70C34 57 24 52 21 43Z')
    a+=P(m,'M23 41C17 23 73 18 76 35Q77 43 68 54Q61 63 66 77C70 96 44 103 36 87Q34 81 35 71Q36 58 23 41Z')
    a+=P(c,'M24 42C16 26 73 19 74 35Q76 42 66 54Q59 63 64 77C67 96 43 100 37 84Q35 76 38 70Q40 57 24 42Z')
    a+=P(b,'M28 42C41 54 53 37 70 39C57 39 44 61 28 42Z M60 49Q49 59 58 72Q54 61 60 49Z')
    a+=P(l,'M26 40Q23 30 48 32Q39 40 26 40Z M39 82Q38 72 50 71Q59 70 62 79Q49 72 39 82Z')
    for x,y,r in [(24,29,6),(33,22,6.6),(44,16,7),(56,12,8),(72,14,10.4)]:
        a+=D(e,x,y,r,r*1.22)+D(c,x,y-.3,r-1.6,r*1.22-1.8)+D(l,x-1.1,y-2,r*.46,r*.51)
    return rim(a,j)

@change(451,456,'Pincel sobre el meñique, brillo del esmalte y cerdas flexionadas')
def manicure(i,k,a):
    body=a[:-7]
    brush=P('562445','M75 26Q76 21 83 16L88 20Q84 25 75 28Z')+P('F33E5A','M76 26Q77 22 82 20L84 23L80 28Z')
    brush+=P('9B359A','M79 17L90 3Q94 1 98 7L97 12L86 23Z')+P('ED8FCF','M82 17L92 5Q94 4 95 6L84 18Z')
    return body+brush

@change(715,732,'Brazos cruzados con puños de tela y dedos en abanico')
def cross(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j];shirt=a[0][0]
    arm=P(shade(shirt,.37),'M22 72C10 73 0 89 9 97C18 103 35 92 48 83L36 65Z')
    arm+=P(shirt,'M13 78C4 88 8 102 23 96L46 82L36 67Z')
    arm+=P(mix(shirt,snow,.24),'M9 90Q9 79 31 71Q18 79 9 90Z')
    arm+=P(e,'M17 81Q24 75 54 62L69 52Q78 36 83 39L82 45Q96 33 95 43Q100 43 98 50L93 55Q96 59 89 63L72 69Q45 85 29 93C16 98 10 88 17 81Z')
    arm+=P(m,'M18 82Q57 64 70 53Q77 40 82 41L78 50Q98 35 92 45Q102 43 91 54Q96 58 85 63Q74 63 65 72L29 91C17 97 12 87 18 82Z')
    arm+=P(c,'M18 82Q57 64 70 53Q77 40 82 41L78 50Q98 35 92 45L83 52Q99 41 96 48Q90 56 82 57Q93 53 92 57Q88 60 73 65L31 87C22 93 12 89 18 82Z')
    arm+=P(l,'M18 84L70 55L79 42L73 56Q56 69 18 84Z')
    arm+=P(b,'M72 56Q67 59 72 64L69 57Z M83 57L89 53L88 55Z')
    return a[:-10]+both(arm)

@change(823,840,'Mano de la frente, pulgar en la sien y muñeca bajo la mejilla')
def palm_face(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    arm=P(e,'M37 78Q45 74 47 67C39 65 21 59 23 52Q24 47 34 52L44 55L22 34C17 28 23 22 30 27L42 36L31 22C26 14 33 11 39 15L53 29L46 18C41 9 51 9 56 15L71 36Q72 26 78 29C83 30 79 42 79 48Q79 62 68 70L60 85Z')
    arm+=P(m,'M40 77L50 66Q26 59 25 54Q26 50 32 54L50 60L24 33C18 27 26 26 29 29L52 48L32 20Q30 15 36 16L62 43L47 16Q46 10 54 16L73 41L75 32Q80 28 78 39L77 50Q75 65 65 69L59 83Z')
    arm+=P(c,'M42 77L52 65Q26 57 26 53Q27 51 33 55L49 60Q57 62 53 58L24 32Q20 26 28 28L53 49Q57 50 55 47L33 20Q30 13 38 18L60 43Q66 48 63 41L48 16Q47 11 54 17L73 44L76 32Q80 30 77 41C75 65 63 61 57 81Z')
    arm+=P(l,'M23 30Q24 24 34 34L49 48Z M33 18Q35 13 44 26L57 43Z M48 15Q52 10 60 26L67 37Z M28 53L51 62Q37 60 28 53Z M42 76L51 67L51 72Z')
    arm+=P(b,'M36 40L40 37L38 39Z M46 31L49 28L47 31Z M59 26L63 24L60 26Z M72 46Q75 43 75 37L73 47Z M50 68Q60 69 65 64L61 68Z')
    return a[:-6]+arm+a[-2:]

@change(1183,1200,'Gorra de guardia de pelo alto, barbiquejo y uniforme ceremonial')
def guard(i,k,a):
    pos=next(t for t,x in enumerate(a) if x[1].startswith('M17 38Q13 33'))
    base=[('B52743' if j==0 else 'F45458' if j==1 else c,d,m) for j,(c,d,m) in enumerate(a[:pos])]
    a=base+P('2B2032','M18 45Q14 39 16 31L14 34C10 22 18 2 29 5Q32 0 42 2Q49 -1 56 2Q69 0 73 6Q87 13 85 34L83 31Q86 40 82 45Q53 37 18 45Z')
    a+=P('403448','M16 31Q16 9 29 7L26 12Q37 2 49 5L44 7Q63 0 75 13L69 11Q83 19 82 34Q66 23 56 37L57 32Q46 37 38 34L34 38L29 32Q24 38 19 40Z')
    a+=P('625368','M19 30Q16 9 32 8L24 21L31 16Z M29 24Q35 8 47 8L39 13L43 14Z M45 21L55 7L53 12L64 8L56 16L56 12Z M68 12L78 25L71 20L74 28Z M38 34L44 21L44 28L49 23L46 29Z')
    a+=P('EFAD38','M17 44C18 87 82 87 83 44C84 94 16 94 17 44Z M35 84L50 89L65 84L51 93L35 88Z')
    a+=both(D('FFC961',19,46,3)+P('FFE9A7','M20 83L27 79L32 83L21 87Z'))
    return a

@change(1201,1206,'Pasamontañas de tela, ojos visibles y nudo lateral')
def ninja(i,k,a):
    hood=P('202638','M19 73C9 61 12 38 16 27C27 -5 75 -5 85 26Q91 43 81 72L62 84Z M82 50Q90 42 99 43L97 49L90 48L95 55L84 57Z')
    hood+=P('37415B','M21 36C22 -4 89 -2 82 53L76 75L18 76Z')
    cap=P('2B344C','M16 41C9 15 32 3 49 3C74 3 88 17 84 43Q52 29 16 41Z')
    cap+=P('5B6989','M18 33Q17 5 54 6L40 9Q60 6 69 14Q41 7 18 33Z M24 35Q48 21 75 34Q47 26 24 35Z')
    mask=P('202638','M13 46C34 57 70 57 86 44C88 70 72 85 50 86Q14 84 13 46Z')
    mask+=P('39445C','M15 50Q42 63 84 48Q80 81 50 83Q28 81 18 63L49 73Q25 65 15 50Z')
    mask+=P('606D89','M19 54Q55 62 79 52Q65 67 19 54Z M32 75Q51 76 72 65Q53 81 32 75Z M61 84Q86 71 87 96L69 94Z')
    return hood+a[:3]+a[6:20]+cap+mask

@change(1797,1802,'Traje oscuro de solapas cruzadas, zapatos juntos y sombra separada')
def levitate(i,k,a):
    c=skins[skin(k)]; d='222339'
    body=D('96A6B8',50,96,19,3)
    body+=both(P(d,'M37 49L51 46L49 81Q49 87 36 85Q30 83 39 79Z')+P('55627A','M40 55L46 54L42 76Z'))
    body+=both(D(c,31,56,4.2,5.4))
    body+=P(d,'M35 42L34 54L26 53Q25 28 40 25H60Q75 28 74 53L66 54L65 41L64 57Q59 59 50 56Q42 60 35 58Z')
    body+=P('52617B','M39 27L33 34L40 34L37 37L52 53L43 29Z M61 28L65 34L59 34L63 36L53 46Z')
    body+=P(snow,'M43 27L50 44L57 27Z M27 52L34 52V54H27Z M66 52H73V54H66Z')
    body+=P('AB3455','M48 27H52L51 31L52 39L50 43L48 39L49 31Z')
    body+=T(a[11:17]+a[19:20],50,52,.96)
    body+=P(d,'M36 16H64V18L62 19Q60 26 54 22L51 19L49 19Q45 26 39 21Z M32 13L39 10L42 3L59 3L62 10L68 13Q51 17 32 13Z')
    body+=P('687D9D','M41 6L57 4L42 8Z M39 18H45L42 20Z M54 18H59L56 20Z')
    return body

@change(2359,2462,'Perfiles inclinados con ojos cerrados, labios próximos y corazón superior')
def kiss(i,k,a):
    chars=[t for t in k if t in '👨👩🧑']
    if not chars:chars=['🧑','🧑']
    colors=[tones.index(t)+1 for t in k if t in tones] or [0]
    def side(n):
        j=colors[n%len(colors)]
        e,b,m,c,l,w=ramps[j]
        girl=chars[n]=='👩'
        top=plum if girl else blue if chars[n]=='👨' else teal
        if n:top=mix(top,plum,.52)
        hair='473046' if j<4 else '372535'
        face=P(shade(top,.3),'M1 92Q4 69 26 69Q46 72 50 93Q31 98 1 92Z')+P(top,'M3 90Q6 68 30 72Q44 78 48 92Q24 94 3 90Z')
        if girl:face+=P(hair,'M4 75C2 39 7 28 22 28L39 38L24 76Z')
        face+=P(b,'M10 55Q13 25 40 35Q48 40 47 54Q52 58 47 60Q50 65 45 69Q42 77 33 77L31 82Q17 84 17 74L16 67Q4 61 10 55Z')
        face+=P(c,'M11 53C15 32 44 23 46 55Q50 57 45 59L46 64Q41 78 26 73Q12 69 11 53Z')
        face+=P(m,'M12 53Q21 77 42 70Q39 77 24 73Z M45 58L42 58L43 60Z')
        face+=P(hair,'M8 63C-3 47 8 23 28 25Q36 20 41 27L46 26L44 30Q51 34 47 47Q40 44 36 37Q31 48 21 48L23 45L15 56L13 53Q9 51 11 59Z' if not girl else 'M4 68Q0 26 23 24Q49 20 47 45Q39 40 34 34Q32 47 18 51L19 47Q13 53 11 68Z')
        face+=P('96657A','M6 48Q7 26 31 27L22 30Q32 27 36 30Q15 31 6 48Z M14 41Q24 31 32 32L22 39L26 35Z')
        face+=P(l,'M14 59Q9 55 14 54Q17 56 14 59Z M37 42Q43 44 44 50Z')
        face+=P('251825','M29 51Q36 55 42 50Q37 60 29 51Z M32 47Q35 43 41 47L36 46Z')
        face+=P('843448' if j<4 else 'FC938B','M42 63Q44 60 47 61Q51 60 50.2 64Q50 68 46 67Q43 66 42 65L48 64Z')
        return T(face,mirror=bool(n))
    return side(0)+side(1)+a[-8:-4]

def portraits(i,k,a):
    # The co-ordinates below are local to each head. The layout matrix belongs
    # to the wearer, so that tilted heads and multi-person groups keep the pose.
    if not 511<=i<=2600:return a
    out=[]
    for c,d,m in a:
        if d.startswith('M35 7h30q24'):
            d='M14 78C4 70 11 52 11 35C11 9 29 4 50 6C83 2 88 23 89 47C89 58 94 69 84 78L85 72Q76 81 62 77L32 75Q19 81 14 67Z'
        elif d.startswith('M15 48C3 20'):
            d='M15 49C6 36 7 17 26 8Q46 -1 64 6C82 8 91 26 84 50Q79 43 74 40L77 44Q63 34 61 19Q55 32 37 34L43 28Q33 34 21 36Z'
        elif d.startswith('M16 45Q6 10 34'):
            d='M16 46C9 35 9 15 22 10C37 2 49 9 68 2L64 8C84 7 91 27 82 45L76 35L76 39L71 23Q57 31 39 27L46 25Q36 26 29 23Q27 35 20 38L21 33Z'
        elif d.startswith('M16 45 Q5 5'):
            d='M16 46Q3 14 27 8C47 -2 70 14 87 6Q86 18 78 22L83 21Q89 33 82 46Q78 41 73 26Q57 33 42 27Q53 28 56 24Q42 29 30 24Q27 34 20 37L21 33Z'
        elif d.startswith('M19 30Q22 10'):
            d='M17 33Q17 11 46 10Q25 13 17 33Z M24 26Q32 10 62 11Q46 12 35 22L40 17Z M66 14Q80 16 81 34Q73 18 66 14Z M70 21Q78 25 78 31Z'
        elif d.startswith('M15 45c0 -20.434'):
            d='M15 44C15 18 30 7 50 7Q85 6 85 43Q86 66 66 77C45 90 14 69 15 44Z'
        elif d.startswith('M16 47C5 8'):
            d='M16 48C4 25 15 8 34 5Q47 1 62 6Q75 8 85 3L81 12Q96 29 84 47L77 38L77 43Q71 36 68 25Q56 32 39 28L45 25L31 24Q26 35 20 38L21 34Z'
        elif d.startswith('M20 27Q25 9 53'):
            d='M17 32Q18 7 55 10Q28 11 17 32Z M27 25Q37 10 68 13Q47 14 36 21L40 17Z M71 15Q83 19 82 34Q79 23 71 15Z'
        elif d.startswith('M9 96Q7 75'):
            d='M9 94Q8 74 29 70Q50 64 71 70Q91 74 91 94C86 100 14 100 9 94Z'
        elif d.startswith('M12 92Q14 78'):
            d='M12 91Q15 77 30 73Q20 78 17 94Z M31 72Q48 87 69 72C65 86 37 93 31 72Z M79 80Q86 84 87 92L83 93Z M20 91L23 82L22 93Z'
        elif d.startswith('M50 46Q50 53'):
            d='M50 48Q50 53 55 54Q55 58 49 58Q46 57 45 54L50 55Z M21 48Q25 64 37 69Q24 65 21 48Z M79 48Q76 62 65 68Q78 64 79 48Z M12 46Q15 40 18 46L15 45L16 50Z M88 46Q85 40 82 46L85 45L84 50Z'
        elif d.startswith('M9 28c0 -6.627') and '🦱' in k:
            d='M10 24C12 12 19 12 25 16Q34 16 32 29C29 39 18 42 12 36L12 42Q5 34 10 24Z'
        elif d.startswith('M25 15c0 -2.209') and '🦱' in k:
            d='M13 25Q15 17 24 20Q16 20 13 25Z M21 15Q26 6 36 13Q26 11 21 15Z M34 17Q35 3 48 7Q40 7 34 17Z M53 12Q63 1 69 15Q62 8 53 12Z M68 18Q71 12 78 19Z M79 24Q87 21 88 31Z'
        out.append((c,d,m))
    return out

def extra(k,a):
    """Interior details for the continuous-light master. They are placed in
    drawing order beneath hair, visors and hands, never on top of a finished face."""
    i=ids.get(k.replace('\ufe0f',''))
    if i is None:return a
    out=[]
    for c,d,t in a:
        out.append((c,d,t))
        def add(items):
            out.extend((col,p,t.transform(m)) for col,p,m in items)
        if 511<=i<=2600:
            if d.startswith('M22 51Q17 17'):
                col=skins[skin(k)]
                add(both(D(mix(col,'EE6C52',.28),30,55,5.6,2.4))+P(mix(col,snow,.36),'M48 54Q47 52 51 51L53 54Z'))
                add(P(shade(col,.22),'M22 33Q30 19 57 18Q43 30 28 30L23 39Z') if 517<=i<589 and '🦱' not in k and '🦲' not in k else [])
            if d.startswith('M17 33Q17 11') or d.startswith('M17 32Q18 7'):
                add(P(mix(c,snow,.23),'M20 25Q26 11 43 11Q29 14 20 25Z M35 18Q44 10 55 12Z M74 18L79 25L77 20Z'))
            if d.startswith('M16 40C16 -5'):
                add(P(mix(c,snow,.36),'M21 47Q19 23 40 20Q24 27 21 47Z M45 56Q48 51 52 55L51 56Z'))
                add(P(shade(c,.21),'M49 51Q49 56 55 56Q51 61 46 56L50 57Z M21 47Q24 66 35 70Q21 64 21 47Z'))
            if d.startswith('M16 45Q6 10') or d.startswith('M16 46C9 35') or d.startswith('M15 49C6 36') or d.startswith('M16 46Q3 14'):
                add(P(shade(c,.29),'M20 34Q24 23 32 21Q24 23 20 34Z M35 22Q51 21 59 16Q52 23 35 22Z M65 17Q71 20 75 29Q68 22 65 17Z'))
            if d.startswith('M9 94Q8 74'):
                add(P(shade(c,.26),'M22 97L27 85L25 91L32 88L26 95Q37 96 48 97Z M72 95Q76 90 73 83L80 96Z M29 73C36 87 61 92 70 73C69 90 36 96 29 73Z'))
            if d.startswith('M26.3 42c0') or d.startswith('M62.3 42c0'):
                x=32 if d.startswith('M26.') else 68
                add(D('885043',x,45.6,3.8,2.8)+D('241B29',x,42,3.85,5.5))
            if d.startswith('M18 45 Q33 65') and '🧔' in k:
                add(P(mix(c,snow,.2),'M22 57Q31 64 34 72L28 63L30 71Z M43 70Q49 79 55 72L51 78Z M58 71Q70 65 77 56Q72 67 65 71L69 66Z'))
    if 859<=i<=876:
        out+=P('C8D6EA','M12 92Q13 78 28 74L39 94L12 94Z M58 76L64 74L65 93L52 94Z')
        out+=P('F7FAFF','M10 92Q14 78 28 75L22 84L29 84L38 94Z M53 94L58 85L65 84L61 81L64 76L68 93Z')
        out+=P('1F7494','M17 85H28V92H17Z')+P(snow,'M18 86H26V88H18Z')
    if 949<=i<=966:
        out+=P('BECDE0','M20 14Q19 22 23 25L21 18Z M32 12L37 26L37 21Z M54 10L50 27L54 21Z M64 14L60 24L64 22Z M27 28Q47 24 63 28L54 29Z')
    if 1039<=i<=1056:
        out+=P('6CE1E1','M64 85H89V86H64Z M68 88H82V89H68Z')
    if 1207<=i<=1224:
        out+=both(P('FF741F','M18 82L27 79L32 95L22 95Z')+P(honey,'M20 87L29 84L30 88L21 90Z'))
    if 1375<=i<=1410:
        cloth= 'BE2849' if i<=1392 else '4E2F62'
        out+=both(P(cloth,'M14 93L12 76Q21 68 29 71L38 84L32 83L35 95Z')+P(mix(cloth,snow,.4),'M14 78Q17 73 26 73L35 84L24 76Z'))
    return out

@change(18,18,'Ojos de estrella esmaltados y reflejos en las puntas')
@change(28,28,'Pupilas a distinta altura y brillo en la lengua')
@change(44,44,'Nubes superpuestas que envuelven y ocultan parte del rostro')
@change(62,62,'Venda envuelta, pliegues cruzados y borde redondeado')
@change(63,63,'Mejillas hinchadas, cejas en tensión y labios fruncidos')
@change(71,71,'Explosión con humo abombado, núcleo luminoso y chispas')
@change(75,75,'Montura y doble reflejo en los cristales de sol')
@change(111,111,'Dientes separados, mandíbula y órbitas')
@change(120,120,'Articulaciones, visera, diodos y rejilla del robot')
@change(127,127,'Patas a ambos lados de la cara del gato asustado')
def expression(i,k,a):
    if i==18:
        x=star('BE4030',32,41,17,5,.53)+star('FF6742',32,40,15,5,.53)
        x+=P('FFED9F','M32 28L34 38L26 39L31 36Z M19 36L29 37L24 39Z')
        return a[:15]+both(x)+a[19:]
    if i==28:
        return a[:15]+a[21:]+D(snow,32,44,2.7)+D(snow,64,32,1.8)+P('FF989C','M49 73Q48 81 56 85Q50 78 52 73Z')
    if i==44:
        def cloud(x,y,r):
            p=P('ABBAD2','M12 63Q-6 55 4 41Q8 35 17 35Q25 12 49 24Q62 3 81 33Q107 38 96 58Q90 70 72 67Q49 86 31 69Z')
            p+=P('DFEBF8','M11 61Q-5 41 18 37Q28 17 48 27Q68 9 79 35Q99 34 95 54Q89 66 71 65Q57 80 32 67Z')
            p+=P('FFFFFF','M6 48Q9 37 22 40Q26 26 44 31Q43 38 42 39Q47 27 57 23Q73 17 77 40Q94 36 94 52Q85 59 69 55Q59 67 42 60Q32 66 20 57Q6 60 6 48Z')
            return T(p,x,y,r)
        return a[:21]+P('B77636','M27 57Q42 55 55 61Q38 60 27 57Z')+cloud(81,31,.37)+cloud(21,51,.46)+cloud(65,74,.68)+cloud(28,87,.43)
    if i==62:
        return a[:22]+P('A97645','M7 39Q47 33 90 12Q96 17 95 24Q38 36 11 43Z')+P('ACBBCF','M7 27Q9 19 14 17C35 7 73 4 88 11Q94 12 95 25Q57 24 11 41Q4 38 7 27Z')+P('F7FAFF','M8 29Q11 20 14 19Q46 6 85 12L90 16L93 22Q46 25 10 38Z')+P('CCD9E7','M8 32Q39 23 77 11Q56 20 8 34Z M29 24Q52 12 72 12Z M72 17L92 18L92 20Z')
    if i==63:
        x=D('68974F',24,64,16,13)+D('9ABC4B',25,62,15,13)+P('D3E46E','M13 64Q12 53 24 52Q16 57 13 64Z')
        x+=P(coal,'M23 33Q35 33 42 22Q41 36 23 33Z')
        return a[:-1]+both(x)+P('47342F','M33 62C43 54 57 69 68 60C60 77 43 58 33 65Z')+P('81A73D','M41 69Q51 72 60 70Q53 77 41 69Z')
    if i==71:
        p=P('A5362B','M6 29Q8 13 25 16Q30 2 44 6Q60 -2 69 13Q93 10 94 25L83 32L92 38L67 40L42 34L14 38L19 31Z')
        p+=P('F06930','M10 28Q10 17 26 19Q30 7 44 9Q56 -1 68 16Q84 11 90 24L76 30L80 35L56 30L25 33L29 29Z')
        p+=P('FFBD53','M11 24Q16 17 27 21Q30 9 43 13Q53 1 65 16Q51 7 47 20Q37 15 34 24Q18 19 11 24Z M71 18Q82 12 89 23L80 20Z')
        p+=P('FFDF82','M50 46L19 37L37 36L24 26L45 33L38 20L53 30L59 20L60 32L80 27L66 36L82 39Z')
        p+=P('FFFFDC','M36 39L29 32L45 37L44 27L51 37L66 30L58 42Z')
        return a[:22]+p+star('FF9330',11,12,6)+star('FF7E2F',85,7,5)+D('FBA32B',95,36,3)
    if i==75:
        return a+both(P('8796AB','M16 45Q14 33 24 33L44 33L42 35H25Q19 35 16 45Z M28 50L40 38L32 48Z'))+both(D(snow,17,38,1.3))
    if i==111:
        return a+P('7F8DA5','M32 70Q49 74 68 70L66 73Q50 77 34 73Z M40 71L41 80L43 72Z M49 74L51 85L52 74Z M58 71L59 81L61 71Z')+both(P('60657B','M22 51Q24 40 38 44Q25 43 22 51Z'))
    if i==120:
        x=P('154D6B','M2 42H10V64H2Z')+P('65DCF2','M3 44H7V61H3Z')
        x+=D('7285A1',21,77,4)+D('E9F5FB',21,76,2.7)+P('435B7A','M19 75L23 77L23 78L19 76Z')
        return a[:10]+both(x)+both(D('CEFFFF',31,44,2.5))+B('355670',32,70,36,12,5)+P('7CF2ED','M37 74H40V79H37Z M43 74H46V79H43Z M49 74H52V79H49Z M55 74H58V79H55Z M61 74H64V79H61Z')+P('EFFAFF','M20 42Q20 31 33 33L71 33L36 35Q24 34 20 42Z')+D('FFE2BF',47,6,2.6)
    if i==127:
        paw=P('984425','M12 89Q10 75 4 66C0 56 6 53 11 56Q13 51 18 56Q23 50 27 58C32 65 27 75 33 86L31 95Q18 99 12 89Z')
        paw+=P('FFB642','M14 89C11 73 2 59 8 57Q12 57 15 65Q11 51 18 58L21 66Q19 51 25 58C29 70 25 77 31 87L29 94Q20 96 14 89Z')
        paw+=P('FFE78D','M8 59Q14 63 18 84L15 79Z M16 57L20 70L15 61Z M22 56L25 68L23 64Z')
        return a+both(paw)+D('F16D6B',50,77,5,4)

@change(133,133,'Solapas del sobre y sello de corazón')
@change(134,134,'Plumas a dos colores en la flecha')
@change(135,135,'Cinta entrelazada con lazo y cabos')
@change(138,138,'Arcos de pulsación separados del corazón')
@change(139,139,'Trayectorias curvas y profundidad de los dos corazones')
@change(158,158,'Contorno de beso impreso con surcos y arco central')
@change(172,172,'Tres letras Z independientes en perspectiva ascendente')
def emotion(i,k,a):
    if i==133:
        return a+both(P('98ADCB','M4 23L30 42L30 45Z M4 79L32 52L34 54Z'))
    if i==134:
        return a+P('347CB5','M7 87L4 76L19 62L20 75L14 81L29 79L16 94L4 95Z')+P('92DFF7','M6 79L17 68L9 79L11 83L5 88Z M12 89L24 82L16 90Z')
    if i==135:
        p=P('AE4622','M37 44Q-2 37 16 19Q33 10 50 33Q71 5 87 22Q102 44 61 45L75 66L61 60L59 69L48 47L34 68L31 59L20 63Z')
        p+=P('FFBE29','M38 43Q-1 35 19 20Q33 13 49 35Q72 10 84 23Q98 43 58 43L72 62L61 56L59 65L48 45L34 64L32 56L25 60Z')
        p+=both(P('E0771D','M22 27Q32 22 42 37Q24 39 22 27Z')+P('FFF39C','M16 30Q16 13 38 23Q24 20 16 30Z M38 45L31 56L44 44Z'))
        return a[:6]+p+D('E37D25',50,39,9)+D('FFDA52',50,37,8)+D('FFF6AB',48,34,2)
    if i==138:
        return T(a[:4],50,62,.82)+both(P('E22A62','M5 42C4 11 36 3 49 22C30 10 13 20 5 42Z M1 26Q8 0 34 4Q13 6 1 26Z'))
    if i==139:
        return a+P('A668DA','M13 56Q7 19 50 13Q19 23 13 56Z M50 87Q79 80 86 48Q91 79 50 87Z')
    if i==158:
        a=P('AF1F46','M3 63C14 52 20 20 42 27Q50 28 54 22C66 10 82 24 98 21Q88 36 86 55C81 79 30 92 3 63Z')
        a+=P('EA335A','M5 62Q20 49 24 37Q33 24 46 31Q51 32 57 25Q68 15 77 23L95 23Q78 48 56 47L45 54L30 54Z M9 65Q29 55 46 57Q64 53 90 36Q82 75 41 76Q21 76 9 65Z')
        a+=P('F99A9A','M9 61L29 49L36 52L46 50L61 44L69 45L84 35Q74 53 54 54L33 57Z M26 42Q34 25 44 33Q34 32 26 42Z M31 72Q55 74 70 59Q60 76 31 72Z')
        return a+P('BA1849','M26 37L31 52L30 47Z M43 31L46 47L48 38Z M56 24L60 41L60 36Z M72 22L74 34L75 27Z M26 61L25 70L28 63Z M43 62L47 76L46 67Z M65 54L71 62L69 56Z')
    def z(x,y,s,c):
        return T(P('385195','M17 16H83V33L43 66H83V84H17V68L57 34H17Z')+P(c,'M19 17H81V30L39 66H81V79H19V68L61 30H19Z')+P('A4D9FF','M22 19H77L74 22H22Z M22 69H69L33 72Z'),x,y,s)
    return z(20,80,.41,'477CD7')+z(46,51,.48,'3C8EF4')+z(77,20,.50,'3386EC')

@change(501,501,'Circunvoluciones y pliegues del cerebelo')
@change(502,502,'Ramas vasculares sobre los ventrículos y luz en los vasos')
@change(503,503,'Bifurcación y ramas finas de los bronquios')
def organs(i,k,a):
    if i==501:
        h=P('9C385D','M61 74Q81 78 89 65Q83 79 61 74Z M64 79Q78 83 88 72Q81 85 64 79Z M69 83L81 81Q77 85 69 83Z')
        h+=P('FFB5B1','M64 76Q81 80 87 70Q80 82 64 76Z M66 81L80 81L74 83Z')
        h+=P('E5778D','M54 77Q62 79 65 90Q63 82 54 77Z')
        return a[:5]+h+a[5:]+P('AF355B','M12 51Q19 43 26 53Q20 49 12 51Z M52 16Q42 19 47 26Q46 20 52 16Z M70 23Q84 21 84 38Q81 25 70 23Z M40 59Q28 64 36 72Q32 65 40 59Z M54 51Q50 46 57 39Q48 43 54 51Z')
    if i==502:
        return a+P('8B244A','M20 46Q39 36 53 50L52 53Q41 43 35 46Q29 57 30 61L33 46Z M56 54L65 67Q72 72 75 81L65 70L60 76L62 66Z M51 49L48 67L40 76L45 66L37 61L47 64Z')+P('FFA181','M24 43Q36 38 49 47Q35 42 24 43Z M49 49L48 64L50 57Z M64 68L72 76L69 71Z')+P('5196DC','M45 42Q34 52 41 58L31 55L36 54Q36 47 45 42Z M48 45Q41 56 50 69L45 70L54 77L52 70L58 69L49 66Q43 56 48 45Z')
    return a+both(P('AD3F58','M34 47L20 54L22 56L30 53L21 70L31 60L33 71L35 60L30 57Z M31 75Q19 74 10 79Q18 72 31 75Z M25 43L27 36L33 45Z')+P('FFD6C7','M40 43L23 52L30 50L18 60L30 54L25 65L34 54L33 66L36 53L33 52Z M37 50L30 36L30 41Z'))

@change(2612,2612,'Hocico y nariz del mono alineados con el eje de los ojos')
@change(2615,2615,'Orangután con patillas de pelo largo, mejillas y hocico oscuro')
@change(2643,2643,'Orejas plegadas y morro saliente con dos fosas')
@change(2646,2646,'Borde carnoso del hocico y profundidad de las fosas')
@change(2662,2662,'Mofletes, bigotes, boca y puente de la nariz del conejo')
@change(2664,2664,'Ardilla con cola tupida, orejas, nuez y manos curvadas')
@change(2675,2675,'Canguro de perfil con corvejón, orejas y cola de contrapeso')
@change(2694,2694,'Ocelos de la cola, alas plegadas y garganta del pavo real')
@change(2700,2700,'Mejillas y manchas del anfibio')
@change(2708,2708,'Dientes, vientre y cresta del tiranosaurio')
@change(2746,2746,'Pétalos blancos con pistilos y filigrana carmesí')
@change(2769,2770,'Nido de ramillas entrelazadas')
@change(2772,2772,'Perfil de ramas irregulares y raíces expuestas')
def wild(i,k,a):
    if i==2612:
        return a[14:22]+D('FFE5AA',50,66,23,17)+a[23:27]+both(D('88563D',46,58,2,2.4))+P('683732','M32 65Q49 75 68 65Q51 82 32 65Z M29 24Q35 17 45 18Z')
    if i==2615:
        r=P('8A3E24','M45 6Q42 2 38 2Q45 0 52 6Q76 4 86 23Q100 43 90 81L85 72Q76 87 62 91L65 86L50 96L35 86L38 92Q14 79 11 67L8 75Q-2 26 21 14Q27 8 45 6Z')
        r+=P('CC6124','M16 58Q2 34 27 16Q38 6 59 9C83 9 96 44 87 72L84 64Q80 82 54 88L58 83L50 90Q21 84 15 58L11 62Z')
        r+=both(P('FFAA3E','M11 45Q14 14 42 13L29 21L37 19Q20 29 19 43L17 34Z M17 54L28 75L19 67L22 74Z M28 72L36 78L32 78Z'))
        r+=P('733D36','M26 56C13 26 39 21 50 31C66 20 85 33 74 53Q80 71 50 84C25 79 20 67 26 56Z')
        r+=both(D('B6673A',35,45,13,14))+D('C48355',50,64,23,16)
        r+=both(D('2E1E26',35,43,5.1,5.5)+D('FFEDD2',33.5,41,1.8))
        r+=P('51272B','M36 53Q51 44 64 53C64 63 36 63 36 53Z M33 67Q48 71 67 65Q54 77 33 67Z')
        return r+both(D('240F1C',44,56,3,1.9))+P('F4AC6C','M39 52Q50 46 61 52L51 51Z M41 73L58 72L50 75Z')
    if i==2643:
        return a[:23]+both(P('A94863','M9 29L8 9Q9 5 31 16Z')+P('F7829D','M10 24L10 9L25 16L18 15Z'))+D('B34165',50,63,21,15)+D('FF94AA',50,61,19,14)+both(D('87304D',42,61,3.8,6))+P('FFD2CE','M35 55Q50 43 65 55Q48 48 35 55Z')
    if i==2646:
        return a+P('F88AA4','M23 76Q50 83 77 76Q52 88 23 76Z')+both(P('FFB3B9','M7 55C4 17 29 15 40 27Q16 20 7 55Z'))
    if i==2662:
        return a[:-2]+both(D('FFFEF9',43,73,9,7))+both(P('9B7987','M1 65Q14 61 30 68Q11 64 1 67Z M0 75Q14 68 31 72Q15 72 0 77Z M4 84Q20 75 33 76Q15 80 4 84Z'))+P('6C454C','M49 68H51C52 75 58 76 63 71Q59 80 50 74Q40 80 37 71Q46 79 49 68Z')+P('DF7090','M43 65Q50 61 57 65Q51 75 43 65Z')+D('FFCED1',48,65,2.5,1.2)
    if i==2664:
        r=P('803E27','M42 83C-15 76 -1 4 34 4Q51 3 55 18Q61 38 43 47Q28 52 19 34Q18 47 39 51Q50 55 52 64L54 44L51 22Q54 19 64 30L72 25L75 35Q83 40 87 45Q100 49 90 55L73 62L69 81L81 84Q88 91 78 92H50Z')
        r+=P('D37935','M45 79Q8 74 6 46C0 13 41 -6 52 20Q58 47 37 44Q25 44 20 27C8 52 39 49 44 58L52 76L47 63Q60 47 54 24L64 34L72 29V37Q81 39 85 48L92 51Q89 55 71 60L66 82L78 87L53 88Z')
        r+=P('F6B257','M8 47Q8 12 35 11Q12 17 15 45L10 37Z M16 52Q23 70 42 72Q20 71 16 52Z M20 23Q35 7 46 18Q26 15 26 30L24 24Z')
        r+=P('FFE5B2','M88 53L73 52Q67 46 63 49Q56 56 60 81L68 82L71 60Z')
        r+=P('A84D24','M39 85Q25 69 44 59C63 51 71 70 55 81L75 85Q80 91 76 92H51Z M56 28L62 36L57 39Z')
        r+=P('DA8037','M45 85Q30 69 47 61Q60 58 60 68Q58 78 49 81Q69 83 71 89L56 90Z')
        r+=D(ink,75,44,3.5)+D(ink,91,51,3)+D(snow,74,43,1.4)
        r+=P('BC6B21','M78 65Q93 51 94 67Q92 75 83 78Q76 73 78 65Z')+P('633522','M76 68Q72 55 93 58L96 62Q85 61 76 68Z M94 59L95 54L91 56Z')
        r+=P('96451B','M63 56Q69 54 74 61Q83 59 84 65C88 70 62 75 61 61Z')+P('EC9849','M62 59Q68 56 73 64L82 63Q85 65 77 68Q65 71 62 59Z')
        return r
    if i==2675:
        r=P('7B402C','M32 63L47 54L69 31L74 44L66 66L73 82L87 87Q91 91 80 91H68Q62 89 56 67Z')
        r+=P('AA5B2F','M2 81C33 78 30 51 51 40L68 23C53 9 54 2 56 2Q62 3 72 16C73 6 80 1 83 3L79 17Q87 19 90 24Q102 27 94 34L81 34C71 45 76 63 55 66Q49 78 51 85L68 90Q76 96 63 96L41 95Q37 91 39 68Q27 82 2 83Z')
        r+=P('DF9046','M6 81Q31 76 34 61Q38 51 52 42L70 24L57 5Q64 9 70 19L77 19L81 6L78 19Q88 22 92 31L80 30L68 49L51 63L46 84L60 91L42 92Q41 75 40 68Q38 60 36 66Q25 80 6 81Z')
        r+=P('FFDB9D','M72 29Q81 25 86 30L94 31L80 33Q74 37 72 51Q70 63 52 65Q68 56 72 29Z M56 10L66 18L67 22Z')
        r+=P('B96332','M33 73Q35 47 51 46Q68 46 59 58L46 71Q41 78 44 89L38 90Q39 79 37 68Z M63 42Q68 37 70 47L76 54Q82 68 75 65Q67 59 63 42Z')
        r+=P('E9984F','M34 67Q41 43 55 48Q65 51 47 64L40 79L39 65Z M64 43Q66 39 68 45L77 58L75 61Z')
        return r+P('FCC37B','M39 58Q44 46 55 51L47 52Z M46 46L67 29L53 44Z')+D(dark,82,24,2.8)+D(dark,95,29,3)+D(snow,81,23,1)
    if i==2694:
        return a+both(P('044686','M43 58Q30 47 24 65Q23 82 44 84Z')+P('196CC1','M41 63Q27 49 26 67L33 76L30 66L39 78Z')+P('53C7C4','M32 59L38 69L32 64Z M28 62L30 69L27 66Z'))+P('83E9E0','M45 58L50 63L55 58Q50 68 45 58Z M44 65L50 70L56 65Q50 75 44 65Z')
    if i==2700:
        return a+both(P('578323','M5 54Q11 42 23 46Q12 46 5 54Z')+D('498932',38,35,3.5)+D('619331',46,32,1.6)+D('D5F79A',28,43,2.5,1.1))
    if i==2708:
        return P('075C4E','M17 56L20 46L24 54L26 40L32 48L34 34L40 41L42 26L49 31L52 17L61 24L46 37L29 55Z')+a+D('A9D957',42,51,2.8)+D('BFFF6C',49,44,1.6)
    if i==2746:
        return a+sum([T(P('C9365C','M49 32Q46 20 50 16Q54 20 51 32Z'),angle=72*n) for n in range(5)],[])+D('DB3950',50,52,16)+star('FFF6DA',50,52,15,12,.54)+D('FFAE32',50,52,4)
    if i in [2769,2770]:
        base=P('81523B','M6 53L0 41L19 55L9 32L29 60L30 42L36 59L11 72Z M58 70L87 33L83 52L98 43L88 60L87 54L63 77Z')
        straws=P('75412B','M2 44Q23 63 96 65Q48 70 11 52Z M3 72Q57 69 95 51Q50 72 3 76Z M16 60Q40 76 92 76Q56 83 16 60Z M19 79Q49 84 81 63Q49 89 19 79Z')
        straws+=P('EFC07C','M11 56Q45 71 88 61Q52 75 11 56Z M27 77Q72 67 97 55Q77 71 27 77Z M19 65L56 82L43 79Z')
        return base+a+straws
    if i==2772:
        return a+P('633C32','M37 73Q44 61 19 39L39 49Q48 57 45 39Q50 60 57 53L79 36L55 62L59 78Z')+P('BB7541','M47 72L45 44Q44 60 35 49L45 62Z M53 61L72 46L58 59Z')

@change(2781,2781,'Cáscara de mango de amarillo a rojo y hoja doblada')
@change(2806,2806,'Vaina de cacahuete estrangulada y relieve de la cáscara')
@change(2816,2816,'Masa irregular y marcas tostadas del pan plano')
@change(2825,2825,'Lonchas de panceta onduladas con vetas de grasa')
@change(2829,2829,'Pan redondeado y cordón de mostaza continuo')
@change(2853,2853,'Nidos de espaguetis, salsa y hojas de albahaca')
@change(2857,2857,'Rebozado crujiente y cola del langostino abierta')
@change(2861,2861,'Pliegues de masa en abanico y costura de la empanadilla')
@change(2865,2865,'Jarabe de fresa y virutas de hielo en la copa')
@change(2903,2903,'Tarro de cristal con base gruesa y reflejo lateral')
@change(2908,2908,'Esfera con paralelos y meridianos simétricos')
def food(i,k,a):
    if i==2781:
        return P('A24B26','M21 57C30 46 22 17 51 9C83 0 96 37 78 68C66 90 44 99 20 92C-4 86 13 68 21 57Z')+P('E86825','M22 60C37 33 23 22 50 14C87 0 93 47 71 75C59 88 34 97 15 85Q6 77 22 60Z')+P('FFB82E','M20 64Q31 51 33 40C43 23 76 21 75 54C71 77 38 101 14 82Q10 77 20 64Z')+P('FFF39D','M21 72C36 53 33 34 52 33Q39 39 36 52Z')+P('307650','M52 11Q82 -5 96 28Q73 30 52 11Z')+P('81C84A','M54 10Q75 1 94 26L71 14L85 24Z')
    if i==2806:
        p=P('A65320','M4 51C3 23 32 23 47 32Q53 34 61 30C97 12 111 71 74 75C60 77 59 65 43 71C21 81 4 70 4 51Z')
        p+=P('EAA040','M6 48Q9 20 43 34Q50 39 62 32C96 16 107 70 74 72Q55 65 44 67C24 76 6 70 6 48Z')
        p+=P('FFD074','M7 45Q14 23 41 36Q48 42 61 35Q82 22 93 45Q83 36 63 42Q55 48 40 42Q21 35 7 52Z')
        p+=P('C0722A','M10 55Q26 51 43 55Q50 57 77 52L92 53Q79 55 60 57Q41 58 26 55Z M16 40Q8 56 24 68L17 58Z M25 32Q18 53 35 68Q22 50 25 32Z M38 35Q31 48 44 66L39 50Z M63 32Q53 52 68 69Q59 51 63 32Z M74 32Q64 53 80 70Q71 48 74 32Z M83 35Q78 48 89 61Z')
        p+=P('FFE7A0','M8 45Q20 39 42 45Q52 48 68 42Q81 39 91 45Q76 41 63 46Q55 50 39 46Q23 43 8 47Z M13 60Q27 56 43 61L72 58L87 61L68 60L39 63Q18 58 13 60Z')
        return T(p,angle=-38)
    if i==2816:
        return a+P('AB5526','M8 52Q21 40 43 24Q22 42 10 55Z M22 65Q39 45 69 25L50 42L24 68Z M44 73Q62 53 85 39L71 51L48 74Z M63 75L83 58L80 63Z')+P('FFE2A9','M19 48L41 26L28 36Z M34 58L64 32L39 50Z M58 62L84 41L71 50Z')
    if i==2825:
        r=P('9F3025','M1 42C16 26 26 33 39 39C65 50 71 33 90 36L100 56Q77 53 69 64Q58 72 38 61C25 55 20 57 10 66Z')
        r+=P('DF543F','M3 42Q15 29 34 39C70 55 67 34 89 38L96 52Q78 50 66 64Q52 66 37 59Q22 51 11 63Z')
        r+=P('FFBA8D','M3 42Q14 31 33 40Q59 52 68 45L85 39L91 41Q80 41 67 50C37 60 30 28 6 49Z M9 56Q22 41 39 53L61 59Q73 57 81 48Q87 44 94 48Q85 46 72 58Q58 68 41 57Q22 46 10 60Z')
        r+=P('FFDEC2','M12 38Q21 33 36 42L23 38Z M50 50L66 48L61 51Z M58 62L76 54Q68 62 58 62Z')
        return T(r,43,33,.93,-25)+T(r,56,64,.93,-25)
    if i==2829:
        p=P('AB4622','M4 46Q5 16 52 20Q96 17 96 43Q97 48 91 54Q95 76 71 79H27Q5 79 9 57Z')
        p+=P('EF9732','M7 48Q5 20 52 22Q96 21 92 46L83 52H12Z')
        p+=P('FFE399','M14 39Q14 24 54 26L78 29Q27 25 14 39Z')
        p+=P('A53122','M9 65C-2 64 -3 39 15 38L80 36C98 34 103 54 91 62Z')+P('E24E2D','M7 61Q-5 43 15 40L80 38Q99 37 97 51L89 58Z')
        p+=P('FFD838','M9 50C17 34 25 56 32 47C42 37 48 55 57 45C67 35 77 53 90 43C84 60 69 42 61 50C54 59 43 45 35 52C24 62 18 42 9 53Z')
        p+=P('E99230','M10 63Q9 53 29 54L78 51Q92 50 90 62Q85 82 24 76Q10 75 10 63Z')+P('FFD37A','M14 65C13 53 51 58 77 54Q91 54 87 62Q84 73 37 72Q14 74 14 65Z')
        return T(p,52,51,.974,-38)
    if i==2853:
        noodles=P('F1A72C','M12 59C6 45 23 40 35 47C53 34 81 39 87 48Q95 64 79 69Q46 81 14 65Z')
        noodles+=P('BD5527','M16 62Q14 38 37 55Q63 70 77 51Q66 76 36 59Q18 46 16 62Z M23 64Q38 72 61 70Q42 77 23 64Z M44 46Q74 37 85 59Q76 41 44 46Z')
        noodles+=P('FFE89B','M21 63Q19 54 28 57C38 59 48 70 78 62Q57 77 28 60Q20 55 21 63Z M11 59Q13 37 44 50Q64 61 69 49Q67 65 42 53Q16 40 11 59Z M73 46Q92 50 81 65Q84 49 73 46Z')
        return a[:49]+noodles+a[49:]+D('F5D377',39,35,2)+D('FFDD91',48,45,1.8)+D('FFDD91',65,38,1.6)
    if i==2857:
        return a+P('E46D21','M25 67L14 54L12 37L24 19L43 10L63 9L86 29L91 54L80 75L68 84L83 61L83 41L73 27L55 18L41 19L26 30L23 46L29 61Z')+P('FEF59E','M21 38L29 25L44 20L33 27L26 41Z M49 18L63 20L73 30L61 24Z M79 42L78 57L75 46Z')+P('DC4223','M13 68L31 66L34 71L41 80L40 95L27 83L7 92Z')+P('FF8961','M12 84L22 70L25 75Z M27 70L37 78L38 89Z')
    if i==2861:
        p=P('AB612A','M5 70Q10 57 11 46Q15 34 23 32Q24 23 38 22Q50 14 60 22Q72 20 78 33Q93 40 91 57L98 68C84 91 21 89 5 70Z')
        p+=P('E7A956','M8 68L14 46L25 33Q31 24 40 25Q55 18 61 24Q77 25 80 37L89 48L94 68Q63 91 8 68Z')
        p+=P('FFDA95','M9 67Q16 38 39 35Q59 23 80 46L92 67Q47 85 9 67Z')
        p+=P('D78C3F','M21 61Q22 36 35 31Q26 40 21 61Z M32 55Q29 36 44 26Q36 42 32 55Z M49 51Q39 32 51 22Q47 35 49 51Z M66 52Q51 38 61 23Q59 37 66 52Z M77 58Q67 50 72 34Z')
        p+=P('FFF4CD','M15 61Q18 36 33 31Q19 44 15 61Z M25 52Q29 26 41 25Q32 37 25 52Z M38 46Q39 24 50 23Q42 32 38 46Z M53 43L53 24Q58 22 59 25Z M20 66Q43 73 77 66Q50 78 20 66Z')
        return T(p,50,50,1,-29)
    if i==2865:
        return a+P('FF6798','M17 37Q39 20 56 28L81 35L72 47L63 41L53 48L46 37L33 47L30 39L24 47Z')+D(snow,34,32,3)+D(snow,54,34,2)+D(snow,69,38,2)
    if i==2903:
        return a[21:39]+D('B4D2DC',50,83,29,5)+D('E9FFFF',50,82,27,3)+P('FFFFFF','M20 76Q14 40 30 41Q23 50 23 74Z M74 45Q83 57 75 70L74 57Z')
    if i==2908:
        x=D('2666AC',50,50,47)+D('DFF6FF',50,50,43)
        x+=both(P('3385DE','M49 4C14 6 14 94 49 96C22 81 22 19 49 4Z M48 4H50V96H48Z'))
        return x+P('3385DE','M4 48H96V52H4Z M10 23Q50 35 90 23L92 27Q50 40 8 27Z M10 77Q50 65 90 77L92 73Q50 60 8 73Z')

@change(2912,2912,'Nieve quebrada, dos vertientes y estribaciones en primer plano')
@change(2944,2944,'Aleros lacados, tejas y ventanas entre los tejados')
@change(2947,2947,'Celosía y plataformas de observación de la torre de Tokio')
@change(2966,2966,'Caballo al galope con crin, riendas y cuatro cascos separados')
def landmarks(i,k,a):
    if i==2912:
        return P('62819B','M2 91L41 17Q48 5 54 13L69 38L75 35L98 91Z')+P(navy,'M52 13L69 38L75 35L98 91H38L57 49L45 54Z')+P('9DB9CA','M5 88L41 20L30 58L43 50Z M60 69L75 35L71 53Z')+P('E2F2FF','M24 50L44 14Q49 6 55 14L69 38L75 35L83 54L74 48L68 55L59 42L52 58L45 43L35 51L36 42Z')+P(snow,'M25 49L44 14Q48 8 52 11L43 31L40 28Z')+P('28837D','M2 91L20 64L56 91Z M44 91L83 63L98 91Z')+P('135A67','M2 91L20 64L22 77L32 80L40 91Z M66 91L83 63L81 79Z')
    if i==2944:
        b=P(navy,'M17 88H83L78 63H22Z')
        for s,y in [(1,54),(.8,35),(.6,18)]:
            tier=B('FAF0D8',19,37,62,24,1)+B('653C39',42,40,16,21,2)+P('A46C44','M49 42H51V61H49Z')
            tier+=both(P(navy,'M24 45H29V56H24Z M32 45H37V56H32Z')+P('25AA96','M4 35Q30 34 50 13V38L13 42Z'))
            tier+=P('174C56','M2 34Q50 40 98 34Q94 43 84 43H16Q6 42 2 34Z')+P(gold,'M4 35Q50 39 96 35Q50 44 4 35Z')
            tier+=both(P('8EDFC3','M15 34Q33 31 48 16Q40 30 15 34Z M32 35L47 24L39 35Z'))
            b+=T(tier,50,y,s)
        return b+both(P(gold,'M40 1Q39 9 50 7V11Q36 11 40 1Z'))
    if i==2947:
        truss=P('C23D3E','M9 96Q33 71 46 20H50Q39 66 18 96Z M21 96L37 68L45 26H47L41 68L29 96Z M14 88L34 82L26 74L39 69L30 64L41 58L35 51L44 45L39 41L46 34L42 33L44 30L49 35L42 41L47 46L38 51L45 59L34 64L43 70L32 75L39 84L15 91Z')
        truss+=P('FFF4E4','M33 53L39 39H45L42 53Z M21 80L28 69H40L35 80H31L34 73L25 80Z')
        return both(P('A6A7BF','M34 54L39 37H46L43 54Z M19 81L27 68H41L36 81H30L33 75L26 81Z')+truss)+P('F0503A','M21 88Q50 54 79 88L70 73H30Z')+B('D24732',47,3,6,27,3)+B(snow,47,10,6,7,0)+B(red,39,23,22,10,2)+B(navy,39,26,22,4,0)+B(gold,41,26,18,2,0)+B(red,26,56,48,13,2)+B(navy,26,59,48,7,1)+B(honey,28,60,44,3,1)+P(navy,'M35 60H38V65H35Z M48 60H52V65H48Z M62 60H65V65H62Z')+D(gold,50,5,3)
    b=a[29:45]
    b+=P('94472D','M44 62Q41 67 31 63L17 76L22 80L33 71Q42 77 53 68L62 70L77 83H84L70 62Z')
    b+=P('8A3F2B','M62 50C82 40 84 60 96 53Q94 66 80 63L86 67Q75 68 69 61Z')
    b+=P('E89B4E','M65 51C80 45 84 60 92 56Q83 63 77 56Z')
    b+=P('A55A32','M13 57L21 48L21 40L28 45C35 41 39 49 45 51C59 54 65 45 73 54Q78 60 71 70L65 75L67 84H61L56 73L59 69Q51 72 42 68L37 75L21 83L18 78L31 69L35 61L29 55L19 64Q10 66 13 57Z')
    b+=P('F2AC62','M15 57L24 48L23 43L29 48C37 47 36 55 52 55Q75 48 72 62Q70 68 61 74L64 82L59 73L63 65Q51 71 40 63Q36 76 24 78L33 70L38 61L30 51L19 61Z')
    b+=P('933837','M27 45Q33 39 38 44L45 48L42 54L47 57Q41 60 36 55L33 50L29 48Z')
    b+=P(blue,'M43 52Q52 55 60 51Q63 65 51 65Q43 65 43 52Z')+P(gold,'M40 51Q51 53 61 50L62 54Q51 57 40 54Z M19 52L24 58Q31 62 43 54Q29 68 21 59Z')
    b+=P(ink,'M18 76L23 80L20 84L14 79Z M15 76L19 72L22 75L17 79Z M60 81H66L69 85H61Z M78 79L82 78L87 83H81Z')+D(ink,25,51,2)+D(ink,16,59,1.3)+D(gold,51,60,2.4)
    return b+a[-2:]

@change(3013,3013,'Fijaciones y reflejos en perspectiva sobre los raíles')
@change(3023,3023,'Caña fundida con argolla hueca y uñas curvas')
@change(3030,3030,'Proa en tres cuartos, cabina inclinada y estela de espuma')
@change(3046,3046,'Tirador telescópico, esquinas reforzadas y etiqueta de equipaje')
@change(3047,3048,'Tapas torneadas, reflejo del cristal y grano de arena')
def road(i,k,a):
    if i==3013:
        return a+both(P('E2E9F1','M15 97L35 28H37L18 97Z')+P('252F49','M14 80H20L19 84H12Z M20 63H24L23 66H19Z M26 49H29L28 51H25Z M30 38H33L32 40H29Z'))
    if i==3023:
        b=both(P('374F74','M45 73L45 24H50V93Q17 85 10 66L3 70L5 45L27 57L19 60Q26 73 45 77Z'))
        b+=D('435579',50,18,15)+D('DBEEFA',50,18,8)+D('354568',50,19,6)+B('405A7A',18,34,64,10,5)
        return b+P('9AB5CD','M37 18Q41 3 55 6Q42 7 37 18Z M47 45H49V80L47 78Z M6 48L21 57L8 53L5 64Z M17 66Q26 80 42 81Q24 82 17 66Z M21 38Q21 35 26 35H75L27 38Z')+both(D('718FAB',19,39,6))
    if i==3030:
        b=P('419CBE','M1 81Q20 72 48 75Q73 75 98 68Q97 92 66 90Q22 93 1 81Z')
        b+=P(navy,'M29 48L37 20H68L83 43L93 50L87 66L32 86Q12 76 2 46Z')
        b+=P('DBEDF7','M4 47L26 44L37 20L68 21L85 44L93 49L89 56L31 69L11 62Z')
        b+=P('23669A','M33 42L40 26L56 27L55 40Z M60 27H66L77 41L59 40Z')
        b+=P(ice,'M43 27H48L37 39Z M53 27H55L47 37Z M62 28H65L70 37Z')
        b+=B(navy,31,17,42,6,3)+P(coral,'M38 17V4L55 10L41 13V17Z M8 52L33 57L91 49L90 53L33 62L10 56Z')+P(snow,'M3 46Q43 34 93 47L33 54Z')
        b+=P('586D88','M5 50L32 56L32 83Q14 71 5 50Z')+P('B9D2E4','M6 48L32 55V65L14 58Z')
        for x,y in [(46,69),(59,66),(71,63),(81,61)]:b+=D(ice,x,y,3)
        return b+P('8EE3EA','M1 70Q17 74 25 80Q34 75 43 81Q53 70 67 76Q82 67 99 66Q85 79 68 79Q54 86 44 85Q16 90 1 70Z')+P(snow,'M12 74Q23 70 30 79Q38 72 46 78Q59 68 67 75Q56 72 45 83Q35 76 28 83Z')
    if i==3046:
        return a+both(B('354669',17,23,11,7,3)+B(navy,17,74,11,8,3)+P('80C4FF','M25 36L25 69Q21 51 25 36Z'))+T(B('FFAC4D',50,36,23,14,3)+B('FFF2C9',54,40,15,3,1)+P('663C4A','M52 42L42 34L45 32Z'),50,48,1,18)
    return a+both(P('F8C990','M16 17H18V83H16Z M14 5H48L12 8Z M14 87H48L12 90Z'))+P('64B2C7','M69 18Q68 35 54 44Q71 39 72 18Z M54 54Q71 67 70 81L73 82Q73 64 54 54Z')+D(honey,43,78,2)+D(honey,48,75,1.4)


@change(3097,3097,'Estela curva de dos colores y firmamento con profundidad')
@change(3128,3128,'Tres explosiones de fuegos artificiales con trazas y chispas')
def sky_lights(i,k,a):
    b=B('263865',4,5,92,92,13)+B('384F85',4,3,92,91,13)
    if i==3097:
        b+=star('B5ECFF',21,21,6)+star(ice,80,74,7)+D(snow,33,73,2)+D(snow,70,53,1.8)
        return b+P('FF8738','M13 85Q19 37 63 23L73 38Q32 47 13 85Z')+P('FFD650','M14 72Q24 35 62 25L67 31Q34 38 14 72Z M24 82Q38 49 67 43Q38 59 24 82Z')+P(honey,'M24 50Q42 22 63 22Q39 35 24 50Z')+T(star(gold,50,50,23,5,.54),66,31,1,16)+P(honey,'M49 22L61 23L71 10L69 25L56 30Z')
    for x,y,s,col in [(64,30,.69,'6DE8DE'),(64,68,.65,'FF829A'),(34,45,1.03,gold)]:
        rays=[]
        for j in range(10):
            rays+=T(P(col,'M49 43Q47 27 52 24L54 26Q50 29 49 43Z')+D(honey,56,22,1.6),50,50,1 if j%2 else .8,j*36)
        b+=T(rays+star(snow,50,50,10,7,.4),x,y,s)
    return b+P(honey,'M27 92Q42 70 34 57Q45 73 27 92Z M72 91L65 82L67 87Z')
@change(3114,3116,'Paños y varillas en perspectiva, asa redonda o mástil clavado en la arena')
def brolly(i,k,a):
    rain=i==3115;beach=i==3116
    c,m,l=('B85129','FF792B','FFF0CC') if beach else ('324897','2776E5','62BFFB') if rain else ('922A4E','ED3957','FF7D79')
    b=B(navy,47,5,6,79,3)+B('8DB3C1',48,6,2,75,1)
    if beach:
        b+=P('FFBB63','M13 92Q37 66 78 81L93 92Z')+P('FFE5A6','M13 92Q31 72 57 77Q37 78 28 92Z')
    else:
        b+=P('884436','M46 74H54V84C54 103 26 103 26 84Q30 77 34 84C34 93 46 92 46 84Z')+P('F7AE6E','M29 84Q31 94 40 95Q30 96 29 84Z')
    top=P(c,'M2 57C1 -7 99 -7 98 57Q86 46 74 57Q51 47 26 57Q15 46 2 57Z')
    top+=both(P(m,'M4 51Q9 12 49 10Q24 22 24 52Q14 45 4 51Z')+P(l,'M27 51Q31 16 50 10V50Q35 46 27 51Z'))
    top+=P(snow if beach else 'B1E4FF' if rain else 'FFCED0','M11 37Q19 19 41 13Q21 23 11 37Z M32 36Q35 23 45 17Q37 25 32 36Z')
    b+=top
    if rain:
        b=T(b,50,55,.90)
        for x,y in [(15,9),(28,5),(75,6),(90,18),(6,34)]:
            b+=T(P('61CBF5','M50 43Q58 54 51 56Q43 57 50 43Z')+D(ice,48,53,1.3),x,y,1,18)
    return T(b,51,50,1,11) if not beach else b
@change(3119,3120,'Brazos de rama, botones, bufanda a rayas y sonrisa de carbón')
def frost(i,k,a):
    return a+both(P('934823','M12 53L3 52L3 49L11 50L12 41L15 42L15 55Z'))+P('FFC451','M28 52H34V59H28Z M40 52H45V59H40Z M52 52H57V59H52Z M66 60H73V64H66Z M66 69H73V72H66Z')+D(ink,41,43,1.5)+D(ink,46,46,1.6)+D(ink,52,47,1.6)+D(ink,58,45,1.5)
@change(3141,3141,'Sobre rojo con pliegues, moneda china y remate dorado')
@change(3176,3176,'Camiseta de corredores con sisas curvas y dorsal sujeto')
@change(3189,3189,'Ranura cromada, palanca y reflejos en los rodillos')
def prizes(i,k,a):
    if i==3141:
        return B('9B193C',16,4,68,93,7)+B('E62943',16,3,67,90,6)+P('AC1639','M17 10H82V32L50 57L17 32Z M17 88L41 58L21 89Z M79 88L59 58L76 89Z')+P('FF5B48','M17 10Q17 4 23 4H76Q82 4 82 10V28L50 52L17 28Z')+P(gold,'M17 26L50 49L82 26V29L50 53L17 29Z M23 14V9H77V14L75 11H25Z M21 80L25 85H75L79 80V87H21Z')+D('9B193C',50,50,19)+D(gold,50,49,18)+D('CF7620',50,49,14)+D('FFCA44',50,50,13)+B('BB341D',44,43,12,12,1)+P(honey,'M32 49Q32 31 51 31Q37 34 32 49Z M44 56H57V44L59 58H44Z')
    if i==3176:
        return P('143B93','M25 5L39 3Q50 11 61 3L75 5Q70 29 87 36L83 94Q50 98 17 94L13 36Q30 29 25 5Z')+P('3288F2','M29 7L37 5C38 34 62 34 63 5L71 7Q66 29 83 39L78 91Q50 95 22 91L17 39Q34 29 29 7Z')+both(P('A6F3FF','M24 9L29 7Q32 32 16 40L14 36Q27 29 24 9Z M36 4H40Q41 20 50 20V25Q37 24 36 4Z M18 45Q20 61 31 76Q21 71 18 45Z'))+B(snow,30,36,40,35,3)+P(navy,'M40 43H60V48L50 65H43L53 49H40Z')+both(D(navy,34,40,1.5)+D(navy,34,67,1.4))
    return a+P('AC4151','M35 23H37V55H35Z M55 23H57V55H55Z')+P(snow,'M15 25L25 24L15 45Z M83 13Q84 7 90 8Z M85 28L87 29V51L85 52Z')+B('FF9E34',14,84,48,3,1)
@change(3193,3193,'Piñata de burro con flecos de papel, hocico y patas articuladas')
def pinata(i,k,a):
    b=P('983F99','M25 43Q4 44 6 25L11 33L16 23L19 37L24 35Z M27 55H42L34 89L19 87Z M61 55H73L84 86L71 89Z')
    b+=P('07B3BA','M19 48L64 41L65 22L58 5Q68 3 73 18L83 7Q86 10 82 21L97 34Q98 39 91 45L76 41Q85 51 77 64L72 94L57 94L59 68L38 70L22 95L7 91L17 61Q14 55 19 48Z')
    b+=P('D84087','M59 16L69 21L61 40L77 50Q75 77 55 70L36 71L25 88L10 83L18 60L19 48L54 44Z')
    for y,c in [(41,'792493'),(47,gold),(53,teal),(59,'F04A69'),(65,'FFC741')]:
        b+=T(P(c,'M21 45Q37 41 66 43L70 51L63 49L60 52L54 50L50 53L46 51L40 53L35 51L29 54L26 52L17 54Z'),50,y,1,4)
    return b+P('FFCB3B','M57 78L75 81L73 87L57 85Z M9 84L25 88L22 94L7 91Z M67 36L78 24L82 27L73 40Z')+P('FFA8C5','M84 38L92 30Q100 36 93 45L86 44Z M63 9L70 18L67 18Z')+D(snow,76,25,5.4)+D(dark,77,25,3.8)+D(snow,78,24,1.3)+D(dark,93,36,1.6)+P('412061','M8 30L15 38L12 38Z M15 71L28 75L26 79L12 75Z')


@change(3237,3237,'Suela asimétrica y tiras en relieve a ambos lados del empeine')
@change(3280,3280,'Guitarra eléctrica de doble escotadura, pastillas, trastes y clavijero')
@change(3295,3296,'Pila cilíndrica con bornes visibles y nivel de carga')
@change(3302,3302,'Ratón con dos botones, rueda y faldón curvo')
@change(3313,3313,'Televisor de tubo con patas, mandos, antenas y reflejo del cristal')
@change(3317,3317,'Cinta con ventanillas, carretes y etiqueta manuscrita')
def studio(i,k,a):
    if i==3237:
        b=P('155079','M19 30C19 -2 79 -9 81 30C81 51 71 59 71 79C71 108 27 101 27 78C26 56 18 49 19 30Z')
        b+=P('26BCC6','M19 25C21 -4 80 -6 81 25C80 45 70 56 70 75C69 99 28 96 27 74C27 56 18 43 19 25Z')+P('7AEAD8','M23 32Q20 5 54 7Q28 9 23 32Z M30 70Q32 86 48 89Q29 88 30 70Z')
        b+=P('177F8A','M22 56Q24 34 58 22Q76 40 75 54L70 63Q65 44 57 37Q37 43 27 64Z')+P('F4F7F1','M21 51Q24 28 58 19Q76 27 76 48L72 56Q67 36 57 31Q35 37 25 58Z')+D(gold,57,25,6)+D(honey,56,23,2)
        return T(b,50,50,1,29)
    if i==3280:
        b=P(wine,'M27 88C9 87 7 62 26 60C35 59 24 48 48 41Q38 58 53 53Q70 52 69 37Q81 47 67 62C59 73 70 78 54 89Q39 99 27 88Z')
        b+=P('F13859','M26 84C12 79 11 67 26 63Q34 61 34 54L41 49Q40 61 59 55L69 46Q71 52 64 58C55 67 66 77 51 86Q37 94 26 84Z')
        b+=P('FFE9D9','M23 68Q39 69 45 53L64 58Q48 71 53 81L39 84Q39 72 23 68Z')
        b+=P('7F3E2C','M43 54L79 9L90 10L87 20L51 61Z')+P('403141','M46 54L78 15L84 21L52 59Z')
        b+=P('FFBA6E','M75 15Q77 3 93 4Q95 12 86 22Z')+D(navy,86,10,2)+P('C5DDEC','M52 48L60 54L58 56L50 50Z M60 39L68 45L66 47L58 41Z M67 30L75 36L73 38L65 32Z M73 22L81 28L79 30L71 24Z')
        b+=P(navy,'M29 70L32 66L44 76L41 80Z M38 60L41 57L52 66L49 69Z')+P(ice,'M35 72L82 14L37 74Z')+D(navy,49,81,2.1)+D(navy,55,76,2.1)
        return b
    if i in (3295,3296):
        b=B(navy,38,3,24,16,5)+D('778CA7',50,5,12,3)+B('5D708A',22,14,56,80,7)+D(navy,50,92,27,6)+B('B0C7D6',23,15,54,76,6)+D('CFDFE8',50,16,27,6)+D(navy,50,14,13,4)
        b+=B('344961',27,23,46,65,6)
        b+=B('37C467',28,24,44,63,5) if i==3295 else B('F43E58',28,72,44,15,4)
        b+=P('E3FFF5','M30 33Q31 25 37 26L35 81L30 78Z')+B(snow,40,52,22,5,2)
        return b+(B(snow,48,44,5,21,2) if i==3295 else [])
    if i==3302:
        b=P(navy,'M14 48C14 -11 86 -11 86 48V62C86 111 14 111 14 62Z')
        b+=P('D4E3EE','M15 44C15 -9 85 -9 85 44V56C85 100 15 100 15 56Z')+P('8395AC','M18 65Q51 94 84 54Q84 81 53 88Q27 90 18 65Z')
        b+=P(navy,'M48 4H52V42Q72 42 85 49V52Q50 40 15 52V49Q28 42 48 42Z')+B(dark,44,18,12,21,6)+B('7293B5',46,19,8,15,4)+B(ice,48,21,4,4,2)+P(snow,'M22 39Q22 16 41 11Q28 16 22 39Z')
        return b
    if i==3313:
        b=both(P('304560','M47 36L22 7L25 4L51 32Z M20 81H32L28 95H16Z')+D(navy,24,6,3))
        b+=D(navy,50,30,15,8)+B('56423F',3,29,94,59,9)+B('946249',4,27,92,57,8)+B('344057',8,31,66,50,9)
        b+=P('4DABC1','M16 37Q37 31 65 37Q73 52 65 75Q41 81 16 75Q9 60 16 37Z')+P('96DDE8','M19 39Q39 34 63 39L38 64L15 69Q12 50 19 39Z')+P(snow,'M19 53Q18 36 34 40Z M27 53L44 39L48 39Z')
        for y in (41,57):b+=D(dark,84,y,7)+D('ECC994',84,y-1,5)+P(navy,f'M81 {y+1}l5 -6l1 2l-5 6Z')
        return b+P('47292D','M78 68H91V70H78Z M78 72H91V74H78Z M78 76H91V78H78Z')
    if i==3317:return a+P(ice,'M12 32H21L13 37Z M67 57L78 51L76 57Z')+P('8BA5C5','M8 75H16V77H8Z M77 75H88V77H77Z M8 20H90V22H8Z')
@change(3338,3338,'Periódico enrollado con papel interior, bandas de texto y faja')
@change(3370,3370,'Pincel con virola, cerdas afiladas y punta cargada')
@change(3380,3380,'Anillas individuales y hojas superpuestas en el bloc')
@change(3415,3415,'Mango calado, remaches, bisel y dientes de sierra')
def bench(i,k,a):
    if i==3338:
        b=B('7486A2',2,27,96,46,20)+B('E3EAF1',2,25,96,44,18)+P('9DACBE','M4 54Q9 62 24 61H85L82 70H23Q7 71 4 54Z')+D('95A6B9',80,47,17,22)+D('F8FFFF',81,47,13,18)+D('8D9FBA',81,47,9,13)+D(snow,79,47,7,9)+D('92A4BA',81,47,4,6)
        b+=P('6C83A0','M12 38H34V42H10Z M10 46H30V48H10Z M10 51H30V53H10Z M12 56H28V58H12Z M51 37H63V49H51Z M52 54H62V56H52Z M52 59H64V61H52Z')
        return T(b,50,50,1,-35)+T(P(red,'M37 25H52Q42 47 52 70H37Q26 47 37 25Z')+P('FF8899','M36 32H49L47 38H34Z'),50,50,1,-35)
    if i==3370:
        return P('8A4131','M41 49L84 6Q92 0 96 9Q97 13 92 18L51 60Z')+P('D17642','M45 47L86 6Q92 3 93 9L52 53Z')+P(honey,'M59 37L88 8L90 9Z')+P('824534','M6 91C23 86 9 52 39 48L51 61C53 81 29 99 6 91Z')+P('D47D33','M15 88Q21 84 22 69Q25 53 37 54L46 64Q37 82 28 80L36 68Z')+P('EE384A','M5 92Q17 87 18 69Q25 77 32 73Q31 81 42 81Q26 99 5 92Z')+P('FF93A0','M13 90Q22 83 21 77Q26 86 13 90Z')+P(navy,'M29 49L46 34L64 52L50 70Z')+P('A3BED1','M32 50L46 37L61 52L49 65Z')+P(snow,'M35 52L49 39L52 42L38 55Z M42 43L57 57L54 58Z')
    if i==3380:
        b=B('627797',10,12,80,85,7)+B('A5B6CE',12,10,76,83,6)+B('FBF6E8',13,9,74,79,4)
        for x in range(23,84,14):b+=D(navy,x,18,4)+B('3A4B61',x-3,3,6,16,3)+B(ice,x-2,5,2,9,1)
        return b+P('82B7D7','M17 33H83V35H17Z M17 45H83V47H17Z M17 57H83V59H17Z M17 69H75V71H17Z')+B('FF8787',29,25,2,58,1)+P('CECCBE','M68 88L87 70V84L83 88Z')+P(snow,'M67 87L71 71L86 69Z')
    b=P('61748B','M6 63L64 17L85 43L16 90Z')+P('B6C7DC','M5 61L63 16L82 39L17 88Z')+P('E1EDF1','M6 62L59 20L62 25Z M14 76L49 47L21 80Z')
    for j in range(8):b+=P(navy,f'M{14+7*j} {86-5*j}l10 -6l-1 8Z')
    b+=P('8E3E20','M56 19L74 5Q79 1 83 8L99 33Q101 38 96 41L77 54Q73 57 69 50L54 27Q51 22 56 19Z')+P('DC763E','M58 19L76 6Q79 5 82 10L96 33Q98 35 94 38L76 50Q74 51 71 46L57 25Z')+P('78311F','M66 21L76 14Q80 13 81 16L91 31Q92 34 89 36L80 41Z')+P('F8CE8C','M70 22L78 17L89 33L81 38Z')+D(navy,62,23,2)+D(navy,74,42,2)
    return b


@change(3501,3501,'Pantalla centrada con altavoz y botón dentro de la carcasa')
@change(3523,3523,'Exclamación y centrado óptico de la leyenda ON!')
@change(3595,3595,'Bastón de Asclepio con serpiente continua que alterna delante y detrás')
@change(3607,3607,'Rizo continuo con cruce definido y terminales redondos')
def sym(i,k,a):
    if i==3501:return a[:1]+B(ink,33,20,34,60,6)+B('CEDFF0',37,30,26,38,2)+P('9AB5D0','M37 68L63 39V68Z')+B(snow,44,24,12,2,1)+D(snow,50,74,2.7)+a[-4:]
    if i==3523:
        return [v if j%4<2 else T([v],43,50)[0] for j,v in enumerate(a)]+B('ACBDD1',69,66,12,19,3)+D('ACBDD1',75,90,5.3)+B('465675',71,68,8,15,2)+D('465675',75,90,3.8)
    if i==3595:
        return P('108D78','M56 18C87 27 80 46 58 47C36 49 33 55 54 62Q78 70 53 82L50 76Q62 71 42 68C20 64 18 42 52 38Q75 34 52 27Z')+B('305894',45,6,10,89,5)+B('578FC9',47,10,3,80,1)+D(gold,50,8,7)+P('46C8A3','M17 28C20 14 43 12 56 18L60 29Q44 25 36 29Q26 34 17 28Z M31 60C17 43 43 39 61 36L64 45Q31 50 31 60Z M62 64Q72 74 52 82Q37 86 31 92Q31 80 50 75Q64 72 62 64Z')+D(ink,27,24,2.4)+P(honey,'M24 19Q35 13 52 20Q31 17 24 19Z')
    return P('465675','M8 74C35 62 68 33 59 23C48 11 31 28 44 45Q63 67 90 69C98 69 98 82 90 82Q54 79 32 50C6 13 64 -11 73 22C80 50 32 76 13 86Q3 89 8 74Z')+P('869BBC','M8 77Q35 63 48 52L50 55Q32 69 8 77Z M33 29Q33 12 53 12Q36 15 33 29Z M59 61Q71 69 92 71Q82 74 59 61Z')
@change(3744,3744,'Dragón de Bután con escamas, barba y mechones')
@change(3750,3750,'Palmera en el disco del cantón de las islas Cocos')
@change(3803,3803,'Tallos, hojas de caña y disco solar en Guadalupe')
@change(3847,3847,'León de Sri Lanka con sable curvo, melena, cola, garras y hojas en los vértices')
@change(3865,3865,'Loto de cinco pétalos, puente y reflejo en Macao')
@change(3889,3889,'Daga curva y cinturón sobre las espadas de Omán')
@change(3953,3953,'Rayos alternos y rostro del Sol de Mayo de Uruguay')
def details_flags(i,k,a):
    y='FFD045';s='FFFFFF';earth='9C5333';f='982740'
    if i==3744:
        return a+P(s,'M63 32L59 24L69 30L66 25L75 31L74 35Z M40 48L36 42L45 45L51 39L51 46Z M84 37Q87 44 78 46Q85 42 82 37Z M30 61L17 56L24 62Z')+P(earth,'M45 51Q48 55 48 50Q51 54 51 49Q54 53 54 48L55 52Q49 56 45 51Z M62 37Q66 41 66 36Q68 39 68 35Q69 43 62 37Z M84 35L90 37L78 37Z M31 59L36 61L33 56Z')
    if i==3750:
        return a[:3]+P('845029','M16 43Q21 39 19 30L21 30Q24 39 20 43Z')+P('00663E','M20 31Q13 30 11 36Q11 30 16 30Q13 29 11 31Q15 25 19 29L15 25Q21 25 21 29Q25 23 28 27L23 29Q29 28 30 34L22 31Q27 33 26 38Q24 33 20 31Q17 33 15 38Q14 34 20 31Z')+a[4:]
    if i==3803:
        return a[:11]+P('5FB04C','M9 75L68 55L89 42L71 57L93 55L74 60L86 67L66 61L11 80Z')+P('076C43','M11 77L76 54L70 58Z M14 80L69 60L70 62Z')+a[11:]+D('F2A326',49,61,12)+D(y,49,61,11)
    if i==3847:
        b=a[:5]+P(y,'M40 23Q47 23 48 29Q40 30 40 23Z M89 23Q88 30 82 29Q82 24 89 23Z M40 77Q40 70 48 70Q46 77 40 77Z M89 77Q83 77 82 70Q89 70 89 77Z')
        b+=P(y,'M47 54Q40 44 43 31L49 48L52 48L51 51L49 51L50 58L47 58L46 52L43 53L42 50L46 49Z')
        b+=P(y,'M58 34L57 31L62 33Q66 30 68 34Q74 37 69 44C74 44 78 43 81 48C90 40 72 39 79 31Q83 27 87 30Q88 35 81 36C92 42 87 49 82 52L81 58L86 65H79Q77 63 81 62L74 57L72 66L65 67Q65 63 69 63L69 55L64 56L62 66H55Q55 63 59 62L57 53L49 54L48 49L57 49L61 43L55 44L54 41L59 40L53 40L51 36L56 36Z')
        b+=P(f,'M63 33Q72 37 64 44Q68 37 63 33Z M67 43L63 49L62 46L60 51L64 50L63 53Q70 50 67 43Z M73 55Q70 48 78 47Q73 50 75 54Z M82 34L85 31L82 32Z M52 36L55 36L53 38Z')+D(f,59,36,1.3)+P(y,'M52 42Q49 44 48 40Q50 42 53 41Z')
        return b
    if i==3865:
        petal=P(s,'M49 56Q38 55 33 41Q42 43 45 49Z M44 56Q33 57 27 49L35 49Z M26 58H50V61H46L43 60H35L32 62Z')
        return a[:7]+both(petal)+P(s,'M50 55Q40 45 50 34Q60 45 50 55Z M31 64H69L66 66H34Z M35 68H65L61 70H39Z M42 72H58Q50 75 42 72Z')
    if i==3889:return a+P(s,'M13 21H19L17 24L18 28H23V30H19Q19 37 10 34Q16 34 14 30H9V28H14L15 24Z')+P('C12D3D','M15 22H17V23H15Z M11 28H21V29H11Z M17 30Q18 33 15 33Z')
    if i==3953:
        b=a[:11]
        for j in range(8):b+=T(P(y,'M48 43L50 34L52 43Z M51 42Q51 38 56 37L56 35Q59 39 55 40L54 44Z'),22,35,1,45*j)
        return b+a[12:16]+P(earth,'M17 33Q19 31 21 33Z M23 33Q25 31 27 33Z M22 33L21 37H23Z M19 38Q22 37 25 38Q22 39 19 38Z')


# Optical follow-up after the 48px comparison
@change(2620,2620,'Caniche con corvejones curvos, pompones redondos, pecho rizado y collar')
def poodle(i,k,a):
    b=P('536A8D','M24 50L38 53Q38 66 31 73L34 82Q47 94 35 94H30Q25 95 25 86L21 72Z M54 51H65L60 79L63 88Q73 93 66 95H55Q51 94 54 88L51 78Z')
    b+=P('A0B4D1','M24 61H34Q34 67 28 72L32 83Q42 91 33 91Q26 91 28 82L24 72Z M55 60H60L57 78Q58 87 64 91H56Q57 87 54 80Z')
    b+=a[2:5]
    b+=P('606F8F','M10 58C8 42 21 32 36 36Q48 40 56 29C63 20 81 27 81 45Q85 57 77 61Q80 66 74 70L73 85C85 87 92 97 78 97Q61 99 65 88L62 69Q54 69 50 61Q39 58 29 63Q18 71 18 85C31 90 31 99 17 97Q5 98 9 89Q10 82 10 58Z')
    b+=P('D6E4F6','M13 57C11 43 22 35 35 39Q47 42 58 30Q77 24 78 46Q83 56 74 60Q77 66 71 68L70 88Q92 96 68 94L64 66Q55 67 52 58Q41 55 27 61Q15 70 15 88Q33 96 12 94Z')
    for x,y,r in [(29,79,6),(55,80,6),(14,81,9),(68,81,9)]:
        b+=D('7085A4',x,y,r+1.5)+D('CFDFEF',x,y-1,r)+D(snow,x-1,y-4,r*.67,r*.42)
    b+=a[7:10]+P('CCD9EF','M13 23Q19 27 24 20Q23 27 13 23Z M52 49Q60 54 66 48Q63 59 52 49Z M67 52Q74 53 76 48Q76 56 67 52Z')
    b+=a[10:]+P('A2BAD6','M51 40Q56 43 58 39Q61 43 65 37Q64 44 59 43Q53 46 51 40Z M70 9Q73 4 77 11Q73 9 70 11Z')+D('345675',18,94,1)+D('345675',75,94,1)
    return b
@change(2956,2956,'Tienda con faldón, entrada abierta, vientos y piquetas')
@change(3111,3111,'Espiral abierta y continua con ojo interior')
@change(3121,3122,'Cometa con dos colas y meteoro con frente incandescente y fragmentos')
def outdoor(i,k,a):
    if i==2956:
        b=both(P('6A5870','M4 86L47 10L45 18L6 87Z M2 80L8 89L6 91L0 82Z'))+P('773D38','M7 86L41 9L62 12L96 78L68 93Z')
        b+=P('E85135','M11 83L41 9L62 12Q76 56 96 78L68 90L41 16Z')+P('FF9D36','M41 10L62 13Q71 45 93 76L69 86Z')
        return b+P('F4C055','M8 83Q31 43 41 9L66 91L57 90L40 29L19 85Z')+P('39394B','M21 84L41 29L57 89Z')+P('89543D','M26 82L49 71L55 87Z')+P('FF862F','M16 84L41 24Q39 67 16 84Z')+P('FFDD80','M44 13L62 14L74 49L61 19Z M18 83L28 63L23 80Z')+P('843D38','M58 14L89 77L85 78Z M45 12L39 4L37 5L41 12Z')
    if i==3111:
        return P('2264BF','M53 3C61 3 62 14 54 15C8 18 7 82 54 82C92 82 95 32 62 32C34 32 33 64 55 64C67 64 67 51 60 51Q54 57 49 51C46 42 54 38 62 38C90 40 83 77 54 77C12 77 18 19 61 19C112 18 111 97 54 97C-11 97 -10 6 53 3Z')+P('43B4FF','M52 4Q6 10 10 52Q13 14 53 10Q58 8 52 4Z M34 46Q42 15 76 24Q41 20 34 46Z M47 92Q77 98 89 73Q71 94 47 92Z M54 43Q61 37 71 45Q63 42 54 46Z')
    if i==3121:
        b=P('E74331','M91 7Q56 11 20 63L35 87Q42 57 91 7Z')+P('FF9033','M98 22Q76 23 48 36Q65 15 81 5Q17 25 8 64L40 86Q58 48 98 22Z')+P(gold,'M89 27Q56 40 35 70L13 57Q31 26 58 18L36 45Z')
        b+=D('C75320',26,72,22)+D('F77A26',26,72,19)+D('FFBF37',26,71,16)+P(honey,'M13 73Q10 55 31 55L53 42L38 63Q29 82 13 73Z')+D(snow,22,66,8)+star('FF8B22',72,78,8)+star(red,62,90,4)
        return b
    b=P('C32F50','M16 55Q23 21 69 5L63 22L97 4L79 33L97 27Q80 73 48 83Z')+P('FA5D35','M19 54L51 21L50 34L88 12L62 44L88 36L49 75Z')+P('FFD24A','M22 51L65 30L50 49L78 45L53 69Z')
    return b+D('5E323A',32,68,28)+D('BB6540',32,66,25)+D('F5A85C',29,63,21)+P('FFCA74','M10 64Q16 36 42 49Q20 45 10 64Z')+D('793F34',24,60,7,5)+D('743E42',42,68,5)+D('8E4B34',22,79,4)+D('AA592F',35,52,2)+P('C15F38','M9 33L17 23L19 36Z M67 85L76 78L81 87Z M79 63L86 54L90 63Z')
@change(3129,3129,'Bengala con varilla, núcleo brillante y puntas encendidas')
@change(3133,3133,'Cucurucho bicolor, boca elíptica y serpentinas de papel')
def cheers(i,k,a):
    if i==3129:
        b=B(navy,3,3,94,94,10)+B('232943',6,5,88,87,9)+P('B88A74','M14 85L58 41L18 89Z')
        for j in range(13):
            b+=T(P('FF9830' if j%2 else 'FFD549','M47 48L50 15L51 42L58 30L51 52Z')+star(honey,50,16,3),56,43,1 if j%2 else .73,j*360/13)
        return b+star(honey,56,43,20,8,.50)+D(snow,56,43,9)+star(snow,24,16,4)+star(gold,76,80,6)
    b=P('A63356','M6 88L24 30L70 76L12 95Q4 97 6 88Z')+P('FFC23F','M8 88L26 32L67 76L11 93Q6 95 8 88Z')+P('DF3865','M8 85Q15 88 17 91L27 88Q20 79 11 76Z M15 63Q32 69 40 84L53 80Q36 58 19 51Z')
    b+=T(D('FF8B47',50,50,34,13)+D('862D54',50,49,29,9),48,53,1,45)
    return b+P('EC3F6A','M48 54C71 44 48 17 72 22Q84 25 80 7Q92 23 78 28C54 24 76 52 48 54Z')+P('217CCC','M58 60C68 41 89 65 95 42C99 67 70 51 58 60Z M39 49C54 26 25 23 40 6Q24 10 34 28Q41 42 39 49Z')+star(gold,55,14,9,5,.5)+star(teal,86,38,10,5,.47)+P('933BB9','M15 12L24 17L19 24L11 19Z M76 75L85 68L90 77L80 83Z')+D('E83667',92,58,4)
@change(3345,3348,'Fajo de billetes con bandas grabadas, faja, pliegues y cantos de papel')
@change(3536,3536,'Nueve luces, ramas curvas simétricas y base central')
def signs(i,k,a):
    if i==3536:
        b=a[:7]+B(snow,48,21,4,52,2)+P(snow,'M33 81Q34 74 50 71Q66 74 67 81Z')
        for j in range(1,5):
            x=50-8*j;y=39+7*j
            b+=both(P(snow,f'M{x-2} 30H{x+2}Q{x+1} {y-4} 50 {y-4}V{y}Q{x-2} {y} {x-2} 30Z')+B(snow,x-2,21,4,7,2))
        return b+B(snow,48,13,4,6,2)
    c=a[10][0];light=a[11][0]
    b=B(shade(c,.28),4,24,92,57,4)+B(light,5,23,90,55,3)+P(c,'M6 75H94V76H6Z M6 71H94V72H6Z M6 67H94V68H6Z')+B(c,4,17,92,48,3)+B(light,7,20,86,42,2)
    b+=both(P(c,'M10 23H32V25H15Q15 29 12 30V53Q16 53 16 58H32V60H10Z M19 30H30V32H19Z M19 50H30V52H19Z')+D(mix(light,c,.48),25,41,9)+star(c,25,41,7,9,.78)+D(light,25,41,4))
    return b+B(shade(c,.31),34,17,32,63,1)+B(mix(c,snow,.24),36,17,28,63,1)+B('FFF3D1',36,17,28,48,1)+P('EDB955','M36 17H64V22H36Z M36 60H64V65H36Z')+T(a[-1:],50,45,.93)

