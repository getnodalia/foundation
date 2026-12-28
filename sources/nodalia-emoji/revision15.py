# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R15. Expressions, movement and pictograms."""
import revision14 as prev
from revision11 import ident,P,T,D,B,at,ramps,layers,skin,round_base,cheeks,gesture,mix
from revision9 import stroke,star
from inventory import tones,rows
from math import sin,cos,pi
notes={}
edits={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes and not 329<=i<=334 and i not in (15,35,104)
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
    if i not in edits or 715<=i<=2242:return prev.flat_master(k,a)
    return a
def twin(a):return a+T(a,mirror=True)
ink='392031'



def redo(a,j,*paths):
    z=a.copy()
    for u,d in enumerate(paths,j):
        c,_,t=a[u]
        z[u]=c,d,t
    return z
@change(25,25,'La lengua se curva sobre la comisura para saborear la comida')
def taste(i,k,a):
    return a[:17]+layers((ink,'M19 54Q46 73 78 53Q77 65 61 71Q33 81 19 54Z'),
    ('A22544','M48 72Q64 68 69 60C79 43 90 55 83 65Q71 80 48 72Z'),
    ('F34262','M50 72C67 69 70 52 79 53C91 59 69 79 50 72Z'),
    ('B6224D','M59 71Q69 68 77 60Q74 67 59 71Z'),('FFACC1','M72 59Q79 50 82 58Q79 55 72 59Z'))
@change(27,27,'Guiño de un lado y un ojo bien abierto del otro, con lengua redondeada')
def wink(i,k,a):
    return a[:15]+P(ink,'M14 48C18 27 40 34 41 47Q41 52 36 48Q26 39 18 49Q14 53 14 48Z')+D('D88B3A',67,40,17,18)+D('FFFEF9',67,41,16.5,17)+D(ink,66,42,8,9)+D('FFFFFF',63,39,2.7)+layers(
    (ink,'M18 57Q45 74 81 56C75 87 27 93 18 57Z'),('F54363','M36 69Q48 66 64 68V79C64 97 36 98 36 79Z'),('B7234D','M48 68L51 68L50 81Q48 80 48 68Z'),('FF8CA4','M39 78Q41 86 48 88Q39 88 39 78Z'))
@change(39,39,'La ceja izquierda se eleva sin agrandar un solo ojo')
def eyebrow(i,k,a):
    return a[:15]+P('743529','M12 32Q18 14 38 20Q44 22 40 26Q24 22 14 34Z M57 30C67 33 76 41 87 33Q82 46 58 36Q53 35 57 30Z')+twin(D(ink,31,45,6.6,7.8)+D('FFFFFF',29,42,2))+stroke(ink,5.6,(37,72),(62,72))
@change(62,62,'Venda en diagonal con extremos superpuestos y cejas despejadas')
def gauze(i,k,a):
    return a[:15]+twin(P(ink,'M19 41Q31 41 39 34Q38 44 19 44Z')+D(ink,31,53,5,6))+P(ink,'M35 77Q47 64 65 77Q65 81 60 79Q49 75 38 79Z')+layers(
    ('A66332','M7 39Q47 27 91 33L89 24L13 22Z'),
    ('93A8C3','M9 35Q13 4 33 4C56 -3 90 8 93 34Q57 26 9 35Z'),
    ('F4FBFF','M11 33Q18 9 32 6Q74 -2 91 32Z'),
    ('BDCDDD','M24 13Q46 7 76 16Q37 10 24 13Z M14 23Q68 10 88 27Q72 22 14 23Z'),
    ('8DA3C1','M5 32C28 12 70 5 79 12L89 22Q47 23 6 46Q3 45 5 32Z'),
    ('FBFEFF','M6 32Q30 14 78 12L86 21Q45 22 7 43Z'),
    ('D1DFEA','M8 37Q37 18 74 17Q44 20 8 40Z M64 14L67 22L65 22Z'))
@change(97,97,'Las manos siguen la curva de la mejilla con pulgares cortos y muñecas flexionadas')
def cry(i,k,a):
    palm=layers(
    ('AC501D','M16 96Q15 85 10 80Q3 71 1 54C0 49 4 47 7 51L6 45Q6 39 12 41Q14 35 18 39Q22 37 23 43L27 61C34 50 39 55 35 62C29 70 36 75 29 85L30 97Q23 100 16 96Z'),
    ('EC881E','M17 95Q16 85 12 80Q5 71 2 53Q4 47 10 64L7 45Q8 40 13 44Q14 36 18 41Q21 39 22 44L26 66Q35 48 34 61C28 72 35 74 27 85L29 96Z'),
    ('FFCB40','M18 94Q17 85 12 78Q6 70 3 52L11 66L9 43L15 63L14 41L20 62L20 41L25 64Q20 71 25 79Q23 64 34 57C28 67 32 74 26 84L27 94Z'),
    ('FFE887','M10 69Q16 70 19 81Q12 77 10 69Z M21 50L23 60L22 61Z M26 69Q27 61 33 58Z M17 86L20 94L18 94Z'))
    return a[:22]+twin(palm)
@change(371,382,'Puños enfrentados con falanges recogidas, nudillos escalonados y pulgar sobre los dedos')
def fist(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M7 31Q13 25 29 27L51 25Q62 19 77 23Q89 25 89 35Q98 39 93 52Q96 61 88 66Q88 77 77 78Q70 87 56 81L32 71L7 72Q0 57 7 31Z'),
    (s,'M8 32L49 28Q63 20 78 25Q89 27 86 37Q95 37 91 51Q94 59 86 65Q86 75 76 76Q71 84 57 79L32 69L8 70Q2 56 8 32Z'),
    (b,'M8 33Q39 32 54 26Q84 18 86 35L79 33Q72 42 57 42Q76 42 79 35Q97 37 90 51Q74 51 71 57Q89 48 90 54Q93 61 84 64L74 65Q89 63 83 70Q80 76 71 74Q73 81 61 78Q49 70 52 64L62 60Q70 68 78 59Q72 59 66 50Q47 45 34 54Q20 61 7 56Z'),
    (m,'M25 67Q34 61 43 61L50 70Q42 65 25 67Z M77 36L64 32L54 33Q70 28 77 36Z M77 43L86 42L88 47Q81 43 77 43Z M69 74L62 71L62 68Z'),
    (e,'M28 52Q36 39 57 39Q72 42 80 52C87 63 69 72 59 57Q54 57 50 60Q42 68 29 66Q47 63 43 53Z'),
    (b,'M24 48Q39 36 57 41Q69 43 78 53C83 63 69 67 60 54Q52 53 48 57Q37 69 18 60Z'),
    (h,'M9 35L40 31Q26 38 9 39Z M46 29Q71 19 81 31Q70 26 46 29Z M43 45Q54 39 68 49L54 45Z M81 38Q91 37 90 45Z M83 54L89 54L86 56Z M72 68L81 67L77 70Z'),
    (w,'M56 27Q69 22 75 27Z M45 43Q54 40 62 45Z'))
    return T(z,mirror=i<=376)
@change(389,394,'Palmas más grandes con más altura desde la muñeca hasta las puntas de los dedos')
def raised(i,k,a):
    return at(a,50,48,.996,1.122) 


@change(469,469,'Prótesis con articulación excéntrica, tendón hidráulico y placas sobre el bíceps')
def arm(i,k,a):
    return layers(
    ('203351','M5 77Q4 68 12 55L24 30L22 19Q21 15 31 5Q35 1 43 4L58 14Q65 19 59 26L52 33L44 36L40 53Q66 29 88 47Q99 55 97 76Q63 98 18 92Q8 91 5 77Z'),
    ('547495','M7 73L27 29L24 18L36 5L58 18L56 25L42 34L35 63C66 31 91 41 94 74Q56 93 17 89Z'),
    ('142C48','M27 29L43 34L40 40L26 35Z M15 71L31 40L35 43L25 66Z M29 75Q64 55 92 58L93 70Q74 82 29 84Z M57 64L74 43L77 44L66 62Z'),
    ('A7C6DA','M13 64L26 37L31 39L22 62Z M35 58L40 36L37 36Z M46 58Q58 44 72 45L61 58Z M70 56L78 47Q84 47 89 55Z M28 28L37 26L47 30L41 32Z M25 19L35 6L41 9L35 20Z M38 21L44 11L51 14L45 23Z M47 24L53 16L58 19L51 25Z'),
    ('E9FDFF','M15 60L26 37L28 38Z M50 54Q61 44 71 45Q60 47 50 54Z M78 48L85 52L77 50Z M27 17L35 7L38 8Z'),
    ('1ED6C3','M25 32L42 38L41 41L24 35Z M40 71L85 62L69 69Z M52 79L80 73L64 78Z'))+D('1A2D48',21,74,16)+D('AAC7E2',21,73,13)+D('59748B',21,74,10)+D('173451',21,74,7)+D('40F2DE',21,74,4)+D('FFFFFF',19,72,1.8)
@change(470,470,'Rodilla biónica con amortiguador, talonera y placa de apoyo curva')
def leg(i,k,a):
    return layers(
    ('1D3553','M43 2Q68 3 84 19L63 43Q65 51 59 58L54 79L61 89Q63 97 57 97H8Q2 97 5 91Q10 86 31 80L36 58Q26 49 34 35Z'),
    ('617D9F','M45 5Q66 6 80 20L59 42L55 52L50 80L58 91Q36 87 7 94L33 81L39 49L35 40Z'),
    ('ADCDE2','M46 7Q63 8 77 19L58 34L38 30Z M39 53L46 58L39 78L34 79Z M15 89L34 82L47 87Z'),
    ('1B334A','M44 69L48 55L55 54L50 70L47 79L41 78Z M38 76L51 77L51 83L33 81Z M7 93Q25 88 59 91L57 95H7Z'),
    ('45DED4','M41 25L61 31L58 35L39 29Z M10 93L52 91L57 94H8Z M50 60L52 59L48 72Z'),
    ('F5FFFF','M40 23L46 7Q61 7 69 14L49 12Z M20 88L34 83L36 84Z'))+D('162C49',47,45,17)+D('ABCBE3',47,44,14)+D('547790',47,45,11)+D('173751',47,45,8)+D('40F2D9',47,45,5)+D('FFFFFF',45,43,2)
@change(510,510,'Los incisivos presionan el labio inferior y dejan un pliegue a cada lado')
def lips(i,k,a):
    return layers(
    ('96203F','M1 50C19 42 23 7 48 22C70 6 79 40 99 45C72 83 36 94 1 50Z'),
    ('46172C','M4 50Q39 29 96 45Q52 93 4 50Z'),
    ('E4BEBC','M22 44L76 32L69 55Q64 61 47 57Q31 66 28 56Z'),
    ('FFFCED','M24 42L45 39L47 56Q33 61 29 55Z M47 37L74 35L68 55Q62 58 49 56Z'),
    ('E94061','M3 50C24 39 26 10 48 25C68 10 77 36 98 45C74 41 66 37 49 42Q37 39 3 50Z M5 52Q14 56 24 55Q33 64 47 58Q64 62 70 54Q83 56 95 48C73 78 36 95 5 52Z'),
    ('AE2647','M16 55Q31 55 37 67Q29 60 16 55Z M58 69Q68 55 84 54Q70 58 58 69Z M46 58L50 59L48 65Z'),
    ('FF8095','M17 42Q34 16 47 28Q33 26 17 42Z M53 25Q63 17 80 36Q64 25 53 25Z M32 68Q47 74 63 65Q51 78 32 68Z'),
    ('FFE3DB','M25 35Q32 26 38 29Z M38 70L50 70L44 72Z'))
@change(787,804,'El índice se acerca al oído en diagonal, sin subir hasta el pelo')
def ear(i,k,a):
    return redo(a,len(a)-5,
    'M83 64Q72 58 77 51L73 46Q71 42 75 41Q78 40 85 48Q94 45 97 60Q91 67 83 64Z',
    'M84 63Q76 59 79 50L74 45Q73 41 77 43L85 50Q93 46 95 60Q90 64 84 63Z',
    'M78 52Q84 49 88 54Q82 51 78 54Z M79 55Q86 53 88 58Q84 56 80 57Z M82 59L88 60L86 61Z',
    'M75 43Q78 42 80 47Z M83 50Q89 46 93 53Q88 49 83 51Z',
    'M81 26Q83 21 91 30Q100 40 96 46Q94 48 93 44Q92 34 81 26Z')
@change(913,930,'Balanza a mayor escala con fiel y platillos reconocibles a tamaño de texto')
def judge(i,k,a):
    return a[:-22]+layers(('723F23','M72 94L76 87V58H81V87L86 94Z M59 65L78 61L98 65L97 69L78 66L59 69Z M60 67L54 81H68L62 67L67 79H56L62 67Z M94 67L87 81H101L95 67L99 79H89L95 67Z'),('FFC446','M78 56H80V91H78Z M57 65Q78 59 100 65L99 68L78 65L57 68Z M53 80H69Q61 94 53 80Z M86 80H102Q94 94 86 80Z M67 92H90L92 96H65Z'))+D('FFEB91',78.5,58,3.8)
@change(1021,1038,'Microscopio con ocular definido, platina separada y rueda de enfoque')
def science(i,k,a):
    return a[:-12]+at(layers(('123555','M60 92H78Q101 76 81 66L83 60Q103 70 92 92H99V97H60Z M60 80H82V84H60Z M63 54L73 50L83 71L72 76Z'),
    ('3596CA','M65 93H82Q100 80 84 65Q105 76 89 93H98V95H62Z M65 57L73 54L80 69L73 72Z M73 75L79 72L80 76L75 79Z'),
    ('96ECEB','M66 58L70 56L75 68L72 70Z M64 81H80V83H64Z M87 66Q101 71 93 83Q96 74 87 66Z'),
    ('1C425F','M60 54L73 48L75 52L62 58Z'))+D('22466A',82,69,6.6)+D('CBF8FD',82,69,4.2)+D('5081A0',82,69,2),82,76,.94,.83,81,73)
@change(1309,1326,'La manga del brazo más lejano se une al hombro y rodea el vientre')
def parent(i,k,a):
    return a[:3]+layers((a[0][0],'M46 40Q62 33 67 48L59 55L44 51Z'),(a[1][0],'M48 40Q61 35 65 46L57 51Z'))+a[3:-6]+redo(a[-6:],0,
    'M58 48Q75 42 85 56Q89 61 84 62Q78 58 69 55L61 56Z M17 66C12 84 35 93 50 94Q69 97 72 90Q73 86 65 86Q62 80 52 83Q35 82 30 67Z',
    'M60 49Q74 44 85 60L77 56L80 60L69 54L61 54Z M19 68Q37 60 30 73Q35 82 51 85Q62 81 64 86L56 87Q79 86 67 92Q30 96 19 78Z')
@change(1803,1880,'Zapato interior girado hacia atrás, talón dibujado y aire entre ambas punteras')
def dance(i,k,a):
    leg=layers(('222338','M15 60Q26 57 35 60C36 67 41 72 42 77Q42 83 36 91L30 89L34 80L25 72Q23 78 21 82L19 93Q13 97 10 92Q10 86 13 77Q15 72 15 60Z'),
    ('43587C','M16 63Q26 61 34 63Q36 70 40 77Q40 82 35 88L32 88L36 79L25 68Q17 84 17 90L12 90Q14 83 15 77Z'),
    ('8395AC','M18 65Q20 64 22 66Q18 71 16 79Q16 71 18 65Z M29 66Q36 69 39 77Q32 70 29 66Z'),
    ('181A32','M10 89Q15 90 19 89Q21 94 19 97Q14 99 3 98C0 98 0 94 4 93Q8 92 10 89Z M31 85Q35 87 38 86L42 91Q44 95 39 95Q30 93 29 90Z'),
    ('A6C2E8','M4 95Q9 92 12 92Q15 94 18 93L18 95Q8 97 4 95Z M33 89Q39 88 41 93Z'))
    return a[:2]+twin(leg)+a[12:]
@change(2189,2206,'Brazo libre de balonmano con codo flexionado, mano de perfil y dedos en extensión')
def handball(i,k,a):
    return redo(a,10,
    'M32 39Q27 41 22 46L12 39Q7 31 4 34L6 38Q-2 34 -1 39Q-2 45 10 48L17 56Q22 64 39 48Z '+a[10][1].split('Z ')[-1],
    'M32 41L22 49L13 41L6 35L10 42L1 38L8 44L1 41Q3 45 11 46L20 55Q23 59 36 48Z '+a[11][1].split('Z ')[-1])


@change(109,110,'Cuernos más altos con punta curvada, luz violeta y raíz ancha')
def horns(i,k,a):
    return twin(layers(('361355','M10 40Q-3 25 3 0Q5 -4 9 2Q17 12 35 12Z'),('8F34CD','M11 35Q0 21 5 1Q11 16 28 15Z'),('CD8AFF','M9 29Q3 18 5 6Q6 16 14 22Z')))+a[6:]
@change(145,145,'Tirita con gasa central, pespunte y orificios a ambos lados')
def mend(i,k,a):
    z=B('AC4E30',14,40,72,24,10)+B('FFDAAB',14,38,72,23,10)+B('EBA46A',38,38,24,23,4)+B('FFC78E',40,40,20,19,3)
    return a[:4]+T(z+sum((D('AA5437',x,y,1.5) for x in [23,31,69,77] for y in [46,53]),[])+P('FFF4D8','M18 45Q20 38 37 40Z M43 41H58L43 44Z'),50,51,1,-35)
@change(1501,1503,'Genio con brazos cruzados sobre la estela y brazaletes de oro')
def genie(i,k,a):
    return a+layers(('185786','M29 40Q16 46 22 58Q27 67 49 61C88 72 82 44 72 41L66 48L51 54L35 51Z'),
    ('338FE1','M30 43Q19 45 24 57C30 65 57 59 64 54L65 50L35 55Z M70 43C88 53 73 66 53 59L67 53Z'),
    ('75D6FF','M24 52Q22 45 30 44Z M32 55L50 53L40 58L30 58Z M68 51L72 45Q79 55 68 58Z'),
    ('FFCE41','M34 53L40 53L42 61L36 62Z M62 54L69 53L68 62L62 62Z'),
    ('E0F7FF','M24 53L28 46L26 52Z M37 54L39 59L36 59Z M64 55L67 55L64 60Z'))
@change(1507,1507,'Trol de nariz bulbosa con orejas puntiagudas, maza de madera, colmillos y túnica')
def troll(i,k,a):
    z=layers(('502D2A','M5 8Q18 -2 27 9L25 25L19 37L24 92L16 94L10 37L1 24Z'),
    ('B56531','M6 9L19 6L25 10L18 31L16 37L22 91H18L12 34L3 22Z'),
    ('F6B658','M8 11L13 9L9 25Z M20 11L15 31L16 13Z M14 37L16 46L15 59Z'),
    ('53283A','M25 92Q31 55 51 58H73Q95 60 100 93Q69 99 25 92Z'),
    ('8E4833','M28 90L38 64L57 62L78 62L91 71L98 91Z'),
    ('E7A761','M29 87L78 61L86 67L41 95Z'),
    ('365434','M36 58L24 30L34 31C32 0 90 -7 90 31L101 27L91 52Q91 76 63 77Q35 76 36 58Z M13 60C-3 51 6 79 21 78Q32 78 30 63Q24 52 13 60Z'),
    ('8FB34B','M38 52L28 33L41 39C26 9 88 -6 86 37L98 31L89 49C89 79 42 84 38 52Z M12 64Q16 53 26 62Q31 69 22 75Q3 76 7 61L12 63L22 65L10 67L22 70Z'),
    ('543244','M33 31Q33 11 50 9L43 4Q68 -3 73 7L83 3L79 12Q94 14 90 31L77 21L78 26L56 17L61 24L46 20Z M41 31L57 34L55 38Z M68 35L83 28L73 38Z M43 53Q60 60 81 51Q69 78 43 53Z'),
    ('FFF1CF','M50 61L47 50L56 62Z M68 62L77 49L74 61Z'))
    for x in (50,74):z+=D('FFF6E4',x,40,6)+D('352336',x,41,3.8)+D('FFFFFF',x-1,39,1)
    return z+D('516E28',62,47,14,10)+D('A7C74C',62,45,13,9)+D('E5F695',58,42,4,2)+D('556925',56,50,2)+D('556925',68,50,2)
@change(1508,1508,'Pie grande de perfil al andar, con zancada, planta del pie, pelaje y rostro despejado')
def bigfoot(i,k,a):
    z=layers(('422537','M13 57Q19 25 36 20Q38 0 55 1Q74 2 72 21L82 26L87 41L99 51L94 51Q103 70 88 70L70 56L67 62L77 75Q93 64 98 80Q100 96 76 97Q61 97 50 75L34 87Q42 95 33 97L12 97Q3 96 10 86L27 57L13 68L11 75Q-3 75 4 58L2 60Z'),
    ('81442D','M15 54Q19 26 39 21Q43 -6 65 7L70 22L80 27L84 41L96 50L89 48L96 62Q96 74 85 64L66 47L64 62L76 80L90 73Q101 88 88 93Q66 103 51 70L30 86L37 95H11L30 55L11 67Q1 83 6 59L5 60Z'),
    ('AF643B','M16 53Q22 24 41 22Q48 -1 61 6Q39 7 44 34L31 31L33 38L25 35L24 43L20 42Z M35 54L50 62L36 71L37 65L26 75Z M65 30L77 30L81 42L74 36L74 43Z M48 40L63 37L62 54Z'),
    ('4C2731','M32 46Q41 54 54 51Q60 48 66 44L63 57L57 54L55 60L44 56L46 61L32 54Z M47 18Q54 11 67 12L74 23Q82 33 64 37Q37 33 47 18Z M26 40L16 57L25 51L23 56Q33 49 34 36Z'),
    ('DE965D','M48 20Q51 13 66 15L71 24Q80 31 65 34Q45 32 48 20Z M87 56L95 59L95 63L92 62L91 66L87 64Z M7 65Q11 61 15 65L12 71L10 67L8 72Z M79 80Q92 69 95 82C99 93 73 102 73 88Z M12 91L24 89L33 95H11Z'),
    ('402432','M55 19L65 17L61 22Z M65 18L69 18L69 21Z M62 23Q65 19 70 23L67 26Z M56 27Q68 31 73 26Q71 33 56 27Z'),
    ('FFCE81','M48 10L53 5L60 6Z M50 19L56 15L63 16Z M28 31L36 25L32 31Z M75 90Q77 84 82 85Z'))
    for x,y,r in [(79,78,4.7),(86,76,3.8),(92,77,3),(96,80,2.4),(97,84,1.8)]:
        z+=D('56303A',x,y,r+.7)
    for x,y,r in [(79,78,4.7),(86,76,3.8),(92,77,3),(96,80,2.4),(97,84,1.8)]:
        z+=D('F5B272',x,y,r-.5)
    return z+D('B46648',85,87,6,3)+D('FFF1C5',59,19,1.1)
@change(2699,2699,'Fénix con plumas de fuego, penacho curvado y pequeñas brasas')
def phoenix(i,k,a):
    return a[14:18]+P('ED2840','M67 28C66 10 48 18 43 0Q51 7 61 7L58 0Q76 3 79 20L87 7Q94 19 83 28Z')+a[19:24]+layers(
    ('AE1036','M72 59Q57 87 12 57L24 56C1 52 1 24 10 7Q13 23 30 24L21 6Q62 14 72 59Z'),
    ('F8411C','M72 58Q49 77 17 58L31 58Q4 47 9 18Q14 29 34 31L24 9C60 21 59 45 72 58Z'),
    ('FFA518','M70 59Q47 67 31 61L44 59Q16 51 11 31Q24 40 39 38L30 17Q48 28 54 45L53 34Z M19 84Q39 84 61 67L41 86L46 79Z M55 7L68 10L75 21Z'),
    ('FFF083','M66 59Q38 59 23 42Q37 50 49 50L42 33Z M27 73L50 68L32 75Z M63 12L72 15L72 18Z'))+star('FF9D20',12,78,6)+star('FF652E',37,7,5)
@change(2731,2731,'Seis patas articuladas que nacen del tórax y dos antenas con puntas redondeadas')
def ant(i,k,a):
    return layers(('773539','M45 46L32 26Q29 23 24 25L6 36L25 29L29 29L42 51Z M52 42L45 18Q40 12 24 10L41 20L48 44Z M54 42L52 23L45 4Q58 16 57 24L59 40Z'),
    ('412138','M44 50L25 65L16 81L6 85Q16 89 21 82L30 68L48 54Z M50 53L55 78Q55 82 50 86L38 94L51 92L60 82L56 54Z M59 50L74 67L87 65L98 71L88 61L77 62L63 46Z'))+a[3:]+D('613042',55,14,2.2)+D('613042',90,8,2.2)
@change(2769,2770,'Nido con briznas curvadas y hebras de hierba entrelazadas')
def nest(i,k,a):
    return a+layers(('89401F','M8 46Q21 86 87 67Q34 95 8 46Z M13 66Q55 77 94 43Q70 79 13 66Z M84 53Q92 36 98 31L90 49Z'),
    ('EA994C','M14 58Q57 83 92 49Q77 76 42 73Q29 71 14 58Z M22 76Q50 78 75 66Q56 81 22 76Z M9 43Q10 59 37 63Z'),
    ('B7A044','M27 67Q6 65 3 52Q16 54 27 67Z M72 61Q78 48 93 50Z M46 74Q57 83 79 79Z'))


@change(2821,2821,'Queso con corteza, huecos excavados en perspectiva y borde de luz en el corte')
def cheese(i,k,a):
    z=layers(('A85824','M4 54L59 10Q89 15 96 37L97 76L4 93Z'),
    ('F6A126','M6 54L66 14L94 36L95 73L6 89Z'),
    ('FFCF43','M6 55L94 36L93 65L7 83Z'),
    ('FFEA80','M4 54L59 9Q85 13 96 36L6 58Z'),
    ('FFF5B4','M5 54L85 37L7 57Z M60 10Q77 12 86 23Z'))
    for x,y,r,h in [(25,66,8,7),(49,72,5,4.6),(77,54,10,9),(87,67,3,3),(56,22,6,3),(43,38,10,4),(77,31,5,2.4),(22,46,3,1.8)]:
        z+=D('FFEF99',x,y+1.1,r,h)+D('C4671A',x,y,r,h)+D('F2A62B',x+.6,y+.23*h,r*.87,h*.74)
    return z
@change(2849,2849,'Bolita de arroz con granos orientados y alga de borde irregular')
def rice(i,k,a):
    z=a[16:18]+a[27:29]
    for x,y,t in [(39,29,-25),(30,48,30),(64,30,30),(46,22,-20),(54,36,90),(63,46,-30),(47,50,-40),(22,57,20),(28,65,-50),(34,39,-10),(71,54,20),(78,61,45),(55,23,20),(66,41,90),(23,78,-25),(75,76,-40),(28,74,45),(44,40,30)]:
        z+=T(D('C5D0DE',50,50,3.8,2.1)+D('FFFDF7',50,48.8,3.6,1.8),x,y,1,t)
    return z+P('417262','M37 86L38 64L40 61L39 80Z M43 78L45 62L46 72Z M53 85L55 72L55 82Z M36 60L45 58L54 59Z')
@change(2861,2861,'Empanadilla con pliegues curvos, masa translúcida y base tostada')
def dumpling(i,k,a):
    return T(layers(('99542F','M3 63Q1 48 10 43Q9 34 21 32Q24 23 34 24Q41 15 50 21Q59 15 67 24Q76 23 80 32Q91 32 91 45Q102 51 96 70Q79 90 23 81Q7 79 3 63Z'),
    ('EBA064','M5 60Q17 12 57 23Q90 26 95 59C101 83 11 92 5 60Z'),
    ('FFE3A7','M6 61Q7 44 14 46L18 60Q9 32 22 35L32 51Q19 27 33 26L44 46Q33 20 48 23L55 45Q51 19 63 25L67 46Q70 19 78 35L78 51Q83 29 89 44L88 58Q93 46 95 61C87 78 13 81 6 61Z'),
    ('FFF6D6','M7 56L13 47L12 56Z M16 38L21 36L27 47Z M26 31L33 27L39 43Z M39 26L47 24L52 37Z M55 25L61 25L65 38Z M70 33Q76 19 77 41Z M82 42Q87 30 88 47Z M13 63Q40 77 84 66Q46 82 13 63Z'),
    ('F6C583','M20 61Q46 29 81 59Q57 69 20 61Z')),50,50,.99,-17)
@change(2911,2911,'Brújula con anilla, escala graduada, doble bisel y pivote central')
def compass(i,k,a):
    z=D('534334',50,12,11)+D('F5D181',50,12,8.5)+D('6F4A29',50,12,6)+D('30405B',50,55,43)+D('C27E32',50,54,41.5)+D('FFDB87',50,53,40)+D('7B4B29',50,53,36)+D('FFF8DA',50,53,34)
    for n in range(24):
        z+=T(P('394562','M48 18H52L50 28Z' if n%6==0 else 'M49 18H51V23H49Z'),50,53,1,n*15)
    return z+T(layers(('283F57','M50 49L59 50L50 83L41 50Z'),('5E8AA1','M50 50H59L50 83Z'),('BD1A3A','M41 50L50 17L59 50Z'),('FF4D5E','M41 50L50 17V50Z')),50,53,1,39)+D('2A374A',50,53,6)+D('FFC653',50,53,4)+D('FFF3CB',49,52,1.8)
@change(3000,3000,'Rodadura en las dos ruedas a la misma altura, con peldaños y nervios en el capó')
def tractor(i,k,a):
    treads=sum((T(P('37465C','M47 34L48 30H52L53 34Z'),78,74,1,30*n) for n in range(12)),[])
    return a[:13]+treads+a[13:]+layers(('1A3346','M49 64H61V68H49Z M49 70H61V73H49Z M60 49L62 49L64 54H62Z M65 48H67L69 53H67Z M70 47H72L74 52H72Z'),
    ('F0F7CD','M53 63H60V65H53Z M52 70H59V71H52Z M61 46L82 44L83 46Z M25 66L27 67L25 69Z'))
@change(3098,3098,'Vía Láctea con nubes de polvo estelar, núcleo luminoso y cresta de montaña')
def milkyway(i,k,a):
    z=B('182044',3,4,94,93,13)+B('28265C',5,5,90,90,12)+layers(
    ('514397','M5 65C38 57 23 23 83 5Q95 4 95 20C70 49 67 69 12 93Q4 90 5 65Z'),
    ('8264CA','M5 81C33 70 30 23 91 10C48 34 88 42 13 91Z'),
    ('C491DE','M10 85C45 64 34 30 88 17C62 31 88 34 10 85Z'),
    ('FFE2F2','M20 76C54 59 43 31 78 27C57 32 62 47 20 76Z'),
    ('111937','M5 76L23 66L38 81L64 68L81 53L95 68V83Q95 95 83 95H17Q4 95 5 76Z'),
    ('31316D','M51 86L81 53L75 71L68 74Z M9 75L23 66L16 76Z'))
    for x,y,r in [(17,24,7),(72,48,4),(45,39,4),(32,17,2),(39,63,3),(85,31,3)]:z+=star('FFF2C9',x,y,r,4,.29)
    for n in range(76):
        x=10+(n*31%79);y=10+((n*n*47+11*n)%69)
        if y<65 and (x<72 or y<47):z+=D('F2F9FF',x,y,.45+(n%3)*.33)
    return z
@change(3127,3127,'Abeto asimétrico con tres pisos de ramas, guirnalda y bolas de cristal')
def tree(i,k,a):
    z=B('7E3D24',41,76,18,23,3)+B('C07938',43,85,6,12,2)
    for y,s in [(63,1),(45,.78),(30,.57)]:
        z+=T(layers(('074944','M50 12C41 30 29 54 3 66L16 67L9 73Q27 75 37 72L31 77Q51 82 66 77L62 74Q83 77 96 70L87 67L97 65Q68 46 50 12Z'),
        ('107764','M50 13Q30 53 9 64L23 62L14 71L36 66L34 73L51 68L64 74L59 69L87 72L81 64L91 64Q66 44 50 13Z'),
        ('2EA96D','M49 19Q28 52 15 60L34 56L26 65Q53 51 53 38L66 53Z'),
        ('FFD65B','M21 53Q50 64 78 48Q60 67 21 56Z')),50,y,s)
    for x,y in [(34,71),(61,79),(76,61),(27,50),(58,45),(43,32)]:
        z+=D('AE2347',x,y,5)+D('FF4766',x,y-1,4.4)+D('FFEBEB',x-1.6,y-2.4,1.6)
    return z+star('D8881C',50,15,16,5,.53)+star('FFCE35',50,14,15,5,.48)+star('FFF5A6',49,12,8,5,.44)
@change(3140,3140,'Fiesta de la luna con dango en bandeja, espigas y lomas a contraluz')
def festival(i,k,a):
    z=B('18213E',3,4,94,92,12)+B('263965',5,5,90,89,11)+D('55567C',62,30,25)+D('FFE498',62,30,20)+D('FFF4CF',60,28,17)+P('CFAD72','M45 42Q57 34 77 39L72 40Z')+P('39517E','M5 64L36 45L61 65L95 42V77H5Z')+P('12243D','M5 56Q38 72 46 70Q83 68 95 58V82Q95 94 83 94H17Q5 94 5 82Z')
    z+=layers(('88B34D','M13 90Q22 63 16 32Q26 58 16 90Z M17 90Q24 62 36 45Q24 69 21 90Z M15 85L5 55L16 73Z M16 89Q21 76 32 71Z'),
    ('F9CD81','M15 46Q19 28 9 15Q21 21 18 42Z M19 52Q21 28 34 17Q35 28 23 43Z M27 57Q31 39 42 34Q39 47 27 57Z M47 74H78L81 92H44Z'),
    ('A15633','M35 74H91V81H35Z M47 82H78L78 85H47Z'))+D('633727',63,88,3)
    for x,y in [(48,69),(63,69),(78,69),(55,56),(70,56),(63,43)]:z+=D('DDA37A',x,y,8.5)+D('FFF5DC',x,y-1,8)+D('FFFFFF',x-2,y-3,4.5)
    return z
@change(3180,3180,'Dardo clavado en el centro con punta de acero y aletas bicolores')
def target(i,k,a):
    return D('8E1A3B',42,58,40)+D('F74356',42,56,39)+D('FFF5E7',42,56,30)+D('E6244D',42,56,22)+D('FFFDED',42,56,14)+D('E02641',42,56,7)+layers(
    ('162845','M41 57L52 43L68 28L73 33L56 49Z'),
    ('0477C1','M50 45L74 22L80 28L56 50Z M67 30L68 16L84 1L83 17L99 16L84 32Z'),
    ('42CBEA','M52 45L78 19L80 21L54 47Z M68 28L69 16L82 4L80 16Z M72 30L94 18L83 30Z'),
    ('F3FAFF','M70 24L71 16L77 10Z M52 45L63 35L54 46Z'))
@change(3182,3182,'Cometa con varillas cruzadas, tela abombada y una cola continua de dos lazos')
def kite(i,k,a):
    z=layers(('34466A','M2 32L43 1L83 33L42 77Z M41 72Q44 95 71 87Q91 83 98 99Q90 79 71 84Q49 92 43 72Z'),
    ('E63754','M6 31Q25 23 42 5L41 35Z M45 79L61 94L63 81L43 90Z M70 78L85 91L88 78L71 91Z'),
    ('FFC437','M45 5Q59 23 79 31L45 35Z'),
    ('3C86EF','M6 34L41 38V71Q29 53 6 34Z'),
    ('13ACB1','M45 38L79 34Q58 54 45 71Z'),
    ('FFEEBD','M42 8H44V71H42Z M6 32L43 35L79 32L43 37Z M30 19L40 10L37 19Z M49 11L61 22L48 17Z'))
    return T(z+D("FFCA47",53,86,2.5)+D("FFCA47",79,84,2.5),51,50,.98,9)


@change(3210,3210,'Nudo llano con cruces por encima y por debajo y cabos rematados')
def knot(i,k,a):
    def rope(d,col,mid,light):
        return layers(('172741',d),(col,mid),('FFE9CA',light))
    red=rope('M5 11C28 4 41 22 63 23C97 25 95 76 63 78C44 78 28 96 5 89L6 69C20 74 39 58 61 57C68 57 68 44 61 43C40 41 19 26 6 31Z','EF4C50',
    'M6 13C28 7 42 23 62 25C95 27 92 74 62 76C38 77 25 92 6 87L7 71C21 76 40 59 61 59C70 59 70 42 61 41C40 39 20 24 7 29Z',
    'M9 15Q19 11 31 18L28 21L9 18Z M9 77L23 73L25 76L9 81Z M54 29L67 30L68 33Z')
    blue=T([(c if c!='EF4C50' else '0797AA',p,t) for c,p,t in red],mirror=True)
    return red+blue+layers(('172741','M32 16Q57 24 65 23L62 44Q46 45 26 36Z M75 41Q86 59 70 74L57 77L51 58Q67 58 66 44Z'),('EF4C50','M31 18Q47 25 64 25L63 41Q45 41 27 34Z M69 43L77 44Q84 65 69 72L59 75L54 60Q69 57 67 44Z'),('FFAA72','M32 21Q42 25 60 28L59 31L31 24Z M60 62Q71 57 71 50Q74 59 61 66Z'),('15354B','M11 12L14 29L17 29L14 12Z M11 73L9 88L12 88L15 73Z M88 12L85 28L88 29L91 12Z M87 73L88 88L91 88L90 73Z'))
@change(3266,3266,'La campana conserva el asa, la falda y el badajo bajo la banda de silencio')
def mute(i,k,a):
    from art import draw
    bell=list(rows)[3264]
    return draw(bell,rows[bell][1])+P('A11D45','M4 13Q0 6 10 5L96 88Q99 97 89 97Z')+stroke('F73557',8,(8,8),(92,91))+P('FF9696','M6 7Q6 5 10 6L68 64Z')
@change(3283,3283,'Banjo con parche circular, aro metálico, puente y clavija lateral')
def banjo(i,k,a):
    z=D('4D3035',50,78,32)+D('AF642D',50,76,31)+D('364763',50,73,30)+D('B7C7DA',50,73,28)+D('FFF6DA',50,73,25)+D('F5D79E',50,74,22)+D('FFF9E6',50,73,21)
    for n in range(12):z+=T(D('47536D',50,23,1.9),50,73,1,30*n)
    z+=B('69402D',44,-3,12,60,2)+P('C67735','M44 7L42 -7L47 -10H53L58 -7L56 7Z')+P('E2AB71','M45 10H55V12H45Z M45 18H55V19H45Z M45 26H55V27H45Z M45 34H55V35H45Z M45 42H55V43H45Z M45 50H55V51H45Z')+B('73362F',39,79,22,4,1)+B('5D6584',44,91,12,7,2)
    for x in (47,50,53):z+=P('9B785A',f'M{x} 0h1V94h-1Z')
    for x,y in [(41,-5),(59,-5),(42,3),(58,3),(42,20)]:z+=D('324862',x,y,3)+D('E0EAF3',x,y-1,2.4)
    return T(z,54,46,.92,39)
@change(3323,3323,'Farol de papel con costillas de bambú, tapas oscuras y luz cálida')
def lantern(i,k,a):
    z=B('302239',31,2,38,96,5)+B('56364A',34,4,32,90,3)+B('A51F39',18,12,64,76,24)+B('FC343E',21,13,57,73,23)+D('FF8140',47,50,22,34)+D('FFB54A',46,50,14,32)
    for y,width in [(21,22),(29,27),(37,30),(45,31),(53,31),(61,30),(69,28),(77,24)]:
        z+=P('C03230',f'M{50-width} {y}Q50 {y+5} {50+width} {y}V{y+2}Q50 {y+7} {50-width} {y+2}Z')
    return z+P('252035','M30 9H70V15H30Z M30 85H70V91H30Z')+P('FFD478','M31 12H69V14H31Z M31 85H69V87H31Z M31 38L36 39L33 44L29 43Z M30 47L33 48V52L29 51Z')
@change(3467,3467,'Esponja de baño con textura porosa, capa verde y espuma con reflejos')
def sponge(i,k,a):
    z=B('155948',6,35,87,53,12)+B('21977D',6,32,87,49,11)+B('D78818',6,22,87,52,10)+B('FFCA38',5,18,87,49,11)+B('FFDD66',6,18,86,40,11)
    for x,y,r in [(16,32,4),(27,47,5),(49,43,3),(35,30,3),(14,53,3),(63,48,5),(78,35,6),(82,50,2),(39,55,2),(56,29,3),(72,58,2),(23,60,2),(50,61,2)]:
        z+=D('FFF49D',x,y+1,r,.83*r)+D('D38B23',x,y,r,.83*r)+D('FBC039',x,y+1,.75*r,.52*r)
    z+=P('63DCCA','M13 76L82 76L76 79L23 80Z')
    z=T(z,50,53,.91,-17)
    for x,y,r in [(67,25,11),(80,25,10),(84,10,5),(56,19,7),(33,16,5),(73,16,7)]:
        z+=D('66ABDC',x,y,r)+D('BAF1FF',x,y,r-.9)+D('FFFFFF',x-r*.21,y-r*.27,.42*r)
    return z
@change(3471,3471,'Ataúd con tapa biselada, herrajes de latón y cruz centrada')
def coffin(i,k,a):
    z=layers(('321E35','M34 4H67L83 31L69 98H34L17 30Z'),
    ('68362D','M35 6H65L81 30L68 96H36L19 30Z'),
    ('A9562B','M36 5H64L80 30L63 90H33L19 30Z'),
    ('F2B563','M37 9H62L76 30L60 86H36L23 30Z'),
    ('78402B','M39 11H61L73 31L59 84H37L26 30Z'),
    ('9A522D','M39 13H60L70 30L57 82H39L27 30Z'),
    ('612E28','M44 21H53V33H66V41H53V66H44V41H32V33H44Z'),
    ('FFCA5C','M46 20H52V32H64V38H52V63H46V38H34V32H46Z M76 48L78 48L76 59L73 59Z M70 73H73L70 82H67Z'),
    ('FFF0A6','M46 20H48V62H46Z M34 32H64V34H34Z'))
    return T(z,50,49,1,26)
@change(3480,3480,'Papelera con borde abierto y paredes inclinadas bajo el papel que cae')
def litter(i,k,a):
    return a[:7]+D('FFFFFF',34,24,8)+P('FFFFFF','M26 35Q28 33 34 34L47 40L63 35L65 41L47 48L40 45V58L48 79Q49 84 41 83L32 62L29 82Q25 86 21 82L25 53L20 59L15 55Z M56 57H86L81 83H61Z M67 47L74 44L78 50L71 54Z')+P('2667C5','M61 61H81L78 79H64Z')+P('FFFFFF','M65 60H67L69 81H67Z M74 60H76L75 81H73Z')
@change(3519,3519,'Rotación horaria con flechas verticales separadas y puntas hacia arriba y abajo')
@change(3520,3520,'Rotación antihoraria con la flecha superior hacia la izquierda')
def arrow(i,k,a):
    z=P('FFFFFF','M16 45C18 12 58 5 78 28L86 21L86 47L60 43L70 35C51 17 28 26 27 45Z')
    return a[:7]+T(z+T(z,50,50,1,180),50,50,.99,0 if i==3519 else 90,i==3520)
@change(3593,3593,'Dos sentidos de conversión opuestos entre el dólar y el yen')
def exchange(i,k,a):
    return a[:2]+P('268455','M49 21H79V13L97 25L79 37V29H49Z M49 71H19V63L2 75L19 87V79H49Z')
@change(3608,3608,'Doble bucle de trazo continuo con ojos despejados y extremos redondeados')
def loops(i,k,a):
    d='M6 24C6 91 45 87 45 53C45 23 16 24 21 50C26 80 82 90 82 53C82 24 52 23 58 51Q63 71 94 73'
    def line(c,w):
        from fontTools.pens.recordingPen import RecordingPen
        from fontTools.svgLib.path import parse_path
        pts=[]
        p=RecordingPen()
        parse_path(d,p)
        for op,ps in p.value:
            if op=='moveTo':pts.append(ps[0])
            elif op in ('curveTo','qCurveTo'):
                a=[pts[-1],*ps]
                for n in range(1,13):
                    b=a
                    t=n/12
                    while len(b)>1:b=[tuple((1-t)*x+t*y for x,y in zip(u,v)) for u,v in zip(b,b[1:])]
                    pts.append(b[0])
        return stroke(c,w,*pts)
    return line('8195B0',12)+line('344967',8)
@change(3699,3699,'Rombo con caras talladas y un punto luminoso en el centro')
def diamond(i,k,a):
    return a[:7]+layers(('1F83CD','M50 8L72 50L50 92L28 50Z M8 50L50 28L92 50L50 72Z'),
    ('8CE5FA','M50 9L62 37L50 31L37 37Z M11 50L38 38L33 51L38 62Z M89 50L63 61L69 50L63 38Z M50 90L38 63L50 69L62 63Z'),
    ('D6F8FF','M50 10V30L38 36Z M12 50L37 39L33 50Z M68 50H87L65 58Z M50 69V88L61 65Z'))+D('FFFFFF',50,50,11)
@change(3740,3740,'Bolivia con escudo ovalado, Cerro Rico, sol, pabellones laterales y cóndor')
def bolivia(i,k,a):
    z=twin(layers(('CA1931','M36 38L47 47L42 61L38 57L36 52Z M32 44L42 49L41 58L36 57Z'),
    ('FCAA1D','M37 42L45 48L42 59L39 57Z M33 46L42 51L40 57L36 55Z'),
    ('08724E','M38 44L43 49L41 58L39 55Z M34 48L40 52L39 56L36 54Z M42 41Q34 34 42 31Q39 36 45 39Z'),
    ('6F3823','M34 38L45 60L46 58Z M31 42L45 57L45 55Z')))
    z+=D('74552A',50,51,11.4,14)+D('258CB4',50,51,10.5,13)+D('FFD377',50,50,8.5,10)+D('ADF1FA',50,50,8,9.5)+D('FFAE00',53,46,3)+P('8B3F25','M42 53L48 44L55 52L57 49L58 54Z')+P('43823B','M42 53H58L55 58L50 60L45 58Z')+P('271F29','M36 33Q48 33 50 36Q52 32 64 33L54 40L48 42Z')+D('FFF7D6',51,35,1.7)
    return a+T(z,50,50,.94)
@change(3966,3966,'Mayotte con cartela inferior y más espacio entre los caballitos de mar y el borde')
def mayotte(i,k,a):
    return a[:2]+T(a[2:],50,49,.86)+P('BF2438','M28 66L37 64L38 70L29 74L30 69Z M72 66L63 64L62 70L71 74L70 69Z')+P('E88E69','M31 66Q50 73 69 66L68 71Q50 78 32 71Z')


def cat(i,k,a):
    tiger=i==2629
    coat,sun=('EE761E','FFB84F') if tiger else ('E89C3E','FFD164')
    z=layers(('653344','M33 53C6 66 8 38 3 28C-1 16 10 5 19 14Q23 19 19 21Q11 14 10 23C17 43 12 57 33 42Z'),
    (coat,'M31 51C8 63 10 37 5 27Q2 12 14 14Q5 16 10 31Q12 58 30 44Z'),
    ('311F31','M4 20Q5 10 15 13Q23 15 20 21Q18 23 14 18Q10 17 10 21Z M4 27L11 25L12 30L6 32Z M8 38L14 37L15 41L9 43Z M12 49L16 45L21 48L17 53Z'),
    ('9A4A26','M28 52Q46 46 49 67L45 80Q55 83 52 89H36Q33 84 36 73Q25 68 28 52Z M66 52L77 50Q74 66 82 79Q91 79 91 87L76 88L64 70Z'),
    ('683036','M18 60C15 30 40 36 56 39L72 30L78 51Q76 63 69 67L64 83C76 82 77 94 69 94H54Q50 93 52 84L52 65L40 63Q36 73 25 80Q23 84 30 86Q35 94 25 94H13Q6 92 11 82Z'),
    (coat,'M20 58C17 33 38 38 54 41L71 32L76 51L66 66L61 84Q70 83 71 91H54L55 63L39 61Q33 75 23 78Q20 85 29 89Q29 94 12 91L13 82Z'),
    (sun,'M21 57Q19 37 48 41Q25 42 21 57Z M34 46Q50 40 65 50L60 57Z'),
    ('FFF2D8','M36 58Q50 62 65 54Q59 70 36 58Z M14 90Q16 84 22 86Q30 86 29 91H14Z M55 91Q55 85 62 85Q71 85 71 91Z'),
    ('552D34','M20 91L22 87L22 91Z M25 91L26 88L27 91Z M61 92L62 87L63 92Z M67 92L67 88L69 92Z'))
    if tiger:
        z+=P('301E30','M21 48Q24 42 30 41L36 54Z M35 39H42L44 51Z M48 40L55 40L51 53Z M20 56L31 57L20 62Z M17 68L27 68L18 73Z M53 65L64 67L54 70Z M53 75L60 76L53 80Z')
        z+=T(a[35:52],51,51,.93)
    else:
        for x,y,r in [(27,47,3),(37,43,3.8),(46,50,3.5),(24,59,3),(34,55,2.4),(56,55,3),(58,67,2.5),(56,77,2),(18,73,2.2)]:
            z+=D('432334',x,y,r)+D('CF712C',x+.6,y+.4,.57*r)
        z+=T(a[63:84],55,54,.9,-7)
    return z
change(2629,2629,'Tigre con zarpas claras, dedos separados y rayas adaptadas al lomo')(cat)
change(2630,2630,'Leopardo con rosetas irregulares, cabeza ladeada y patas en dos planos')(cat)
@change(2706,2706,'Dragón ondulante con espinas separadas, vientre estriado y garras en dos planos')
def dragon(i,k,a):
    return layers(('BD4525','M14 79L15 66L20 69L19 57L12 44L24 45L19 30L32 35L33 23L42 34L52 30L54 43L63 41L60 53L70 56L64 64L54 58Q35 18 22 68Z M80 56L92 48L85 65L94 64L72 78Z'),
    ('166453','M1 70Q14 91 20 53C23 29 47 29 56 54Q69 78 71 45L87 41C91 87 56 94 40 61Q34 47 31 65Q22 98 1 70Z'),
    ('29B578','M4 75Q18 87 22 53C26 30 47 33 55 55Q71 81 73 43L85 42C87 83 58 93 41 59Q34 45 29 64Q23 91 4 75Z'),
    ('F3D568','M7 79Q25 89 29 58Q34 43 43 57Q64 94 84 62Q69 100 39 61Q33 51 31 65Q23 93 7 79Z'),
    ('116A59','M28 52L14 52L8 62L13 60L15 67L21 58L32 59Z M54 70L50 84L38 87L33 95L42 91L40 96L56 93L65 75Z M78 70Q79 80 84 82L95 76L92 82L97 83L89 87Q79 95 69 77Z'),
    ('85E26F','M28 53L15 53L11 59L20 56L32 58Z M56 71L51 86L41 88L37 92L53 90L63 76Z M26 48Q38 25 53 53Q37 34 26 48Z'),
    ('BA8434','M33 53L35 48L36 54Z M42 56L44 63L41 61Z M50 66L49 71L47 67Z M58 72L57 78L55 76Z M66 74L67 81L64 80Z M74 71L78 76L75 76Z'))+a[35:]
@change(2713,2713,'Foca con aleta lobulada, cola bifurcada, manchas en el lomo y bigotes curvos')
def seal(i,k,a):
    return P('475B7C','M26 66Q4 56 2 65L9 71Q-3 83 3 89Q16 87 24 72Z')+a[13:16]+layers(('637DA4','M46 55Q44 67 29 80C20 89 34 94 45 84Q55 75 55 61Z'),
    ('A7C6DD','M5 66Q14 63 19 68Z M6 84L14 73L11 81Z M31 83Q44 74 47 63Q44 76 31 83Z'))+sum((D('657FA8',x,y,r,r*.75) for x,y,r in [(31,64,3),(42,58,2),(36,60,1.8),(48,51,2),(25,67,1.5)]),[])+a[17:25]+P('273551','M63 37Q39 35 41 38L62 39Z M64 40Q47 42 44 48L65 42Z M82 36Q95 32 100 36L83 38Z M83 39Q97 40 99 45L82 41Z M72 36Q75 41 80 40Q79 44 73 41Q69 44 66 40Q72 42 72 36Z')
@change(2732,2732,'Abeja de perfil con dos alas nervadas, patas articuladas y pelusa en el tórax')
def bee(i,k,a):
    z=layers(('433042','M32 58L36 73L20 84L29 84L41 74L39 64Z M43 60L54 76L48 87L56 84L61 74L54 61Z M58 62L70 78L68 85L76 81L78 75L66 60Z M77 53L100 61L78 64Z'),
    ('39779A','M44 48C-9 5 61 -7 53 31C75 -10 107 34 53 49Z'),
    ('ACF0FC','M45 45C-1 3 58 0 49 38L51 44Q65 7 81 20Q93 32 54 46Z'),
    ('FFFFFF','M37 33C22 8 41 10 45 22Q35 17 37 33Z M64 28Q76 16 80 25Z'),
    ('6BB9D9','M46 42L38 23L45 34Z M57 42L78 27L68 38Z'))
    return z+D('382638',57,55,34,21)+D('FFBE26',56,54,32,19)+P('402538','M43 37Q58 54 43 72L53 75Q66 55 53 34Z M64 34Q77 52 65 74L76 71Q88 51 74 37Z')+P('FFF39E','M50 38Q68 33 77 45L60 41Z')+D('79432D',37,51,14,18)+P('FFA227','M24 41L24 35L31 37L34 31L37 35L45 32L43 38L50 41L45 44L49 48L43 51Z')+P('422337','M18 46C14 26 0 37 6 24Q11 19 20 41L26 21L31 22L24 44Z')+D('332336',19,55,17,16)+D('FFC549',18,56,15,13)+D('302232',14,54,6.6,8)+D('FFFFFF',12,51,2.4)+D('B16332',25,62,3,1.8)


@change(2785,2785,'Melocotón con dos lóbulos, surco curvado, tallo y hojas con nervaduras')
def peach(i,k,a):
    return layers(('8C3D39','M46 26L37 5L43 3L52 22Z'),
    ('176949','M47 25Q65 -2 96 10Q83 34 47 27Z M45 29Q17 35 6 13Q29 5 45 29Z'),
    ('68B833','M49 25Q67 1 94 10Q67 13 49 25Z M8 13Q28 9 44 26Z'),
    ('C3EC60','M52 24L72 14L64 20Z M12 14L37 23L21 19Z'),
    ('AE3445','M48 27C99 0 116 74 50 97C-11 84 -12 4 48 27Z'),
    ('F65856','M47 29C96 4 110 70 50 94C-8 81 -9 8 47 29Z'),
    ('FF8F68','M48 30C2 4 -9 68 48 91C33 78 69 57 48 30Z'),
    ('FFB667','M51 30C81 12 96 39 88 60Q77 36 58 59Q63 44 51 30Z'),
    ('DD3D47','M46 28C65 40 56 70 46 86Q71 49 55 27Z'),
    ('FFE3A1','M13 46Q16 28 35 32Q24 33 16 48Z M59 30Q75 25 81 36Z'))
@change(2813,2813,'Pan de molde con rebanadas marcadas, costra tostada y miga irregular')
def bread(i,k,a):
    return a[:17]+layers(('AA5223','M44 11Q87 13 75 45V82L72 85V45Q83 15 44 11Z M58 10Q94 11 80 43V78L78 79V42Q92 13 58 10Z'),
    ('FFD67E','M47 11Q80 13 75 36Q77 13 47 11Z M60 10Q89 12 84 33Q86 13 60 10Z M76 48L78 46V75L76 77Z M15 78H62L58 82H20Z'))+sum((D('E9B974',x,y,r,.74*r)+D('FFE3A6',x,y+.6,.75*r,.5*r) for x,y,r in [(21,35,3.8),(38,29,2.4),(55,39,3),(37,46,3),(27,60,2.8),(54,69,2),(22,74,1.7),(32,34,1.5),(48,57,3.8),(22,51,2)]),[])+P('FFF8D6','M14 37Q16 20 41 22Q20 23 14 37Z')
@change(2872,2872,'Tarta de cerezas con trenzado de masa, fruta a la vista y molde acanalado')
def pie(i,k,a):
    z=layers(('485577','M4 47L95 47L82 81Q49 97 17 81Z'),('A0B1C6','M8 53L91 53L81 78Q49 92 19 79Z'),('647DA1','M15 61L20 64L26 81L21 79Z M30 65L35 68L38 83L34 82Z M47 71H53L52 85H48Z M64 68H70L66 82L62 83Z M81 61H87L80 78L75 81Z'))
    z+=D('A04D1C',50,47,48,29)+D('F2A039',50,44,48,28)+D('9F1638',50,44,41,23)
    for x,y in [(23,46),(39,34),(49,53),(54,30),(72,47),(65,59),(26,54)]:z+=D('E12D48',x,y,7,5)+D('FF8590',x-2,y-2,2,1.3)
    z+=P('FFBA4C','M12 41L18 36L55 65L46 67Z M28 26L35 23L81 58L75 62Z M54 23L63 21L90 41L89 49Z')
    z+=P('FFDF83','M14 54L50 22L58 23L22 58Z M35 63L71 27L78 30L45 66Z M62 65L86 39L90 44L73 63Z')
    for c,dx,dy,w,h in [('DD7C21',0,0,6,4.7),('FFB642',0,-1,5.9,4),('FFE3A0',-1.6,-2,2.5,1.4)]:
        for n in range(24):
            t=n*pi/12;x=50+43*cos(t);y=44+25*sin(t)
            z+=D(c,x+dx,y+dy,w,h)
    return z
@change(2884,2884,'Botella de espumoso con corcho en vuelo, espuma y gotas en arco')
def fizz(i,k,a):
    z=layers(('0F4139','M38 20H62V42C62 51 76 48 76 67V99Q72 105 24 99V67C24 50 38 51 38 42Z'),
    ('157850','M40 23H52V47Q31 54 34 97H27V65Q27 56 40 46Z'),
    ('FFF5D9','M25 67Q50 72 75 67V89Q50 94 25 89Z'),
    ('E79627','M38 24H62L64 44L50 53L36 44Z M25 67H75V70H25Z M25 87H75V89H25Z'),
    ('FFDD65','M38 27H49V47L38 42Z M35 23H65V30H35Z'),
    ('F6FFE0','M41 24Q37 17 29 18Q38 11 47 20Q42 2 38 1Q53 -1 52 17Q58 6 70 12Q58 17 59 24Z'),
    ('9FE3B3','M29 66Q32 51 40 55L35 66Z M29 93H35L31 98Z'))+D('CF3043',50,79,9)+star('FFCE5A',50,79,6,5)
    z=T(z,41,54,.9,28)
    z+=T(B('AD5825',44,42,12,17,3)+B('FDA952',41,39,18,9,3)+B('FFE799',43,40,9,3,1),78,11,.95,48)
    return z+sum((D('E5A433',x,y,r)+D('FFF6B7',x,y-.5,.7*r) for x,y,r in [(37,15,3),(61,6,2.5),(70,33,3),(77,39,2),(46,28,2)]),[])
@change(3154,3155,'Costuras dobles con puntadas que giran con la superficie de la pelota')
def ball(i,k,a):
    yellow=i==3155
    rim,mid,lit=('8A982F','C2E238','EEFB70') if yellow else ('7E91AD','D3E1F4','FFFEF8')
    z=D(rim,50,51,46)+D(mid,50,49,45)+D(lit,46,44,39)
    seam=P('B7203D','M20 17Q50 50 20 83L18 81Q46 50 18 19Z')
    for n in range(11):
        t=n/10;y=21+58*t;x=34-11.4*(1-2*t)**2
        seam+=T(P('BA2039','M44 46L50 49L56 46L56 49L50 52L44 49Z')+P('FE624D','M44 46L50 48L56 46L50 50Z'),x,y,.85,72*t-36)
    seam.sort(key=lambda layer:layer[0])
    return z+T(seam+T(seam,angle=180),50,50,1,25 if not yellow else -24)
@change(3174,3174,'Caña flexionada y sedal unido a la boca del pez, con aletas y escamas')
def fish(i,k,a):
    return redo(a[16:27],0,'M10 73Q25 6 92 10V48L90 50V13Q30 12 16 78Z')+T(layers(
    ('165574','M51 52L64 62Q78 48 94 57C98 69 89 87 69 76L57 85L60 74L49 77L57 68Z'),
    ('0A9FA8','M54 56L64 65Q77 51 92 58Q92 81 69 74L61 81L64 70L54 74L60 68Z'),
    ('86ECF2','M65 70Q83 76 93 58Q90 83 65 70Z'),
    ('FFA22C','M67 60L71 50L83 54Z M82 76L73 86L75 76Z M77 66L67 65L70 70Z'),
    ('106B7B','M79 57Q77 68 87 68Q78 70 77 58Z M73 60Q71 64 76 63L73 65Z'))+D('112B47',86,61,3.7)+D('FFFFFF',87,60,1.3),49,53,.98,-16)
@change(3429,3429,'Escalera de madera con peldaños encastrados, espigas y sombra lateral')
def ladder(i,k,a):
    z=[]
    for x in [25,75]:
        z+=B('683B33',x-5,4,11,94,4)+B('BF6E34',x-5,3,8,92,3)+B('FFBC68',x-5,4,3,89,1.5)
    for y in range(17,92,17):
        z+=B('74402F',25,y,50,7,1)+B('DA8949',24,y,51,5,1)+B('FFE0A6',25,y,50,2,1)
        for x in [24,74]:z+=D('71352A',x,y+3,2.2)
    return T(z,50,49,.97,19)

