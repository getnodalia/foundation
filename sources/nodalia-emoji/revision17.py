# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R17. Anatomy, actions, pictograms and emblems."""
import revision16 as prev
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

    return a if ident(k) in edits else prev.extra(k,a)

def flat_master(k,a):
    i=ident(k)
    if i not in edits or 715<=i<=2566:return prev.flat_master(k,a)
    return a
def twin(a):return a+T(a,mirror=True)
ink='392031'


def paths(a,j,*ds):
    z=a.copy()
    for n,d in enumerate(ds,j):
        c,_,t=a[n]
        z[n]=c,d,t
    return z


def relief():
    return twin(P(ink,'M16 31 Q29 29 36 20Q39 18 39 22Q35 33 17 34Q14 34 16 31Z'))

@change(28,28,'La mirada se abre en diagonal opuesta sin tocar los bordes de los ojos')
def zany(i,k,a):
    return a[:21]+D(ink,33,49,7)+a[22:23]+D(ink,69,37,5)+D('FFFFFF',30.6,46,2.4)+D('FFFFFF',67.5,35.5,1.7)+a[26:]

@change(38,38,'Corredera con ojal y lengüeta metálica unida al último diente')
def zip_lips(i,k,a):
    return a[:40]+layers(('273750','M74 71Q79 67 83 70L93 81Q95 84 91 87L84 91Q81 92 79 88L73 76Q72 73 74 71Z'),
      ('BBCFE0','M76 73L81 71L91 83L82 89L75 76Z'),('4B5D78','M80 82L86 78L89 83L82 87Z'),('FDFDF9','M76 73Q83 68 87 79L81 73L77 76Z'))

@change(49,49,'Cejas de alivio y soplo que se ensancha desde los labios')
def exhale(i,k,a):
    return a[:17]+relief()+D('672136',47,67,6,7)+layers(
       ('95B7D9','M50 68Q60 69 66 64Q78 58 84 69C99 67 100 87 88 89C82 98 70 94 68 88Q58 88 59 78Z'),
       ('DFEFFF','M50 68Q61 70 66 65Q77 59 84 70C97 68 99 84 87 87Q79 97 69 86Q60 86 60 77Z'),
       ('FFFFFF','M50 68Q61 70 66 65Q78 58 84 71Q96 69 95 81Q91 74 83 78Q77 68 70 75Q67 70 62 73Z'))

@change(61,61,'Termómetro inclinado hacia la sien con capilar, escala y boquilla sujeta en la comisura')
def fever(i,k,a):
    return a[:19]+layers((ink,'M31 74Q42 63 58 69L59 74Q46 69 32 77Q29 78 31 74Z'),
       ('46546E','M52 71L84 39C92 32 103 43 95 51L60 76Q50 81 52 71Z'),
       ('BAD7EA','M53 72L86 40C92 35 100 44 94 50L59 75Q52 78 53 72Z'),
       ('FBFEFF','M54 72L86 40Q93 35 95 45L61 71Z'),('EB3143','M59 71L80 52L83 55L61 73Z'),
       ('587996','M65 63L63 61L65 59L67 61Z M70 58L68 56L70 54L72 56Z M75 53L73 51L75 49L77 51Z M80 48L78 46L80 44L82 46Z'))
@change(66,66,'Expresión de sofoco con cejas tensas, lengua caída y sudor en la mejilla')
def overheated(i,k,a):
    return a[:17]+relief()+twin(D(ink,32,42,5,7))+layers(
      ('602133','M29 64C27 49 73 49 71 64Q69 78 50 78Q31 78 29 64Z'),
      ('A72A44','M32 63Q49 56 68 63L65 71Q50 81 35 71Z'),
      ('F74769','M35 64Q50 60 65 64L64 78C63 95 37 95 36 78Z'),
      ('FF7991','M36 66Q37 90 55 88Q39 93 37 78Z'),('C32B50','M48 64L52 64L50 78Z'))+at(a[-3:],-15,84,1,1.13)
@change(93,93,'Gota desplazada a la mejilla para dejar limpia la esclerótica')
def nervous(i,k,a):
    return a[:-3]+at(a[-3:],56,88,1.15,1.28)
@change(98,98,'Mueca de frustración con labio quebrado y comisuras tensas')
def wincing(i,k,a):
    return a[:25]+P(ink,'M27 72L36 62Q39 59 42 62L50 68L58 62Q61 59 64 62L73 72Q76 77 70 76L61 69L53 75Q50 78 47 75L39 69L30 76Q24 77 27 72Z')
@change(99,99,'Cejas elevadas y boca recogida para expresar esfuerzo sostenido')
def straining(i,k,a):
    return a[:25]+at(relief(),50,45)+P(ink,'M35 74Q50 53 65 74Q67 78 63 77Q50 69 37 77Q33 78 35 74Z')
@change(108,108,'Banda de censura más expresiva con almohadilla, exclamación y destello')
def swearing(i,k,a):
    return a[:23]+P('FBFCFF','M24 62H28L25 81H21Z M32 62H36L33 81H29Z M19 66H38V69H19Z M18 74H37V77H18Z M44 61H51L49 74H46Z')+D('FFFFFF',47.5,79,2.8)+star('FFCE58',68,71,11,6)
@change(119,119,'Alienígena de píxeles con planos de luz violeta, sombra y pupilas separadas')
def invader(i,k,a):
    p='M5 41H15V31H25V21H15V11H25V21H35V31H65V21H75V11H85V21H75V31H85V41H95V81H85V61H75V81H65V91H55V81H65V71H35V81H45V91H35V81H25V61H15V81H5Z'
    return at(P('452579',p),50,53)+P('9250DD',p)+P('C48CFF','M15 31H85V36H15Z M5 41H15V45H5Z M85 41H95V45H85Z M25 51H75V59H25Z M15 11H25V15H15Z M75 11H85V15H75Z')+twin(P('331D60','M24 40H36V54H24Z')+P('E9F9FF','M25 40H30V46H25Z'))+P('6C35B8','M35 66H65V71H35Z M5 76H15V81H5Z M85 76H95V81H85Z')
@change(162,162,'Estallido irregular con núcleo blanco y puntas desplazadas')
def burst(i,k,a):
    return layers(('DF3047','M7 12L37 30L42 2L58 26L86 8L76 35L99 42L75 57L95 78L64 72L60 99L44 77L15 91L26 64L1 56L23 43Z'),('FF8B22','M20 24L41 36L44 14L56 35L75 21L69 41L91 44L68 54L82 71L60 65L58 87L46 69L26 81L34 60L11 55L33 47Z'))+star('FFDE4B',50,51,31,9,.51)+star('FFFBE1',50,51,23,7,.38)
@change(163,163,'Estrella en órbita con estela oblicua, retorno fino y luz en el vértice')
def dizzy(i,k,a):
    z=a[:1]+layers(('DB7817','M24 8L35 25L54 22L42 38L50 57L29 51L14 65L14 43L-1 32L18 28Z'),('FFC73A','M24 6L35 23L54 20L42 35L50 53L29 47L14 61L14 39L-1 28L18 25Z'),('FFEE87','M24 6L35 23L54 20L28 34L14 61L14 39L-1 28L18 25Z'))
    return P('EC9120','M31 22C60 15 105 53 88 78C73 100 10 69 4 41Q9 55 31 65C100 97 85 34 31 22Z')+P('FFCD49','M33 21C61 16 104 54 86 76Q80 82 69 81C102 68 65 28 33 21Z')+at(z[1:],51,49,.97)


@change(245,250,'Índice arqueado que toca el pulgar solo por la punta y deja aire entre las falanges')
def pinch(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M11 70Q22 59 30 39L44 11Q50 2 56 7Q63 3 68 13Q75 10 80 22Q89 22 90 40C95 62 76 77 57 84Q48 87 36 96C29 102 9 80 11 70Z M56 21L50 44Q46 56 57 52L63 47Q64 33 56 21Z'),
      (s,'M14 71L45 14Q51 5 56 10Q62 5 67 16Q73 11 79 25Q89 22 88 43C90 68 54 81 34 94Q22 89 14 71Z M55 18L47 45Q45 57 57 54L66 48Q67 32 55 18Z'),
      (m,'M59 13Q69 23 67 42L67 49L50 62L34 82L55 80Q86 68 86 41Q85 24 79 28L77 44Q78 16 69 17L72 32Z M24 65L40 34L38 64Z'))
    return z+paths(a,3,'M55 11Q61 5 66 16Q76 40 71 50L54 64L66 48Q70 31 55 11Z M69 15C78 13 83 44 76 53Q77 29 69 15Z M80 25C89 22 91 45 84 54Q87 39 80 25Z',
      'M68 14Q79 43 71 52L57 65Q74 53 73 38Q72 23 68 14Z M78 23Q87 44 77 56Q84 39 78 23Z')[3:]
@change(463,468,'Puño cerrado de perfil, pulgar que cruza los dedos y masa del bíceps separada del antebrazo')
def flexed(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return layers((e,'M5 81Q4 74 9 54L16 32Q8 23 15 13L23 5Q28 1 36 4L51 11Q56 14 53 20Q55 25 50 28Q50 35 42 36L31 35L37 54C61 23 97 38 98 75C97 98 50 91 25 95Q9 96 5 81Z'),
      (s,'M7 79L18 31Q7 19 25 7Q30 3 49 12Q54 15 51 20Q54 24 48 26Q47 37 29 32Q27 41 37 58C56 27 94 38 96 76Q96 88 71 90L21 92Q8 90 7 79Z'),
      (b,'M10 73L20 30Q11 19 24 10Q29 4 38 9L49 14Q53 18 47 20L34 17L29 21L40 21L49 22Q52 26 45 26H34Q39 29 46 28Q46 35 30 30L26 28Q25 47 37 62C58 32 89 39 94 68Q78 54 62 69Q45 80 31 62Q37 81 59 75L79 69Q90 68 91 79Q78 86 55 84L20 87Q10 84 10 73Z'),
      (m,'M17 25L28 16Q32 12 38 16L45 20Q35 16 29 27L23 31Z M21 82Q42 86 60 79Q26 89 21 82Z'),
      (s,'M19 30Q21 23 27 21L32 16Q36 13 41 17L46 20Q47 26 40 25L36 24Q30 34 19 30Z'),
      (b,'M19 28L27 19Q33 12 38 16L45 20Q46 25 39 22L35 21Q30 32 19 28Z'),
      (h,'M18 40Q18 69 25 81Q8 76 18 40Z M48 59C56 44 75 40 84 54Q71 46 63 55Q50 68 48 59Z M17 19Q23 3 35 9Q24 10 17 19Z M24 23Q34 10 40 19Q33 16 24 23Z'),
      (w,'M51 56Q59 45 70 47Q60 47 51 56Z M13 66L17 51L14 70Z'))

@change(477,482,'Planta continua con cinco dedos de longitudes distintas y arco interior despejado')
def foot(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return layers((e,'M39 85C36 61 19 52 19 29Q20 21 27 22Q30 14 38 16Q42 8 50 12Q54 4 64 10C76 -3 90 13 81 27C85 49 66 55 68 72C77 101 42 105 39 85Z'),
     (s,'M41 84C39 60 21 50 21 29Q22 21 29 25Q29 15 39 19Q41 10 51 15Q55 7 65 13C72 -2 89 14 79 26C83 46 65 54 65 72C75 98 46 103 41 84Z'),
     (b,'M42 81Q40 65 30 50L23 34Q28 37 33 31Q39 33 44 26Q51 27 56 22Q61 24 66 20Q71 28 79 24Q84 39 65 52Q49 59 49 70Q54 60 64 58Q60 66 66 80Q68 91 55 93Q43 93 42 81Z M22 29C21 22 30 22 30 28C31 34 24 36 22 29Z M30 23C29 16 39 17 40 23C41 29 32 32 30 23Z M41 19C40 11 51 12 51 18C52 26 42 28 41 19Z M52 15C52 8 64 7 64 15C64 23 53 24 52 15Z M66 15C65 2 82 2 82 15C82 26 66 25 66 15Z'),
     (h,'M28 37C44 37 66 15 77 30Q82 42 57 48Q36 56 28 37Z M44 81C44 69 60 66 64 78Q51 74 44 81Z M69 14Q70 3 79 11Q71 10 69 14Z M32 24Q32 17 37 21Z M44 18Q44 13 49 16Z M55 15Q55 10 61 13Z'))
@change(489,494,'Molde del audífono con entrada al canal, tubo translúcido y dos micrófonos')
def aid(i,k,a):
    return a[:16]+D('226885',55,64,5.5)+D('6BCDCF',55,64,3.8)+D('E6FFFF',54,63,1.3)+D('17455A',28,46,1.3)+D('E3FFFF',22,42,1.2)

@change(508,508,'Lengua con borde inferior redondeado, pliegue corto y reflejo húmedo')
def tongue(i,k,a):
    return layers(('5B1D36','M5 25C28 35 72 35 95 25Q92 82 50 85Q8 82 5 25Z'),
       ('9C2545','M9 34Q48 51 91 34Q83 81 50 81Q17 81 9 34Z'),
       ('CA385A','M12 52Q15 35 50 43Q84 35 88 51C91 72 73 95 50 95C26 95 10 72 12 52Z'),
       ('F25A7A','M13 53Q17 37 49 44Q82 37 85 51C86 74 72 90 50 90C29 90 13 73 13 53Z'),
       ('FF8196','M18 54Q22 41 46 45L50 62L54 45Q73 38 82 51Q76 48 63 54Q53 69 50 78Q43 56 18 54Z'),
       ('C23154','M43 43Q50 44 57 43Q51 45 50 64Q49 46 43 43Z'),('FFD0D1','M19 53Q21 46 35 46Q23 49 19 53Z M62 45Q78 41 82 53L76 49Z M30 79Q40 84 51 84Q41 90 30 79Z'))

@change(679,696,'Comisuras recogidas y cejas dirigidas hacia arriba sin tapar la nariz')
def frowning(i,k,a):
    return a[:-1]+P(ink,'M40 67Q50 55 60 67Q61 70 58 69Q50 64 42 69Q39 70 40 67Z')
@change(895,912,'Suma de tiza con más margen respecto al pulgar y un uno con pie propio')
def blackboard(i,k,a):
    return [(c,'M16 45Q25 28 35 40Q41 44 34 51L22 60H38V65H15V60L30 45Q27 39 20 48Z M42 48H50V39H55V48H64V53H55V62H50V53H42Z M66 43L74 36H79V60H85V65H67V60H74V44L69 48Z' if p.startswith('M18 45Q28 29') else p,t) for c,p,t in a]
@change(1075,1092,'Pincel con virola, cerdas manchadas de pintura y mango que pasa detrás de la paleta')
def painting(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M62 88L83'))
    return paths(a,j,'M63 84L81 44L88 47L68 90Z','M77 53L82 42L90 46L84 57Z M82 46L89 49L85 52Z','M80 44C77 36 91 33 93 23Q100 44 89 48Z','M81 41Q91 32 93 25Q95 37 90 41L87 38Z')
@change(2093,2170,'Agarres de lucha con hombros separados, codos bajos, dedos curvados y manos sobre las solapas')
def grappling(i,k,a):
    return paths(a,len(a)-7,
       'M70 45Q83 40 77 56Q71 70 62 65L39 53C29 56 24 50 30 44Q35 39 43 47L61 54Z',
       'M70 47Q80 41 75 56Q69 66 62 63L39 51Q30 54 30 48Q35 40 43 49L62 56Z',
       'M32 46Q36 43 43 49L37 47Z M66 52Q71 45 74 47L70 48Z',
       'M24 46Q30 41 35 50L39 56L55 48Q60 41 68 43C75 47 71 55 62 55L44 67Q36 72 29 65L22 55Q20 49 24 46Z',
       'M26 47Q31 44 34 53L38 59L56 49Q61 42 67 45C72 47 68 54 61 53L42 65Q35 69 29 61L24 54Q22 49 26 47Z',
       'M30 61Q36 65 42 62L55 55L42 66Q35 69 30 61Z M57 50Q64 44 69 48L63 47Z M62 51L70 48L69 50Z M63 53L69 51L67 53Z M36 60L38 56L41 58Z',
       'M25 53Q23 44 30 48Q26 48 25 53Z M40 59Q57 49 64 45Q53 55 40 59Z')
@change(2463,2566,'Corazón más ancho con dos lóbulos suaves y punta separada del pelo de la pareja')
def couples(i,k,a):
    return a[:-4]+at(a[-4:],50,15.5,1.17,.9,50,17)


@change(1357,1362,'Barba rizada con mechones en la mandíbula y bigote en dos arcos')
def santa(i,k,a):
    return paths(a,len(a)-6,
       'M11 49Q17 62 35 62L60 62Q78 61 84 47Q88 58 82 66Q85 79 75 82Q73 93 60 93Q48 103 36 94Q22 93 20 83Q11 81 13 68Q8 62 11 49Z',
       'M12 49Q18 61 33 63L65 62Q78 59 83 48Q85 65 77 69L81 67Q82 77 71 80L75 76Q73 89 58 90L61 86Q48 99 37 89Q24 89 22 78Q17 78 15 68L21 71Q13 66 12 49Z',
       'M36 70Q48 65 60 70Q47 85 36 70Z',
       'M16 65Q23 66 33 59Q42 54 48 60Q55 54 63 59Q74 66 80 65Q69 81 48 67Q25 80 16 65Z',
       'M16 62C29 68 33 48 48 58C62 48 68 68 80 62Q68 77 48 64Q28 76 16 62Z')
@change(1447,1464,'Sonrisa oscura más abierta y dos colmillos afilados con base curva')
def vampire(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M36 50Q50 54'))
    return paths(a,j,'M34 49Q49 54 66 49Q51 69 34 49Z','M38 51Q41 52 46 52L43 61Z M54 52L62 51L57 61Z')
@change(1797,1802,'Silueta en levitación más esbelta y reflejos en las gafas de sol')
def floating(i,k,a):
    return a[:1]+at(a[1:14],50,50,.81,1)+a[14:]+P('ACD8F4','M38 18H46L40 21Z M53 18H61L56 21Z')
@change(2057,2074,'Pista de montaña con una segunda cota de roca tras la rueda trasera')
def trail(i,k,a):
    return paths(a,0,'M1 94L10 86L24 88L37 82L54 89L64 84L70 70L82 26L98 64L99 93Q52 100 1 94Z',
       'M5 93L13 88L26 90L38 85L53 91L65 86L82 31L87 50L83 47L95 81L96 92L70 93Z',
       'M18 93L23 90L28 93Z M36 91L41 88L47 92Z M67 91L72 89L77 92Z M75 57L82 32L82 41L85 48L81 46Z')

@change(2631,2631,'Cabeza de caballo en tres cuartos con testuz larga, ollar, crin y orejas separadas')
def horse(i,k,a):
    z=layers(('492839','M57 94Q61 75 49 59L38 74Q23 90 9 78C0 71 6 59 17 50L31 31L28 8Q39 9 46 18L57 15L65 3Q73 9 72 22Q91 32 96 53L88 49Q98 67 95 80L87 75L89 91Z'),
     ('7D4035','M58 90Q62 75 48 55L39 66L19 52L33 33L31 12L45 22L57 18Q71 29 81 50L78 47Q88 68 78 89Z'),
     ('B4623C','M19 54L34 31Q49 16 60 25L54 29Q66 39 69 64L74 79L60 88Q64 72 51 58Q67 54 58 42Q58 55 43 53L35 68Z'),
     ('E49A56','M27 44Q39 22 53 24Q37 29 34 44Z M53 38Q68 39 56 52Q61 45 53 38Z'),
     ('FAD1A0','M11 59L24 46L41 26L46 28L27 57Q42 61 35 71Q23 85 10 76Q4 69 11 59Z'),
     ('442336','M28 34Q38 16 60 17L65 5L70 25Q86 27 91 47L79 38Q95 53 93 73L84 64L86 87L78 89Q79 55 60 32Q53 23 43 30Q46 25 48 24Z'),
     ('995961','M46 22Q57 16 65 26Q57 22 46 22Z M67 32Q82 33 89 45Z M72 42Q86 50 89 61Z'),
     ('743A3C','M8 70Q18 75 27 71Q19 79 8 72Z M32 14L41 21L34 26Z'))
    return z+D('5A3036',16,64,3,4)+D('341F2B',41,39,5.3,6.1)+D('FFFFFF',39.4,36.8,1.8)
@change(2646,2646,'Hocico con tabique más estrecho, aletas nasales y luz en el borde')
def snout(i,k,a):
    z=D('9C3855',50,51,46,34)+D('F17A92',50,49,44,32)+D('FFA0AD',50,45,43,27)
    return z+twin(D('D85678',32,50,12.5,17)+D('651F3C',32,48,11,15)+P('A33957','M22 52Q32 61 42 51Q33 74 22 52Z')+P('FFD2CD','M12 45Q17 21 42 24Q20 28 12 45Z'))
@change(2655,2655,'Pelaje largo en dos planos con mechones que cubren las patas del mamut')
def mammoth(i,k,a):
    return a+layers(('663633','M42 34Q50 49 56 42L59 52L64 42L73 56L75 43L84 52L81 37Q93 51 87 69L81 62L79 69L69 63L62 72L55 64L51 70L44 62Z'),('975031','M44 34L54 49L52 37L61 51L62 36L74 51L75 40L84 53L84 60L77 55L75 63L64 54L63 63L56 55L52 63Z'))
@change(2680,2680,'Espolones y dedos oblicuos con tres plumas iridiscentes en la cola')
def rooster(i,k,a):
    return a[16:32]+a[48:]+P('E78924','M45 74L39 83L45 82L45 89L36 93L44 92L40 96L50 92L55 95L53 91L49 89L49 77Z M61 70L57 81L64 79L64 88L57 93L65 92L63 96L69 92L79 94L75 90L68 88L65 70Z')+P('43C3AE','M4 50Q10 19 39 40Q12 28 4 50Z M8 35Q20 13 41 35Q22 19 8 35Z')
@change(2701,2701,'Cocodrilo con vientre escamado, placas dorsales y patas con garras')
def gator(i,k,a):
    return a+layers(('87C749','M11 50L19 52L19 55Z M21 52L29 51L28 56Z M32 50L39 50L38 55Z M42 49L48 49L47 53Z'),
        ('133D39','M26 72L27 78L23 78L24 73Z M29 73L30 78H34L32 73Z M57 73L57 78L61 78L60 72Z M63 72L64 78H68L65 73Z'))+D('174131',89,48,1.6)
@change(2719,2719,'Espiral de concha con estrías sobre las vueltas y labio interior nacarado')
def shell(i,k,a):
    return a+P('DE794C','M14 39Q16 25 33 22Q19 28 16 43Z M21 52Q25 33 45 29Q26 38 24 54Z M31 60Q33 40 56 33Q38 43 34 63Z')+P('FFF4CD','M67 70Q83 68 87 48Q88 68 71 77Z M27 53L30 42L29 52Z')
@change(2727,2727,'Caracol con anillos concéntricos, pie musculoso y antenas terminadas en ojos')
def snail(i,k,a):
    return a+P('FAD283','M14 51Q22 21 48 26Q26 29 17 51Z M24 58Q39 72 58 56Q48 77 24 58Z')+P('407A41','M12 80Q36 88 65 79Q49 88 12 80Z')+D('FFFFFF',70,30,1.2)+D('FFFFFF',93,25,1.2)
@change(2734,2734,'Caparazón de mariquita con patas articuladas, antenas y reflejos curvos')
def lady(i,k,a):
    z=twin(P('24304A','M39 31Q36 12 24 10L24 6Q40 7 44 26Z M23 38L11 31L5 39L4 33L10 25L26 32Z M22 52L8 49L3 55L3 48L8 43L22 45Z M26 67L14 76L14 85L9 82L9 73L23 62Z'))
    z+=D('1C2138',50,26,23,20)+D('3D4A64',50,24,20,16)+twin(D('F3F4ED',40,14,3.6))+D('591632',50,56,36,39)+D('DD2146',50,54,34,37)+D('F94150',50,48,32,28)
    return z+P('2B2038','M48 18Q50 16 52 18V92H48Z')+twin(D('302036',31,40,6.5)+D('302036',26,60,5)+D('302036',37,76,6.2))+P('FFABA3','M21 45Q26 21 45 24Q29 28 21 45Z M59 24Q78 26 79 45Q72 31 59 24Z')
@change(2771,2771,'Sombrerillo con láminas radiales bajo el borde y volumen en el pie')
def cap(i,k,a):
    return a+P('CA836C','M17 56L39 61L26 60Z M61 61L80 56L74 59Z')+P('FFF6DF','M40 68L46 69L41 85Z')
@change(2785,2785,'Melocotón bilobulado con rubor, hendidura asimétrica y hoja veteada')
def peach(i,k,a):
    return a+layers(('E95155','M46 27Q68 38 49 75Q60 39 46 27Z M27 72Q46 91 63 80L50 92Z'),
       ('FFBE73','M54 31Q78 19 88 45Q71 30 59 38Z'),('FFF0AA','M15 50Q19 28 40 33Q24 34 15 50Z'))


@change(2798,2798,'Guindilla con tallo curvo, cáliz lobulado y reflejo que sigue la piel')
def pepper(i,k,a):
    return layers(('8C253B','M7 84C36 71 42 57 53 31Q68 6 84 23C99 37 81 66 54 77Q35 86 7 87Z'),
      ('EF3044','M13 84Q39 73 54 34Q66 13 83 25C98 46 62 81 13 84Z'),
      ('FF5952','M26 79Q45 67 56 34Q66 15 79 24Q65 26 60 41Q49 70 26 79Z'),
      ('205E44','M54 26Q60 15 76 18Q77 9 91 5Q97 7 94 12Q82 12 82 22Q91 26 90 38L81 29L72 33L69 25Z'),
      ('68B542','M60 22Q68 18 77 21Q80 11 91 8Q79 15 79 24L70 22Z'),
      ('FFF2BA','M45 64Q54 51 59 36Q64 27 68 33Q59 50 45 64Z'))
@change(2809,2809,'Raíz de jengibre con nudos redondeados, anillos y sección recién cortada')
def ginger(i,k,a):
    return layers(('90482B','M9 85Q1 73 17 64L29 55L16 43C6 29 24 16 34 29L43 40L42 15Q43 1 58 6Q66 8 64 26C92 5 106 40 77 47L66 54L78 69Q92 90 69 92Q59 93 47 67L27 85Q17 96 9 85Z'),
     ('D48643','M11 83Q5 73 22 63L34 55L17 39C10 30 26 22 33 32L44 45L45 14Q46 6 56 9Q64 11 61 32L76 23C92 15 99 37 80 43L62 53L77 72Q88 89 69 89L48 63L24 85Q16 91 11 83Z'),
     ('F3B960','M13 78L23 63L38 53L19 37Q16 24 31 33L44 49L47 13L60 13L57 38Q85 13 90 31L57 50Q64 65 77 76L69 85L48 59L26 78Z'),
     ('B36636','M29 61L39 66L35 60Z M34 58Q44 57 46 65Z M46 26L56 22L46 23Z M66 30L73 42L67 37Z M55 71L66 65L63 70Z M24 44L33 35L29 42Z'),
     ('FFEA98','M50 37Q48 17 51 18L57 15Z M32 52L20 35L35 46Z M61 39Q80 24 85 28Z'))+D('FFED9F',20,77,11,12)+D('FFBF52',20,77,8,9)+D('FFF5CA',52,13,9,6)+D('FFC451',52,13,6,4)
@change(2811,2811,'Seta marrón con sombrero carnoso y láminas en abanico')
def boletus(i,k,a):
    return a+P('E3AE71','M10 55L36 58L14 56Z M15 59L39 57L21 62Z M23 63L44 57L32 65Z M56 57L75 64L66 65Z M60 56L85 59L78 62Z')+P('EEE3BC','M38 69L44 66L39 85Z')
@change(2844,2844,'Mantequilla cortada en perspectiva, canto iluminado y reflejo en el platillo')
def butter(i,k,a):
    return D('597895',50,72,48,21)+D('CEE3ED',50,68,48,21)+D('87AAC9',50,67,39,16)+layers(
      ('C57822','M12 52L63 21L90 31V56L38 83L12 75Z'),
      ('FFBB36','M38 60L89 32V54L38 80Z'),('FFEC7E','M13 52L64 21L90 31L38 60Z'),
      ('FFF6A3','M13 52L38 60V81L13 74Z'),('D99025','M22 46L24 45L49 53V76H47V54Z'),
      ('FFDC48','M14 54L18 73L37 79L14 74Z'),('FFFFDA','M15 52L63 23L21 52L36 58Z'))
@change(2850,2850,'Arroz con granos irregulares en los dos planos del cuenco')
def rice(i,k,a):
    return a+P('BACCE4','M23 43Q29 36 31 44Z M34 26Q41 29 36 32Z M43 39Q50 34 52 41Z M59 24Q61 32 55 27Z M67 39Q74 31 75 37Z M75 43L82 44L78 47Z')+P('FFFFFF','M22 40Q26 31 31 40Z M30 36Q32 29 38 35Z M42 37Q45 29 52 38Z M58 37Q69 35 65 42Z M46 45Q53 42 55 48Z M66 34Q70 28 76 33Z')
@change(2875,2875,'Piruleta con vetas de caramelo, brillo curvo y palo cilíndrico')
def candy(i,k,a):
    return a+P('FFFBEB','M25 35Q32 10 60 13Q36 17 25 35Z M20 42Q22 37 25 40L22 47Z M50 23Q63 20 73 34Q63 24 50 23Z M12 92L32 70L32 73Z')+P('BF274D','M41 74Q73 84 88 47Q78 83 41 74Z')
@change(2899,2899,'Vajilla de porcelana con ala en relieve, tenedor de cuatro púas y hoja de cuchillo')
def dishes(i,k,a):
    z=D('536B89',50,50,32)+D('BBCFE0',50,49,31)+D('FAFDFE',50,48,30)+D('93AFC8',50,49,24)+D('D9E7F5',50,50,23)+D('F3F9FD',51,52,21)
    return z+layers(('485876','M2 14H4L5 35H7V14H9L10 35H12V14H14L15 35H17V14H19V36Q19 43 14 44L16 84Q11 91 6 84L8 44Q2 43 2 36Z M85 49Q84 16 97 12L98 84Q93 91 88 84L90 50Z'),
       ('BDCDDD','M3 36H18Q18 41 12 42L14 83H8L10 42Q4 42 3 36Z M87 47Q88 21 96 16V84H90L92 48Z'),
       ('FFFFFF','M9 79L11 51L11 80Z M89 42L94 22L91 42Z'))
@change(2904,2904,'Ánfora con dos bandas en greca, asas ahuecadas y esmalte en el cuello')
def amphora(i,k,a):
    return a+P('FFCB74','M31 49H69V52H31Z M35 65H65V67H35Z M34 30L40 23L40 31Z M22 22Q11 23 14 37Q7 22 22 22Z')+P('682F30','M39 32H61V34H39Z M42 74H58V77H42Z')
@change(2930,2930,'Casa abandonada con tablas cruzadas en puerta y ventana y tejas desplazadas')
def ruin(i,k,a):
    return a+layers(('583638','M18 60L38 57L39 85H18Z M56 44L78 46L77 63L55 62Z M15 42L32 26L32 31L20 44Z'),
     ('B36E43','M13 61L39 74L39 81L13 68Z M16 79L40 60L43 65L18 84Z M52 45L80 57L80 62L52 51Z M52 58L79 41L82 46L54 63Z'),
     ('F0B369','M16 79L41 60L42 62L17 81Z M55 57L80 41L80 43L54 60Z'))
@change(2944,2944,'Castillo japonés con basamento de sillares, saeteras y hastial de entrada')
def castle(i,k,a):
    z=layers(('526585','M21 71H79L84 89H16Z'),('8998B1','M22 72H36V78H20Z M38 72H48V78H38Z M17 86L20 80H30V86Z M32 80H47V86H32Z M62 72H78L80 78H62Z M72 80H80L82 86H72Z'),
      ('293552','M39 89V76Q49 66 61 76V89Z'),('A15A37','M42 89V77Q50 71 58 77V89H52V76H49V89Z'))
    return a+z
@change(3005,3005,'Silla eléctrica con tapicería turquesa y bastidor claro visible en fondo oscuro')
def wheels(i,k,a):
    table={'283': '475C7D','252':'344664','516':'869DB9','337':'1393A1','253':'20747D','819':'B1CCE4'}
    return [(table.get(c[:3],c),d,t) for c,d,t in a]+P('59D3DA','M72 16L74 16L72 45L70 49Z M37 50H66L65 52H37Z')
@change(3091,3091,'Sol con rayos biselados y corona de luz alrededor del disco')
def sunshine(i,k,a):
    return a+star('F69119',50,50,48,12,.51)+D('FFBB25',50,50,34)+D('FFDA39',49,48,31)+D('FFEB6A',46,44,26)+P('FFF8CD','M24 45Q28 21 54 24Q32 28 24 45Z')
@change(3138,3138,'Carpas japonesas con boca abierta y tres hileras de escamas')
def carp(i,k,a):
    z=P('FFFFFF','M35 21Q44 28 35 36Q41 28 35 21Z M44 20Q53 28 44 37Q50 28 44 20Z M54 23Q61 28 54 34Q58 27 54 23Z M63 24Q69 28 63 33Q66 28 63 24Z')
    return a+z+at(z,50,83)
@change(3141,3141,'Sobre rojo con el carácter 福 dibujado en oro y cierre bajo el pliegue')
def luck(i,k,a):
    return a[:5]+D('9E1929',50,49,26)+D('C5202C',50,48,24)+P('FFD670','M33 31L38 34L36 37L31 34Z M30 38H42L38 45L43 50L41 53L38 50V66H34V52L30 55L28 52Q34 48 36 42H30Z M44 31H65V34H44Z M46 36H64V45H46Z M49 39V42H61V39Z M44 47H66V65H44Z M47 50V54H53V50Z M56 50V54H63V50Z M47 57V62H53V57Z M56 57V62H63V57Z')
@change(3156,3156,'Balón de baloncesto con textura en los paneles y reflejo lateral')
def basket(i,k,a):
    return a+P('FFD076','M21 26Q33 10 47 13L47 17Q31 18 21 26Z M12 46Q13 35 19 29L15 46Z')+sum((D('CC6124',x,y,1.05) for x,y in [(34,27),(39,27),(36,31),(42,31),(39,35),(57,72),(61,75),(57,78),(62,80),(67,75)]),[])
@change(3419,3419,'Engranaje mecanizado con corona, seis taladros y cubo hueco')
def gear(i,k,a):
    z=a+D('5E7293',50,50,33)+D('ADC0D9',50,49,31)+D('DEEAF4',50,49,20)+D('435778',50,50,17)+D('E4EEF8',50,51,13)
    for j in range(6):
        x=50+25*cos(j*pi/3);y=50+25*sin(j*pi/3)
        z+=D('485C7F',x,y,3.8)
    return z+P('F7FEFF','M24 36Q33 19 54 20Q37 22 24 36Z')
@change(3451,3451,'Cuarta pata trasera de la silla y travesaño bajo el asiento')
def chair(i,k,a):
    return P('552D27','M63 44H70L68 84H63Z M28 68L64 63V68L28 73Z')+a
@change(3469,3469,'Bastidor de carro con perfil de acero, ruedas anilladas y rejilla más fina')
def cart(i,k,a):
    return layers(('415575','M6 17H22L28 31H96L85 68H34Q25 72 35 74H83V80H31Q16 72 27 63L16 23H6Z'),
       ('A7C2D6','M28 34H92L83 65H35Z'),
       ('384E71','M32 37H89L82 62H37Z'),
       ('A9C6DE','M40 36H43L46 63H43Z M52 36H55L56 63H53Z M64 36H67L66 63H63Z M76 36H79L76 63H73Z M33 46H88V49H33Z M36 55H86V58H36Z'),
       ('F94D68','M2 15H20Q25 18 20 24H2Z'),('F0F6FF','M30 33H91L89 36H31Z M6 16H19V18H6Z'))+sum((D('31436A',x,83,9)+D('9CB5D3',x,83,6)+D('425478',x,83,3) for x in (36,78)),[])
@change(3599,3599,'Identificador japonés con los tres picos de la placa y espacio para el nombre')
def badge(i,k,a):
    return layers(('B31540','M7 44L22 9L36 35L50 5L65 35L79 9L94 44V75Q50 107 7 75Z'),('F3435D','M10 44L22 15L36 42L50 11L65 42L79 15L91 44V72Q50 103 10 72Z'),('FF938F','M14 43L22 22L33 43Z M40 43L50 20L61 43Z M68 43L79 21L87 43Z'),('98234A','M16 46H85V74H16Z'),('FFFCF3','M17 47H84V71H17Z'))
@change(3631,3631,'Minúsculas ab y cd con alturas de x alineadas y ascendentes en b y d')
def lower(i,k,a):
    return a[:7]+P('FFFFFF','M23 30Q32 24 38 28Q44 31 42 47H38L37 45Q24 52 22 42Q21 34 37 35Q36 29 25 34Z M37 39Q26 38 28 42Q32 46 37 41Z M49 18H54V29C78 18 82 56 54 46V48H49Z M54 34V41C70 51 72 25 54 34Z M43 62L38 65Q26 57 27 69Q28 79 39 71L43 75C32 89 14 73 24 61Q33 53 43 62Z M68 54H74V79H68V77C42 88 42 48 68 59Z M68 65Q54 57 54 69Q55 78 68 72Z')
@change(3634,3634,'Rótulo abc con dos ojos abiertos y la c a la misma altura que la a')
def abc(i,k,a):
    return a[:9]+at(a[9:],74,54,.96,.8,74,54)
@change(3873,3873,'Malaui con medio sol naciente, disco rojo y 31 rayos finos sobre el negro')
def malawi(i,k,a):
    rays=''
    for j in range(31):
        u=(j+.5)*pi/31
        def xy(r,v):return f'{50+r*cos(v):.3f} {37-r*sin(v):.3f}'
        rays+='M'+xy(10,u-.038)+'L'+xy(17,u)+'L'+xy(10,u+.038)+'Z'
    return a[:4]+P('E52740',rays+' M40 37C40 24 60 24 60 37Z')
@change(3892,3892,'Polinesia Francesa con piragua de doble casco, sol radial y olas azules')
def tahiti(i,k,a):
    z=a[:7]
    for j in range(10):
        u=(j+.5)*pi/10
        z+=P('FFAE1F',f'M50 51L{50+13*cos(u-.12)} {51-13*sin(u-.12)}L{50+13*cos(u+.12)} {51-13*sin(u+.12)}Z')
    return z+P('1764AC','M38 54Q40 52 44 54T50 54T56 54T62 54L61 56Q58 54 56 56T50 56T44 56L39 56Z M40 57H60L58 59H42Z M44 60H56L53 62H47Z')+P('D1233A','M39 49Q50 52 61 49L59 53H41Z M49 39H51V52H49Z M48 40V49L42 48Z M52 41L58 48H52Z')
@change(3799,3799,'Gibraltar con almenas, tres portales y llave suspendida de una cadena')
def rock(i,k,a):
    return a+P('A82139','M34 47H43V48H34Z M57 47H66V48H57Z')+P('FFCE42','M49 49H51V57H49Z M47 51H53V52H47Z M47 54H53V55H47Z')

