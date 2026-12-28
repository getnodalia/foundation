# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R8 · vector masters in the original 100-unit space."""
from revision7 import (P,T,D,B,star,heart,mix,shade,stroke,ink,cyan,teal,sky,blue,snow,mist,gold,coral,red,rose,mint,plum,coal,skins,ramps,ids,both,skin,rim,navy,ice,dark,honey,hoop,metal,deep,tire,silver,slate,frost,walnut,oak,maple,amber)
import revision7 as previous
import revision6 as r6
from math import sin,cos,pi
from inventory import rows,tones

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
    if 329<=i<=334:return r6.revise(k,a)
    a=previous.revise(k,a)
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    if 329<=i<=334:return r6.extra(k,a)
    if i in edits:return a
    return previous.extra(k,a)

def flat_master(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    if 329<=i<=334:return r6.flat_master(k,a)
    if i not in edits:return previous.flat_master(k,a)
    # The COLRv0 directory has a 16-bit record count. Omit only secondary
    # fabric and hair reflections from the fallback. Preserve eyes, hands
    # and the silhouettes of every element. The v1 edition keeps every layer.
    if 1509<=i<=2566 and not 1803<=i<=1880:
        omit=('M17 32Q18 7','M27 25Q37','M7 48Q9 39','M15 55Q19','M28 42L33','M6 49L14','M15 70L24','M60 71Q76','M17 81Q10','M38 44Q43','M8 36L12','M14 59Q9 55')
        return [(c,d,t) for c,d,t in previous.flat_master(k,a) if not d.startswith(omit) and not (2463<=i<=2566 and c in ('996F70','F4556E'))]
    if 1803<=i<=1880:
        return [(c,d,t) for c,d,t in previous.flat_master(k,a) if not d.startswith(('M18 65L','M4 95Q','M20 53','M12 53','M17 13'))]
    if 859<=i<=1308:
        # Keep the contour, eye reflections and all tools. Composite glossy
        # secondary tints only in the full COLR v1 edition.
        omit=('M17 33Q','M12 91Q','M22 51Q','M16 73Q','M42 12L','M18 14L','M23 20Q','M8 17L','M45 13L','M18 78L','M16 24Q','M73 53L','M62 88L66')
        return [(c,d,t) for c,d,t in previous.flat_master(k,a) if not d.startswith(omit)]
    return previous.flat_master(k,a)

for i in range(329,335):notes[i]='Restaurado el índice frontal de R6 con su tono original'

@change(451,456,'Primer plano de tres dedos en distintos planos. Pincel apoyado en el esmalte fresco')
def lacquer(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=[]
    def tip(x,y,u,s):
        # Taper the phalanx into the lateral folds. The lacquer extends beyond the tip.
        finger=P(e,'M37 99Q33 78 37 60L39 35C39 10 62 12 62 35L65 67Q68 83 63 99Z')
        finger+=P(m,'M38 99Q36 74 39 61L40 34C41 14 60 15 61 34Q66 76 62 99Z')
        finger+=P(c,'M39 98Q38 72 41 59Q39 25 46 27L57 31C55 54 62 79 56 98Z')
        finger+=P(l,'M42 82Q39 57 43 40L46 43L44 65Z M46 51Q51 54 55 50Q53 55 46 51Z')
        finger+=P(b,'M46 59Q52 56 56 59Q49 58 46 59Z M45 60Q50 62 56 60Q50 64 45 60Z')
        finger+=P('86134A','M40 43C39 27 44 5 51 3C59 3 62 23 60 41Q59 50 51 50Q42 50 40 43Z')
        finger+=P('D9216C','M42 41C41 24 45 6 51 5Q60 8 59 39C59 51 42 51 42 41Z')
        finger+=P('FF5698','M42 37C42 18 48 4 52 6C58 10 58 23 55 32Q53 44 42 43Z')
        finger+=P('FFCCE0','M44 31Q43 13 51 8Q46 18 46 29Z M44 34L46 32L45 37Z M48 46Q56 45 57 38Q57 47 48 46Z')
        return T(finger,x,y,s,u)
    # The lower ends meet one continuous edge of the hand.
    z+=tip(28,48,42,.86)+tip(44,51,40,1.01)+tip(61,68,39,.91)
    z+=P('712151','M74 61Q72 53 79 44L85 47C83 53 81 59 74 61Z')
    z+=P('F33A85','M73 61C73 54 76 47 81 47Q80 57 73 61Z')
    z+=P('BD3D89','M78 46L86 16L91 18L83 48Z')+P('FF9DC7','M79 45L86 19L88 20L81 46Z')
    z+=P('5B2559','M76 22L82 1Q92 -2 100 6L95 27Q85 31 76 22Z')
    z+=P('AB3D93','M77 21L83 2Q91 -1 99 6L94 26Q84 28 77 21Z')+P('EF81BE','M79 21L84 2L93 3L87 25Z')+P('FFE0EF','M81 20L85 3L88 3L83 21Z')
    return T(z[:-4]+T(z[-4:],53,48,.925),51,53,.908)

@change(445,450,'Agarre en trípode. El lápiz se apoya en el dedo medio y pasa entre el índice y el pulgar')
def pencil(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(e,'M17 53C15 39 23 35 31 30Q44 19 54 21C67 22 75 37 97 41Q102 58 94 79Q78 75 71 78Q59 84 54 80Q46 85 40 80Q28 83 27 68L16 67Z')
    z+=P(b,'M19 54C18 40 26 36 32 31Q48 17 61 25L75 42L67 72Q64 83 52 77C45 85 41 74 36 79Q28 77 28 65L17 66Z')
    z+=P(m,'M19 58Q18 41 28 36L46 24Q57 20 69 29Q81 39 96 43Q101 57 93 77L75 74Q64 81 57 75L45 61L44 40Q30 42 26 57Z')
    z+=P(c,'M20 55Q17 40 43 27C57 18 68 31 76 36Q82 42 96 44Q98 52 94 67C76 64 77 76 58 69L42 46L49 33Q26 40 26 55Z')
    z+=P(c,'M31 68Q30 76 36 76L39 72Q46 81 50 76L46 69Q56 82 59 77L53 68Z')
    z+=P(l,'M20 50Q20 38 44 27Q29 36 26 42Z M60 26Q68 28 76 40Q67 32 60 26Z M75 41Q87 44 96 44L90 49Z')
    z+=P(e,'M41 77Q35 72 36 68L39 65Z M53 79L48 71L49 68Z')
    # A sharpened cedar pencil. The line of contact with the grip is 42,54.
    z+=P('182641','M4 97L10 75L61 4Q68 -3 77 10L23 84Z')
    z+=P('13758F','M12 75L55 15L66 22L22 83Z')+P('44C8DC','M12 75L56 15L60 17L17 79Z')
    z+=P('F3BD80','M12 75L16 79L19 79L22 83L10 91L8 89Z')+P('FFE1AB','M12 75L15 79L9 89Z')
    z+=P('E94D59','M59 10L63 4Q71 3 75 10L70 17Z')+P('E3EDF9','M54 16L59 9L71 17L66 23Z')+P('8495B4','M62 21L67 14L71 17L66 23Z')
    z+=P(b,'M29 70Q25 61 44 49Q57 42 72 50L74 66Q66 76 54 73L42 69Q32 78 29 70Z')
    z+=P(e,'M22 55L29 47L36 42L38 44Q29 58 28 65Q26 71 20 68Q14 65 16 53Z')
    z+=P(m,'M18 55L24 45L34 40L26 60Q24 70 19 66Q15 63 18 55Z')
    z+=P(c,'M17 55Q19 40 34 36L25 50Q22 67 18 64Z')
    z+=P(m,'M27 67Q28 60 41 51C50 43 65 43 78 53L77 68Q68 75 54 68L45 65Q33 78 27 67Z')
    z+=P(c,'M27 64C37 52 48 45 60 46Q67 47 79 52Q85 70 70 70C58 71 54 60 43 64Q31 75 27 64Z')
    z+=P(l,'M28 65Q45 44 61 48Q40 52 32 66Z M18 58Q17 45 28 42Z')
    z+=P(b,'M44 54Q48 54 48 61Q46 56 44 54Z M56 63Q62 65 66 64Q63 68 56 63Z M75 48L85 51Q78 51 75 48Z')
    z+=P(e,'M30 74C18 75 18 64 28 57L45 48L42 61Z')
    z+=P(m,'M23 68Q22 61 39 53L54 49L47 63Q27 79 23 68Z')
    z+=P(c,'M23 66C24 56 48 48 58 47L47 61Q41 61 33 68Q24 74 23 66Z')
    z+=P(l,'M24 67Q25 57 45 52Q28 60 24 67Z')
    z+=P(b,'M41 54Q46 56 46 62L44 62Z M30 70L38 64Q34 70 30 70Z')
    return rim(z,skin(k))

@change(508,508,'Lengua con raíz oscura bajo el labio, surco ahusado y borde inferior húmedo')
def tongue(i,k,a):
    z=P('411932','M3 9C20 24 78 24 97 9Q93 21 86 25C89 61 88 95 50 95C12 95 11 61 14 25Q7 21 3 9Z')
    z+=P('8F2448','M15 23Q50 33 85 23Q93 91 50 93Q9 91 15 23Z')
    z+=P('CF3C60','M17 32Q32 25 49 37Q65 26 83 32C91 72 78 92 50 92C20 92 10 66 17 32Z')
    z+=P('F25F79','M19 44C22 30 48 33 49 62C53 34 79 30 82 45Q88 91 50 90Q13 89 19 44Z')
    z+=P('FF90A2','M20 51C22 67 28 80 50 82C69 82 79 71 81 55Q82 88 50 89Q17 88 20 51Z')
    z+=P('B3385D','M42 34Q50 36 57 34Q50 39 50 69Q47 47 42 34Z')
    return z+P('FFD0CB','M25 67Q31 80 48 83Q31 84 25 67Z M68 78Q77 69 77 65Q77 74 68 78Z')

@change(823,840,'Mano sobre la frente con dedos asimétricos, pulgar en la sien, muñeca y puño de manga unidos')
def facepalm(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    coat,shine=a[0][0],a[1][0]
    z=a[:17]
    z+=P(ink,'M43 69Q49 60 56 65Q46 64 43 69Z')
    z+=P(e,'M55 79L52 64C48 58 41 54 38 49L28 38Q22 33 26 30Q28 28 35 33L27 23Q25 17 31 18L39 25Q32 13 38 12Q42 10 46 19L53 29L50 20C49 14 55 13 58 20L68 42C71 40 70 32 75 33Q81 34 77 46C76 56 68 62 69 71L72 78Z')
    z+=P(b,'M55 77L53 62L29 38Q21 27 33 33L43 41L29 23Q26 15 33 21L46 35L37 18Q35 11 41 14L55 35L52 19Q54 13 58 24L67 45Q72 45 73 35Q80 32 76 45Q67 62 68 75Z')
    z+=P(m,'M56 77L55 63L41 49L27 34Q26 29 34 35L45 43L29 22Q27 16 34 23L48 37L38 17Q37 11 42 16L57 36L52 19Q55 13 59 26L66 46Q71 48 74 35Q79 36 75 44C74 54 65 60 68 73Z')
    z+=P(c,'M57 76Q58 67 54 60L29 34L43 43Q48 47 44 40L30 20L48 38Q52 40 48 33L39 14L56 37Q61 41 58 34L54 18L66 47Q70 50 75 37Q75 51 65 60L65 74Z')
    z+=P(b,'M68 43Q65 47 67 51Q64 49 68 43Z M48 39L45 35L46 39Z M55 36L57 38L53 36Z M54 67L67 63L57 67Z')
    z+=P(l,'M31 22L43 35L37 30Z M39 14Q41 13 46 24Z M54 19Q55 13 59 28Z M46 43Q55 48 57 61Z M55 42L61 53L57 43Z M72 44L75 36L74 42Z')
    z+=P(mix(coat,ink,.52),'M50 71Q61 68 71 66Q79 78 86 94Q72 100 56 99Q52 89 50 71Z')
    z+=P(coat,'M52 73L70 68Q78 79 83 93Q73 97 58 97Q54 86 52 73Z')
    z+=P(shine,'M53 74L70 69L74 78L56 83Z M57 85L68 83L64 95L58 96Z')
    return z

@change(877,894,'Birrete centrado con caída lateral de borla y estola a ambos lados del cuello')
def scholar(i,k,a):
    z=a[:-8]
    z+=P('212C44','M20 24Q44 15 68 23L67 34Q45 27 21 34Z M4 17L45 1L86 16L45 29Z')
    z+=P('41557E','M8 17L45 3L82 16L45 26Z')+P('687D9D','M8 17L45 3L52 7L28 18Z')
    z+=P('EB9525','M43 13L78 15L80 34L75 35L75 18L43 16Z M75 32Q84 29 82 48L77 46L74 48Z M17 78L23 73L39 96L32 96Z M64 73L70 79L54 96L48 96Z')
    return z+P('FFDB66','M44 13L77 15L77 17L44 15Z M76 34L79 33L78 45L75 45Z M18 78L21 75L34 96Z M68 75L70 79L53 96Z')+D('FFC42F',44,14,3.8)

@change(895,912,'Pizarra separada de la sonrisa. Tiza con sombra y cantoneras')
def teacher(i,k,a):
    return a[:-7]+T(a[-7:],59,59,.8,0)

@change(985,1002,'Engranaje de taller con dientes recortados y cubo perforado')
def worker(i,k,a):
    z=a[:-3]
    for c,r in [('2F4D70',19),('ACC8DB',16.8)]:
        pts=[(79+q*r*cos(t),75+q*r*sin(t)) for j in range(9) for q,phase in ((1,0),(1,.49),(.79,.52),(.79,.97)) for t in [(j+phase)*2*pi/9]]
        z+=P(c,'M'+'L'.join('%.2f %.2f'%p for p in pts)+'Z')
    return z+D('5D7E9E',79,75,10)+D('D7EDF7',79,75,8)+D('264464',79,75,5)

@change(1039,1056,'Portátil más bajo y bisel de pantalla recogido para liberar el ojo y la mejilla')
def engineer(i,k,a):
    return a[:-6]+T(a[-6:],59.7,62,.816,-1)+P('7ACDDE','M62 88L66 91H79L76 88Z')

@change(1057,1074,'Cantante con estrella en la sien, ojo visible, rejilla y anillo del micrófono')
def singer(i,k,a):
    z=a[:-10]+star('D02956',20,39,12,5)+star('FF6B69',20,39,9,5)+a[-9:]
    z+=P('3D4562','M73 53L88 71L86 72Z M79 51L93 65L93 62Z M83 51L94 60L93 56Z M72 61L86 52L83 51Z M75 66L91 55L89 54Z M81 71L94 62L93 60Z')
    return z+P('FFB746','M62 74L72 82L69 85L59 77Z')

@change(1147,1164,'Policía con gorra de plato curva, visera, placa metálica, solapas y hombreras')
def police(i,k,a):
    z=P('162E55','M10 96Q8 71 33 67H67Q91 70 90 96Q49 103 10 96Z')
    z+=P('2356A5','M12 94Q12 73 32 69L50 90L68 69Q86 73 88 94Q49 100 12 94Z')
    z+=P('4787DA','M13 90Q17 71 33 70L42 90L28 83L27 95Z M69 70Q81 71 87 90L71 88L65 79Z')
    z+=a[4:-8]
    z+=P('142644','M17 25Q3 16 19 10L45 3Q50 1 57 3L82 10Q98 16 82 25L75 30Q65 40 50 39Q32 40 25 30Z M30 71L49 82L42 92L22 75Z M69 71L51 82L58 92L78 75Z')
    z+=P('274B86','M16 21Q7 14 31 10L51 4L79 11Q94 14 83 21Q52 16 16 21Z M18 22Q50 16 82 22L77 27Q52 23 23 27Z')
    z+=P('5184BA','M15 18Q16 12 44 6L34 14L37 18Z M26 31Q44 26 71 30Q45 29 35 35Z')
    z+=P('E39320','M20 26L45 23L55 23L80 26L77 29Q49 26 23 29Z M40 11L50 7L60 11Q59 23 50 27Q41 24 40 11Z M65 82L72 79L79 82Q78 92 72 94Q65 92 65 82Z')
    z+=P('FFE37F','M42 12L50 9L58 12Q58 21 50 24Q43 21 42 12Z M66 83L72 81L78 83Q77 90 72 92Q67 90 66 83Z M24 26L39 25L27 28Z')
    z+=star('B7691C',50,16,6,5)+star('BA791F',72,86,4,5)
    z+=P('D1EAFC','M16 77L27 72L29 75L18 80Z M84 77L73 72L71 75L82 80Z M23 84H37V88H23Z')
    return z+P('10213D','M46 81H54L52 87L55 98H45L48 87Z')

@change(1201,1206,'Ninja con abertura de tela por debajo de los dos ojos')
def shinobi(i,k,a):
    return a[:-3]+T(a[-3:],50,57,.98)+P('212B42','M15 54L24 72L19 67Z M24 80Q46 85 67 72Q55 86 31 87Z')

@change(1225,1242,'Corona de cinco puntas con aro elíptico, gemas facetadas, manto y broche')
def regent(i,k,a):
    z=P('691D41','M11 96Q9 72 38 68H62Q91 72 89 96Q50 102 11 96Z')
    z+=P('C82B56','M14 95Q15 74 34 71L42 98Z M86 95Q85 74 66 71L58 98Z')
    z+=P('FFECB9','M24 74L31 69L50 83L69 69L76 74Q50 103 24 74Z')
    z+=a[2:-12]
    z+=P('934622','M15 10L30 17L32 5L42 14L50 1L58 14L68 5L70 17L85 10L78 35Q50 29 22 35Z')
    z+=P('D07918','M17 12L34 20L33 8L44 19L50 3L57 16L67 8L66 20L83 12L77 32Q50 26 23 32Z')
    z+=P('FFC638','M17 12Q39 29 50 3Q61 29 83 12L77 32Q50 26 23 32Z')
    z+=P('FFF293','M18 14L32 21L26 30L23 29Z M33 29L49 6L45 28Z M58 28L66 20L73 19L68 30Z M22 29Q50 23 78 29L78 31Q50 26 22 31Z')
    z+=P('B96318','M22 30Q51 24 78 30V34Q51 28 22 34Z M42 21L50 10L58 21L50 30Z')
    z+=P('FFDF5A','M22 30Q53 25 78 30L77 32Q51 27 23 32Z M42 20L50 10L58 20L50 28Z')
    z+=P('C01950','M44 20L50 12L56 20L50 26Z M44 89L50 83L56 89L50 96Z')
    z+=P('FF7795','M44 20L50 12V20Z M44 89L50 83V89Z')+both(D('017996',30,23,2.4)+D('FFCC43',16,10,2.7))
    return z+D('FFB61C',50,3,2.7)

@change(1261,1266,'Gorro con paneles rojos, remate dorado y ribete de seda')
def cap(i,k,a):
    return a[:-3]+P('80152F','M15 29Q20 5 50 5Q83 5 85 29Z')+P('EB344D','M18 26Q25 6 50 6Q79 7 82 26Z')+P('A41537','M30 27Q34 7 50 6Q39 9 35 27Z M67 27Q65 11 50 6Q68 9 72 27Z')+P('FF7576','M23 20Q30 9 42 9L35 13Z M39 21Q44 7 51 9L46 21Z')+P('281E38','M14 23Q50 18 86 23V32Q52 26 14 32Z')+P('595172','M16 24Q48 20 73 24L21 27Z')+D('D08B28',50,5,5)+D('FFDF77',49,4,3)+D('FFCE3F',50,26,4)+D('009883',50,26,2.4)

@change(1803,1880,'Pareja de baile con apoyo exterior, rodillas relajadas y zapatos orientados hacia el suelo')
def dance(i,k,a):
    legs=P('222338','M16 60L36 59L40 74Q44 80 46 90L40 93L30 78L25 71L19 92H10L14 76Z')
    legs+=P('43587C','M18 64H34L44 89L41 91L25 68L18 90L12 89Z')
    legs+=P('8395AC','M18 65L23 66L16 78Z M28 65L35 69L39 81Z')
    legs+=P('181A32','M11 88Q15 92 19 89Q21 94 18 96Q3 100 2 96Q0 94 7 92Z M39 90Q43 91 45 87L48 92Q49 98 43 96L40 94Z')
    legs+=P('A6C2E8','M4 95Q7 92 11 93L13 95Z M41 92L45 91L46 94Z')
    n=len(a)//2
    return a[:1]+a[n:n+1]+both(legs)+a[6:n]+a[n+6:]

def crater(x,y,r,shadow=False):
    a,b,c=('8193B9','1C2846','465777') if shadow else ('FFF1AF','CD8632','F3BD57')
    return D(a,x,y,r,.78*r)+D(b,x,y-.5,r*.95,r*.71)+D(c,x+.32,y+.14,.76*r,.5*r)

@change(3086,3086,'Creciente inclinado con puntas finas y luz de borde')
def arc(i,k,a):
    z=P('CE7C23','M11 73C45 93 92 55 68 8C101 23 105 74 66 90Q34 102 11 73Z')
    z+=P('FFCD55','M13 75C47 94 93 54 70 10C102 33 97 76 64 89Q34 99 13 75Z')
    z+=P('FFF3A4','M18 79C56 93 87 53 73 18C92 51 58 99 18 79Z')
    return z+crater(80,63,3.8)+crater(60,83,2.4)+crater(73,72,1.8)+crater(85,38,2.3)

@change(3087,3087,'Luna nueva con mirada de reojo, relieve en penumbra y cráteres rasantes')
@change(3092,3092,'Luna llena con mirada lateral, mares de borde irregular y pequeños cráteres')
@change(3093,3093,'Sol de cara cálida con rayos alternos, ojos entornados y hoyuelos')
def orb(i,k,a):
    shadow=i==3087
    day=i==3093
    e,m,l,h,d=('17213E','405279','57698F','829EC0','171B3E') if shadow else ('D28C31','FFD476','FFE395','FFF3BC','71372D')
    z=D(e,50,50,46)+D(m,50,49,44)+D(l,47,45,38)
    if not day:
        z+=P(m,'M20 31Q26 10 46 16Q40 26 49 25Q48 31 37 29Q27 35 20 31Z M20 58C31 54 30 68 42 71L45 80Q28 78 20 58Z M75 26Q86 39 82 53L76 46Q71 42 75 26Z')
        for q in [(27,26,4),(40,15,2),(75,30,3),(79,58,4),(62,79,2),(21,60,2.3),(25,65,1.5)]:z+=crater(*q,shadow)
    z+=P(h,'M12 43Q16 16 45 9Q22 18 12 43Z M43 56Q48 47 47 40L51 53Z')
    z+=P(e,'M43 55Q51 56 56 53Q51 61 43 55Z M36 70Q53 74 64 68Q49 78 36 70Z')
    z+=P(d,'M30 60Q50 72 71 59Q53 81 30 60Z M21 37Q29 23 41 35Q29 31 21 37Z M55 34Q66 23 76 37Q66 31 55 34Z')
    if day:
        z+=both(P(d,'M23 47Q33 31 42 47Q32 42 23 47Z')+D('FF9056',27,53,7,3))
        return rays()+T(z,50,50,.72)
    for x in (33,65):
        z+=D(e,x,44,10,8.5)+D('FFF6DC',x,43,9,7.3)+D(d,x-3,43,5.6,6)+D('211E36',x-3,43,3.8,4.7)+D(snow,x-4,41,1.65)
    return z

@change(3088,3089,'Perfil lunar orientado hacia el lado oscuro de su fase, nariz y barbilla modeladas')
def crescent(i,k,a):
    z=P('BB732D','M72 4C-8 9 -7 94 72 96Q54 75 57 66Q62 65 61 59Q73 56 65 51Q54 45 57 32Q59 17 72 4Z')
    z+=P('FFD063','M68 6C-5 14 -4 88 68 94Q52 78 55 65Q62 62 58 58Q69 57 65 53Q47 42 68 6Z')
    z+=P('FFE791','M62 9Q18 19 18 50Q18 83 63 91Q45 73 52 62L59 60L53 57Q59 56 65 55Q41 43 62 9Z')
    z+=P('B9632B','M29 36Q35 24 48 32Q36 30 29 36Z M34 60Q44 65 59 59Q54 66 47 66Q40 66 34 60Z M48 53Q56 56 65 54Q59 59 48 53Z')
    z+=D('A65927',41,42,9)+D('FFF9E5',41,42,8,7.6)+D('673238',44,42,5.3,6.7)+D('292034',45,43,3.5,4.9)+D(snow,43,40,1.8)
    z+=D('F19E52',32,53,7,4)+crater(22,39,2.4)+crater(31,71,3)+crater(26,66,1.3)
    return T(z,mirror=i==3088)

def rays():
    z=[]
    for j in range(12):
        z+=T(P('F48A18','M42 25Q48 12 50 0Q52 11 58 25Z')+P('FFD239','M45 20L50 2L50 18Z'),50,50,1 if j%2==0 else .92,30*j)
    return z

@change(3091,3091,'Sol con rayos alternos, corona cálida y brillo desplazado')
def sun(i,k,a):
    return rays()+D('DB651B',50,50,33)+D('FFB421',50,49,31)+D('FFDC42',47,45,26)+P('FFF49D','M22 49Q30 13 64 24Q35 25 22 49Z')

@change(3094,3094,'Planeta bandeado con sombra proyectada y anillos separados por una división')
def rings(i,k,a):
    z=P('775275','M2 50C2 25 98 25 98 50L89 50C89 35 11 35 11 50Z')
    z+=D('7F4256',50,50,32)+D('DE804A',49,48,30)+D('FFC881',45,44,25)
    z+=P('D98858','M23 35Q48 42 76 34L78 39Q50 49 22 39Z M23 49Q53 59 78 44Q56 64 24 54Z')
    z+=P('FFEEB4','M30 28Q54 35 70 27Q58 39 30 28Z M26 42Q46 51 75 41Q57 54 26 42Z')
    z+=P('8D5067','M23 54Q52 71 78 52L73 68Q54 81 33 75Z')
    z+=P('7D4A64','M2 48C12 66 89 66 98 48C103 79 -4 79 2 48Z')
    z+=P('F7BD72','M2 48C6 66 95 66 98 48C99 75 0 75 2 48Z')
    z+=P('FFEFBD','M2 48C8 67 92 66 98 48C99 71 1 71 2 48Z')
    return T(z,50,50,1,-29)

@change(3098,3098,'Vía Láctea con franja de polvo, núcleo estelar y silueta de montañas')
def galaxy(i,k,a):
    z=B('11244D',5,4,90,92,12)+B('263C80',7,6,86,87,11)
    z+=P('4D51A7','M7 64Q32 48 37 32Q43 17 69 6H84Q93 6 93 19V39Q55 60 49 78L23 90L7 85Z')
    z+=P('9167CC','M7 79L34 50L47 33L76 7Q65 26 69 25L91 12L74 36Q47 58 32 78L18 86Z')
    z+=P('E7A8E5','M9 85L41 52L38 53L71 22L67 30L80 25L55 46L57 47L33 71L32 66Z')
    z+=P('291C53','M7 78L23 67L36 79L57 72L73 60L93 77L92 87Q90 94 79 94H17Q7 94 7 78Z')
    for x,y,r in [(21,26,7),(76,45,6),(44,46,5),(36,15,3),(20,57,3),(87,32,3),(57,59,3)]:z+=star('FFEAAD',x,y,r,4)
    for j in range(40):z+=D(snow,13+j*23%74,13+(j*j*17+13*j)%57,.65+(j%3)*.25)
    return z

@change(3099,3107,'Nube de lóbulos suaves con luz cenital, sombra inferior y precipitación distinguible')
def clouds(i,k,a):
    storm=i in (3101,3107)
    e,m,l,h=('304467','526B98','7089AE','ADC6E6') if storm else ('657DA5','A5BDDE','D7E5F6','FBFEFF')
    z=P(e,'M21 86C-8 85 -5 43 18 42Q24 23 39 29C56 -1 86 13 85 42C104 44 106 86 79 86Z')
    z+=P(m,'M21 83C-6 81 2 43 21 45Q23 27 41 32C59 2 85 19 82 45C103 47 102 83 78 83Z')
    z+=P(l,'M12 74Q-5 55 23 46Q29 30 45 37C47 10 85 14 79 50Q97 48 94 66Q87 78 70 73Q62 83 36 75Z')
    z+=P(h,'M7 67Q2 49 21 48Q24 30 42 35Q24 38 26 52Q13 50 7 67Z M40 44Q47 4 74 26Q52 20 40 44Z M79 51Q96 48 94 64Q89 52 79 56Z')
    z+=P(m,'M46 66Q53 50 71 57Q51 56 47 73Z M18 73Q28 61 37 72Q24 67 18 73Z')
    out=[]
    if i in (3100,3102,3103,3104):
        out+=T(sun(i,k,a),61 if i==3102 else 68,26 if i==3104 else 36,.64 if i==3102 else .55)
    dims={3099:(50,50,.96),3100:(43,57,.83),3102:(38,64,.69),3103:(45,53,.89),3104:(39,39,.75)}.get(i,(50,35,.89))
    out+=T(z,*dims)
    if storm:
        out+=P('F5761F','M46 49L69 48L52 67L65 67L34 100L44 77H32Z')+P('FFDC43','M48 51L63 50L48 69H61L40 92L48 74H36Z')
    if i in (3101,3104,3105):
        for x,y in ([(24,78),(81,77)] if storm else [(23,76),(51,82),(79,76)]):
            out+=T(P('1B6CC0','M50 33C54 44 65 53 56 61Q47 67 42 59Q39 54 50 33Z')+P('56CAFF','M50 36C57 46 61 57 49 60Q40 58 50 36Z'),x,y,.85,19)
    if i==3106:
        for x,y in [(23,76),(50,84),(77,76)]:
            for j in range(3):out+=T(B('3388D0',48,38,4,24,2),x,y,.95,j*60)
    return out

@change(859,876,'Bata sanitaria con solapas y cuello, tubo del fonendoscopio separado de la mejilla')
def medic(i,k,a):
    z=a[:-8]
    z+=P('9AB0C6','M6 94Q8 74 25 73L35 81L44 96Z M52 83L65 74Q83 81 82 94L49 96Z')
    z+=P('F4FAFF','M8 92Q10 77 25 75L32 83L26 84L37 95Z M55 83L64 76L74 79L80 93L51 95L63 84Z')
    return z+T(a[-8:],59,54,.838)

@change(913,930,'Balanza apartada de la boca y dos bandas en el cuello de la toga')
def judge(i,k,a):
    return a[:-22]+P('F0EAD3','M40 77L44 78L43 92L38 89Z M46 78L50 77L52 90L47 92Z')+T(a[-22:],61,61,.77)

@change(931,948,'Sombrero de paja con cinta tejida y costura en el peto')
def farm(i,k,a):
    return a+P('925221','M21 16Q46 11 67 16L69 21Q45 16 19 21Z M32 87H57L51 90H38Z')+P('FAE095','M21 17Q48 12 67 17Q43 15 21 18Z M35 87L53 88L36 89Z')

@change(949,966,'Cuchara con veta y borde biselado, pañuelo de cocina con nudo')
def cook(i,k,a):
    return a+P('803324','M84 55C76 61 81 68 85 64Q80 66 84 55Z M70 92L78 75L77 80Z')+P('AC2A36','M38 81L45 79L50 82L46 88L41 87Z')+P('F46E65','M39 81L45 80L49 82L42 84Z')

@change(967,984,'Gafas con patillas y ranura central en el mango de la llave')
def wrench(i,k,a):
    return a+P('324660','M11 36L17 37L18 43L12 42Z M71 37L77 36L76 42L71 44Z M64 86L78 72L80 74L66 88Z')+P('F5FCFF','M66 88L80 74L67 89Z')

@change(1003,1020,'Maletín un poco más bajo con costura, esquinas y cierre visibles')
def briefcase(i,k,a):
    return a[:-13]+T(a[-13:],54,58,.89,2)+P('65362A','M69 90L72 90L73 93L70 94Z M91 87L95 86L95 89L92 90Z')

@change(1021,1038,'Microscopio recolocado con separación respecto a la montura de las gafas')
def lens(i,k,a):
    return a[:-12]+T(a[-12:],60,59,.814,3)

@change(1075,1092,'Boina de pintor con costura de borde y pulgar asomando por la paleta')
def artclass(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a+P('93243B','M11 25Q40 15 67 21L59 24Q31 22 17 28Z')+D(e,71,86,3.8,4.7)+D(c,71,85,2.7,3.4)

@change(1093,1110,'Piloto con insignia alada de pecho y vivo claro en la visera')
def flyer(i,k,a):
    return a+P('FFDB73','M57 87L67 89L78 87L75 91L67 92L60 91Z M21 29Q44 38 68 28Q45 40 21 29Z')+D('ECA432',67,90,3.4)

@change(1111,1128,'Traje espacial con costuras, válvulas de conexión y un reflejo fino de la cúpula')
def orbital(i,k,a):
    return a+P('547399','M13 82L23 85L18 93L9 92Z M76 85L86 82L91 92L81 93Z M68 88H75V90H68Z M68 92H77V94H68Z')+P('F6FDFF','M11 31Q15 12 39 7Q19 16 11 31Z M11 87L20 89L19 91L10 89Z M79 89L88 87L89 89L81 91Z')

@change(1129,1146,'Cabeza del hacha apartada de la cara y pieza de acero pulido')
def axe(i,k,a):
    return a[:-5]+T(a[-5:],66,65,.677,-5)

@change(1165,1182,'Lupa con iris aumentado, esclerótica y destello en el cristal')
def glass(i,k,a):
    z=a[:-4]
    z+=D('B1DFEB',66,47,14,12)+D('DBEEFA',66,47,13,10)+D('1F5983',62,47,9.5)+D('1C2941',62,47,7)+D(snow,60,44,3)
    return z+P(snow,'M51 40Q54 28 72 33Q60 32 51 40Z M74 55L79 48Q79 55 74 55Z')

@change(1183,1200,'Túnica de guardia con cuello oscuro, hombreras y botones de latón')
def guard(i,k,a):
    return a+P('28243C','M19 80L30 76L33 79L22 84Z M67 79L70 76L81 80L78 84Z M39 84Q50 88 61 84L57 91L43 91Z')+P(gold,'M20 81L31 77L32 79L21 83Z M68 79L69 77L80 81L79 83Z')+D(gold,50,94,1.9)

@change(1207,1224,'Chaleco de obra naranja abierto sobre camiseta azul petróleo')
def builder(i,k,a):
    return a+P('114E59','M31 77Q50 88 69 77L61 96Q50 99 39 96Z')+P('FF8630','M29 77L33 77L43 96L34 96Z M67 77L71 77L66 96L57 96Z')+P('FFF8BB','M29 78L32 79L39 96H36Z M68 79L71 78L64 96H61Z')

# Short aliases used for the zoological plates. Each group has separate contours.
def pigment(*pairs):
    return sum((P(c,d) for c,d in zip(pairs[::2],pairs[1::2])),[])
def eye(x,y,r):
    return D('30253A',x,y,r,r*1.1)+D('FFFDF7',x-r*.27,y-r*.35,r*.34)
def detail(i,why,*pairs):
    art=pigment(*pairs)
    change(i,i,why)(lambda i,k,a:a+art)

@change(2612,2612,'Mono con pelaje sobre las sienes, orejas cóncavas y morro separado de las mejillas')
def monkey(i,k,a):
    z=both(D('68373A',20,29,18,19)+D('AD5B44',20,28,16,16)+D('F5A08B',20,29,12,12)+P('9C4B49','M11 33Q8 16 24 21Q14 21 11 33Z'))
    z+=P('61373A','M44 11L39 4Q51 4 57 10L63 7L62 13C101 23 105 93 50 96C-6 94 0 16 44 11Z')
    z+=P('AC5D34','M46 13L43 6L54 13L60 10L58 14C96 21 101 87 49 88C-2 86 5 17 46 13Z')
    z+=P('D8924C','M15 43Q19 17 44 15L38 19L48 17Q27 22 15 43Z')
    z+=P('E7A76C','M50 36C28 11 4 51 24 66Q30 90 50 90Q70 90 76 66C96 51 72 11 50 36Z')
    z+=P('FFE1A8','M50 39C26 12 3 62 32 68L68 68C97 62 74 12 50 39Z')
    z+=both(P('AE633E','M23 45Q28 35 38 41Q29 39 23 45Z')+eye(33,50,5.4)+D('FAAC80',26,60,5,2.4))
    z+=D('FFEDC0',50,70,21,17)+both(D('7A4441',46,61,1.9,2.5))
    return z+P('552F37','M34 68Q50 76 66 68C60 85 40 85 34 68Z')+P('F4777B','M40 77Q49 73 60 77Q51 84 40 77Z')

@change(2666,2666,'Erizo con lomo abombado, púas dispuestas siguiendo la curva, vientre y patas')
def spines(i,k,a):
    z=D('533039',27,80,7,5)+D('533039',65,80,7,5)+P('65363B','M5 64C0 36 20 12 47 13Q75 13 83 52L57 77Q14 86 5 64Z')
    z+=P('9C573A','M5 54Q7 17 44 15Q70 12 81 43L46 64Q16 72 5 54Z')
    for j in range(5):
        d=''
        for t in range(11-j):
            x=9+6.6*t+j*1.7;y=52+9*j-32*(max(0,1-((x-42)/35)**2))**.65
            if y>75 or x>76-j*6:continue
            d+=f'M{x:.1f} {y:.1f}q3 0 10 5q-5 -7 -12 -10Z '
        z+=P(['FFE1A0','DA904E','F3BD77','C47D52','F4AB67'][j],d)
    z+=P('A55D40','M12 70Q42 74 60 41Q72 31 84 53L96 60Q84 82 48 82Q27 83 12 70Z')+P('FFE3A5','M16 72Q44 75 61 43C74 32 76 56 94 60Q78 87 16 72Z')
    z+=P('FFEFCC','M52 62Q71 36 80 54Q64 48 52 62Z')+D('79433A',57,46,8,9)+D('F59377',58,47,5,6)
    return z+eye(74,54,4)+D('F89575',67,61,4,2)+P('873C3B','M77 64Q84 69 90 62Q85 72 77 64Z')+eye(93,59,4.7)

@change(2715,2715,'Pez ángel con aletas transparentes, cuerpo oval y bandas que siguen su volumen')
def tropical(i,k,a):
    z=pigment('18516B','M28 34Q48 3 82 12Q61 17 61 42L71 58Q65 75 81 87Q59 88 38 67Z M65 50C83 46 88 27 97 29Q89 50 97 72Q88 73 65 54Z','2EB5B7','M34 30Q54 9 73 13L58 25Z M55 64L69 82L42 68Z M69 51L93 34Q87 49 94 68Z','FFB128','M77 51L91 41Q87 49 91 61Z')
    z+=P('975127','M2 54Q14 18 45 18Q71 19 78 51Q68 78 41 78Q22 77 8 61L3 60L6 57Z')
    z+=P('FFBE26','M4 54Q16 20 45 20Q69 21 76 51Q54 100 8 59L9 56Z')
    z+=P('FFF49A','M6 52Q40 6 68 39Q27 29 6 52Z M8 58Q41 71 65 62Q39 91 8 58Z')
    z+=P('12658C','M37 21Q24 35 31 73L39 75Q31 45 47 20Z M57 23Q44 43 51 74L59 70Q53 43 64 28Z')
    z+=P('51D6D7','M31 38Q33 26 38 22L46 21L37 35Z M53 36L58 24L63 29L59 38Z')
    z+=P('FFED9F','M45 51Q61 42 65 46Q62 58 47 60Z')+P('F49A19','M46 53L63 47Q60 56 48 58Z M25 43Q31 54 22 60Q28 53 25 43Z')
    return z+D('FFFBEA',20,48,6.7)+eye(20,48,5)

@change(2717,2717,'Tiburón en ligero escorzo con cola asimétrica, vientre curvo y tres agallas')
def shark(i,k,a):
    return pigment('2C4261','M3 47Q9 30 39 27Q44 13 56 10Q54 23 60 27Q79 29 85 43Q89 34 98 32Q91 44 93 58L96 74Q88 73 83 60C65 44 32 78 7 54Z','6386A2','M5 46Q12 31 40 29Q45 16 54 13Q53 23 59 29Q78 29 85 46L94 36Q88 53 93 70Q86 65 84 57C55 44 21 75 5 46Z','97BED0','M8 43Q32 17 73 36Q40 29 8 43Z M43 27L53 15L48 27Z','DEF4F6','M6 48Q26 58 45 49Q72 41 83 55C64 45 27 80 6 48Z','243246','M11 51Q26 57 35 52Q24 66 11 51Z M35 39Q32 46 36 50Q30 46 35 39Z M39 38Q35 46 40 49Q33 46 39 38Z M43 38Q39 44 44 48Q38 44 43 38Z','FFFFFF','M16 53L20 54L19 56Z M21 54H25L24 57Z M26 54L31 53L28 56Z','364C69','M40 53Q59 43 65 49Q60 63 76 79Q54 78 40 53Z','7598AE','M43 53Q61 45 63 50Q60 64 72 77Q55 71 43 53Z')+eye(23,43,3.8)

@change(2742,2742,'Lombriz continua de sección redonda, anillos curvados y reflejo en el lomo')
def worm(i,k,a):
    z=pigment('9D3452','M4 75C37 101 17 7 53 9C78 10 66 67 83 38Q97 31 98 47C96 69 67 79 58 54C50 26 54 64 39 82Q19 100 4 75Z','EB5972','M8 79C39 95 19 9 53 11C76 13 65 69 84 40Q96 33 96 48C90 68 68 76 60 53C49 19 51 68 37 81Q24 94 8 79Z','FF95A4','M17 82C38 77 28 12 52 12C73 12 64 63 83 52Q71 69 64 52C52 16 47 30 42 57Q31 89 17 82Z','C44060','M22 79Q28 80 28 87Q25 82 22 79Z M29 69Q35 68 41 76Q36 72 29 69Z M34 51Q41 49 47 56Q41 53 34 51Z M40 24Q46 20 53 29Q43 24 40 24Z M55 30Q57 22 68 21Q59 25 55 30Z M60 49Q63 43 73 43Q64 47 60 49Z M67 63Q66 55 75 51Q69 57 67 63Z','FFE1DB','M35 44Q41 4 58 16Q43 15 35 44Z')
    return z+D('A53552',86,43,12,13)+D('FF879D',86,42,11,11)+eye(85,40,3.7)+P('752746','M89 47L96 44Q93 50 89 47Z')


@change(2637,2637,'Ciervo con grupa curva, pezuñas divididas y uniones redondeadas en los corvejones')
def deer(i,k,a):
    a[0:2]=pigment('783F31','M25 51Q29 62 35 65Q43 69 37 77L32 88L27 88L31 74Q16 68 19 52Z M52 52L57 69Q56 74 66 86L70 85Q63 70 63 67L62 47Z','AD6537','M16 40Q7 39 5 31Q15 28 24 35C39 33 49 46 62 26L70 14L80 18L96 33Q94 41 79 36L74 33Q72 50 61 56Q56 60 59 72L62 87L56 89L50 71L46 58Q34 61 30 55Q26 65 19 67Q15 75 20 87L14 89Q7 72 11 63C13 59 8 49 16 40Z')
    return a+P('EFA564','M16 61Q26 58 26 47Q31 55 17 64L14 71Z M51 57L57 54L54 68L57 82Z')+P('FFDBA8','M14 48Q16 37 23 39Q17 41 14 48Z M66 42Q74 37 72 28Z')

@change(2677,2677,'Huellas con almohadilla trilobulada y cuatro falanges escalonadas')
def tracks(i,k,a):
    p=P('27344B','M21 71C21 60 33 52 38 43Q49 29 62 43C68 53 80 58 79 72C77 89 60 81 50 81C38 81 22 90 21 71Z')+P('495E7D','M24 70C25 59 36 54 41 44Q51 33 60 46C65 56 77 60 76 72C71 83 63 77 50 77C37 76 23 86 24 70Z')+P('8BA1BD','M28 66Q45 33 54 43Q45 44 28 66Z')
    for x,y,r in [(16,40,-23),(37,23,-8),(63,23,9),(84,40,25)]:
        p+=T(D('24364D',50,50,10,14)+D('435976',50,49,9,13)+P('849EBB','M43 50Q43 39 52 39Q46 42 43 50Z'),x,y,1,r)
    return T(p,27,73,.56,-26)+T(p,72,29,.57,24)

@change(2693,2693,'Flamenco con cuello en S continuo, pico acodado, plumas de vuelo y tarso plegado')
def pinkbird(i,k,a):
    return pigment('A12B54','M35 54L43 54L36 89L49 91Q52 94 49 95H31L34 68Z M44 54L49 52L64 78Q65 82 59 81L45 80Q41 81 42 84L39 84L39 77H56Z','FF7166','M38 57L40 58L34 90Z M46 57L48 56L59 78Z','541C46','M5 72L12 55L47 55Z','B72657','M6 67Q11 36 48 41C34 17 53 4 72 4Q90 2 88 20Q85 31 73 22C59 15 50 24 60 37C79 61 54 66 33 63Q18 63 6 67Z','FF5881','M9 64Q16 38 52 44C36 18 55 5 74 6Q91 5 84 20Q81 25 72 18C58 12 46 26 59 39C77 63 50 62 32 61Z','FFAEB4','M13 57Q31 32 56 47Q31 42 13 57Z M52 38Q35 13 71 8Q46 15 52 38Z','D02B5B','M9 64Q19 50 44 49L36 53L53 52Q49 61 9 64Z','FF8892','M12 61Q31 42 49 53Q35 50 12 61Z','341C3D','M80 17C89 8 100 19 93 34Q88 27 81 25Z','FFE1AA','M80 20Q83 12 91 19L89 26L82 24Z')+eye(76,14,2.9)

@change(2702,2702,'Tortuga de perfil con patas articuladas, escama ocular y placas de caparazón en perspectiva')
def tortoise(i,k,a):
    p=pigment('275242','M2 57L22 54L42 61L39 78Q44 84 31 82L26 66L61 62L69 80Q55 85 54 78L48 65Z','417746','M12 53Q8 69 12 82Q19 87 27 84L27 64L59 62L66 84Q70 89 83 84Q84 80 76 74L74 61Q85 58 89 46C105 38 98 18 86 17C72 15 65 25 69 38L58 52Z','96C851','M16 57Q10 67 15 82L24 83L25 61L62 58L68 82L80 83L73 76L69 63Q84 53 84 44C104 41 97 19 85 19C70 17 67 30 72 39L65 50Z','D7E684','M70 53Q77 46 76 36Q82 44 94 38L82 45L77 54Z M75 26Q81 15 91 24Z','275242','M4 54C6 3 62 1 74 56Q55 79 4 59Z','377F4A','M7 52Q14 5 50 20Q65 26 70 53Q41 65 7 52Z','9BCB4F','M8 49L19 37L21 23L24 22L22 35L34 41L48 33L47 20L51 22L51 33L64 36L67 40L50 36L36 44L35 56L31 56L32 44L20 39Z M9 51Q39 58 71 51L72 56Q44 73 7 57Z','F3D76C','M8 54Q40 61 70 54Q61 66 17 60Z','BCD971','M17 33Q25 16 44 19L29 24Z','214836','M85 35Q91 37 96 33Q94 40 85 35Z')
    return p+eye(81,28,4.7)+P('EDF0A1','M16 82L17 78L19 83Z M21 82L22 78L24 83Z M72 84L73 80L75 84Z M77 84L78 80L80 83Z')

@change(2704,2704,'Serpiente enroscada de vientre estriado con lengua bífida y anillos de sombra')
def serpent(i,k,a):
    return pigment('23473D','M14 58Q-4 42 5 33Q12 48 36 44Q90 37 89 71C94 103 10 101 6 79Q4 64 14 58Z','4F954B','M15 61Q74 39 84 67Q95 89 47 91Q5 93 9 74Z M9 45L29 49L17 55Z','B4D445','M11 70Q17 52 54 52Q21 60 11 70Z M23 86Q65 89 83 70Q82 93 23 86Z','285640','M15 71Q33 49 75 62Q48 62 30 72Q57 81 84 66Q65 99 15 71Z','95234C','M77 36L85 42L99 41L91 45L98 50L83 46Z','275240','M50 78C28 54 21 35 33 18C50 -5 97 5 94 28Q93 44 68 40C43 34 61 54 71 69Q64 78 50 78Z','92C639','M52 75Q18 35 37 18C53 2 93 6 92 28Q91 42 68 37C36 29 62 61 68 68Z','F1EB99','M53 74C32 45 34 26 57 29Q81 37 92 25Q91 41 65 36C34 28 62 62 65 69Z','C1AD51','M42 43L50 42L42 45Z M44 53L53 49L45 55Z M48 62L57 57L50 64Z M53 70L62 63L56 71Z','D4EC72','M36 27Q37 11 65 11Q44 16 36 27Z','437E44','M32 29L39 26L32 35Z M33 38L39 35L35 45Z M37 50L42 44L42 57Z M43 61L47 56L50 68Z M60 31Q84 36 91 26Q85 38 60 31Z')+eye(62,21,6)+D('204733',86,22,1.9)
detail(2653,'Moteado irregular desde la mandíbula hasta el pliegue de la rodilla','873F29','M63 24L69 21L72 26L68 31L62 29Z M61 33L67 34L64 40L59 39Z M56 43L62 42L60 49L54 49Z M49 53L58 51L56 57L48 57Z M13 57L17 57L19 63L13 66Z M51 65L56 63L57 71L53 73Z M18 76L15 79L14 75Z','FFE2A3','M13 45Q14 33 30 36Q18 37 13 45Z M53 43L63 21L58 36Z')
detail(2674,'Zorrillo con lista marfil en el costado, pelaje y dedos','C8CEDE','M27 48Q30 28 65 41L51 40L59 45Q33 39 27 48Z M28 74L32 61L31 70Z M69 82L72 77L73 82Z','627095','M18 24Q26 20 36 34L28 30L34 35Z M26 55Q40 45 55 47L42 50L47 50L33 60L34 55Z')
detail(2689,'Cisne con tres capas de remeras y sombra bajo la unión del cuello','94A8C6','M6 49Q32 76 53 64Q40 80 6 49Z M16 40Q32 54 43 53Q29 57 16 40Z M48 77Q68 76 68 57Q76 74 48 77Z','FFFFFF','M14 48Q36 61 49 55Q44 69 14 48Z M22 36L42 48L32 45Z')
detail(2698,'Ganso con ala plegada en tres planos y máscara perfilada','A2B0CB','M11 47Q24 69 49 61Q42 74 11 47Z M17 42Q37 54 46 51Q36 58 17 42Z M46 76Q72 76 65 49Q80 75 46 76Z','FBFFFF','M22 51Q49 55 46 58Q34 62 22 51Z')
detail(2721,'Medusa con campana translúcida, canales lobulados y flecos','F5C9F0','M23 49Q20 33 42 24Q28 34 27 49Z M39 49Q37 33 46 23Q42 36 43 49Z M53 47L51 22Q62 39 58 47Z M70 49Q70 31 54 23Q76 34 75 50Z','BE5CC1','M21 53Q34 44 45 53Q28 51 24 57Z M55 52Q71 46 83 53L77 57Z')
detail(2724,'Gamba con antena, anillos del abdomen y varios pares de patas','962E35','M11 37Q8 4 68 13Q13 10 11 37Z M24 26Q34 25 39 44L35 43Z M15 50Q27 46 37 55L35 58Q28 51 15 50Z M27 70Q33 60 43 61Z M50 64Q43 71 55 74Q48 69 55 65Z M59 61L54 70L64 72L58 69L64 61Z','FFEFAB','M17 35Q24 27 30 36Q23 31 17 35Z M16 55Q20 53 28 55L18 60Z')


def paths(a,start,*outlines):
    z=a.copy()
    for j,d in enumerate(outlines,start):
        c,_,t=z[j];z[j]=(c,d,t)
    return z

@change(1509,1526,'Masaje con muñecas que entran desde arriba y dedos que siguen el cuero cabelludo')
def massage(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=pigment(e,'M7 6Q14 1 24 2Q27 8 39 12C47 13 48 20 41 20L30 17L35 25C39 32 33 33 30 30L23 22L26 32C28 39 22 39 20 34L16 25L16 35Q14 42 10 36Q4 19 7 6Z',m,'M8 7Q15 3 23 3L29 10L43 15Q46 20 39 18L27 15L34 28Q34 32 30 28L20 18L25 33Q24 38 21 33L14 19L14 36Q12 39 10 31Z',c,'M8 8L22 4L29 12L19 9L25 18L17 13L16 18L11 14L10 28Z',l,'M9 10L12 6L20 5L12 9L11 18Z M27 11L41 16L35 15Z')
    return a[:17]+both(z)

@change(1599,1634,'Rodilla apoyada con pliegue interior y caída de pantalón continua sobre el empeine')
def kneel(i,k,a):
    return paths(a,3,'M43 58L62 56Q61 65 54 79Q61 82 79 80L81 91C52 96 37 97 38 85Z','M46 59L59 59Q57 69 51 79Q58 84 78 82L79 89Q37 96 41 84Z','M48 54C18 51 10 56 12 70L14 89L24 89L28 73C48 76 63 72 64 58Z','M46 56C19 54 12 59 14 69L16 87H22L26 70C43 72 59 72 61 59Z','M17 81Q10 51 42 60Q14 61 17 81Z M51 83L72 84L61 86Z M25 66L30 69L23 68Z')

@change(1924,1925,'Guantes térmicos con pulgar y puño elástico en vez de discos')
def glove(i,k,a):
    g=pigment('1A2E48','M59 47L56 55Q47 61 43 55Q39 49 43 43Q46 38 52 42L54 44Q60 40 59 47Z','425882','M58 44L56 52Q49 59 44 54Q40 48 45 43Q48 40 54 46Z','899CC2','M43 49Q45 40 52 45L46 46Z M56 46L57 47L55 52Z','F45768','M56 51L61 52L59 57L54 55Z')
    x,y,u,v=(10,40,79,36) if i==1924 else (8,43,89,17)
    j=80 if i==1924 else 68
    return a[:j]+T(g,x,y,1)+T(g,u,v,1,mirror=True)+a[j+2:]

@change(1949,1966,'Palmas abiertas para mantener el equilibrio sobre la tabla')
def surfer(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    p=pigment(b,'M57 55Q51 54 46 54L41 51Q39 48 43 48Q40 43 44 44L50 47Q49 42 52 44L56 49Z',c,'M55 54Q44 52 42 49L47 50L43 45L51 49L51 45L56 52Z')
    return a[:20]+T(p,8,29)+T(p,78,35,1,12,True)+a[28:]

@change(1985,2002,'Se une la brazada al costado con un deltoides y una línea de agua sobre el torso')
def swim(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a[:18]+pigment(b,'M29 51Q37 36 50 32Q53 42 67 49L74 57L45 63Z',m,'M31 49L45 34Q48 46 68 51L47 61Z',l,'M38 44Q43 40 47 45L52 51Z')+a[18:]

@change(2021,2038,'Manos cerradas alrededor de la barra con pulgar en oposición y nudillos graduados')
def lift(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a[:36]+both(pigment(b,'M18 18C16 9 19 7 22 9Q30 6 30 12L29 17Q26 23 20 22Z',c,'M19 18Q17 10 21 10L22 15L23 10L26 10L26 15L28 11Q30 18 26 20L21 21Z',m,'M19 18Q23 14 28 16Q27 18 19 20Z',l,'M20 17L25 16L21 18Z'))+a[42:]

@change(2057,2074,'Bicicleta de montaña con camino pedregoso, taco de cubierta y detalle de horquilla')
def mtb(i,k,a):
    return pigment('59415A','M1 94L10 86L24 88L37 82L54 89L64 84L82 89L92 84L99 93Q52 100 1 94Z','C1825C','M5 93L13 88L26 90L38 85L53 91L65 86L79 91L93 87L96 92L70 93Z','EFB87F','M18 93L23 90L28 93Z M36 91L41 88L47 92Z M67 91L72 89L77 92Z')+a[1:]+both(P('657D9C','M14 59L10 64L7 63L11 58Z M17 57L22 55L22 58L17 60Z M26 56L31 58L30 61L25 59Z M5 69L8 68L7 73L4 73Z M5 78L8 77L9 82L6 83Z'))

@change(2075,2092,'Palmas de apoyo planas con dedos hacia fuera, pulgar interior y carga sobre la muñeca')
def cart(i,k,a):
    for j in (9,13):
        a=paths(a,j,'M39 52Q20 54 14 85L11 90Q1 92 3 96Q3 99 19 97Q31 98 27 94L23 89Q23 78 31 73L45 64Z','M39 53Q22 56 16 86L12 91L5 94Q1 97 17 96L26 96L22 92Q19 89 24 78L34 67L44 62Z','M17 86Q22 60 34 58Q23 67 17 86Z M7 94L15 91L18 92Z','M6 95L14 94L9 95Z M11 96L16 94L14 96Z M21 91L20 95L19 92Z')
    return a

@change(2093,2170,'Lucha con solapa curva, ribete del maillot y planta de ambos pies más estable')
def wrestle(i,k,a):
    # The athletes keep their own skin tones. Trim runs under the arms.
    part=P('FFEAD5','M28 42L33 41Q36 47 44 46L40 50Q33 49 28 42Z M7 60L12 55L23 65L20 69Z M-8 84L1 83L5 86H-8Z M30 84L42 84L44 86H29Z')
    return a[:5]+part+a[5:48]+T(part,mirror=True)+a[48:]

@change(2171,2188,'Mano libre con palma ladeada sobre el agua y dedos en abanico')
def polo(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a[:5]+pigment(b,'M14 47Q0 41 2 33L5 34Q3 28 7 30L11 36Q13 31 15 35L18 41Z',c,'M16 43Q10 47 3 35L8 38L6 31L12 38L14 35Z',l,'M8 36L12 40L14 39L14 42Z')+a[5:]

@change(2207,2224,'Malabares con palma ahuecada y espacio entre pulgar e índice')
def balls(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a[:11]+both(pigment(b,'M13 54Q3 48 3 40Q4 38 7 41Q7 34 11 40L13 44Q19 38 18 44L15 51Z',c,'M13 52L5 42L10 46L9 40L13 46L17 42Z'))+a[11:]

@change(2225,2242,'Meditación con manos unidas a la muñeca y pinza entre el pulgar y el índice')
def lotus(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    h=pigment(b,'M21 57L22 65Q9 75 1 63Q0 60 5 61Q5 55 10 56Q14 56 14 61Z',c,'M22 58L20 65Q9 71 3 62L8 64Q4 56 11 57Q15 63 10 63L10 60L8 60L10 65Z',l,'M5 63L11 66L16 64L11 67Z')
    return a[:10]+a[12:17]+both(h)+a[19:]

@change(2255,2358,'Parejas cogidas de la mano con dedos entrelazados, dos mangas y bajos de camiseta')
def joined(i,k,a):
    return paths(a,len(a)-4,'M41 62Q45 57 50 60Q54 57 59 63L56 67Q53 73 47 70L42 66Z','M45 65L51 60Q54 59 58 63L54 67Q50 72 45 65Z','M42 63Q44 59 48 61L53 63Q55 66 49 65L51 68L49 69L44 66Z','M49 65L55 64L52 66Z M51 68L55 66L53 69Z')+both(P('CDEAE6','M6 49L14 50L13 52L5 51Z M35 50L42 48L42 50L37 53Z M13 60Q22 64 35 60L35 62Q23 65 13 62Z'))

@change(2463,2566,'Parejas con corazón. Escotes distintos, pliegue lateral y caída de hombros')
def lovers(i,k,a):
    return a[:4]+pigment('12516B','M12 69L26 66L39 69Q27 93 12 69Z M4 86Q5 74 13 73L9 81L10 88Z','8350A5','M61 70L73 65L89 69Q83 81 67 78Z M91 74Q98 79 96 88L90 89Z','6ED8DE','M15 70L24 77L20 80L11 71Z M36 69L27 78L31 80L41 71Z','D5ACF8','M60 71Q76 83 90 70Q79 90 60 71Z M58 77L52 88L55 80Z')+a[4:]


@change(3481,3481,'Agua potable. Grifo de cuello curvo, gota bajo la boca y vaso medio lleno')
@change(3483,3485,'Pictograma sanitario de hombros redondeados y espacio entre brazos, cuerpo y piernas')
@change(3486,3486,'Bebé en gateo con rodilla, brazo apoyado y pañal')
@change(3490,3491,'Asa y correas de la maleta. Se distingue la cinta de recogida de la llave de consigna')
@change(3556,3557,'Avance. Separación óptica entre triángulos y barra de salto')
@change(3560,3561,'Retroceso. Separación óptica entre triángulos y barra de salto')
@change(3563,3563,'Doble flecha superior con espacio central')
@change(3565,3565,'Doble flecha inferior con espacio central')
@change(3575,3575,'Vibración. Ondas curvas alrededor del teléfono y pantalla más amplia')
@change(3629,3629,'Número 10 centrado, ojo del cero abierto y asta del uno separada')
@change(3642,3642,'ID con interletraje positivo, contraforma más ancha y márgenes iguales')
def signage(i,k,a):
    white='FFFFFF'
    def p(d):return P(white,d)
    def person(f):
        return D(white,50,21,7.6)+p('M42 33Q50 29 58 33Q62 34 64 41L70 56C72 62 66 64 64 59L57 43L63 65H58V80Q55 86 52 80V65H48V80Q45 86 42 80V65H37L43 43L36 59C34 64 28 62 30 56L36 41Q38 34 42 33Z' if f else 'M33 42Q33 31 44 31H56Q67 31 67 42V57C67 62 60 62 60 57V42H58V79C58 85 51.5 85 51.5 79V58H48.5V79C48.5 85 42 85 42 79V42H40V57C40 62 33 62 33 57Z')
    if i==3481:
        z=p('M18 29H30V24H24Q20 21 24 18H42Q46 21 42 24H36V29H48Q66 29 66 45H55Q55 39 48 39H18Z M60 47C56 51 53 56 60 57C67 56 64 51 60 47Z M45 60H76L72 81H49Z')+P('4287E8','M50 63H71L70 68H51Z')
    elif i in (3483,3484):z=person(i==3484)
    elif i==3485:z=T(person(False),31,50,.81)+T(person(True),68,50,.81)
    elif i==3486:z=D(white,29,39,10)+p('M35 51Q41 35 58 41L52 57L44 56L39 66Q32 73 21 70Q17 66 22 63L29 62Z M61 42Q78 48 68 61H79Q85 66 79 70H58Q50 70 53 61Z')
    elif i==3490:
        z=B(white,21,34,58,32,5)+p('M37 34V27Q37 22 42 22H58Q63 22 63 27V34H58V27H42V34Z M15 71H85V76H15Z')+P('3175D1','M30 34H34V66H30Z M66 34H70V66H66Z')
        for x in range(22,82,8):z+=D(white,x,79,2)
    elif i==3491:
        z=p('M17 37H83V77H17Z M41 23H72L79 28L74 32L69 29L65 32L60 29L56 32L52 29H41Z')+D(white,34,26,8)+P('316DCD','M22 42H78V72H22Z')+D('316DCD',32,26,2.5)+B(white,29,50,42,19,3)+p('M41 51V46H59V51H55V49H45V51Z')+P('316DCD','M35 50H38V69H35Z M62 50H65V69H62Z')
    elif i<=3565:
        z=p('M18 27Q18 24 21 26L44 46Q47 48 44 50L21 70Q18 72 18 69Z M49 27Q49 24 52 26L75 46Q78 48 75 50L52 70Q49 72 49 69Z')
        if i in (3557,3561):z=T(z,46,50,.94)+B(white,77,26,6,44,2)
        else:z=T(z,52,50)
        if i in (3560,3561):z=T(z,mirror=True)
        if i in (3563,3565):z=T(z,52 if i==3563 else 48,48,1,-90 if i==3563 else 90)
    elif i==3575:
        z=B(white,34,21,32,54,6)+B('F68D2C',38,27,24,39,1)+D('EF892B',50,70,2)+both(p('M16 31Q19 27 21 32Q14 48 21 64Q20 69 16 66Q8 48 16 31Z M25 37Q28 34 29 38Q25 48 29 58Q27 62 24 59Q20 48 25 37Z'))
    elif i==3629:
        z=p('M16 31L29 23H36V74H27V34L16 41Z M43 49C43 13 83 13 83 49C83 85 43 85 43 49Z M52 49C52 73 74 73 74 49C74 25 52 25 52 49Z')
    else:z=p('M22 24H31V73H22Z M40 24H54C89 24 89 73 54 73H40Z M49 32V65H55C77 65 77 32 55 32Z')
    return a[:7]+z

@change(3585,3585,'Infinito continuo de lóbulos abiertos y cruce central biselado')
def infinity(i,k,a):
    d='M50 42C94 -19 117 101 63 71L50 58C6 119 -17 -1 37 29Z M43 50C4 3 4 97 43 50Z M57 50C96 97 96 3 57 50Z'
    return T(P('A1B3C9',d),50,50,1.04)+P('485777',d)+P('8296B0','M11 45Q17 19 40 37Q18 25 11 45Z M61 36Q79 19 90 44Q80 28 61 36Z')

@change(3697,3698,'Triángulo rojo de extremos suavizados, bisel inferior y brillo superior')
def triangle(i,k,a):
    z=pigment('B51E40','M7 79L45 14Q50 6 55 14L93 79Q98 88 88 88H12Q2 88 7 79Z','F43A4B','M9 78L47 15Q50 10 54 17L91 79Q92 83 86 83H14Q7 83 9 78Z','FF7265','M16 69L48 16Q51 13 53 18L68 44Q53 23 48 26Z','FFB379','M39 34L49 17Q51 16 52 19Z')
    return T(z,50,50,1,180) if i==3698 else z

@change(3411,3411,'Bomba de hierro con anilla, mecha trenzada y chispas')
def fuse(i,k,a):
    return D('1B2437',43,56,40)+D('354058',42,53,37)+D('485876',39,48,30)+pigment('8596B0','M11 50Q17 21 45 21Q20 27 11 50Z','19273E','M50 24L57 9L75 18L66 34Z','8999A9','M53 22L59 11L67 14L59 27Z','FFBC4F','M62 15Q78 -6 88 13L91 27L86 28Q82 0 66 17Z','AB5D3C','M70 7L74 6L76 9L73 11Z M81 6L85 9L82 12L79 9Z M85 15L88 14L89 19L85 20Z')+star('FF8E1A',87,30,12,7)+star('FFF395',87,30,8,5)+D('FFFFF1',87,30,4)


@change(32,33,'La mano cubre la boca con cuatro dedos superpuestos en diagonal y muñeca apoyada en la barbilla')
@change(104,104,'Bostezo con muñeca que nace en el borde y palma girada hacia la boca')
def hush(i,k,a):
    h=pigment('A34925','M48 98Q45 89 33 81L21 71C17 67 21 63 25 65L21 60C19 55 24 52 28 55L30 57C28 49 34 47 39 52L44 57C44 50 50 50 54 54L68 67Q80 82 71 98Q61 102 48 98Z','E77F1E','M49 97L44 88L22 70Q17 62 35 73L23 60C21 52 29 56 33 62L44 70L32 55C31 49 36 50 41 56L52 67L46 56Q46 48 63 64C77 75 75 87 70 97Q61 100 49 97Z','FFBF35','M51 97Q45 84 36 81L21 68Q22 65 29 70L41 78L23 59Q22 53 34 63L49 74L33 54Q36 49 48 64L58 72L47 55Q50 51 59 62Q78 74 68 96Q57 99 51 97Z','FFEA95','M24 58L39 69L32 65Z M34 53Q37 51 44 61Z M49 55L63 67L57 63Z M64 70Q75 79 66 93Z M34 77L44 83L47 87Z','DF8422','M43 76L47 77L44 78Z M53 71L55 70L55 72Z M53 81Q62 79 66 83L62 82Z')
    return a[:{32:14,33:25,104:15}[i]]+(T(h,67,48,.98,39) if i==104 else h)

@change(46,46,'Mirada de reojo dentro de la esclerótica y párpado superior continuo')
def sideways(i,k,a):
    z=a[:17]+both(P('C17240','M15 42H44C41 62 20 64 15 42Z')+P('FFF4D8','M17 43H42C40 59 20 59 17 43Z'))
    for x in (27,67):
        z+=D('3D2635',x,47.5,5.5,6.1)+D('FFFAE9',x-1,46,1.3)
    return z+both(P('673035','M14 39Q27 41 42 39L44 44Q31 46 14 43Z'))+a[-1:]

@change(97,97,'Grito con manos adaptadas a las mejillas y talón de la palma fundido con la muñeca')
@change(131,131,'Manos a la altura de las orejas, palmas hacia dentro y brazos visibles')
def ears(i,k,a):
    e,b,m,c,l=('9C431F','DD7326','F7A02A','FFC440','FFE890') if i==97 else ('542633','794132','A95F40','BE774B','E9A069')
    h=both(pigment(e,'M9 96Q15 83 7 70Q2 60 4 41Q6 35 9 40Q8 31 12 31Q15 31 16 37Q16 32 19 32Q23 32 23 43Q26 38 29 44L28 63L32 59C36 53 40 56 38 62Q35 76 29 81L28 97Q16 100 9 96Z',b,'M11 95Q15 83 8 69Q4 58 5 42Q6 37 10 54Q10 30 12 33Q14 31 17 53Q17 27 21 36L23 56Q25 37 28 45L26 69Q39 50 36 62Q34 73 27 81L27 96Z',m,'M14 96Q16 81 10 70L6 42L12 58L12 34L18 57L19 34L22 57L26 44L23 69L34 59Q35 65 28 74L23 82L25 96Z',c,'M14 66L19 57L23 61L20 72L27 68L21 82L23 96L16 96L17 83Z',l,'M11 38L14 49L12 47Z M19 38L21 52L19 47Z M13 74L18 81L17 89Z M30 65L34 60L32 65Z'))
    return a[:22]+h if i==97 else a[:18]+T(h,50,45,1.032)

@change(127,127,'Patas de gato acolchadas con separación en el extremo y sin dedos humanos')
def kitten(i,k,a):
    return a[:41]+both(pigment('933F26','M10 92C10 84 1 61 6 55Q7 52 10 52Q14 46 19 50Q28 48 28 62Q25 79 30 88Q22 94 10 92Z','FFAE31','M12 90C11 81 4 65 7 56Q10 51 12 61C10 47 20 48 19 59C22 45 29 53 24 68Q22 76 28 87Q19 92 12 90Z','FFDC79','M13 88Q13 81 8 64Q14 71 21 65Q19 82 25 86Z','FFF1AF','M7 64L9 57L10 65Z M13 59L14 53L17 58Z M21 60L23 54L25 59Z'))+a[-1:]

@change(477,482,'Planta del pie con falanges de largo progresivo, arco lateral y almohadilla del talón')
def sole(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=pigment(e,'M18 37C13 26 17 19 24 23Q24 13 33 17C34 10 39 8 45 12C47 4 54 2 60 9C67 -4 83 4 81 18Q80 26 82 34Q85 41 73 56Q65 67 68 77C72 104 36 106 34 83Q33 60 23 50Z',m,'M20 38C15 29 18 18 25 29Q23 14 33 20L36 24C30 10 45 5 46 19Q46 3 57 8L60 18C62 -4 82 3 79 19Q78 26 80 34Q82 42 71 54Q63 67 66 77C71 100 37 104 36 82Q34 63 24 50Z',c,'M21 36C15 22 23 21 27 32Q22 14 33 20L37 27C32 9 45 8 47 22Q46 6 55 8Q62 12 56 23L45 27L58 27C61 -4 80 1 77 17Q76 27 79 34Q81 39 64 57Q59 63 61 74Q44 65 37 81Q34 61 23 47Z',b,'M26 40Q39 24 70 29Q49 29 26 40Z M43 66Q44 50 65 46Q48 54 43 66Z M67 24Q74 25 77 18Q75 27 67 24Z',l,'M20 29Q19 22 23 28Z M27 21Q30 17 33 22Z M36 18Q38 11 43 15Z M48 16Q49 7 56 10Z M64 15Q64 5 72 7Q66 9 64 15Z M28 42Q42 29 57 33Q39 35 28 42Z M40 81Q43 69 59 75Q45 74 40 81Z')
    return z+D(c,51,84,12,10)+P(l,'M42 84Q43 73 55 77Q46 77 42 84Z')

@change(495,500,'Nariz de aletas redondeadas, puente fundido y fosas con sombra interior')
def nose(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return pigment(e,'M39 10Q51 2 61 10Q59 48 80 61Q97 86 66 85Q50 98 34 85Q3 86 20 61Q40 48 39 10Z',m,'M40 11Q50 4 60 11Q59 51 78 61Q96 84 65 83Q50 94 35 83Q5 84 22 61Q41 51 40 11Z',c,'M40 12Q50 5 59 12Q57 51 72 59Q86 68 78 77Q66 73 61 77Q50 84 39 77Q32 73 20 78Q12 68 30 57Q42 45 40 12Z',b,'M39 55Q28 68 41 78Q22 70 39 55Z M62 55Q74 67 59 78Q79 70 62 55Z M39 83Q51 89 61 83Q51 94 39 83Z',l,'M44 15Q52 10 54 15L46 49Z M35 68Q39 55 54 60Q42 59 35 68Z M19 70Q23 61 29 62Z')+both(P(e,'M22 78Q30 72 38 82Q25 84 22 78Z'))

@change(1527,1544,'Corte de pelo con hojas curvas, eje remachado y anillas de tijera huecas')
def trim(i,k,a):
    z=pigment('33466A','M58 14Q76 20 84 51L93 67L89 69L76 49Z M96 13Q98 31 83 51L70 69L66 68L77 47Z','9AB4C8','M61 18Q73 23 81 48L78 47Z M94 18Q92 37 75 55L80 41Z','F3FFFF','M64 22L78 46L74 43Z M93 20L82 45L82 39Z')+D('354568',80,48,5)+D('FFFFFF',79,47,2)
    for x in (66,91):
        z+=T(P('DC3153','M40 50C40 34 60 34 60 50C60 66 40 66 40 50Z M44 50C44 60 56 60 56 50C56 40 44 40 44 50Z')+P('FF9989','M41 49Q41 39 52 40L46 43Z'),x,76,.91)
    return a[:-10]+z


@change(2838,2838,'Paella con asas de hierro, gamba curva, mejillones abiertos, arroz y judías')
def rice(i,k,a):
    z=both(P('29263A','M14 39C-8 23 0 11 26 20L19 24Q-2 17 15 33Z'))
    z+=P('2A2B3D','M7 39Q8 74 34 80Q86 91 93 41Z')+P('5A5764','M12 52Q37 74 86 55Q54 89 21 68Z')
    z+=D('282535',50,41,43,26)+D('CF5E21',50,41,39,22)+D('F9AB21',50,39,38,19)
    z+=P('FFE78D','M20 35L24 30L23 34Z M35 31L38 27L39 30Z M41 24L45 22L45 25Z M63 48L68 44L66 48Z M44 54L50 53L46 56Z M72 38L80 35L77 38Z M51 37L53 32L54 37Z M32 41L36 38L35 42Z M40 44L45 41L44 45Z')
    for x,y,r in [(27,43,-35),(61,30,58),(72,45,29)]:
        z+=T(P('21273E','M49 61C32 45 47 29 55 42Q68 39 52 60Z')+P('517386','M49 56Q38 41 50 42Z')+D('FF8613',54,49,3,7),x,y,.85,r)
    z+=P('E43F25','M25 29Q44 13 48 32Q53 45 40 36Q43 24 31 31L32 36Z M34 46Q42 36 53 43L63 41L60 49Q41 58 34 46Z')
    z+=P('FFB363','M32 27L34 23L38 23L37 27Z M42 29L46 27L47 30L44 32Z M38 45Q45 41 50 45Q44 43 40 48Z M46 51L48 46L50 50Z')
    return z+P('418641','M49 29L54 24L57 34L53 37Z M23 43L32 51L27 52L20 46Z M72 27L80 32L79 35L72 33Z M55 54L63 48L66 53Z')

@change(2842,2842,'Ensalada con hojas rizadas, pepino en rodajas, tomates y aros de cebolla')
def salad(i,k,a):
    z=D('133F49',50,48,47,19)+P('226636','M5 46Q0 24 15 27Q16 10 31 16Q44 -3 55 18Q71 5 80 25Q95 24 94 45L85 59L26 66Z')
    z+=P('6FB037','M8 44Q4 32 19 31Q15 20 34 20Q49 3 55 23Q68 13 77 28Q93 26 90 43L81 49L45 44Z')
    z+=P('A0D143','M35 39Q24 29 32 26Q43 20 44 31Q56 25 58 32L53 38L64 36Q70 29 80 39L67 51Z')
    for x,y in [(25,37),(60,24),(74,45)]:
        z+=D('BC323A',x,y,10)+D('FC5844',x,y-2,9)+D('FFD673',x,y,5)+D('FE663B',x,y,4)+D('FFEEDF',x-3,y-5,2)
    for x,y in [(43,44),(80,30)]:
        z+=D('236B48',x,y,10,9)+D('E0EB8E',x,y,8,7)+D('83C058',x,y,5,4)+D('E1EEB3',x,y,2,3)
    z+=P('FFCFE7','M16 53C11 37 38 38 31 57L29 55Q32 42 21 46L19 54Z M48 44C43 29 73 28 68 45L65 47Q67 31 55 36L51 44Z')
    z+=P('124454','M3 43Q47 67 97 43Q96 88 50 91Q9 90 3 43Z')+P('158580','M6 48Q50 68 94 48Q85 87 50 87Q17 87 6 48Z')
    return z+P('DAEFE3','M4 43Q50 62 96 43L95 48Q51 67 5 48Z')+P('63CAB2','M12 53L26 58Q32 80 53 84Q20 83 12 53Z')

@change(2889,2889,'Jarras inclinadas con asas huecas, espuma que desborda y reflejos en el vidrio')
def cheers(i,k,a):
    glass=pigment('405879','M10 40C-4 41 -4 73 12 77H19V71Q5 68 6 56Q6 47 14 48Z M10 33H48V84Q44 93 11 86Z','BEE8F3','M12 33H46V83Q32 90 14 84Z','BD5816','M14 37H44V80Q31 86 16 81Z','FD9D15','M15 42H42V76Q34 83 17 78Z','FFDB53','M20 43H27L26 75L21 76Z M31 44H35L34 76H31Z','FFF7B8','M17 49L19 50L19 64L17 66Z M38 57L41 58V70L38 69Z','C0875B','M9 34Q7 24 17 23Q24 12 34 22Q49 17 49 34Q49 46 36 41Q30 47 21 41L20 56Q12 60 12 52Z','FFF9DF','M10 32Q10 25 18 25Q25 14 34 24Q46 18 48 32Q49 43 37 38Q30 46 20 39L18 54Q14 57 14 49Z','FFE1A8','M11 33Q17 40 25 34Q33 40 42 34L46 37L38 36Q32 42 21 37L16 43Z')
    return both(T(glass,47,50,.88,13))+P('FF9E23','M48 4L53 4L51 17L49 17Z M39 13L44 19L36 16Z M58 18L63 11L66 14Z')

@change(2905,2907,'Globo con costas recortadas, relieve continental y terminador sobre el océano')
def globe(i,k,a):
    shores=[
    'M9 43L14 34L23 32L26 27L31 28L32 24L43 21L41 18L49 10L64 8L77 17L72 21L84 21L92 34L88 43L84 41L82 47L76 49L72 42L67 41L65 37L61 41L59 37L49 32L46 33L43 30L41 34L37 32L31 36L38 39L46 38L55 41L60 51L68 53L58 62L59 68L54 72L50 81L43 85L39 80L37 72L38 64L34 56L21 57L14 51L16 43Z M59 41L67 43L72 48L63 51Z M63 69L67 65L65 76L62 77Z M22 26L26 19L28 25Z',
    'M8 38L13 28L17 26L22 18L32 12L35 18L40 12L45 16L42 22L49 23L57 15L59 24L65 27L56 30L51 35L47 37L46 44L43 38L37 38L36 42L41 48L47 50L51 47L62 49L68 55L79 58L75 65L70 68L66 75L61 76L58 83L53 90L48 87L48 80L49 70L44 63L42 56L46 52L36 48L32 42L26 41L20 31L14 33Z M53 6L68 9L75 15L62 22L61 15L54 12Z M46 43L54 44L56 46L49 46Z M31 20L31 25L38 23Z',
    'M7 42L10 34L20 20L34 10L49 6L62 8L71 13L80 16L84 23L69 20L58 24L53 32L49 36L43 33L47 40L42 44L38 44L41 52L37 55L31 45L25 44L19 56L16 54L13 44Z M44 50L49 49L52 55L47 59L42 55Z M30 50L37 55L40 62L49 64L41 65L35 61Z M57 28L60 32L55 39L51 40Z M53 46L56 49L54 54Z M61 55L72 58L77 64L69 62L62 60Z M43 71L51 67L54 64L61 68L65 65L72 75L69 83L65 85L58 79L48 82L42 79Z M80 79L84 74L81 81L76 83Z'][i-2905]
    return D('1B4179',50,50,47)+D('2168AE',50,49,45.6)+D('278DD5',45,43,39)+D('49ABE4',38,35,28)+T(P('155362',shores),50,51.4,.986)+T(P('77BC50',shores),50,50,.986)+P('B9E892',['M17 41L27 37L40 41L35 45L26 42L20 46Z M45 21L51 13L63 12Z','M18 29L25 20L32 17L29 22L36 27L29 26Z M48 53L53 49L61 52L53 53L47 58Z','M16 34L28 22L38 18L30 26L33 29Z M46 74L54 69L59 72Z'][i-2905])+P('AAE3DC','M14 32Q23 10 49 8Q28 13 14 32Z')+P('1A5592','M18 78Q56 106 88 69Q65 111 18 78Z')

@change(3125,3125,'Ola rompiente en espiral con borde de espuma recortado y crestas de agua secundaria')
def breaker(i,k,a):
    return pigment('1F4F99','M2 80C34 76 16 9 63 13Q92 11 97 43C74 25 54 74 98 80Q58 97 2 80Z','197FD3','M4 79C29 76 23 15 61 15Q88 9 96 40C67 22 47 77 92 81Q49 92 4 79Z','28C4D8','M19 75Q29 68 36 42C46 6 82 9 91 33C54 24 51 77 76 84Q29 78 19 75Z','A3EFF5','M10 79C44 69 20 20 68 14Q89 16 97 38L91 35Q95 43 90 47L87 38L83 36Q76 39 75 47L73 41Q63 43 60 60Q55 42 74 31Q44 26 40 55Z','FFFDF6','M20 68Q22 57 31 43C28 33 34 29 38 29Q37 20 45 20C46 12 55 9 60 13Q75 3 80 16C86 13 94 20 92 25Q99 28 97 39L91 31L81 29L85 34Q69 23 66 40L63 35L57 42Q57 33 63 27Q39 25 40 43L36 40L37 50L32 46Z M9 82Q25 70 40 78Q64 68 78 78L68 78Q84 80 96 75Q85 87 65 82Q38 91 24 82Z','D2F6FB','M25 82Q35 76 52 82L65 79L62 84Z')+D('73DDF1',21,33,3)+D('ACF6FE',26,22,4)+D('48D3EE',78,48,3)+D('76D9FC',88,54,2)

@change(3113,3113,'Paraguas plegado en diagonal, cinta con broche y mango de gancho')
def umbrella(i,k,a):
    return T(pigment('334467','M46 66H53V88C53 102 29 102 29 88Q29 83 35 86C35 94 46 94 46 87Z M48 5Q50 0 52 5L53 19H47Z','4D2565','M48 78Q43 73 31 75Q29 56 48 10H52Q70 52 69 74Q55 74 48 78Z','8952BC','M48 11Q30 62 33 73L42 72L50 29L51 76L67 70Q63 39 48 11Z','BA87E3','M48 17L35 63L42 52Z M51 24L53 69L61 61Z','FAC561','M38 43L62 40L64 47L37 50Z','DBECFF','M31 88Q36 100 48 92Q35 100 31 88Z')+D('FFF6B3',56,44,2.4),50,49,.97,40)


@change(3714,3714,'El escudo de la tricolor incorpora arco, cúpula, minaretes y espigas')
def tricolor(i,k,a):
    white='FFFFFF'
    return a[:4]+both(P(white,'M37 33C24 51 35 65 50 69L50 67Q42 66 36 58L40 59L34 53L38 53L33 48L36 48L33 44L36 42L35 39Z M39 57V43L38 41L41 37L44 41L43 43V56Z M37 59H50V62H38Z M38 46L34 44V49L38 50Z'))+P(white,'M43 44Q42 40 49 37L50 34L51 37Q58 40 57 44Z M44 45H56V57H53V51Q50 46 47 51V57H44Z M41 35L46 31L50 32L54 31L59 35L53 33L50 35L45 33Z M41 64H59V66H41Z')

@change(3722,3722,'Águila de Samoa Americana con pico caído, remeras y garras sobre los bastones')
def eagle(i,k,a):
    return a[:4]+pigment('65311E','M54 46L66 42Q74 34 92 30L86 36L91 36L86 40L91 40L85 44L88 47L77 51L89 57L77 56L80 59L65 54L59 50Z','A5532C','M64 46Q75 40 87 34L77 42L88 38L76 45L85 43L68 50L85 55Q59 54 64 46Z','949BA8','M53 45Q60 39 68 43L63 47L65 51L59 50Z','FFFFFF','M55 45L64 43L61 46L63 48L57 47Z','FFB823','M58 45L51 47L54 50L54 48L58 48Z M60 53L79 59L84 59L83 62L59 55Z M60 58L76 53L83 54L76 55L59 60Z','3F2431','M64 53L68 52L67 58L65 56Z M71 53L75 54L72 58Z')+D('29192B',59,45,1.3)

@change(3804,3804,'Escudo de Guinea Ecuatorial con raíces, ramificación, seis estrellas y cinta')
def ceiba(i,k,a):
    return a[:7]+P('775131','M48 56L49 51L45 47L50 49L55 46L51 51L52 56L50 55Z')+P('087842','M44 48Q41 44 46 45Q46 41 50 43Q53 41 54 45Q58 44 56 48Z')+P('53A63D','M44 46H48Q49 42 53 45L51 47Z')+a[11:]+P('8093A6','M39 57Q50 61 61 57L60 60Q50 63 40 60Z')

detail(3807,'Quetzal de Guatemala con pluma caudal y hojas de laurel en negativo','367845','M53 42Q62 50 59 59L57 62Q61 51 53 42Z M35 44L34 39L38 43L39 49Z M63 45L66 39L65 45L61 50Z','FFCD4A','M53 37L56 38L53 39Z M39 58L43 61L42 62Z M61 58L58 62L57 61Z')
detail(3834,'Torres de Angkor con escalones y cornisas de distinto ancho','FFFFFF','M34 47L38 41L42 47Z M45 43L50 34L55 43Z M58 47L62 41L66 47Z M27 53L31 49L35 53Z M65 53L69 49L73 53Z','BD3042','M35 48H41V49H35Z M59 48H65V49H59Z M46 42H54V43H46Z M25 60H45V61H25Z M55 60H75V61H55Z M25 62H75V63H25Z')

@change(3844,3844,'Cedro libanés con ramas asimétricas, claros entre pisos y raíces abiertas')
def cedar(i,k,a):
    return a[:5]+P('00884B','M50 33L53 37L58 38L55 39L63 42L56 42L68 47L65 48L60 47L72 53L68 54L64 52L71 56Q61 54 55 54Q50 61 64 65L54 64L50 66L47 63L36 66Q48 60 46 54L37 53L27 57L29 54L24 54L39 47L32 48L41 43L37 43L46 39L42 39L47 37Z')+P('FFFFFF','M36 53L45 48L43 51Z M52 44L58 46L53 46Z M51 51L54 49L63 53L54 51Z M43 45L48 42L47 44Z')

@change(3893,3893,'Ave del paraíso de Papúa Nueva Guinea con plumas curvas y dos filamentos caudales')
def paradise(i,k,a):
    return a[:8]+P('FFD24B','M44 29L54 29Q58 25 62 32L68 36Q64 25 66 20L70 26L71 21L75 29L76 24L81 35L83 32L82 39L88 43L81 42C99 58 76 72 68 54C81 66 91 56 76 45Q83 56 73 57Q81 53 72 45Q71 50 64 51L67 46L57 47L64 43L53 42L61 40L49 34Q64 40 57 33Z')+D('A32232',57,30,1)

@change(3964,3964,'Kosovo con las seis estrellas sobre el mapa en arco simétrico')
def kosovo(i,k,a):
    z=a[:2]+P('F4C05B','M50 36L54 39L53 42L61 43L60 48L67 49L65 55L71 56L67 60L61 60L57 64L56 69L49 66L43 71L41 66L37 64L38 59L30 53L34 50L33 46L39 46L39 43L44 43L47 39Z')
    for x,y in [(19,39),(30,32),(43,28),(57,28),(70,32),(81,39)]:z+=star('FFFFFF',x,y,4.7)
    return z

@change(3972,3972,'Dragón galés con dedos en las garras, ala nervada, escamas y cola enroscada')
def dragon(i,k,a):
    red='DC203E'
    z=P(red,'M10 37L19 32L21 28L27 29L37 23L32 31L38 32L34 35L39 38L35 40L41 46Q49 42 60 46Q70 46 77 41C59 40 71 22 82 32L87 29L83 36L81 39L77 32C68 31 68 40 81 39C86 42 71 50 63 50L67 57L62 63L72 68L76 64L76 71L68 71L56 64L59 56L51 56L48 65L53 69L52 72H40L44 68L42 59L37 57L34 67L25 71L18 69L24 67L28 63L29 54L22 51L17 58L10 54L12 49L15 53L21 44L30 47L26 39L20 39L14 42L11 40L19 36Z M37 45Q44 32 41 26L62 23L57 28L67 36Q56 30 55 41L49 37L45 46Z M74 48Q84 50 82 59L88 56L85 63L76 59L80 58L75 53L66 52Z')
    z+=P('FFFFFF','M44 42L45 29L56 25L47 30L53 35L46 32Z M27 34L33 32L29 36Z M16 36L20 34L18 36Z')+D('FFFFFF',23,33,1.35)
    z+=P('9A2243','M44 49L50 46L48 50Z M54 51L60 47L58 51Z M34 53L40 54L34 56Z M56 55L61 52L64 57L60 54Z M65 50L72 48L67 51Z')
    return a[:3]+T(z,49,50,.976)


@change(502,502,'Corazón anatómico con sección elíptica de los vasos y ramificación sobre el músculo')
def vessels(i,k,a):
    z=a[:10]+pigment('AA2949','M34 39Q49 36 58 48C66 60 59 71 76 81Q59 73 58 56Q51 46 41 45L33 58L36 45L22 48Z M44 53Q38 58 46 70L56 80L43 74L39 66L30 65L40 63Z','FFAA88','M30 37Q41 35 48 41Q40 38 30 39Z M42 47Q55 47 57 57L50 51Z M52 69Q61 76 65 81Z','4385C0','M23 56Q34 61 48 43Q43 52 42 57Q59 59 60 75Q55 61 43 61L50 69L38 59Z')
    for x,y,r,s,col in [(24,12,7,-13,'4A7EBB'),(48,4,5,-12,'D93650'),(63,3.8,4,9,'D93650'),(78,10,5,39,'D93650'),(86,31,6,66,'4A7EBB')]:
        z+=T(D(col,50,50,r,2.9)+D('542948',50,50,r-.95,1.63),x,y,1,s)
    return z

@change(503,503,'Pulmones con bronquios ramificados, lóbulos suaves y anillos traqueales')
def lungs(i,k,a):
    z=B('864052',44,5,12,32,5)+B('E1928B',46,6,8,30,3)
    for y in range(8,33,5):z+=B('FFE0BE',45,y,10,2.6,1.3)
    return z+both(pigment('A43A59','M45 37C44 13 32 12 21 24C10 35 2 58 3 81Q5 98 21 90Q48 81 46 64Z','EA6E80','M43 37C41 14 31 16 21 27Q4 50 6 80Q7 94 23 85Q47 77 44 61Z','FC9396','M38 23Q17 18 9 67Q19 68 42 57Q45 33 38 23Z','FFD0B6','M11 56Q16 26 33 23Q19 30 11 56Z','BE425B','M7 71Q25 64 41 63Q18 69 7 71Z M31 72Q28 78 21 84Z','A64459','M50 32L35 46L32 35L32 48L19 51L30 52L24 62L34 54L39 61L37 50L50 40Z','FFE1C5','M50 30L35 45L33 38L33 48L22 51L33 50L26 59L35 52L37 56L36 48L50 38Z'))

@change(2957,2957,'Niebla con dos torres de puente que asoman por encima de los bancos de nubes')
@change(2964,2964,'Puente nocturno con luces sobre la calzada, suspensión parabólica y reflejos en el río')
def span(i,k,a):
    fog=i==2957
    z=B('829BB8' if fog else '232943',4,4,92,92,14)+B('8FD3ED' if fog else '182F51',6,6,88,87,12)
    z+=P('9EC5DA' if fog else '475779','M6 48H9V32H19V51H22V40H34V57H61V50H69V44H76V33H87V51H94V80H6Z')
    if not fog:z+=D('FFEBAC',43,21,6)+star('FFF6B8',80,22,3)+star('FFFFFF',21,19,3)+star('FFF6B8',54,12,2)
    z+=P('F36A3F' if fog else 'FFA43D','M5 46Q21 39 27 23Q50 63 73 23Q80 40 95 46V49Q77 40 73 28Q51 64 27 28Q20 43 5 49Z')
    for x,h in [(13,43),(20,38),(33,34),(40,41),(46,44)]:
        z+=both(B('EEF5F2' if fog else 'E88F46',x,h,1,55-h))
    z+=both(pigment('963A39','M21 71L23 22H32L34 71Z','FA6838','M23 70L24 20H31L32 70H29V30H26V70Z','FFDE86','M24 28L24 21H26L25 68H24Z M26 35H29V38H26Z M26 44H29V47H26Z'))
    z+=B('512943',5,54,90,8)+B('FFCA63',5,54,90,4)
    if fog:
        return z+P('B9D7E8','M6 59Q16 47 28 54Q40 40 52 54Q68 46 73 54Q87 44 94 51V81Q94 94 82 94H18Q6 94 6 81Z')+P('E3EFF2','M6 66Q14 52 35 62C45 56 56 72 69 58Q88 53 94 66V80Q93 94 82 94H17Q6 94 6 82Z')+P('F9FFFF','M6 75Q22 63 41 75Q52 70 68 73Q83 65 94 71Q94 92 81 93H17Q6 92 6 75Z')
    z+=B('215992',6,70,88,23,11)+P('FFC156','M15 72H36L28 75L33 76L21 80L28 82L25 88L23 83L19 82L24 78L20 76Z M61 73L83 72L76 76L79 77L72 84L70 80L65 79L71 76Z')
    for x in range(10,94,5):z+=D('FFFA9A',x,54,1.15)
    return z+P('56A1D5','M33 83L51 80L46 84Z M52 87L78 85L66 89Z')

@change(3036,3036,'Paracaídas con paneles curvos, correas y paracaidista con las rodillas flexionadas')
def jump(i,k,a):
    z=both(P('768AA1','M3 33L40 61L43 59L5 33Z M24 33L44 64L46 62L26 33Z M47 32L48 61L51 60L49 32Z'))
    z+=pigment('A52935','M2 36C7 -7 93 -7 98 36Q82 30 74 40Q51 30 26 40Q16 30 2 36Z','EB4D35','M5 33C9 -5 90 -6 95 33Q82 28 74 37Q50 27 26 37Q16 29 5 33Z','FFCB40','M7 28Q17 11 34 8Q22 17 20 32Z M27 35Q32 8 50 6L46 30Z M55 30L52 6Q69 11 73 35Z M80 31L71 11Q84 16 92 28Z','FFEA95','M10 24L26 12L19 23Z M32 27L35 17L45 9L40 17Z','283756','M49 69L59 69L66 78L63 94Q58 98 57 94L58 82L52 79L46 88L35 89Q30 84 36 83L43 81Z','126C91','M45 58L36 52L33 46L31 49L36 59L44 65L43 74L57 76L58 66L65 57L68 47L64 46L60 55L55 59Z','32B5D1','M36 53L46 59L53 60L61 54L57 63L56 72H46L47 63Z','193853','M44 57L49 60L51 69L55 57L58 57L54 72H47L46 63Z')
    return z+D('2A2F49',51,52,7)+D('F5B34A',51,53,5)+P('304065','M44 52Q48 41 57 48V52Z')+D('FFBD53',33,46,3)+D('FFBD53',66,46,3)

@change(3162,3162,'Bolos con cuello estrecho, base torneada y tres huecos en la bola')
def pins(i,k,a):
    z=[]
    pin=pigment('72839D','M38 85C25 66 44 49 43 36C41 21 37 10 50 9C63 10 59 21 57 36C56 49 75 66 62 85Q50 90 38 85Z','E4ECF2','M39 84C29 65 47 49 45 34C43 21 40 12 50 11C60 12 57 21 55 34C53 49 71 65 61 84Q50 87 39 84Z','FFFFFF','M38 72L47 46L43 72L41 82Z M44 23Q43 10 52 14Q46 15 44 23Z','E83049','M43 28H57V32H43Z M43 35H57V39H43Z')
    for x,y,s in [(27,43,.85),(78,45,.84),(52,52,1)]:z+=T(pin,x,y,s)
    return z+D('232744',28,70,26)+D('354770',27,68,24)+P('759DC6','M6 68Q8 46 29 48Q13 52 6 68Z')+D('102043',23,59,3.8)+D('102043',34,60,3.8)+D('102043',27,70,4.2)

@change(3343,3343,'Bolsa de dinero anudada, tejido plegado y signo monetario en lugar de medallón')
def sack(i,k,a):
    return pigment('794029','M41 25L28 7Q28 3 40 6Q53 1 66 7Q76 4 58 25C95 49 104 96 53 96C-9 98 8 47 41 25Z','D5932C','M42 25L31 7L42 9Q51 2 66 8L57 26C92 52 99 95 50 93C3 95 8 49 42 25Z','FFCA4C','M42 27Q-4 74 36 88C86 99 92 60 57 28Z M47 24L39 7L50 6L51 21L57 8L63 9L55 24Z','FFEA92','M24 71Q14 52 45 29Q27 48 24 71Z M44 8H49L48 21Z M69 51L61 35L73 46Z','84462D','M35 21Q48 18 63 22L61 28Q49 24 37 28Z M50 36H53V40Q62 42 64 48L58 51Q56 45 48 46Q39 50 52 55C72 60 66 74 53 75V81H48V75Q37 74 35 66L41 64C46 75 68 68 51 62C31 58 34 43 48 40V36Z','FFF1AC','M38 22Q46 19 59 23L38 24Z M24 78L33 84L39 87Q27 86 24 78Z')

@change(3404,3404,'Martillo de carpintero con uña dividida y cabeza biselada')
def hammer(i,k,a):
    return T(pigment('623532','M42 28H58L60 88Q51 98 40 88Z','B46732','M44 31H56L58 87Q48 93 42 87Z','FFB85A','M44 34H48L46 87L43 86Z','29384D','M14 9H27L31 16L42 10Q79 5 89 38Q75 29 61 30L59 37H40L38 29L28 25L26 32H14Z','8293AB','M16 11H25L28 19Q63 0 84 33Q69 25 58 29L57 35H42L39 27L27 23L24 30H16Z','D0DFEE','M16 12H22V28H16Z M31 20Q62 2 81 29Q60 11 31 20Z M42 29L56 30V33H42Z','324A67','M69 27L85 33L76 28Z'),46,55,.95,39)
detail(3744,'Dragón de Bután con escamas en el lomo, hocico y garras en torno a las perlas','A46038','M24 62L33 60L31 63Z M34 58L39 54L38 58Z M40 52L43 48L43 52Z M47 48L52 48L49 50Z M57 44L60 40L60 44Z M62 37L66 33L65 37Z M67 31L73 32L71 34Z M72 38L75 42L71 41Z M32 49L29 52L32 53Z M52 66L51 62L54 65Z M71 51L75 49L72 48Z')


@change(2681,2683,'Pollitos de plumón suave. Alas, cascarón y pico distintos según la postura')
def chicks(i,k,a):
    z=[]
    if i!=2681:
        foot=pigment('A45126','M28 66L39 66L36 85Q50 88 43 92H28L20 95Q16 90 23 87L29 85Z','FF8C1C','M30 69L35 68L34 87L42 90L29 89L21 92L30 86Z')
        z+=both(foot)
    z+=D('BC6528',49,56,32,31)+D('FFAF23',49,55,31,29)+D('FFE06B',49,58,25,24)
    z+=P('FFEF91','M29 70Q44 77 68 64Q58 84 39 78Z')
    if i!=2682:z+=both(pigment('C37126','M26 42Q11 39 2 32Q3 45 9 50L4 49Q8 59 20 60Q13 61 14 64Q32 69 37 52Z' if i==2681 else 'M26 38Q7 42 3 65L13 61L9 68Q22 69 30 55Z','FFD239','M26 45L5 36L12 49L9 50L25 59Z' if i==2681 else 'M26 41Q10 47 7 61L17 56L13 66L28 55Z'))
    h=pigment('B95D24','M30 11L23 3L43 7Q56 2 67 5L63 9Q83 15 83 36C83 74 16 75 16 36Q16 19 30 11Z','FFBE22','M34 12L27 6L43 10Q53 5 64 6L59 10Q81 15 81 36C81 70 18 73 18 36Q18 19 34 12Z','FFDD44','M23 27Q35 8 52 13C88 13 83 51 58 54Q31 60 19 42Z','FFF2A5','M23 30Q27 14 48 14Q32 18 23 30Z M32 8L44 11L39 12Z')
    if i==2682:
        h+=eye(66,31,5.6)+D('F48B35',61,43,6,3)
        z+=T(h,50,48,.93)+pigment('C66024','M77 31Q92 32 96 41L77 44Z','FF9222','M79 32L93 39L78 39Z','BA601D','M13 57Q31 38 55 58C49 74 33 77 14 68L7 72Z','FFB728','M13 63Q24 45 51 58Q44 74 16 66L10 69Z','FFE357','M17 60Q28 52 45 59L26 58L34 63Z')
    else:
        z+=h+both(eye(34,33,5)+D('F98C41',29,44,5.6,2.7))+P('BD5520','M38 43Q50 34 62 43Q49 59 38 43Z')+P('FF8A1C','M40 43Q50 36 60 43Q50 46 40 43Z')
    if i==2681:
        z+=pigment('6A7790','M7 56L21 64L32 54L50 68L63 56L73 65L92 53Q94 97 50 97Q9 97 7 56Z','D2DBEC','M9 59L21 67L32 57L50 71L63 59L73 68L90 57Q90 95 50 95Q14 94 9 59Z','FFFCED','M10 60L21 67L32 57L50 71L63 59L73 68L87 61Q60 102 20 81Z')
    return z

@change(2731,2731,'Hormiga de tres segmentos con mandíbulas, antenas y seis patas articuladas')
def ant(i,k,a):
    z=pigment('4D3542','M37 46L26 35L14 38L11 34L28 31L44 43Z M43 41L38 23L28 17L31 15L42 21L49 40Z M52 42L49 21L39 10L45 9L54 19L57 41Z M49 53L38 67L34 89L26 90L31 84L32 66L42 49Z M52 52L57 76L68 86L63 87L52 79L46 55Z M58 50L73 63L87 62L91 66L72 68L55 55Z M69 33Q66 9 55 8Q69 3 73 31Z M75 31Q73 9 89 9Q80 13 78 31Z')
    for x,y,r in [(24,58,21),(49,47,13),(74,39,16)]:
        z+=T(D('34263B',50,50,r,r*.79)+D('693D4B',50,48,r-2,r*.66)+D('A26157',49,45,r*.69,r*.37)+D('DE9583',46,43,r*.31,r*.12),x,y,1,-17)
    return z+P('413348','M84 38L98 43L91 47L94 43L83 43Z M83 43L93 53L80 49Z M18 45Q28 54 22 73Q25 56 18 45Z M31 43Q40 52 35 67Q37 53 31 43Z')+D('FFD39E',77,38,5.2)+eye(77,38,4)

@change(2758,2758,'Abeto de ramas caídas con pisos irregulares y ramitas iluminadas')
def fir(i,k,a):
    z=B('653731',40,62,20,36,3)+B('AC653E',43,67,9,29,2)
    for x,y,s in [(50,61,1),(50,47,.88),(50,33,.72),(50,21,.51)]:
        z+=T(pigment('133F42','M50 12C41 35 24 61 5 69L16 70L8 78L23 76L21 80L40 75L38 81L51 78L69 81L66 76L81 79L79 75L93 76L86 70L94 69Q67 54 50 12Z','136552','M50 15Q30 58 12 68L24 65L16 73L39 65L33 73L48 69L63 74L59 67L81 73L75 66L86 69Z','25915B','M50 19Q35 60 18 64L32 60L29 65L48 54L63 63L60 57L73 62Z','6AB75C','M50 22Q27 63 26 59L43 48L42 54L53 39Z'),x,y,s)
    return z
detail(2629,'Tigre con máscara crema, pliegue de la pata y rayas en el flanco','FFCF82','M24 70L32 62L29 69Z M33 58Q38 62 44 59L42 61Z M51 76L53 67L54 76Z','642826','M35 44L40 45L38 53Z M26 61L35 58L30 62Z M58 70L64 68L62 71Z')
detail(2630,'Leopardo con rosetas abiertas, marcas de bigotes y reflejos sobre el lomo','6F3428','M28 66Q22 60 31 59Q36 60 34 64Q28 57 28 66Z M42 47Q47 41 50 47L48 50Q48 45 42 47Z M61 66L66 67L61 70Z M65 41L69 42L66 43Z M79 41L83 41L80 43Z','FFEAB7','M26 54Q26 42 39 42Q28 44 26 54Z')
detail(2649,'Cabra con barba, mechones de pelaje y sombra en la paletilla','BB8757','M73 40Q77 46 85 43L82 57L79 52L76 54Z M42 55Q48 52 50 49L49 59L45 56L38 59Z','F3D0A1','M75 41L80 47L81 54L77 49Z M18 53L24 43L38 41Q22 47 18 53Z')
detail(2663,'Conejo con dibujo interior en la oreja y volumen en el muslo','9EB8CF','M53 28L46 14L52 22Z M40 60Q61 57 60 81Q58 63 40 60Z M69 67L78 61L73 66Z','FFFDFC','M32 79Q31 63 48 65Q36 66 32 79Z M55 44Q59 35 72 35L63 39Z')
detail(2679,'Gallina con plumas superpuestas y punta de las alas','ABB7D0','M16 45L27 51L22 43L35 53L20 51Z M25 53Q41 66 60 51Q54 66 25 53Z','FBFCFF','M24 50Q44 55 52 50Q45 57 24 50Z')
detail(2760,'Palmera con sección de las hojas y textura de la corteza','7DC258','M14 24Q22 17 42 30L29 26L30 30Z M58 25Q67 13 85 15Q72 16 58 25Z M59 37L74 43L80 54L71 46Z','733E34','M39 78L49 81L41 82Z M51 60L58 64L53 65Z')


@change(251,256,'Gesto de poco. Pinza curva y hueco entre las yemas, con los demás dedos en flexión')
def pinch(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    return rim(pigment(e,'M94 61L72 92C56 85 48 73 32 68L11 62C-2 57 4 44 14 46L41 49C45 42 39 38 38 33L17 31Q4 32 5 24C5 12 33 12 48 13Q63 15 74 31Q76 40 95 56Z',b,'M92 59L72 89Q56 84 41 71L12 60Q-1 52 13 48L42 52Q49 50 42 32L19 29Q0 30 10 20Q22 12 46 15Q64 15 72 33Q77 46 92 59Z',m,'M92 60L71 88C55 77 48 69 36 66L10 58C0 52 13 46 24 50L50 54Q40 49 45 39L39 29L15 28Q4 29 9 21C22 14 40 13 53 18Q62 20 73 36Q77 48 92 60Z',c,'M89 59L72 83Q58 75 54 68L37 63L10 56Q2 51 18 49L45 54L58 52Q40 48 46 37L43 27L16 26C1 28 11 19 24 18Q56 11 67 31L74 43Z',b,'M35 32Q28 24 41 21Q59 18 63 29Q68 37 62 41Q72 55 60 58L43 56Q36 51 41 46Q28 44 35 32Z',m,'M38 31Q29 23 48 23Q63 24 61 36Q56 39 43 35Q32 37 44 45L61 43Q71 55 58 56L42 54L44 46L35 40Z',c,'M36 29Q34 22 54 25Q60 28 60 33L42 32Z M36 39Q33 34 52 34Q61 34 62 42Q37 45 36 39Z M42 50Q39 44 54 45Q63 45 62 52Q44 54 42 50Z',l,'M9 24Q11 17 42 17L21 20Z M7 54Q9 47 29 53L16 52Z M37 28Q43 22 53 28L44 26Z M37 38Q42 32 56 37L45 36Z M43 49Q47 44 58 48Z M68 39Q75 51 88 60L77 55Z',b,'M51 62Q64 65 74 54Q69 66 51 62Z M23 52L22 57L21 52Z'),j)

@change(463,468,'Brazo flexionado. Puño cerrado de perfil, muñeca estrecha e inserción del bíceps')
def biceps(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=pigment(e,'M6 80C3 63 15 44 18 30L15 22Q14 15 26 9Q32 5 40 11L48 16Q51 19 47 24Q48 29 42 29Q40 33 36 32L30 30Q28 45 36 58Q48 32 77 46Q95 37 97 76Q94 88 70 85Q54 93 23 89Q9 89 6 80Z',b,'M9 82Q6 63 19 31L19 17L34 11L47 18L41 27L29 28Q26 47 35 61Q47 36 76 48Q94 38 95 75Q91 86 69 82C38 91 17 89 9 82Z',m,'M9 74Q11 55 20 31L28 30Q26 47 34 65C39 51 53 38 75 49Q93 40 94 71Q82 87 65 79Q42 89 16 84Z',c,'M10 73C11 56 19 47 20 34L26 32Q24 50 32 66Q39 76 41 60Q55 35 77 53Q91 41 92 67L90 76Q80 66 73 73Q62 81 45 79Q31 75 22 82L12 78Z',m,'M17 21Q21 14 30 10Q35 8 46 17Q49 22 40 20Q47 25 43 27L37 25Q43 30 36 30L25 28L21 34Z',c,'M17 20Q25 12 31 11L45 18Q46 21 38 18L31 16Q44 25 42 26L32 22Q36 24 37 29L27 25L21 30Z',b,'M20 24Q28 14 37 21L31 20Q27 24 23 25Z M21 34Q25 35 28 32L24 36Z M36 65Q62 77 76 57Q66 79 36 65Z M71 48L78 51L85 48L78 56Z',l,'M12 69L22 38Q20 61 12 69Z M21 19L29 12L37 15L30 14Z M40 60Q52 36 72 51Q54 46 40 60Z M81 49Q90 47 91 60Z M33 79Q53 84 63 78Q51 85 33 79Z')
    return rim(z,j)

@change(3244,3244,'Zapatillas de ballet con puntera satinada, cintas cruzadas y hueco interior')
def slippers(i,k,a):
    p=pigment('813050','M50 24Q66 24 67 52L64 81Q62 97 50 97Q36 97 34 78C28 49 34 24 50 24Z','ED7C86','M51 26Q71 26 61 83C60 96 40 99 37 80Q29 28 51 26Z','FFBCAE','M38 73Q31 28 50 28Q65 26 63 61L59 83Q42 79 38 73Z','893549','M40 57Q36 24 53 30Q62 33 59 52Q54 67 40 57Z','BC655D','M41 54Q42 34 51 36Q60 37 58 55L50 59Z','CA5365','M39 54L60 43L61 47L40 59Z M39 41L60 52L59 57L38 44Z','FFDFCF','M40 53L59 43L60 45L41 56Z M39 42L60 52L60 55L39 45Z M36 61Q34 27 47 29Q37 31 38 64Z M38 79L59 85Q43 90 38 79Z')
    return P('BB4D6B','M29 40L23 10L45 1L48 6L30 14L36 42Z M35 34L72 9L75 15L40 38Z M68 36L79 6L86 9L73 41Z M65 42L41 14L46 10L69 34Z')+P('FFAEBA','M32 36L25 11L42 4L29 13Z M39 33L72 10L72 13Z M66 34L81 7L69 36Z M61 34L43 14L45 13Z')+T(p,32,49,.92,12)+T(p,67,48,.94,-12)

@change(3318,3319,'Lupa con montura metálica, destello curvo y mango con virola')
def lens(i,k,a):
    z=pigment('1E293E','M42 52L53 42L95 81C102 89 88 101 81 94Z','4B5B76','M52 60L60 51L94 84Q96 88 88 92Z','98ACC6','M58 67L69 56L74 61L63 72Z M68 70L73 66L90 84Z')
    z+=D('364568',38,38,36)+D('AFBED5',38,37,34)+D('F2F5FB',38,36,32)+D('3A6687',38,37,29)+D('62C8E6',38,38,27)+D('9EE8F6',35,35,23)
    z+=pigment('F5FFFF','M16 40Q16 14 41 15Q24 21 16 40Z M18 46L22 35Q28 28 38 26Z','5AB1D4','M33 59Q60 54 60 32Q64 60 33 59Z')
    return T(z,mirror=i==3319)


@change(413,438,'Saludo con las raíces del pulgar redondeadas, muñecas más estrechas y manos entrelazadas')
def shake(i,k,a):
    a=paths(a,0,'M1 34Q4 19 14 12Q18 9 23 12L33 18C47 17 51 20 60 29L89 57C96 65 88 75 82 72Q82 80 73 80Q69 88 61 85Q57 93 47 88L19 65L13 66Q6 64 7 52Q6 43 1 34Z','M3 34Q5 23 17 13Q24 14 33 20C45 19 52 21 62 32L89 60Q94 68 82 70Q83 78 71 78Q68 86 60 83Q55 92 46 85L19 62L11 63Q7 60 9 53Z','M3 33Q7 19 17 13L32 21Q47 20 58 30L88 58Q93 68 82 67L77 64Q81 76 72 76Q69 77 63 72Q70 83 60 81Q58 87 49 84L20 59L10 61Q8 38 3 33Z','M7 28Q10 19 17 14L29 21L18 17Z M35 54L59 75L45 66Z M55 44Q68 47 79 63Z')
    return paths(a,5,'M98 30Q92 42 94 49Q95 56 85 61L54 40L42 48C29 55 18 46 28 35L42 22Q47 17 54 17H67L81 10Q91 9 98 30Z','M96 30Q91 42 92 51L85 59L54 38L41 46C34 51 21 47 30 36L44 22Q49 18 56 19L68 19L82 11Q92 14 96 30Z','M96 29Q88 41 91 51L85 57L58 37Q55 34 49 38L39 45C29 51 23 42 32 35L45 23Q50 19 58 20H69L82 12Q92 17 96 29Z','M31 38L46 23Q53 19 67 22L49 25Z M69 21L82 13Q88 16 92 23L82 17Z M60 38Q68 42 82 53L70 48Z')

@change(577,582,'Rizos con mechas iluminadas y huecos escalonados')
@change(613,624,'Rizos con mechas iluminadas y huecos escalonados')
def locks(i,k,a):
    c=a[10][0]
    return a+P(mix(c,'110C23',.54),'M15 27Q10 35 21 35Q13 40 15 27Z M27 21Q24 30 38 26Q25 37 27 21Z M42 14Q41 26 55 22Q41 31 42 14Z M61 14Q55 29 71 24Q57 35 61 14Z M75 26Q77 34 86 31Q77 40 75 26Z')+P(mix(c,'FFE3C5',.34),'M16 24Q23 15 26 22Q23 20 16 24Z M28 19Q30 12 38 16Q31 15 28 19Z M43 15Q52 4 57 13Q54 11 43 15Z M59 10Q66 5 69 14Q65 10 59 10Z M71 21Q73 13 80 20Q74 17 71 21Z')

@change(733,750,'El gesto de acuerdo cierra un óvalo sobre el pelo. Las muñecas prolongan las mangas')
def yes(i,k,a):
    for j in (len(a)-10,len(a)-4):
        a=paths(a,j,'M19 18C30 10 43 -2 50 5Q53 8 49 11Q51 15 44 17L37 19L28 29Q21 27 19 18Z','M21 18Q38 3 48 5Q53 8 44 11L48 12Q50 15 39 16L29 26Z','M22 18Q42 2 48 6Q40 7 26 19Z','M36 13L46 10L41 13Z M39 15L47 13L43 15Z M25 19L32 23L30 24Z')
    return a

@change(787,804,'Dedo junto al oído con índice flexionado y nudillos graduados')
def ear(i,k,a):
    return paths(a,len(a)-5,'M83 64Q72 55 78 45L70 33C68 28 74 26 77 30L85 42Q92 41 94 51L96 61Q90 67 83 64Z','M84 63Q75 55 80 44L72 32Q72 29 75 30L84 44Q94 42 94 60Q90 65 84 63Z','M78 46Q84 43 88 49Q80 47 78 51Z M78 51Q84 49 88 55Q83 52 79 54Z M81 55Q84 54 89 58L84 57Z M75 38L78 37L78 38Z','M73 30Q74 27 79 38Z M80 44Q86 41 91 47Q87 44 80 45Z M79 50L83 49L81 51Z')

@change(841,858,'Palmas de encogimiento de hombros con muñecas que se prolongan dentro de la manga')
def shrug(i,k,a):
    for j in (len(a)-16,len(a)-8):
        a=paths(a,j,'M80 66Q82 57 77 52Q71 48 72 43Q73 40 77 43L81 46Q88 46 95 41Q99 39 98 44Q103 46 94 52Q88 56 89 65Z','M81 64Q84 57 78 51Q69 40 77 45L81 48Q94 44 96 42L93 46Q102 44 96 49Q85 54 88 65Z','M82 63Q84 56 78 50L74 44L81 49L96 44L91 48L98 46Q91 52 85 53L86 62Z','M80 48Q84 51 88 50Q83 53 80 48Z M86 49Q90 47 96 46L92 48Z M82 58L87 58L83 59Z','M74 44L81 49L79 49Z M81 49L92 46L84 50Z')
    return a

@change(1273,1290,'Esmoquin con solapas de raso, pajarita de dos pliegues y botón')
def suit(i,k,a):
    return a[:-2]+P('232033','M48 80Q31 70 34 82Q31 96 48 87H52Q69 96 66 82Q69 70 52 80Z')+P('534D6A','M36 78L48 83L38 81L37 87Z M63 78L53 82L63 81Z M20 77L32 74L39 86Z M80 77L68 74L61 86Z')+B('363A51',46,79,8,9,3)+D('273143',50,92,1.8)

@change(2003,2020,'Mano de bote con dedos repartidos sobre la curvatura del balón')
def hoopshot(i,k,a):
    return paths(a,len(a)-3,'M8 62Q9 55 14 53L19 50L28 54Q31 57 29 59L23 57L24 62Q23 65 20 63L17 58L15 63Q14 65 12 64L12 61Q9 65 8 62Z','M9 62Q12 54 18 52L27 55Q31 59 26 57L20 55L22 62L18 57H16L13 62L14 56Z','M11 59Q15 52 19 53L24 55L16 55Z M19 57L21 60L19 59Z')

@change(2189,2206,'Lanzamiento de balonmano con dedos alrededor de la pelota y muñequera')
def court(i,k,a):
    return paths(a,17,'M73 26Q69 22 71 17Q74 15 77 22Q82 22 86 15Q89 12 90 16L92 13Q95 13 94 17Q91 24 83 29H74Z','M74 27L72 18L77 24Q85 23 89 16L88 20L93 15Q90 23 81 27Z')+B('3F516A',73,27,11,4,1)

@change(31,31,'Abrazo con muñecas orientadas hacia el exterior y palmas abiertas')
def embrace(i,k,a):
    return a[:15]+T(a[15:20],47,53,1,-6)+T(a[20:],53,53,1,6)
@change(35,35,'Gesto de silencio con espacio entre el dedo y la nariz y sombra sobre los labios')
def quiet(i,k,a):
    return a[:16]+T(a[16:],50,49,1.035,-4)
@change(36,36,'Pulgar bajo la mandíbula e índice siguiendo el mentón')
def ponder(i,k,a):
    return a[:15]+T(a[15:],52,50,1.04,-6)
@change(37,37,'Saludo con el borde de la mano alineado con la frente')
def salute(i,k,a):
    return a[:15]+T(a[15:],50,50,.99,-6)
@change(59,59,'Ojeras con sombra más corta bajo el párpado')
def bags(i,k,a):
    return [(('B66036' if c=='8F463B' else c),('M19 56Q30 62 41 55Q32 63 19 56Z' if c=='8F463B' else d),t) for c,d,t in a]
@change(132,132,'Dedos solapados delante de la boca en vez de dos manos enfrentadas')
def silence(i,k,a):
    return a[:18]+T(a[18:23],54,50,1,6)+T(a[23:],47,49,1,-8)


@change(1917,1917,'Esgrima en fondo con rodilla flexionada, guante, careta de rejilla y hoja curva')
def fencing(i,k,a):
    z=pigment('35435E','M58 48Q40 52 33 60Q28 65 21 86L15 91H34L42 72L55 68L83 91L98 91L85 81L71 53Z','A5B6CE','M58 51L34 63L23 86L30 88L39 69L55 66L83 87L90 86L68 54Z','EBF5FD','M34 65L52 55L64 58L39 66L28 79Z M57 64L69 56L85 83Z','2B5189','M17 86L31 86L31 94H8Q9 90 17 86Z M80 89L90 84L98 92L96 95H84Z M49 53L64 45L70 56L52 62Z','627B9A','M47 24Q62 18 74 28L83 14Q96 14 92 22L80 41L67 37L67 49L51 57L39 40L16 43L13 34L36 31Z','D2DBEA','M45 29Q59 20 74 32L84 17L90 20L79 38L65 32L65 48L52 53L40 38L18 41L17 35L37 33Z','F3FAFF','M52 32L66 27L57 34L61 43L53 49L45 37Z M20 36L40 33L37 36Z M77 33L86 21L83 30Z','374561','M38 5Q57 -1 61 19Q63 34 39 33L31 26Q24 14 38 5Z M5 10Q6 26 19 36L18 39Q4 28 5 10Z','647993','M35 10Q51 2 53 16Q55 29 39 29Q25 23 35 10Z','B4CBE0','M32 17L51 13L33 19Z M33 22L52 18L34 24Z M37 26L51 22L40 27Z M36 10L39 26L39 9Z M42 8L45 25L45 7Z M47 10L50 22L49 10Z')
    return z+D('344259',20,39,7)+D('92A4BE',17,39,6)+D('3D5274',88,15,6)+P('4976A4','M41 39L52 48L64 41L65 44L51 52Z M84 16L88 11L92 14Z')

@change(2835,2835,'Falafel con corte de garbanzo y perejil sobre plato de cerámica')
def food(i,k,a):
    z=D('48526B',50,65,48,25)+D('E9DABA',50,63,46,23)+D('9D5E37',50,63,40,18)
    for x,y,r in [(28,42,18),(55,32,19),(76,46,17),(39,58,21),(66,62,18)]:
        cake=pigment('67351F','M32 49Q30 41 39 36L47 31L57 33Q70 32 70 52Q66 72 46 69L35 64Z','A34D1B','M33 51Q32 37 47 33Q70 28 68 55Q58 75 37 60Z','CC7933','M34 49L39 39L47 34Q66 31 64 52L57 56L47 61L35 56Z','F6B951','M36 47L41 40L49 37L45 41L45 44Z M51 43L57 38L60 42Z M40 54L45 51L44 56Z M52 53L56 52L54 57Z','914416','M37 49L42 47L41 50Z M46 46L49 43L51 47Z M59 51L64 47L63 52Z M50 36L54 34L55 36Z')
        if x==66:cake+=D('A8B747',51,48,15,14)+P('EEE181','M39 49Q43 30 61 38L58 42L50 41Z M49 52L58 46L61 52L55 51L52 57Z')+D('4A7C37',46,53,2)+D('4A7C37',53,46,2)
        z+=T(cake,x,y,r/20)
    return z

@change(2909,2909,'Mapa plegado con perfiles continentales sobre tres caras de distinto valor')
def mapfold(i,k,a):
    return pigment('294B71','M4 13L34 19L65 10L96 17V87L65 80L34 91L4 84Z','80D2E9','M6 16L34 21L65 13L94 19V84L65 78L34 88L6 82Z','5FA4DB','M34 21L65 13V78L34 88Z','5B973C','M7 25L18 26L23 23L32 27L28 35L23 37L19 45L14 44L14 37L8 33Z M22 48L30 49L40 54L36 62L29 69L28 78L25 68L26 59L20 52Z M41 39L45 32L50 33L52 27L61 25L66 23L72 26L85 26L92 33L85 35L81 42L74 43L73 50L68 44L64 40L62 47L57 40L52 41L61 49L56 53L54 63L50 64L47 54L40 53L37 47L43 41L51 41L49 36Z M76 61L83 56L89 62L88 69L82 66L77 69Z','AED45F','M8 26L18 28L23 25L30 28L19 36L15 32L9 32Z M23 50L37 55L29 62L27 57Z M42 47L49 43L56 48L53 57L47 52L41 52Z M50 34L61 26L76 30L85 29L89 32L77 37L69 33L63 36Z M80 59L85 60L87 64Z','ECFBFF','M33 20L34 20V87H33Z M65 12L66 14V78H65Z M7 18L30 22L13 21Z')

@change(3024,3024,'Salvavidas de sección redonda con cabo exterior y cuatro bandas ceñidas al aro')
def ring(i,k,a):
    z=P('866C56','M12 28Q10 10 28 11L74 10Q90 10 89 28L90 74Q90 90 74 90L28 89Q10 90 11 72Z M14 29L13 74Q14 88 28 87L74 88Q88 88 87 73V28Q88 12 74 12L28 13Q13 12 14 29Z')
    z+=hoop('982B3D',50,50,45,24)+hoop('F04B38',50,49,43,20)+hoop('FF9056',50,45,37,5)
    for t in (0,90,180,270):
        z+=T(pigment('ACB2BB','M37 7Q50 2 63 7L58 31Q50 28 42 31Z','F6F4E9','M38 8Q53 3 62 8L58 26Q50 22 42 26Z','FFFFFF','M40 11Q50 7 59 10L58 14L41 16Z'),50,50,1,t)
    return z

@change(3387,3387,'Chincheta en perspectiva con punta metálica y base elíptica')
def pin(i,k,a):
    return T(pigment('374765','M46 47H54L51 94L49 99Z','CEDCEB','M47 48H50L50 89Z','95203E','M29 9H71L60 20L62 36Q77 39 79 54Q76 68 50 68Q22 67 21 54Q23 39 38 36L40 19Z','E63854','M27 51Q30 41 41 39L42 15H59L60 40Q72 41 76 52L51 59Z','FF7786','M30 50Q32 42 43 40L44 17L50 16L47 42Z')+D('AA2040',50,13,22,10)+D('FF525E',50,10,22,8)+D('FFABAC',44,8,11,3)+D('822440',50,55,26,10)+D('BA2449',50,55,21,7)+B('BECEDD',47,54,6,13,1),50,50,.92,37)

@change(3443,3443,'Fonendoscopio con tubos de acero curvos, pabellón en relieve y olivas inclinadas')
def scope(i,k,a):
    return pigment('153E57','M6 13Q6 6 22 8V13Q11 12 11 16C11 63 52 63 52 16Q50 10 42 13L40 8Q57 4 57 16Q58 50 36 56C26 105 85 102 78 47L86 46C94 111 16 111 27 56Q3 51 6 13Z','37ADC0','M7 23H10Q13 55 31 51Q50 52 53 23H56Q54 53 34 55C25 102 85 104 80 46L84 46C91 107 21 109 29 55Q9 48 7 23Z','B0C7DE','M7 21Q4 8 19 10V12Q10 10 10 21Z M53 21Q53 11 44 12L43 9Q56 7 56 21Z','292C40','M17 11Q16 3 22 6Q30 10 23 17Q18 19 17 11Z M40 6Q45 1 46 10Q45 18 40 17Q36 10 40 6Z')+D('303B56',81,40,16)+D('9CB2CA',81,39,14)+D('E2EFF7',81,38,10)+D('9CAAC7',81,37,7)+D('FCFFFF',79,34,3)

detail(3815,'Palma haitiana con frondas, base de hierba y cinta inferior','00723F','M41 45Q45 40 50 44Q56 40 60 46L53 43L56 47L50 44L44 47L46 44Z M39 56Q49 59 60 56L55 59H44Z','FFC43F','M43 58Q50 61 57 58L57 59Q50 62 43 59Z')
detail(3847,'León de Sri Lanka con perfil de melena y empuñadura de la espada','FFD045','M43 34L45 42L47 50L51 50L46 53L42 51L44 50Z M52 38L57 37L54 40L58 43L55 42L51 41Z','982740','M63 40L66 42L62 44Z M69 47L72 50L66 48Z M54 37L57 38L54 39Z')
detail(3930,'Escudo de Esuatini con puntadas, penachos y remate de las dos lanzas','FFFFFE','M31 46L34 44L33 47Z M31 50L34 48L33 51Z M31 54L34 52L33 55Z M40 56L45 58L44 59Z','171924','M67 47L70 45L69 48Z M67 51L70 49L69 52Z M67 55L70 53L69 56Z M48 40L54 42L53 43Z','C2CBD6','M17 44L24 42V46Z M17 55L24 53V57Z')
detail(3951,'Globo de Naciones Unidas con meridianos adicionales y nervaduras en las hojas de olivo','58B4EA','M21 39L24 47L23 46Z M22 52L26 57L26 56Z M31 64L36 67L33 66Z M72 55L78 47L76 53Z M68 65L73 60L71 64Z','FFFFFF','M32 41L33 41L48 46L38 32L39 32L50 46L53 32L54 32L51 46L68 40L68 41L51 48L60 61L59 61L50 49L44 63L43 63L49 48Z')


@change(2924,2924,'Grúa de obra con torre y pluma de celosía, contrapeso y cable de carga')
def crane(i,k,a):
    z=pigment('A3541B','M18 94V20L26 4L34 20V94H30V23H22V94Z M4 18H96V31H4Z','FFB327','M19 93V19L26 7L33 19V93H31V23H21V93Z M5 19H95V29H5Z','70412B','M7 18L25 5L79 18H73L26 7L11 18Z M74 30H76V66H74Z M80 30H82V66H80Z','FFF2AC','M6 20H94V23H6Z M19 30H21V92H19Z')
    for y in range(31,90,12):z+=P('EE852A',f'M21 {y}l11 10v2l-11 -9Zm10 0l-10 10v2l10 -9Z')
    for x in range(7,89,12):z+=P('B76824',f'M{x} 21l6 6 6 -6v3l-6 6 -6 -6Z')
    return z+B('374564',4,29,13,16,2)+B('5D7E9E',5,31,9,10,1)+B('AB631C',30,29,15,15,2)+B('F9BA33',31,30,13,13,1)+B('265A7E',34,32,8,7,1)+P('9BE6F4','M35 32H41L35 38Z')+B('4F6681',9,89,33,8,2)+B('96B2C7',12,89,25,3,1)+P('354C66','M71 62H85L80 70Q90 77 80 82Q72 87 69 75Q74 79 78 78Q82 74 76 72Z')+B('FFB433',72,62,11,5,1)

@change(3170,3170,'Uniforme de artes marciales con cuello cruzado, perneras de tela y cinturón anudado')
def gi(i,k,a):
    return pigment('546881','M6 53L20 21L37 10H63L80 21L94 53L77 64L71 53L76 91L50 87L25 91L29 54L23 64Z','D2DBE6','M8 53L22 22L37 12L49 25L63 12L78 23L92 53L78 61L69 43L74 88L51 84L27 88L31 43L22 61Z','FFFDF6','M12 49L23 24L33 17L45 42L35 56L30 32L19 55Z M42 55L65 14L74 24L68 36L67 55Z M30 62H58L36 85L27 88Z M74 27L91 52L80 55Z','A0ADC4','M39 11L60 11L49 29Z M30 43L33 57L39 23L34 33Z M70 32L64 58H68Z M69 63L71 84L65 82Z M51 61L38 85L35 86Z','738199','M34 14L46 42L48 39L36 12Z M62 12L36 57L40 58L66 13Z','212536','M27 55Q48 59 72 55L73 63L53 64L63 79L57 83L49 67L36 81L32 75L45 63L27 63Z','49566B','M28 56L46 59L29 60Z M46 57H53V62H46Z M56 60L71 56V59Z','FFCB4D','M55 75L59 73L60 75L56 77Z')

@change(3279,3279,'Acordeón con fuelle abierto, bajos, teclas y laterales de nácar')
def squeeze(i,k,a):
    z=pigment('332B44','M20 21L75 15V82L20 75Z','842942','M22 25L70 19L69 76L22 70Z')
    for x in range(24,73,5):
        h=(x-24)//6
        z+=P('DF6C67',f'M{x} {25-h}l2 -1v{46+h*2}l-2 2Z')
    z+=B('68213D',3,16,26,66,5)+B('DD3950',5,17,22,62,4)+B('FFFBE8',8,20,16,56,2)
    for j in range(1,10):
        y=20+j*5.5
        z+=B('5D6880',8,y,16,1.1)
        if j not in (3,7):z+=B('22273A',14,y-1.6,10,3.8,.4)
    z+=B('72233B',68,10,26,78,5)+B('E34550',69,11,23,74,4)+B('F86D71',70,14,6,66,3)
    for col in range(2):
        for j in range(6):z+=D('FFEDC3',81+5*col,27+j*7+col*4,1.8)
    return T(z,50,50,.95,-10)

@change(3660,3660,'禁 con trazos equilibrados y espacio entre el bosque y el radical inferior')
def kanji(i,k,a):
    return a[:7]+both(P('FFFFFF','M18 23H30V16H35V23H47V28H37L47 36L44 40L35 32V44H30V33L20 42L16 38L28 28H18Z'))+P('FFFFFF','M27 46H73V51H27Z M18 55H82V60H53V75Q53 81 40 79L39 74H47V60H18Z M29 63L35 65L21 78L17 74Z M64 65L69 62L83 74L79 78Z')
@change(3667,3667,'営 con contraformas abiertas y trazo central más grueso')
def openkanji(i,k,a):
    return a[:7]+P('FFFFFF','M26 18L31 16L38 25L33 27Z M44 16L50 14L55 24L49 26Z M61 25L69 15L75 18L67 27Z M18 28H82V42H76V33H24V42H18Z M32 37H68V54H53L51 59H74V80H68V77H32V80H26V59H45L47 54H32Z M38 42V49H62V42Z M32 64V72H68V64Z')
detail(2703,'Lagarto con reflejos en el lomo y marcas en los flancos','AEDC4E','M32 71Q44 54 62 34L56 45Z M55 52L61 45L61 49Z','297753','M48 62L55 55L53 60Z M60 49L65 42L64 47Z')
detail(2720,'Coral con brotes laterales y pequeñas cavidades','F59674','M36 44Q31 34 27 35Q21 39 36 49Z M68 54Q72 41 80 40Q83 45 68 56Z M34 70Q30 62 25 61Q18 65 34 73Z','CC3446','M26 37L30 39L27 40Z M75 44L79 42L77 45Z M38 58L41 56L40 60Z M26 63L29 66L27 66Z')
detail(2735,'Saltamontes con ala membranosa, fémur ensanchado y costillas','335133','M10 62L41 45L33 53L60 55L69 63Z M27 80L36 39L41 27L48 34L56 58L42 44L33 80Z','86B440','M11 63L34 50L32 59Z M29 80L40 31L53 56L41 40Z M45 56L63 57L53 60Z','E4E897','M14 62L31 54L27 58Z M39 35L41 37L35 50Z')
detail(2736,'Cucaracha con antenas largas, alas superpuestas y reflejo del pronoto','814834','M46 30Q37 10 5 9Q32 5 46 27Z M54 30Q65 9 95 8Q72 4 54 28Z M35 54Q41 75 50 86L46 60Z','BF7546','M40 43L50 49L49 75Z M57 50L63 46L55 68Z M42 30Q49 24 56 31L46 29Z')
detail(2802,'Nervio central de la hoja con abanico de venas secundarias','CCE985','M23 82L42 56L35 25L46 52L69 25L57 45L78 39L52 51L40 64L73 59L35 70Z','99BE41','M20 85L27 80L33 73L25 85Z')
detail(2852,'Fideos ondulados en el caldo y anillos de cebolleta','FFE49B','M23 45Q34 34 44 43T67 42Q56 54 40 46Q31 42 23 45Z M36 50Q47 47 57 51L67 48Q60 55 36 50Z','68A546','M21 39L27 38L24 42Z M58 34L62 32L64 35L58 37Z')
detail(2855,'Brocheta de oden con cara tostada, muesca central y reflejo en la bola','FFD99C','M54 15L78 10L63 16Z M22 70L32 59L35 62L30 62Z M31 72L39 69L35 73Z','AF6235','M55 19L63 20L65 24L61 22Z M27 79L33 75L31 79Z M43 56Q56 58 61 48Q55 60 43 56Z')
detail(2967,'Tobogán con asidero curvado, barandilla y sombra del carril','32527E','M12 71L15 26Q19 3 30 9L40 21L36 25Q20 -1 18 30L16 71Z','B4D4EE','M15 39L16 20Q20 9 26 10Q18 13 18 23Z M19 54L30 54L29 57L19 57Z')
detail(3138,'Carpas de viento con líneas de sujeción, escamas y radios de la cola','FFF6CF','M43 17Q56 27 43 36Q52 27 43 17Z M55 18Q66 27 55 35Q62 27 55 18Z M68 19Q76 26 68 34Q74 26 68 19Z M43 53Q56 62 43 71Q52 62 43 53Z M55 54Q66 63 55 70Q62 63 55 54Z M67 55Q75 62 67 69Q73 62 67 55Z','90CBE7','M76 25L89 17L83 24Z M75 28L88 35L81 29Z M13 16L27 21L15 20Z M13 47L26 53L13 51Z')
detail(3193,'Piñata con capas de flecos, crin y borlas de las patas','942964','M19 41L20 46L23 41L30 46L31 40L39 44L42 40L52 46L55 40L61 44L65 40Z M19 54L23 58L27 54L31 57L36 54L41 58L46 54L50 57L54 54L61 58L63 54Z','FFCF56','M23 48L27 51L28 46L36 49L43 46L46 50L53 47L59 52L62 46Z M69 24L66 27L69 18Z M24 73L20 79L21 72Z M58 73L60 79L57 76Z')
detail(3210,'Trenzado de la cuerda con pasadas de luz sobre cada cabo','DBECD9','M15 22L20 23L19 27Z M27 31L33 33L32 37Z M19 62L25 64L22 68Z M28 53L35 54L31 58Z M39 42L45 44L42 48Z M49 32L55 34L53 38Z','FF8C72','M63 44L68 43L67 48Z M70 53L76 52L75 57Z M73 61L78 62L77 65Z')
