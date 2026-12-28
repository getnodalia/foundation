# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R14. Expressions, movement and pictograms."""
import revision13 as prev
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
    if i not in edits or 715<=i<=2242:return prev.flat_master(k,a)
    return a
def twin(a):return a+T(a,mirror=True)
ink='392031'


@change(37,37,'Dedos juntos en diagonal, pulgar recogido y muñeca en línea con el antebrazo del saludo')
def salute(i,k,a):
    return a[:22]+layers(
    ('A54C1E','M48 30Q46 27 51 24L71 11Q75 8 80 10L98 21Q102 24 99 30L93 44L78 35Q72 31 68 33L60 35Q55 35 56 31Q50 34 48 30Z'),
    ('EF8A20','M49 28L73 11Q77 9 81 13L99 24L92 42L77 32Q73 29 60 33L64 26L51 31Z'),
    ('FFCC46','M49 28Q76 8 78 12L99 24L94 36L79 28Q75 26 70 28L59 33Q55 29 69 24L51 30Z'),
    ('E99219','M55 27L74 16Q77 14 82 19Q76 16 73 19Z M60 27L75 20Q79 19 83 23L76 22Z M65 28L75 24L81 26Q74 25 65 28Z M91 28Q93 30 88 34L91 29Z'),
    ('FFF0A3','M51 27L74 11Q78 10 84 15L77 14Z M82 17L96 24L95 27Z'))
@change(60,60,'Mascarilla curvada que se adapta al puente de la nariz, con pliegues y elásticos en tensión')
def mask(i,k,a):
    return a[:15]+twin(P(ink,'M16 40Q26 51 40 39Q39 50 28 50Q18 50 16 40Z'))+twin(P('FDFDF9','M5 45L27 56L25 61L5 49Z M9 69L32 75L30 79L11 73Z'))+layers(
    ('8AA6BF','M18 57Q42 52 50 49Q57 52 82 57L78 78Q54 98 22 78Z'),
    ('D1E6F1','M19 58Q37 56 50 51Q62 56 81 58L77 77Q51 94 23 77Z'),
    ('FAFEFF','M20 58Q36 56 50 51Q65 56 80 58L78 63Q46 58 22 64Z M24 66Q48 62 76 66L73 69Q48 67 25 69Z M26 72Q48 71 74 72Q55 80 26 72Z M28 77Q51 82 72 77Q51 88 28 77Z'))
@change(63,63,'Mejillas hinchadas, cejas en tensión y boca apretada para distinguir las náuseas de una sonrisa')
def ill(i,k,a):
    return a[:15]+twin(layers(('72913D','M9 65Q10 51 27 53Q38 58 38 69Q20 88 9 65Z'),('B3D55B','M10 62Q19 47 33 58Q39 64 37 70Q17 83 10 62Z'),('DDF18D','M13 62Q16 53 26 56Q17 57 13 62Z'),
    ('514026','M18 33Q32 29 39 20Q41 33 18 33Z M17 42Q28 48 40 39Q39 49 30 49Q20 50 17 42Z')))+P('51342A','M35 65Q43 60 49 61Q60 60 65 65L63 67Q50 63 37 67Z')+P('75993F','M43 69Q50 73 57 69Q52 76 43 69Z')
@change(72,72,'Corona de fieltro hundida, badana de cuero con hebilla y ala levantada a los lados')
def cowboy(i,k,a):
    return a[:14]+a[15:24]+layers(
    ('512637','M23 23L28 5Q30 -2 39 0Q49 5 61 0Q70 -2 72 5L77 23Q87 24 97 14Q105 28 85 34Q48 28 15 34Q-4 30 3 14Q14 24 23 23Z'),
    ('92462D','M25 21L30 4Q32 0 42 4Q52 8 62 3Q67 1 70 5L75 21Q54 16 25 21Z'),
    ('C77A42','M29 15Q32 1 40 6Q54 11 67 4Q58 13 42 9Q33 8 29 15Z'),
    ('432339','M24 24L26 16Q50 10 74 16L76 24Z'),
    ('B25E2F','M3 17Q17 26 29 22Q50 18 71 22Q87 26 97 17Q96 33 81 31Q50 26 19 31Q6 32 3 17Z'),
    ('E49A57','M6 22Q16 27 28 24Q52 17 73 24Q87 26 94 22Q90 29 75 28Q51 23 27 28Q10 31 6 22Z'),
    ('FFD16B','M44 15L56 15L56 22H44Z'),('713733','M46 17H54V20H46Z'))
@change(74,74,'Las gafas descansan sobre la nariz postiza y los extremos del bigote suben por fuera del labio')
def disguise(i,k,a):
    z=a[:15]+twin(P('302333','M12 30Q16 17 29 20Q40 20 44 29Q27 24 12 30Z'))+P('23273C','M43 42Q50 34 57 42L55 47Q50 42 45 47Z')
    lens=D('26293D',30,44,17.4)+D('CEE6EC',30,44,13.4)+D('F5FFFF',29,44,11.3)+D(ink,31,45,5.5,7)+D('FFFFFF',29,42,2.1)+P('FFFFFF','M18 42Q22 31 34 32Q24 35 18 42Z')
    return z+twin(lens)+P('322338','M50 63C66 52 68 77 84 65Q78 84 50 73Q23 84 16 65C30 76 33 53 50 63Z')+P('65505B','M26 70Q37 60 44 64Q36 64 26 70Z M56 64Q63 60 74 70Q64 65 56 64Z')+P('B44D35','M44 44Q50 39 56 44L62 60Q62 69 50 69Q38 69 38 60Z')+P('FF9960','M45 44Q51 41 55 45L60 59C63 69 35 69 40 58Z')+D('FFE2AA',47,54,4,5)
@change(164,164,'Tres gotas afinadas en la punta, con reflejos que siguen la curva del agua')
def sweat(i,k,a):
    drop=layers(('08649E','M50 3C47 27 14 49 20 72C26 106 75 100 80 70C84 49 56 27 50 3Z'),('2AA4EC','M50 10C46 29 18 50 23 70C30 99 72 93 77 68C80 50 55 29 50 10Z'),('68DAFF','M49 17C46 35 19 52 26 71C34 82 50 80 63 64Q68 48 49 17Z'),('F0FFFF','M34 49C21 67 38 72 38 58Q38 51 45 38Z M54 85Q70 81 73 69Q71 86 54 85Z'))
    return T(drop,25,69,.65,36)+T(drop,53,24,.46,-9)+T(drop,80,65,.48,-35)


@change(463,468,'El brazo flexionado enlaza la muñeca, el antebrazo y el codo con un contorno continuo')
def biceps(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return layers((e,'M6 82Q3 70 13 32L11 21Q12 11 19 8L32 4Q38 3 48 13L55 20Q58 26 52 28Q51 35 44 34Q38 41 30 33L29 37L38 53C65 23 98 37 98 76Q94 92 70 93L23 94Q9 94 6 82Z'),
    (s,'M8 81Q6 69 15 32L13 21Q13 11 23 10L32 6Q38 6 53 21Q56 25 50 26Q47 35 42 32Q39 38 29 30L27 37L37 57C66 25 95 39 96 76Q94 88 71 91L22 92Q10 92 8 81Z'),
    (b,'M11 76Q10 60 17 33L16 21Q15 15 22 12L33 8Q39 10 54 23L51 25L35 16L24 19L35 19L49 28Q49 33 43 31L33 24L24 26L33 27L41 32Q41 38 30 30L25 29Q23 50 41 62C56 33 88 35 94 68Q78 53 63 68Q42 79 31 62Q37 81 59 75L79 69Q90 68 91 79Q78 86 55 84L20 87Q13 85 11 76Z'),
    (m,'M23 39Q25 54 35 61Q25 59 23 39Z M39 60Q66 27 89 56Q72 31 39 60Z M21 82Q42 86 60 79Q26 89 21 82Z'),
    (h,'M18 40Q18 69 25 81Q8 76 18 40Z M48 59C56 44 75 40 84 54Q71 46 63 55Q50 68 48 59Z M18 19Q20 11 33 10Z'),
    (w,'M51 56Q59 45 70 47Q60 47 51 56Z M13 66L17 51L14 70Z'))
@change(477,482,'Planta con arco interior, almohadillas y talón unidos por un cambio gradual de volumen')
def sole(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M20 31C22 14 67 5 78 21Q88 34 71 59C65 69 73 84 63 94Q46 105 35 91Q30 84 32 69Q32 61 24 48Q19 37 20 31Z'),
      (s,'M22 30C24 15 65 7 76 22Q85 34 69 58C62 71 73 86 61 93Q39 103 34 85Q38 61 27 49Q20 37 22 30Z'),
      (b,'M23 30C28 14 72 8 79 29Q78 44 62 49Q46 53 43 77C45 56 60 53 65 54C60 66 66 80 61 88Q46 98 37 85C41 58 22 53 23 30Z'),
      (h,'M28 34Q43 19 68 24Q77 29 70 37Q64 44 51 43Q38 50 28 34Z M40 81C41 68 60 67 61 79C62 92 39 96 40 81Z'))
    for x,y,r in [(28,25,6.6),(37,18,7.3),(48,13,7.6),(60,10,7.8),(75,12,10.3)]:
        z+=D(e,x,y,r,r*1.14)+D(b,x,y-.3,r-1.25,r*1.14-1.35)+D(h,x-1,y-2,r*.57,r*.62)
    return z+P(b,'M21.5 26Q25 32 32 24Q39 28 44 20Q51 23 55 18Q61 21 66 16Q70 23 80 21L78 32Q61 21 47 32L24 40Z')
@change(495,500,'Puente continuo, aletas redondeadas y fosas bajo el volumen de la punta')
def nose(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return layers((s,'M39 7Q50 -2 61 7C61 36 66 53 80 65C100 85 78 97 64 90Q50 105 36 90C21 98 1 84 21 65Q39 50 39 7Z'),
    (b,'M40 8Q50 1 60 8Q60 48 76 65C92 83 77 91 64 87Q49 98 35 87C20 92 8 82 24 65Q41 49 40 8Z'))+twin(layers(
    (m,'M40 15Q42 52 33 65Q27 72 32 81Q19 75 17 83Q13 76 28 64Q38 51 40 15Z'),
    (e,'M18 84Q23 76 35 85L39 90Q28 85 20 87Z')))+P(h,'M44 11Q53 4 55 12L54 50C53 61 67 63 58 74C52 81 30 75 41 62Q46 45 44 11Z')+D(w,46,65,6,3)
@change(503,503,'Dos lóbulos de distinta forma dejan espacio al corazón. Los bronquios se ramifican hacia el exterior')
def lung(i,k,a):
    return layers(('8C344B','M7 86C0 65 11 24 34 18C47 13 46 43 45 75Q45 84 31 88L15 93Q7 95 7 86Z M55 44Q53 5 73 22C92 39 102 98 82 93C62 87 56 86 57 77Q68 61 55 52Z'),
    ('D95971','M9 85C3 63 16 26 34 20Q45 18 43 52L42 73Q41 84 28 84L14 90Q10 90 9 85Z M57 42Q55 8 74 26C92 49 97 95 82 90Q56 85 61 77Q69 61 58 51Z'),
    ('F88988','M12 69Q13 28 35 22Q43 22 40 41Q31 35 12 69Z M60 43Q55 16 68 23Q81 32 85 53Q72 37 60 43Z'),
    ('FCB3A7','M16 48Q22 26 34 24Q21 39 16 48Z M66 25Q78 35 81 47Z'),
    ('914552','M43 2H57V32L78 56L75 61L50 42L24 61L21 57L43 32Z'),
    ('FFE3CE','M45 2H55V33L67 45L75 43L68 48L83 65L74 59L84 77L70 56L77 79L65 51L54 42L50 39L40 46L34 53L38 71L33 62L29 78L30 56L16 74L24 60L12 68L32 49L22 44L35 46L45 33Z'),
    ('DA867D','M45 6H55V9H45Z M45 13H55V16H45Z M45 20H55V23H45Z M45 27H55V30H45Z'))
@change(715,732,'El cruce de brazos deja ver la boca. Se distinguen las muñecas y la caída de los puños de tela')
def no(i,k,a):
    edge,shirt,lit=[c for c,p,t in a[-3:]]
    arm=layers((edge,'M9 79Q34 73 65 52L76 67Q50 86 22 97C5 104 -2 85 9 79Z'),
       (shirt,'M10 81Q48 68 65 55L73 66Q37 90 19 96C4 99 4 84 10 81Z'),
       (lit,'M11 82Q29 77 49 66L25 79Q14 81 8 87Z M61 57L64 55L73 66L69 69Z'))
    return a[:-38]+at(a[-38:-6],50,53,1,.95)+T(arm,mirror=True)+arm
@change(859,876,'El tubo del fonendoscopio se estrecha al llegar al cuello y la campana cae sobre una sola solapa')
def doctor(i,k,a):
    return a[:-6]+layers(('1A3954','M23 66C-6 97 52 104 31 70L27 73C44 94 4 94 25 69Z M61 68C66 61 81 69 75 82L71 81Q74 66 63 72Z'),
        ('30A6B1','M18 74Q8 91 24 91Q11 89 18 74Z M69 68Q78 71 73 80Z'))+D('243F61',72,84,10)+D('CFDEEB',72,83,8.2)+D('256F8B',72,83,5.6)+D('BDF4FF',70,81,3)


@change(1057,1074,'Micrófono inclinado hacia la boca con rejilla abombada, aro y reflejo metálico')
def singer(i,k,a):
    z=a[:-8]+layers(('1B223C','M54 92L72 63L85 74L61 97Q55 99 54 92Z'),
          ('465373','M56 92L71 67L77 74L59 95Z'),('F6CA6B','M64 76L67 72L77 80L74 83Z'))
    return z+D('283146',81,61,17)+D('75819B',80.5,60,14.4)+D('BCCBE1',79,58,12)+P('3C4B6A','M69 52Q84 54 91 68L90 70Q83 57 68 55Z M75 47Q93 53 94 63Q90 54 73 49Z M67 60Q77 62 85 74Q78 65 67 62Z M69 66Q74 53 84 47L86 48Q76 56 70 68Z M76 73Q80 61 91 53L92 55Q83 62 78 74Z')+P('E9F9FF','M69 54Q73 45 84 47Q74 50 69 54Z M65 60Q73 61 84 77Q76 67 65 63Z')
@change(1183,1200,'Se suaviza el perfil del gorro y se añaden mechones cortos siguiendo el pelo de la copa')
def guard(i,k,a):
    return a[:-15]+layers(('221F32','M15 43C6 27 13 1 36 0Q49 -3 66 0Q92 1 85 43Z'),
    ('39384D','M16 40C10 17 20 1 38 1L63 1C80 1 89 21 84 39Q47 31 16 40Z'),
    ('57536C','M16 31Q15 7 39 3L34 9Q47 2 62 3Q44 8 38 18L41 9Q23 19 21 30L23 16Z M48 24Q57 5 71 8Q62 8 57 18L59 12Z M72 17L81 28L78 15L84 34L75 30Z'),
    ('777189','M20 17Q21 9 34 6L27 12L27 9Z M36 9L46 4L57 3L48 6Z M21 29L24 21L31 16Z'))+a[-12:]
@change(1509,1526,'En el masaje se ven las muñecas desde arriba. Los dedos se curvan hacia las sienes y dejan la frente libre')
def massage(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M8 6Q14 -1 23 3L26 6Q36 9 41 16L45 22Q46 28 41 28L39 27Q40 35 33 33Q31 41 24 37Q18 42 14 35Q6 36 6 29L5 19Q4 14 9 7Z'),
     (m,'M10 6Q16 1 22 4L24 7Q36 12 43 23Q44 28 40 25L32 18Q41 35 34 31L26 21Q34 37 26 36L19 23Q23 37 17 36L12 24Q14 36 9 33Q3 18 11 8Z'),
     (b,'M11 6Q16 2 21 4L24 8Q38 14 42 24L28 15Q37 27 36 30Q31 29 24 17L29 32Q28 39 24 30L17 19Q22 34 17 35L10 19L10 32Q5 21 10 12Z'),
     (h,'M13 5L17 4L16 11Q10 14 9 21L9 14Z M19 15Q24 17 26 25Z M25 13L33 21L27 17Z'))
    return a[:-30]+twin(at(z,51,51.4,1,1))
@change(1581,1598,'El peso descansa en una pierna. Se separan las perneras, las suelas y el perfil de las manos')
def stand(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers(('263655','M33 53H68Q69 68 74 87C85 88 90 98 80 98L64 97Q61 97 60 91L50 68L45 93Q45 98 41 98H22C13 97 19 88 30 88Z'),
    ('4A6183','M35 55H66Q68 75 72 87L62 89Q56 74 51 64L47 63L42 88L32 87Z'),
    ('7995B3','M37 59L46 62L41 72L42 65Z M54 60L65 59L68 78L61 65Z M33 81L42 84L32 85Z'),
    ('D2E8FA','M20 94L43 95V97H20Z M62 94L85 95L84 97H62Z M27 90L33 88L37 91Z M67 91L72 88L78 91Z'))
    arms=layers((s,'M24 39Q20 46 23 55L22 63Q23 70 28 69Q33 67 31 61L29 54L33 42Z'),
     (b,'M25 42Q22 49 25 57L24 64Q28 72 28 61L30 65Q27 56 31 43Z'))
    return z+twin(arms)+a[15:]
@change(1881,1898,'La toalla cruza el pecho en dos capas y el vapor asciende en curvas con extremos finos')
def spa(i,k,a):
    return a[:-3]+layers(('70ABBB','M9 94Q15 79 25 74Q53 84 73 75Q84 79 91 94Q58 100 9 94Z'),
      ('D5EBEF','M11 93L23 76L61 87L41 94Z M41 96L75 77Q84 82 88 93Z'),
      ('FFFFFF','M18 85L24 77L58 87L52 90Z M52 94L75 78L79 82Z'))+twin(P('62BCD8','M7 79C12 66 -4 64 6 47C5 58 22 66 7 79Z M7 39C5 29 9 23 5 17Q16 27 7 39Z'))
@change(1917,1917,'En la estocada se prolonga la hoja y se afina la malla de la careta con luz en los bordes')
def fence(i,k,a):
    return a+P('AFF3FF','M29 20Q27 1 45 10Q34 9 29 20Z M36 14L46 29L45 30Z M43 12L50 23L50 25Z M31 24L46 15L44 15Z M32 28L50 18L48 18Z M-1 6L16 34L14 33Z')
@change(2225,2242,'Las tibias se cruzan delante del cuerpo y ambos pies descansan sobre las piernas en la postura de loto')
def meditate(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers(('2D3C5C','M14 75Q17 64 39 65L63 65Q92 65 86 83Q79 94 37 91Q9 90 14 75Z'),
    ('5C759B','M15 78Q17 62 42 70L56 80L40 86Q15 89 15 78Z M56 72Q76 62 84 74Q87 86 61 87L45 81Z'),
    ('8DAEC8','M17 76Q21 67 38 72L26 75Z M61 73Q77 65 82 75Q77 71 61 73Z'))
    feet=twin(layers((s,'M48 81L32 71Q18 69 25 77L44 86Z'),(b,'M47 81Q18 66 27 77L44 84Z')))
    return z+a[5:-5]+feet+layers(('374A6B','M39 78Q52 78 76 74Q77 90 51 90L27 88L23 83L36 79Z'),
    ('627DA1','M36 80L56 84Q66 90 22 87Q19 81 36 80Z M51 83L75 75Q78 82 63 86Z'))+a[-4:]


@change(2595,2595,'Dos perfiles de distinta altura. Los brazos se envuelven y una mano se apoya en la espalda')
def hug(i,k,a):
    return layers(('143854','M1 77Q2 54 22 49C2 4 53 -6 56 26C90 2 105 40 83 59Q99 65 99 84C91 99 10 101 1 77Z'),
    ('2F64AD','M39 87Q42 60 59 53C40 27 81 6 90 35Q95 48 81 60Q96 63 97 82Q81 95 39 87Z'),
    ('508DEE','M57 44C48 21 86 13 89 39C85 65 61 48 48 72Q43 60 60 54Z'),
    ('97CDFF','M57 35Q60 20 79 25Q65 24 57 35Z M85 63Q93 64 96 76Z'),
    ('08637A','M3 76Q3 56 26 49C10 33 19 10 36 10C55 10 64 30 47 48L52 58Q57 69 83 65L86 74Q83 81 61 82L58 92Q14 91 3 76Z'),
    ('0A9FA9','M4 73Q6 54 30 50C15 36 16 15 35 12C51 11 63 30 45 47C46 59 59 72 74 66Q85 63 86 69L78 71L86 72Q77 83 55 77L54 89Q9 87 4 73Z'),
    ('62DED7','M22 31Q25 12 41 16Q26 19 22 31Z M7 68Q13 53 31 54Q19 56 7 68Z M47 55Q59 71 81 66Q58 75 47 55Z'),
    ('254C87','M90 73Q61 94 27 72C20 69 11 74 20 81C38 94 72 103 93 86Z'),
    ('518BE1','M90 75Q65 94 28 74L19 73Q16 75 27 79L19 79C42 93 82 100 94 83Z'),
    ('84B9F4','M33 78Q62 89 85 79Q65 93 33 78Z'))
@change(2601,2601,'La presión se concentra en el antepié y el talón. Las huellas izquierda y derecha alternan el paso')
def track(i,k,a):
    foot=layers(('7A3F2B','M21 48C12 16 79 15 75 39Q75 53 64 67C54 79 70 93 55 97C34 103 39 83 37 74Q35 65 21 48Z'),
        ('B96944','M23 45C18 23 71 14 73 38C75 51 59 63 59 71Q63 98 48 95Q39 93 40 78Q39 65 23 45Z'),
        ('D48859','M26 41C27 26 65 20 69 35Q74 50 54 46Q27 56 26 41Z M43 83Q47 75 55 81Q59 95 46 92Z'))
    for x,y,r in [(17,32,4.7),(24,23,5.3),(34,16,5.9),(46,11,6.6),(63,9,8.5)]:
        foot+=D('A35435',x,y,r,r*1.25)+D('CF7E53',x-.5,y-1,r*.72,r*.91)
    return T(foot,26,63,.73,-10)+T(foot,74,36,.73,10,True)
@change(2644,2644,'Lechón de perfil con oreja caída, hocico en escorzo, pezuñas y cola en bucle')
def pig(i,k,a):
    return layers(('883E57','M77 40C90 33 94 26 88 24C81 23 92 44 99 27Q97 44 85 34Q77 24 85 21Q101 18 89 36L81 44Z M35 65H79L76 85H66L62 73L45 80L43 86H35Z'),
    ('CA607D','M7 56L14 47Q19 34 31 33L27 19Q41 14 49 29C74 25 95 36 90 60Q89 67 86 70L85 86H73L70 75Q53 82 36 76L34 86H21L19 72L7 71Z'),
    ('F798AC','M11 56L17 48Q24 33 44 33Q82 22 88 49Q91 62 83 69L82 81H74L71 70Q51 81 33 73L32 83H23L22 70L10 67Z'),
    ('FFD0D2','M20 46Q26 33 39 36Q31 38 20 46Z M47 37Q72 24 84 47Q70 36 47 37Z M28 20Q45 18 47 34L34 47Z'),
    ('DF6988','M30 22Q43 20 45 35L34 43Z M20 62Q27 69 36 60Q31 75 20 62Z'),
    ('78384C','M21 80H35L34 86H21Z M72 80H85V86H73Z'))+D('B54970',10,62,9,11)+D('FFABB6',9,61,7.6,9)+D('994460',7,62,1.4,3.8)+D('994460',12,61,1.4,3.8)+D(ink,24,52,3.7,4.4)+D('FFFFFF',23,50,1.45)
@change(2652,2652,'Cuello erguido y orejas largas de llama. El vellón se ondula sobre cuatro patas a distinta profundidad')
def llama(i,k,a):
    return layers(('885433','M31 61L42 61L40 88H31Z M61 63L71 61L70 88H62Z'),
    ('B67949','M14 54Q4 55 4 38L17 46C26 35 44 48 53 43Q62 36 61 18Q54 0 62 1L70 13L75 1Q80 -1 79 13L84 19L94 21Q101 34 83 33Q78 48 80 61Q80 71 75 74L78 91Q78 96 65 95L62 76Q45 80 31 74L26 91Q26 96 15 95L18 73Q10 66 14 54Z'),
    ('F6CE94','M16 53L8 45L18 49C26 37 34 48 42 44C68 49 56 28 65 18L60 5L69 16L76 6L76 14L83 21L94 24Q97 31 80 31Q77 43 78 65Q77 73 72 72L74 91H67L64 72Q47 78 29 71L23 92H18L21 72Q11 68 16 53Z'),
    ('FFF0C9','M17 51Q18 40 31 46Q40 41 50 46Q65 46 62 31L65 19L74 15Q85 17 81 24L76 30Q75 56 68 59Q60 70 51 63Q39 70 31 63Q16 67 17 51Z'),
    ('FFFFFF','M20 54Q21 42 34 48Q43 43 50 49Q65 48 64 33Q68 57 55 55Q43 59 41 54Q27 60 20 54Z'),
    ('704339','M16 90H26Q28 97 14 95Z M64 90H77Q82 96 65 95Z M85 27L96 26Q91 33 85 27Z'))+D('392532',75,22,3)+D('FFFFFF',74,21,1)
@change(2660,2660,'La cola de la rata se afina hacia el extremo. Lomo, patas y bigotes siguen el perfil de la cabeza')
def rat(i,k,a):
    return layers(('A95B70','M31 77C-3 93 -10 36 18 21C4 40 -1 74 31 71Z M27 76L42 78L48 86L27 85Z M61 69L81 82L59 83Z'),
    ('39415E','M16 67C11 37 43 24 63 37C70 9 89 28 79 45L97 63Q101 75 65 77Q32 86 16 77Z'),
    ('808BA5','M18 72C14 47 39 25 63 39L72 34L94 64Q99 70 78 73L33 79Q17 79 18 72Z'),
    ('BBC7D6','M20 60Q30 24 63 42Q37 36 20 60Z M46 74Q76 73 80 59L95 66Q87 76 46 74Z'),
    ('4A5067','M24 69Q51 44 56 67L51 75Q56 54 24 69Z M74 63L97 57L78 64L98 72Z'),
    ('EF9EA2','M31 77Q45 74 46 84H30Z M62 74Q71 70 82 81L62 82Z'))+D('49556D',63,39,13,16)+D('DD8D9A',62,38,10,13)+D('FAC5BF',60,36,6,9)+D(ink,77,51,4.2)+D('FFFFFF',76,50,1.6)+D('9A425D',95,65,4.2)
@change(2677,2677,'Almohadillas redondeadas con una hendidura central y dedos orientados en abanico')
def paws(i,k,a):
    z=[]
    for c,off in [('26314D',0),('526885',1.8),('8095AC',4.4)]:
        z+=at(P(c,'M13 68C22 53 30 39 50 41Q69 40 86 68C95 91 74 100 59 93Q50 89 40 93C22 100 5 90 13 68Z'),50,68-off*.6,1-off*.057,1-off*.13,50,68)
        for x,y,r,t in [(15,40,12,-24),(38,19,12,-10),(63,19,12,10),(86,40,12,24)]:
            z+=T(D(c,50,50,r-off,r*1.49-off*1.5),x,y-off*.58,1,t)
    return T(z,27,68,.54,-20)+T(z,73,30,.54,20)
@change(2684,2684,'El pájaro recoge el ala sobre el pecho, con plumas superpuestas y patas apoyadas')
def bird(i,k,a):
    return layers(('AE592C','M40 77L44 88L34 91H55L48 88L47 77Z M59 75L62 86L57 89H75L66 86L64 75Z'),
     ('D97D20','M80 27Q88 27 99 36L82 41Z'),('FFCC50','M83 29L98 35H81Z'),
     ('194883','M23 65L2 52L11 51L1 39L25 48L38 44C43 5 83 5 86 32C83 70 70 85 44 82Q27 78 23 65Z'),
     ('2984D8','M8 45L29 51L41 46C41 12 79 6 84 33Q77 83 46 79Q32 75 26 63L9 54L23 57Z'),
     ('72D9F5','M46 36Q48 18 68 18Q52 21 46 36Z M34 71Q60 76 70 50L83 40Q70 96 34 71Z'),
     ('DAFAFF','M45 77Q72 71 75 53Q72 78 45 77Z'),
     ('204F91','M62 50Q64 78 23 65L13 59L22 56L14 52Q49 36 62 50Z'),
     ('459FEC','M59 49Q59 63 30 64L19 60L37 56L20 54Q41 40 59 49Z'),
     ('A2E9FF','M24 53Q44 40 54 49Q44 46 24 53Z'))+D('EFFFFF',72,32,8)+D('202537',73,32,5.9)+D('FFFFFF',71,30,2.1)
@change(2707,2707,'Se alarga la cola del saurópodo con una curva que equilibra el cuello. Se marcan el vientre y las patas del fondo')
def dino(i,k,a):
    return layers(('145359','M36 67L46 66L53 88Q50 91 41 90Z M63 61H72L85 86Q84 89 76 89L68 83Z'),
    ('126468','M1 41Q20 62 32 51Q43 40 62 48C73 52 63 8 81 6Q94 4 98 17Q99 27 84 26Q80 27 79 50Q80 70 73 74L77 95H64L59 78Q53 81 43 77L42 95H28L30 73Q5 67 1 41Z'),
    ('1CA894','M4 47Q19 63 34 52Q46 42 63 50C75 53 65 8 83 8Q94 8 96 17Q97 24 83 24Q77 26 77 58Q76 69 70 72L74 92H66L61 75Q54 78 41 74L39 93H30L33 71Q10 67 4 47Z'),
    ('85D5A2','M9 55Q23 70 36 67L40 65Q50 78 63 68C78 62 69 34 81 22L92 22Q78 24 78 47Q82 78 62 75L42 74L31 70Q19 68 9 55Z'),
    ('72E1CA','M21 57Q30 58 38 50Q54 43 64 54Q47 49 35 57Z M72 26Q74 8 86 11Q78 11 72 26Z'),
    ('C2EFE6','M31 93L33 89L34 93L36 89L39 93Z M67 92L68 88L70 92L72 88L74 92Z'))+D('073C4A',85,15,3.6)+D('FFFFFF',84,14,1.3)+D('125E6B',94,18,1.1)+D('17847B',42,57,3)+D('17847B',51,54,2.6)+D('17847B',35,61,1.7)


@change(2750,2750,'El tallo cede por el peso de la rosa. Los pétalos se doblan bajo el cáliz y uno se desprende')
def rose(i,k,a):
    return layers(('185846','M23 95Q30 69 14 56L3 35Q21 39 25 57C30 5 67 0 78 28L93 30L80 41L59 42L47 28L68 27C63 0 25 9 31 68Q30 84 32 95Z'),
    ('419451','M26 94Q31 74 25 58C30 9 59 1 74 23Q44 -3 28 55L29 94Z M28 75Q40 52 55 60Q48 82 28 78Z M6 39Q27 46 22 62Z'),
    ('9CCB4A','M27 81Q42 59 51 62Q44 63 27 81Z M7 39L22 59L18 48Z'),
    ('901A43','M54 33C83 20 95 36 96 62Q90 73 78 68Q67 80 46 66L39 66Q40 43 54 33Z'),
    ('C62054','M54 35Q75 24 83 36Q70 33 65 56L57 69Q33 74 54 35Z M76 44Q93 30 94 60L81 67L71 67Z'),
    ('F35069','M43 63Q44 39 67 34Q56 38 59 57Q42 54 43 63Z M75 51Q81 38 87 42L93 62Q83 48 78 62Z M66 84Q85 81 90 72Q92 90 66 84Z'),
    ('FF929C','M45 55Q48 41 59 37Q53 41 45 55Z M84 44L91 56L88 46Z M76 84L87 77Q85 83 76 84Z'))
@change(2781,2781,'La pulpa ensancha la base del mango. Una hoja plegada, pecas y reflejos siguen su piel')
def mango(i,k,a):
    return layers(('884126','M64 24Q59 7 79 1L83 6Q66 10 69 24Z'),
    ('C45A20','M13 68C20 51 20 24 48 16C78 6 95 31 89 53C81 79 52 95 24 94C9 94 4 86 13 68Z'),
    ('FA9033','M15 66C23 48 22 24 49 18C77 12 93 33 86 53C76 76 45 94 22 91Q6 89 15 66Z'),
    ('FFC037','M16 68C27 51 23 37 44 31C72 21 86 34 78 54C71 73 37 87 21 87Q9 85 16 68Z'),
    ('F35D3E','M28 34Q43 10 69 19Q86 26 86 45Q65 26 50 30Z'),
    ('FFEC90','M18 72Q28 34 46 34Q33 41 29 62Q26 73 18 72Z'),
    ('245B3A','M74 14Q46 -4 18 12Q42 35 74 14Z'),('67A736','M70 14Q47 -1 22 12L55 15L35 17Q48 24 70 14Z'),
    ('BDDF66','M26 11Q46 6 66 14Z'))+sum([D('D56D21',x,y,r) for x,y,r in [(61,62,1.3),(67,59,1),(65,66,.85),(72,54,.9),(58,68,1.1),(53,64,.7)]],[])
@change(2800,2800,'Corte oblicuo de pepino con grupos de semillas, estrías y una rodaja separada')
def cucumber(i,k,a):
    z=layers(('155C36','M12 61L69 9C83 -1 107 17 95 35L41 89Z'),
     ('49932C','M14 62L69 12Q83 1 94 20L34 82Z'),
     ('81B62F','M18 59L68 16Q80 6 89 14L32 71Z'),
     ('B9DF58','M19 63Q75 6 83 14L60 29L31 63Z'),
     ('247040','M34 79L90 24L87 31L49 76Z'))
    disk=D('176039',50,50,24,21)+D('AEDC58',50,50,21,18)+D('E4F6A2',50,50,17,15)
    for t in (0,120,240):
        disk+=T(P('A0CA5A','M50 49Q41 44 48 38Q48 44 50 46Q54 41 53 38Q59 45 50 49Z'),angle=t)
    return z+T(disk,27,73,1,39)+T(disk,70,78,.82,-16)
@change(2828,2828,'Porción con borde de masa tostado, queso fundido, albahaca y rodajas de pepperoni')
def pizza(i,k,a):
    z=layers(('A24C2B','M7 24Q47 -5 94 31L89 43L35 96Q27 102 26 90Z'),
     ('FA9F36','M10 24L90 36L87 42L33 94Q29 99 28 90Z'),
     ('BC3020','M11 24Q55 3 90 35L31 91Z'),
     ('FFD25D','M14 26Q54 9 88 34L75 47L74 57Q72 64 69 55L43 78Q41 92 38 84L31 92Z'),
     ('FFEA95','M18 29Q49 12 81 34L52 47L51 58L43 58L30 82Z'))
    for x,y,r in [(33,39,11),(64,37,9.5),(42,64,8.5)]:
        z+=D('A02B26',x,y,r)+D('EE4431',x,y-1,r-1.6)+D('FF9372',x-3,y-3,2)+D('FF9372',x+2.7,y+2,1.3)
    return z+layers(('497E2F','M49 33Q36 23 47 21Q54 27 49 33Z M55 56Q54 45 66 47Q64 56 55 56Z M27 57Q24 49 34 53L32 59Z'),
      ('AA4721','M9 29C-3 29 -4 15 9 10Q57 -6 96 24Q104 35 91 40Q58 13 9 29Z'),
      ('F18B32','M7 26C-3 22 4 14 13 11Q63 -2 96 27Q99 35 92 37Q59 11 7 26Z'),
      ('FFCD67','M4 20Q16 6 42 9Q13 11 10 20Z M51 10Q80 13 94 30L74 19Z'),
      ('C25D20','M18 21L21 15L25 13Z M39 18L41 12L44 11Z M65 21L69 16L70 19Z'))
@change(2831,2831,'La tortilla de maíz se curva alrededor del relleno, con pliegues de lechuga y queso entre las dos caras')
def taco(i,k,a):
    z=layers(('B8501E','M3 79C-4 9 76 -19 94 61L94 78L8 89Z'),('FFC23C','M6 76C1 14 72 -15 91 61Z'),
      ('43712A','M3 78Q-3 66 9 61Q3 45 18 44Q16 30 30 32Q39 14 53 25Q59 12 70 27Q89 22 87 43L96 60Z'),
      ('77BA3F','M5 67Q4 57 16 65Q1 39 26 53Q12 33 36 39Q36 18 51 29Q60 17 64 39Q75 17 84 39L51 62Z'),
      ('914226','M8 73L22 53L31 53Q34 37 46 47Q62 28 70 44L85 42L91 67Z'))
    for x,y,r in [(18,57,7),(40,38,10),(65,34,8),(74,44,7)]:
        z+=D('BF3228',x,y,r)+D('F9553E',x-1,y-1,r-1.5)+D('FF9F64',x-3,y-3,2)
    return z+layers(('FFF1BD','M6 74Q23 50 46 47L33 58L68 37L74 39L58 53L88 44L62 65Z M29 50L17 39L31 46L35 40L38 44Z M45 44Q46 35 56 34L49 39L54 44Z M67 39L76 30L81 35Z'),
     ('CD6523','M9 89C10 38 92 9 99 72Q102 84 95 85Q50 88 9 89Z'),
     ('FFC647','M12 86C19 35 91 16 97 73Q99 82 91 82Z'),
     ('FFE586','M15 83Q33 29 78 43Q47 37 31 68Z'))+sum([D('E88C26',x,y,t) for x,y,t in [(61,58,2),(77,66,2.4),(84,62,1.3),(36,73,2),(73,54,1.7),(68,72,1.4),(45,64,1.4),(50,70,1.6)]],[])
@change(2854,2854,'El boniato se abre en una sección irregular con fibras amarillas y bordes de piel tostada')
def yam(i,k,a):
    return layers(('592140','M5 89Q12 72 14 56Q23 26 56 14L89 41Q80 81 37 85L9 94Z'),
    ('A03951','M8 89Q18 69 18 56Q29 23 58 16L87 38Q75 74 35 81Z'),
    ('D66668','M16 73Q19 37 50 22Q27 40 29 56Z M38 72L55 65L49 71Z'),
    ('762348','M35 32Q59 16 57 8C79 -2 110 37 88 52L67 54Z'),
    ('C94A53','M38 31L52 12Q75 0 92 40L84 47L69 48Z'),
    ('F29B32','M39 30L56 10Q78 2 94 40L84 53L64 58Z'),
    ('FFCC54','M41 29L57 12Q76 5 92 39L80 51L66 55Z'),
    ('FFF3A1','M44 28Q63 7 74 23Q63 21 56 31L49 30L65 49L78 45L70 53Z'),
    ('D88126','M64 43L71 31L68 42Z M76 40L83 33L79 40Z M55 33L60 26L56 37Z'),
    ('672339','M37 53L42 47L40 53Z M52 59L56 56L55 62Z M20 76L24 69L25 73Z'))


@change(2918,2918,'La sombrilla se clava en la arena. Los gajos alternan luz y sombra junto a la línea del agua')
def beach(i,k,a):
    z=D('DC8437',50,77,49,17)+D('FFD162',50,74,49,16)+D('FFF19A',49,72,44,13)+D('E9AC45',61,75,27,6)
    z+=P('0A9FC1','M1 74Q11 86 43 82Q74 78 98 85Q80 99 30 95Q2 91 1 74Z')+P('AAFAFF','M3 73Q20 85 48 80Q77 76 98 84Q70 79 46 85Q7 89 3 73Z')
    z+=stroke('844525',4,(40,74),(66,10))+stroke('FFD8A3',1.8,(39,74),(65,10))
    z+=layers(('BF3544','M16 27C35 -7 98 7 96 55Q83 45 74 51Q65 39 52 41Q45 30 33 33Q26 26 16 27Z'),
       ('FF5E54','M18 25Q36 1 63 13Q43 10 34 31Q25 23 18 25Z M54 39Q55 28 63 13Q78 21 75 48Q65 38 54 39Z'),
       ('F9FBFF','M34 31Q44 12 63 13Q54 22 52 40Q46 31 34 31Z M75 49Q77 24 63 13Q85 17 95 52Q84 45 75 49Z'),
       ('FFAA84','M26 20Q44 7 62 13Q44 11 26 20Z M62 16Q70 21 71 33Z'))
    return z+D('FF8753',23,68,6)+D('FFFFFF',21,67,2.4)
@change(2928,2928,'Techo de paja a capas, maderas curvas y umbral con sombra bajo el alero')
def hut(i,k,a):
    z=D('774127',50,86,42,10)+B('A55833',12,40,76,50,6)+B('D88B43',16,44,68,44,5)
    z+=P('8A4326','M20 52L22 89H18Z M27 55L29 90H26Z M72 55L74 90H71Z M80 56L81 90H78Z M32 90V65C31 42 69 40 68 64L69 90Z')+P('452837','M36 90V64C36 44 64 45 64 64L65 90Z')+P('F7B85E','M31 89L67 87L71 91L30 92Z')
    return z+layers(('91502B','M2 50Q28 33 46 8L43 1L51 6L58 0L55 9L99 51L85 49L87 55L66 48L68 55L51 50L48 56L36 50L30 56L27 50L10 55L14 49Z'),
      ('DA8733','M5 48Q30 33 48 8L53 8L94 48L77 44L82 51L60 46L63 50L50 47L47 53L32 46L32 52L23 47L14 52L18 45Z'),
      ('FFC259','M10 44Q41 22 49 9L22 44L29 31Z M26 44L49 11L43 37L40 31L34 45L33 38Z M48 45L51 11L62 43L53 34Z M58 16L84 44L73 39L73 43Z'),
      ('FFE89C','M24 37L42 18L32 32Z M37 35L47 17L43 30Z M50 33L52 17L55 35Z'))
@change(3003,3003,'Escudo curvo, estribo bajo y asiento tapizado. Las llantas se separan de los guardabarros')
def bike(i,k,a):
    z=[]
    for x in (18,82):
        z+=D('1F2637',x,74,16.9)+D('45506C',x,74,13.3)+D('AECEE6',x,74,9)+D('506884',x,74,5)+D('F2FCFF',x-3,70,2)
    return z+stroke('3B4767',6,(18,74),(31,25),(41,19))+layers(
     ('17334A','M22 30L23 21L37 19L41 40L30 55L40 68L51 67L62 48Q95 35 99 64L98 70L56 80L36 80L24 63L4 66L0 62Q4 47 21 49Z'),
     ('047684','M23 27L34 23L38 39L28 55L39 70L53 69L64 48Q94 41 97 66L56 77H37L26 60L4 63Q9 48 23 52Z'),
     ('14A5AB','M5 60Q13 49 31 55L34 61L26 58Z M25 26L35 26L36 38L25 50Z M57 70Q63 43 82 48Q95 50 96 61L84 56Z'),
     ('8DE4DC','M27 29L30 29L27 44Z M64 61Q72 44 89 55Q74 50 64 61Z M9 56Q16 51 24 54Z'),
     ('323047','M54 43Q57 39 86 40Q94 43 87 49Q67 47 57 51Z M28 28L42 19L47 22L37 26Z'),
     ('91635E','M55 44Q65 40 88 42L88 45Q63 44 57 48Z'),
     ('F7C263','M22 20L30 21L31 31L21 33Z M91 51L96 55L96 60L90 58Z'),
     ('D9FAFF','M21 21H25V31L21 32Z M35 71H54V73H36Z M33 26L35 12L37 12L36 23Z'))+D('34485F',37,12,6)+D('C9F2FA',36,11,4)
@change(3036,3036,'La campana de paracaídas se infla en secciones. Los cordones convergen en las manos y el arnés')
def parachute(i,k,a):
    z=[]
    for x,y,xx in [(3,40,36),(25,33,43),(48,32,49),(73,34,56),(97,42,64)]:
        z+=stroke('607E95',1.6,(x,y),(xx,64))
    return z+layers(('B6343A','M1 42C4 -11 92 -10 99 44Q86 34 74 40Q63 32 49 37Q37 31 25 39Q11 33 1 42Z'),
      ('F64344','M3 38Q6 10 39 6Q27 14 24 36Q13 30 3 38Z M30 34Q38 3 51 5Q64 9 69 35L50 32Z M74 37Q71 15 62 7Q92 13 96 40Q87 33 74 37Z'),
      ('FFB127','M24 37Q28 5 49 5Q38 7 36 33Z M50 5Q70 5 74 37L60 33Q59 7 50 5Z'),
      ('FFDF76','M26 28Q31 6 46 6Q32 11 26 28Z M62 9Q73 16 72 33Z M10 23Q15 12 33 8Z'),
      ('154368','M34 62L46 68H54L65 62L69 67L58 73L57 81L64 88L69 89Q73 93 68 95L61 94L51 87L42 98Q35 101 33 95L38 92L44 82L42 73L30 67Z'),
      ('4681A4','M46 81L50 83L40 95L37 94Z M52 83L55 81L64 90L62 92Z'),('F0F6FF','M34 95L41 96L39 98Q35 98 34 95Z M64 93L71 91L69 94L66 95Z'),('2188B8','M35 64L47 70L56 69L65 64L65 67L55 72L55 83H46L44 72L34 67Z'),
      ('FFB834','M45 70L48 71L51 79L54 71L57 70L53 83H49Z'))+D('242F4A',50,61,8)+D('FFBD53',50,62,6)+D('244258',50,60,6,3)+D('FFBE43',33,63,3.8)+D('FFBE43',67,63,3.8)
@change(3111,3111,'El ciclón gira alrededor de un ojo abierto. Las bandas azules se estrechan hacia los extremos')
def spiral(i,k,a):
    import math
    def band(start,end,sizes,ink):
        pts=[]
        for j in range(35):
            t=j/34
            r=sizes[0]*(1-t)+sizes[1]*t
            a=start+(end-start)*t
            pts.append((a,r,sin(t*pi)**.66*sizes[2]))
        points=[(50+cos(a)*(r+b*d),50+sin(a)*(r+b*d)) for b,pp in ((1,pts),(-1,pts[::-1])) for a,r,d in pp]
        return P(ink,'M'+'L'.join('%.2f %.2f'%p for p in points)+'Z')
    z=[]
    for a0 in (0,pi):
        z+=band(a0+.35,a0+5.33,(8,51,10.6),'164383')+band(a0+.37,a0+5.13,(10,49,8),'1676CF')+band(a0+2,a0+5.08,(22,49,3.9),'54C6FC')
    return z
@change(3172,3172,'Green en perspectiva, tela ondeante y sombra de la pelota junto al hoyo')
def golf(i,k,a):
    return D('125741',50,77,49,18)+D('269859',50,74,48,16)+D('7FCA4E',51,71,44,12)+D('B8E263',40,69,27,6)+D('E0F39D',42,74,15,5.5)+D('1A3838',42,73,14,4)+B('384766',39,5,4.5,70,2)+B('DFECF1',39.5,5,1.3,68)+layers(('9D2343','M43 7C61 -1 72 18 94 13Q68 35 43 31Z'),('F2404B','M43 8Q55 3 67 11L80 16Q60 17 61 29Q56 25 43 29Z'),('FF9387','M44 9Q55 4 66 13Q54 8 44 13Z'))+D('32734C',73,80,10,3.3)+D('BED8E8',71,74,7.3)+D('FFFFFF',70,72,5.7)
@change(3192,3192,'El osito tiene orejas con interior de terciopelo y extremidades redondeadas con costuras en las patas')
def bear(i,k,a):
    z=D('794033',50,64,28,30)+D('CE7C48',50,64,25,28)+D('FFD291',50,67,16,19)
    z+=twin(D('7D4438',27,18,16)+D('D68954',27,18,14)+D('7F4239',27,18,9)+D('F39B78',27,19,7))
    z+=twin(T(D('90492F',50,50,12.5,19)+D('E69B58',50,48,10,17)+D('FFBD77',48,43,6,10),21,59,1,29))
    z+=D('8D4836',50,33,31,26)+D('D6884C',50,32,29,25)+D('F3AE64',49,30,26,22)
    z+=twin(D('382334',36,30,4)+D('FFFFFF',35,29,1.4))+D('FFE2AB',50,42,16,11)+D('432538',50,38,7,5)+D('A07B69',48,36,2.7,1.2)
    z+=P('5B2A31','M49 41H51V45Q55 49 59 44Q59 51 50 47Q42 51 41 44Q44 49 49 45Z')
    z+=twin(T(D('804034',50,50,16,19)+D('DB8B51',50,50,14,17)+D('FBD296',50,52,10,12)+P('AB5E46','M45 49L53 56L54 54L47 48Z M44 54L52 48L54 50L47 56Z'),28,79,1,-29))
    return z+twin(P('BA2646','M50 58Q31 46 34 66Q38 71 50 62Z'))+D('F64457',50,60,5)
@change(3383,3384,'Las gráficas tienen cuadrícula, borde de papel y un trazo continuo con extremos redondeados')
def chart(i,k,a):
    z=B('526684',7,6,86,90,8)+B('BED0DB',8,7,84,86,7)+B('F9FFFF',10,8,79,82,6)
    for v in range(22,87,13):
        z+=B('D2E0EC',v,9,1.6,80)+B('D2E0EC',11,v,77,1.6)
    pts=[(11,74),(38,41),(57,55),(88,19)]
    if i==3384:pts=[(x,96-y) for x,y in pts]
    return z+stroke('F73755' if i==3383 else '1D79ED',6,*pts)
@change(3443,3443,'Los dos auriculares se conectan por tubos curvos y la campana metálica muestra un doble anillo')
def steth(i,k,a):
    z=layers(('284561','M13 8Q-4 60 28 65L27 74C26 107 83 105 81 72L81 56H73V74C72 98 32 95 34 73V65Q60 62 56 10H51C52 70 0 74 18 10Z'),
      ('16878F','M28 53Q42 57 48 35L55 36Q51 61 34 63L34 74C30 94 75 102 75 72V53H79V78C74 103 29 101 29 72L30 62Q14 61 9 39L14 37Q18 52 28 53Z'),
      ('72CFCB','M11 38Q17 61 39 55Q16 64 11 38Z M31 72Q34 89 46 91Q32 91 31 72Z'),
      ('B6CEDE','M15 10Q9 25 14 37L10 39Q6 20 13 10Z M52 10Q54 24 49 37L53 38L55 10Z'))
    return z+B('263853',12,6,13,9,4)+B('263853',44,6,13,9,4)+D('172F48',77,46,19)+D('B2C7D9',77,45,17)+D('E3F8FF',76,44,15)+D('4684A1',77,45,12)+D('2D607E',78,46,9)+D('94EDE5',74,42,6)+D('F5FFFF',72,41,3)
@change(3460,3460,'Fibras escalonadas bajo dos vueltas de cordel y mango de madera con brillo lateral')
def broom(i,k,a):
    z=B('824529',44,0,12,63,5)+B('CF7E3F',46,1,8,61,4)+B('F8BD71',47,3,2,47,1)
    z+=layers(('A95728','M39 44L61 44C62 66 78 79 83 90L65 96L55 95L49 99L24 94L15 91Q36 66 39 44Z'),
     ('EFA03C','M40 46H60L80 89L67 94L60 81L62 95L53 94L48 97L18 90Z'),
     ('FFD568','M43 51L52 51L48 96L38 94L45 66L33 92L21 90Z M55 54L59 54L72 91L68 92Z'),
     ('B15C27','M25 92L40 68L29 92Z M37 95L45 68L42 94Z M52 96L51 71L56 95Z M77 90L64 68L73 92Z'))
    z+=B('8D2947',34,48,32,12,4)+B('EB5150',34,49,32,4,2)+B('FFAA66',34,55,32,2,1.5)
    return T(z,53,45,.98,36)


@change(3199,3199,'La silueta del trébol se une al tallo sin picos. Tres reflejos recogen la curvatura de los lóbulos')
def club(i,k,a):
    shape='M44 69C12 99 -16 35 30 35C15 -6 85 -6 70 35C116 35 88 99 56 69Q56 84 73 94Q52 98 27 94Q44 84 44 69Z'
    return P('92AAC5',shape)+at(P('202839',shape),50,50,.954)+layers(
    ('37405A','M12 61C2 45 22 31 37 40C17 8 68 -5 69 25Q68 35 62 40Q92 32 91 55Q59 45 12 61Z'),
    ('657390','M12 57Q13 37 33 40Q17 44 12 57Z M32 26Q33 8 54 11Q38 12 32 26Z M71 40Q85 38 88 51Q83 43 71 40Z M48 73Q47 85 36 92L46 90Z'),
    ('FBFEFF','M35 21Q37 12 46 12Q41 13 35 21Z M15 50Q17 44 23 43Z M79 42Q85 43 86 47Z'))
@change(3200,3200,'El peón tiene cuello torneado, base elíptica y brillo lateral continuo en la pieza')
def pawn(i,k,a):
    z=layers(('92A7C2','M32 36Q18 44 33 51Q36 61 11 76Q2 97 50 97Q98 97 89 76Q64 61 67 51Q82 44 68 36Z'),
        ('23283E','M33 38Q21 44 35 49Q41 63 13 78Q4 94 50 95Q96 94 87 78Q59 63 65 49Q79 44 67 38Z'),
        ('46536D','M41 49H60Q57 64 79 74Q57 81 20 74Q42 63 41 49Z M15 80Q51 86 85 80L88 86Q53 93 13 86Z'),
        ('8B9AAF','M42 49L51 51L36 73H29Q43 60 42 49Z M21 82L78 83Q55 88 21 82Z'))
    return z+D('AFC1D6',50,23,22)+D('262F46',50,23,20.5)+D('455370',47,20,16)+D('788CA8',44,16,10)+D('ECF8FF',41,13,5,3)+B('21283A',28,39,44,10,5)+B('7889A4',30,40,40,4,2)
@change(3353,3353,'Sobre apaisado de papel blanco. El cierre proyecta una sombra sobre dos pliegues diagonales')
def letter(i,k,a):
    return B('4D647D',2,14,96,72,8)+B('ACC2DA',4,16,92,67,7)+layers(
     ('E5EEF9','M5 22L37 53L5 78Z M95 22L64 53L95 78Z M8 82L44 50H57L93 82Z'),
     ('99ADC6','M6 22L94 22L55 60Q50 64 45 60Z'),
     ('FAFFFF','M5 20Q5 16 13 16H88Q95 16 95 20L54 56Q50 60 46 56Z'),
     ('D5E4F6','M12 19L89 19L50 51L26 32L50 47Z M17 80L45 59L20 80Z'))
@change(3596,3596,'Tres cintas verdes con el reverso más oscuro conservan el sentido de giro del reciclaje')
def recycle(i,k,a):
    blade=layers(('155C3B','M24 19L30 9Q32 5 38 5H56Q62 5 66 12L74 26L84 20L78 49L49 42L59 36L49 20L42 30Z'),
    ('23814F','M27 19L31 11Q34 7 41 9L49 18L41 27Z'),
    ('43B665','M34 7H56Q61 7 65 15L74 29L81 25L76 46L54 41L62 36L48 13Q44 7 34 7Z'),
    ('96E493','M47 8L57 9Q61 9 65 17L72 30L61 15Q57 10 47 8Z M28 18L33 12L30 18Z'))
    return sum((T(blade,50,51,.93,t) for t in (0,120,240)),[])
@change(3885,3885,'Los dos banderines de Nepal recuperan la media luna con rayos y el sol de doce puntas')
def nepal(i,k,a):
    def rays(x,y,r,lo,n):
        return P('FFFFFF','M'+'L'.join('%.2f %.2f'%(x+sin(pi*j/n)*(lo if j%2 else r),y-cos(pi*j/n)*(lo if j%2 else r)) for j in range(2*n))+'Z')
    return a[:2]+rays(42,70,12,8.6,12)+P('FFFFFF','M28 27Q38 39 48 27Q39 48 28 27Z')+P('FFFFFF','M31 30L34 30L32 27L35 29L34 25L37 27L37 24L38 27L40 24L40 28L43 26L42 29L45 28L43 31L38 33Z')+D('FFFFFF',38,31,4.7)

