# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R13. Expressions, movement and pictograms."""
import revision12 as prev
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
    if i not in edits or 1039<=i<=1056:return prev.flat_master(k,a)
    return a
def twin(a):return a+T(a,mirror=True)
ink='392031'

@change(50,50,'La nariz de madera termina en una sección ovalada. Dos vetas y un brote lateral la separan de la mejilla')
def liar(i,k,a):
    z=round_base()
    for x in (31,61):
        z+=D(ink,x,39.5,6,7)+D('FFFFFF',x-1.6,37,2)
    return z+layers((ink,'M23 32Q28 22 41 29Q33 28 23 32Z M58 25Q71 22 76 32Z M29 75Q40 66 59 74Q65 78 59 79Q41 73 31 79Z'),
        ('9A4321','M43 49L96 44Q104 51 98 61L46 65Q37 60 43 49Z'),
        ('D37E3D','M43 51L96 46L96 59L44 62Z'),('F7BF65','M44 51L95 46L92 53Q77 50 63 55L43 58Z'),
        ('AB522A','M53 59Q60 54 85 57Q59 57 53 59Z M70 53L77 50L83 52Z'),
        ('297442','M80 48Q78 29 94 27Q97 42 80 48Z'),('91C74C','M81 44Q79 33 93 29Z'))+D('85482A',96,52.7,4.6,8.5)+D('FFCC80',96,52.6,3.55,6.6)+D('CD743D',96,53,1.9,3.9)

@change(68,68,'El gesto de mareo gana una ceja alzada, un párpado entrecerrado y una boca ondulada sin quiebros')
def woozy(i,k,a):
    z=round_base()+cheeks(55,10,22)
    z+=layers(('98401E','M19 30Q25 16 42 22Q46 25 41 27Q29 24 19 30Z M60 38Q75 29 82 44Q72 38 62 43Q57 43 60 38Z'),
      (ink,'M53 50C59 37 74 40 77 52Q66 46 58 54Q52 56 53 50Z M22 68C39 48 52 89 73 64C77 59 81 64 77 70C55 97 40 57 27 73Q20 78 22 68Z'))
    return z+D('FFFFFF',32,40,12.7,13.6)+D(ink,34,41,7.3,9)+D('FFFFFF',32,37,2.4)

@change(90,90,'El gesto de preocupación se distingue del ceño triste por las comisuras bajas y la boca abierta')
def frown(i,k,a):
    return a[:21]+P(ink,'M29 77C30 53 70 53 71 77C70 84 60 76 50 77C36 77 28 85 29 77Z')+P('AD4757','M36 76Q50 66 64 76Q49 73 36 76Z')

@change(132,132,'Los dedos del mono se solapan sobre el hocico. Se ven las palmas y la base de las orejas')
def speak(i,k,a):
    left=at(a[18:33],56,59,1.05,.95)
    right=at(a[33:],46,60,1.06,.95)
    return a[:15]+left+right

@change(471,476,'La rodilla se adelanta y la pantorrilla se afina hacia el tobillo. Se distinguen empeine, talón y dedos')
def leg(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M23 6C30 -1 46 2 53 9C67 22 74 34 71 47Q70 58 62 66L54 81Q59 88 77 90C86 90 84 99 76 99Q68 99 52 96C44 94 32 102 34 90Q41 76 39 61Q37 49 45 42Q22 35 18 23Q14 13 23 6Z'),
      (m,'M23 8Q39 -3 56 15Q77 36 65 54L52 81Q55 89 79 92Q85 100 59 95C46 91 33 100 37 88C46 64 34 54 48 41Q31 34 21 24Q14 16 23 8Z'),
      (b,'M20 17C22 -4 47 4 57 20L65 32Q68 40 59 47Q53 53 49 80L45 90Q36 96 40 85C45 70 34 55 51 42Q25 27 20 17Z'),
      (s,'M31 33Q43 38 55 36L47 42Z M46 51Q54 46 57 48Q53 54 52 66Z M36 90Q42 95 50 90Q45 97 36 94Z M69 96L71 92L72 96Z M75 97L77 93L78 97Z'),
      (h,'M22 18Q25 2 43 10Q28 9 22 18Z M44 58Q42 68 45 73Q49 53 44 58Z M50 84Q52 89 67 92L53 91Z'),
      (w,'M57 33Q70 34 63 43Q65 37 57 33Z'))
    return T(at(z,49,50,.92,1),50,50,1,2)

@change(508,508,'La lengua asoma desde el interior de la boca. Se redondean los bordes con un surco central y reflejos de humedad')
def tongue(i,k,a):
    return layers(('6D1D40','M7 17Q48 32 93 17Q89 55 78 69H22Q12 56 7 17Z'),
       ('381B36','M10 19Q50 35 90 19C76 70 23 69 10 19Z'),
       ('A41F4B','M14 37Q36 23 50 39Q65 23 86 37C90 109 10 109 14 37Z'),
       ('E53A60','M16 38Q34 25 50 42Q70 24 84 39C86 104 14 104 16 38Z'),
       ('FF6680','M18 45Q28 31 43 40Q53 53 60 39Q73 34 82 45C80 91 21 96 18 45Z'),
       ('C22751','M42 35Q50 40 58 35Q51 40 50 66Q49 44 42 35Z'),
       ('FF9DA5','M21 53Q22 67 37 74Q23 70 21 53Z M22 45Q25 34 38 39Z'),
       ('FFF0D7','M35 74Q39 76 48 77Q40 80 35 74Z M65 38Q71 35 77 42Z'))

@change(751,768,'Una mano abierta a la altura del hombro. La base del pulgar continúa en la muñeca y el codo se acerca al cuerpo')
@change(841,858,'Las dos manos giran hacia arriba al encoger los hombros. La tela se pliega sobre los codos')
def offer(i,k,a):
    shrug=i>=841
    off=-16 if shrug else -8
    e,s,m,b,h,w=ramps[skin(k)]
    dark,cloth,shine=[c for c,p,t in a[-3:] if c]
    z=layers((e,'M78 67Q80 60 75 55L69 49Q66 43 72 44L79 48L90 39Q95 37 95 42Q102 40 100 47Q98 52 90 57Q86 59 89 65Z'),
      (b,'M80 64Q81 58 77 55L71 49Q67 44 74 47L80 50L91 41Q96 39 92 44L86 49L96 43Q101 43 97 48Q93 53 87 56L87 64Z'),
      (s,'M79 51L93 42Q92 46 84 51Q91 50 97 45Q93 51 84 53Z M80 56L87 55L82 57Z'),
      (h,'M71 46L83 51Q77 51 71 46Z M84 55L96 49L89 55Z'),
      (dark,'M58 90Q74 76 75 61Q81 58 91 61C98 95 79 97 58 90Z'),
      (cloth,'M60 88Q73 80 77 63L89 62Q97 97 60 88Z'),
      (shine,'M76 64Q83 61 90 64L89 67L77 68Z M82 71L75 86L78 72Z'))
    z=P(dark,"M57 77Q76 73 79 66L88 86Q84 95 59 86Z")+P(cloth,"M56 77Q75 72 80 67L85 86Q78 91 61 85Z")+z
    z=at(z,56.2,47,.87,.96)
    if shrug:z=twin(at(z,52,59,1,.91))
    else:z=at(z,49,49,.97,1)
    base=a[:off]
    if shrug:
        base=base[:2]+P(cloth,'M14 75Q50 68 86 75L81 90Q50 95 19 90Z')+base[2:]
    return base+z

@change(1039,1056,'El portátil ocupa el primer plano. Se separan el bisel y la base metálica y se centra el signo de terminal')
def code(i,k,a):
    return a[:-7]+layers(('1B304C','M41 88L48 57Q49 54 53 54L96 49Q101 49 100 55L94 87L45 94Z'),
      ('386989','M44 89L51 56L98 51L92 85Z'),('0A415E','M48 86L53 59L96 54L91 82Z'),
      ('137D92','M48 85L53 59L94 55L69 82Z'),('E7FFFF','M58 63L70 68L69 71L56 78L57 73L65 70L58 67Z M71 72L84 71L83 75L70 76Z'),
      ('435670','M22 90L94 83Q95 91 88 92L31 97Q23 97 22 90Z'),('ACCAE0','M23 90L95 83L90 88L29 94Z'),
      ('FFFFFF','M25 90L79 85L41 91Z'))

@change(1309,1326,'La mano superior reposa sobre el vientre y la otra acompaña la curva inferior con los dedos recogidos')
def parent(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return a[:-8]+layers((e,'M59 49Q67 44 80 53L86 59Q86 64 82 62Q74 56 69 55L61 56Z M17 66C12 84 35 93 50 94Q69 97 72 90Q73 86 65 86Q62 80 52 83Q35 82 30 67Z'),
      (b,'M61 49Q73 44 85 60L77 56L80 60L69 54L61 54Z M19 68Q37 60 30 73Q35 82 51 85Q62 81 64 86L56 87Q79 86 67 92Q30 96 19 78Z'),
      (h,'M25 73L50 87Q30 84 25 73Z M61 50Q70 46 78 54Z'),
      (s,'M54 91L69 89L63 91Z M57 93L66 92L60 94Z'))+a[-2:]


@change(1797,1802,'El traje cae desde las solapas. Se separan las perneras, los zapatos y la sombra que indica levitación')
def floating(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=D('96A6B8',50,97,20,3)
    z+=twin(layers(('232C47','M34 47H51L48 83Q37 87 28 85Q25 82 34 79Z'),
        ('415374','M36 58L48 61L44 79L35 80Z'),('869CB5','M36 61L42 61L36 78Z M30 82L42 81L32 83Z'),
        (b,'M19 54L29 55Q29 68 23 67Q18 65 19 54Z')))
    z+=layers(('20273F','M18 57Q15 31 39 25H60Q85 31 82 57L71 59L67 41L69 63H31L32 40L29 59Z'),
        ('426080','M20 53Q20 33 37 29L50 47L64 29Q79 34 80 54L73 56L66 37L66 58L34 60L34 37L27 56Z'),
        ('EFF8FF','M36 26H64L50 50Z M18 55L29 56V60L19 59Z M71 56L82 55L81 59L71 60Z'),
        ('CA2549','M45 31H55L52 35L54 43L50 50L46 43L48 35Z'),
        ('22304A','M35 28L50 51L32 40L36 37L31 34Z M65 28L50 51L68 40L64 37L69 34Z M51 49L52 62H49Z'))
    z+=a[11:18]
    z+=layers(('212337','M28 15L34 12L37 2Q49 0 62 3L65 12L72 14C69 20 30 20 28 15Z M37 17H63Q64 27 54 23L50 20L47 23Q36 26 37 17Z'),
       ('506686','M36 12L39 4L58 5L62 12Z'),('A0B4CA','M39 5L54 6L41 8Z M30 15L60 15L46 17Z'))
    return z

@change(1925,1930,'La tabla se inclina con el peso del cuerpo. Las botas apoyan sobre las fijaciones y la chaqueta sigue el giro')
def snowboard(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers(('392C63','M0 81Q5 86 13 85L91 74L100 69C100 83 90 84 78 86L13 96Q1 97 0 81Z'),
      ('9465F2','M1 82Q5 86 20 83L91 73L100 69Q96 78 88 79L9 92Z'),
      ('67F0F6','M14 85L23 83L33 89L24 90Z M68 77L74 76L85 81L79 82Z'),
      ('263854','M41 49Q32 52 24 61L19 78Q12 78 11 86L34 83L35 70L47 66L61 71L71 80L90 77Q89 71 77 70L66 51Z'),
      ('526990','M24 76L27 62L42 53L64 52L74 69L64 71L48 62L32 67L30 76Z'),
      ('DBEEFF','M15 81L30 78L33 81L13 85Z M69 74L84 72L87 75L72 77Z M38 55L54 62L48 62Z'),
      ('155669','M10 45L33 32Q45 30 51 35Q68 31 79 17L87 25Q79 36 61 44L69 56Q54 66 40 56L32 43L15 56Z'),
      ('099BA1','M10 46L34 34L50 36L67 31L80 18L85 23L65 39L56 40L65 54L43 57L32 40L14 54Z'),
      ('66ECE2','M18 45L31 37L28 42Z M46 35L63 38L58 42Z M37 42L47 52L42 51Z'),
      ('FF595F','M38 52L62 49L63 53L40 55Z'),
      ('2C375A','M10 42Q3 38 1 43Q0 57 13 56L17 51Z M76 17Q76 5 88 7Q101 9 86 26Z'),
      ('6D86A2','M3 43L10 44L14 50L7 48Z M79 15Q80 6 90 10L84 16Z'))
    z+=P('27374D','M15 81L32 80L34 82L14 86Z M67 74L85 71L88 74L70 78Z')+P('D5F9FF','M18 82L33 79L34 82L18 84Z M70 75L83 72L86 74L73 77Z')
    z+=P(b,'M34 25L47 28L46 36L35 35Z')
    z+=at(a[48:59],51,52,1.09,1.13,50,48)
    z+=layers(('B21B41','M21 23Q21 2 38 2Q54 0 58 20Z'),('F84555','M23 16Q30 -4 52 10L55 15Z'),
        ('F7FFFF','M30 13L36 5L47 6L36 14Z'),
        ('14283F','M19 16L53 14L54 26Q49 34 39 27Q22 35 19 24Z'),
        ('31CAD7','M22 18L50 16L49 25L40 24L27 28Q21 27 22 18Z'),('EDFFFF','M23 24L29 18H34L25 26Z M34 25L42 17H47L39 24Z'))
    return z

@change(1967,1984,'La proa corta el agua y la pala entra entre las ondas. Se separan la espuma, la sombra del casco y la estela')
def rowing(i,k,a):
    z=layers(('154D95','M1 71Q18 60 49 69Q79 75 99 60C91 90 56 98 32 88Q15 82 4 91Q9 81 1 71Z'),
        ('149AE1','M2 70Q28 60 51 69L96 62Q85 93 47 89Q17 79 9 85Z'),
        ('8EF5FF','M1 70Q22 60 60 71Q30 69 14 75Z M49 86Q77 90 95 70Q81 96 49 86Z'))
    return z+a[4:-1]+P('EEFEFF','M3 85Q13 83 15 78L17 84L24 80L22 87Q30 87 40 84Q20 95 3 85Z M52 83Q78 88 99 65Q83 90 52 83Z')

@change(2021,2038,'Se flexionan las piernas y se ensancha el apoyo. Los discos de la barra llevan un aro interior y topes de acero')
def lift(i,k,a):
    suit=a[3][0]
    legs=twin(layers(('1F2D49','M36 65C27 66 19 69 19 76L22 89L10 94L10 98H35L32 81L51 78L51 67Z'),
        ('536A93','M37 67Q18 71 22 79L25 88L31 87L29 79L48 76Z'),
        ('90A5C4','M23 77Q25 70 37 71L27 75L25 83Z'),(suit,'M24 87L32 87L34 96H12L18 92Z'),
        ('E3F8FF','M10 95H35V98H10Z M19 90L26 92L22 93Z')))
    z=legs+a[10:-22]+a[-22:-19]
    z+=twin(layers(('1B304C','M7 4Q13 -1 16 4L17 28Q13 33 7 28Z'),('EC3852','M9 4H15V28H9Z'),
       ('FF9E98','M10 5H12V25H10Z'),('91B2C7','M3 9H8V24H3Z')))
    return z+a[-15:-6]+a[-2:]

@change(2075,2092,'Las manos sostienen el cuerpo sobre las palmas y las puntas de los dedos se abren al tocar el suelo')
def cartwheel(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    left=layers((e,'M37 51Q18 63 13 78L8 89C-1 90 -4 96 6 97L27 97Q33 94 23 91Q22 81 32 71L44 61Z'),
       (b,'M36 54Q19 67 14 80L9 91Q6 91 2 95H26L20 92Q21 79 41 59Z'),
       (s,'M13 95L19 91L18 95Z M6 95L13 92L11 95Z M18 76L22 70L21 80Z'),
       (h,'M17 79L33 59L21 71Z M11 90L15 81L15 89Z'))
    return a[:9]+twin(left)+a[17:]

@change(2243,2248,'Bañera de porcelana con patas curvas y reborde esmaltado. La espuma flota sobre una línea de agua')
def bath(i,k,a):
    z=layers(('326290','M6 54Q4 86 20 88L17 95H27L31 89H70L75 95H85L82 87Q94 84 94 54Z'),
        ('7ACBE8','M8 57H92Q92 84 75 86H25Q8 85 8 57Z'),('C5F3FF','M11 58H87Q87 81 66 81H30Q13 79 11 58Z'),
        ('F5FDFF','M13 62H80Q15 60 26 78Q14 75 13 62Z'))
    return a[:16]+z+a[21:]

@change(2249,2254,'Se curva el cabecero y se añade una almohada. El edredón cae sobre el larguero y deja visible el colchón')
def sleep(i,k,a):
    z=layers(('612E31','M3 84V31C4 19 12 16 17 24L20 70H89V58Q97 54 97 63V86H89V80H11V85Z'),
        ('B6683C','M5 77V29Q11 19 15 28L16 72H93V77Z'),('E8A565','M7 29Q7 24 13 26L9 31V66L7 70Z'),
        ('9DAED1','M15 46Q21 38 42 46L55 54H90V72H16Z'),('FFFFFF','M16 43C17 34 31 42 40 50L53 58L28 61Q18 57 16 43Z M17 62L86 59V69H18Z'))
    return z+a[5:21]+a[22:]


@change(2693,2693,'El cuello del flamenco se curva en S. Una pata sostiene el cuerpo, la otra se dobla por detrás')
def flamingo(i,k,a):
    z=layers(('9D3155','M39 54L45 56L42 94L52 95L53 98H37Z M48 55L53 54L59 73L27 68L23 73L19 72L25 64L54 68Z'),
       ('FF8569','M40 57H43L40 93Z M28 66L56 69L55 71Z'),
       ('A82150','M8 62C14 39 34 31 53 39C45 14 67 -6 85 8Q94 11 94 24L80 25C72 22 62 25 68 39C81 64 46 64 27 59Z'),
       ('F34971','M10 60Q26 30 55 42C42 5 88 -8 91 21C79 25 54 12 66 40C76 63 45 63 28 56Z'),
       ('FF95A2','M17 53C43 23 71 55 61 36Q52 16 77 17Q57 20 65 39Q68 60 43 57Z'),
       ('FFE1C1','M56 29Q54 10 77 9Q61 11 56 29Z M27 44Q41 37 53 46Z M76 21Q88 16 91 22L86 29Z'),
       ('A71C51','M8 60Q24 47 49 52Q35 55 29 59L25 57Z M83 27L92 20Q104 28 92 37Q94 28 83 27Z'),
       ('272C47','M88 25L93 20Q102 27 92 36L94 31Z'))
    return z+D(ink,81,15,2.7)+D('FFFFFF',80,14,1)

@change(2702,2702,'El caparazón forma una bóveda de placas. Las patas de ambos lados se leen por separado y el cuello se inclina')
def turtle(i,k,a):
    z=layers(('22534A','M21 57L37 60L34 82L16 81Z M56 64L71 53L77 79Q69 84 60 81Z'),
      ('2F683A','M14 51L1 47L12 61C22 67 21 73 18 86Q22 90 35 87L42 73H55L57 89L73 88L72 72C77 68 81 62 83 55Q104 51 98 32C91 13 68 22 69 44L64 53Z'),
      ('93C843','M15 52L4 49L16 59L26 69L21 84L32 85L40 69H58L60 86H70L68 70Q76 64 79 53C102 52 102 29 87 25Q72 20 72 43L63 57Z'),
      ('E0E769','M26 63L69 56Q72 49 84 50L74 61Q60 80 26 63Z M75 34Q82 20 93 32Z M59 72L64 83H60Z'),
      ('224F36','M5 61C6 3 72 -4 76 60Q43 73 5 61Z'),
      ('4C9444','M9 58C15 9 65 9 72 58Q34 68 9 58Z'),
      ('86C543','M28 34L43 26L56 36L49 51L32 53Z M13 39L25 36L28 50L12 55Z M60 37L67 41L71 55L54 50Z'),
      ('DDDF62','M15 36Q31 10 53 23L38 23Z M7 57Q41 64 75 55L74 60Q42 69 7 61Z'),
      ('32472D','M80 44Q88 48 97 41Q91 52 80 44Z M23 86L27 80L26 86Z M62 87L64 81L65 86Z'))
    return z+D(ink,84,36,4.6)+D('FFFFFF',85,34,1.7)

@change(2711,2711,'Delfín arqueado con hocico fino, vientre claro, aleta dorsal y dos lóbulos en la cola')
def dolphin(i,k,a):
    return layers(('204B7E','M3 62L15 53Q25 23 55 27L73 14Q76 24 68 33Q87 44 87 68Q97 72 99 84L84 79Q77 90 63 88Q67 77 78 71Q68 52 53 55L49 71Q40 67 37 58L18 62Q-2 71 3 62Z'),
      ('338CC8','M6 62L18 53Q28 25 57 30L71 18Q71 28 65 34Q85 43 85 70Q93 72 96 81L83 76Q79 84 67 86Q70 78 81 73Q76 50 51 51L38 55L19 60Z'),
      ('7BCAF9','M19 54Q40 13 76 48Q40 35 27 55Z M76 78L88 73L83 76Z'),
      ('E3F8FF','M5 63L23 57C49 38 72 48 79 64Q66 49 46 57L32 57L16 62Z M31 39Q47 27 63 37Z'),
      ('205793','M39 52Q42 60 48 67Q56 42 39 52Z M6 61Q16 61 25 56Q22 61 6 62Z'),
      ('66B4E2','M41 52L49 51L47 61Z'))+D('152A54',28,50,3.8)+D('FFFFFF',27,49,1.3)

@change(2727,2727,'La espiral se afina hacia el centro. Los tentáculos se separan de la concha y el pie sigue el suelo')
def snail(i,k,a):
    z=layers(('244C3A','M2 80L23 66L62 65C77 63 65 41 82 39C99 35 100 59 90 69C88 84 66 92 2 80Z'),
       ('62AE51','M5 79Q21 78 28 68L64 67C76 67 69 39 85 42Q99 45 89 66Q85 89 5 79Z'),
       ('ACD958','M26 78Q68 79 73 60Q88 68 92 56Q91 84 26 78Z'),
       ('603424','M15 66C-4 23 43 -5 68 23Q87 47 62 71Q31 80 15 66Z'),
       ('BD6134','M18 65C-2 26 40 1 65 25Q83 45 59 69Q33 78 18 65Z'),
       ('FEB05C','M64 53C77 27 39 7 22 30C4 54 39 83 55 55C67 34 33 23 32 44C31 58 47 58 46 47Q47 40 39 44Q44 35 51 43C57 54 42 67 30 55C12 36 42 14 59 33Q67 40 64 53Z'),
       ('FFE29D','M21 30Q30 11 52 20Q35 19 21 30Z'),
       ('315034','M75 48L70 30L73 30L79 48Z M86 45L93 26L96 26L89 46Z M79 53Q85 57 90 52Q85 61 79 53Z'))
    for x,y in [(71,30),(94,25)]:z+=D('325C34',x,y,5)+D('F5FFD2',x,y,3.7)+D(ink,x+1,y,2.5)
    return z

@change(2756,2756,'El brote nace de dos hojas de distinta forma. Nervios finos y un tallo que se estrecha en la unión')
def sprout(i,k,a):
    return layers(('155C41','M30 95Q37 74 42 62Q10 63 3 24Q45 21 47 52Q55 13 97 9Q92 48 54 54Q43 69 38 95Z'),
       ('389C47','M6 27Q35 21 44 57Q17 62 6 27Z M50 50Q59 14 93 13Q90 47 50 50Z'),
       ('82C52E','M7 27Q33 23 42 53L21 39Z M52 48Q58 20 92 13L78 25Z M32 95L43 66L35 94Z'),
       ('CBE769','M16 33Q33 39 44 58Q25 39 16 33Z M50 52Q67 28 86 21Z M69 34L71 23L73 31Z M34 46L25 45L37 50Z'))

@change(2795,2795,'Patata irregular con pequeñas hendiduras, sombra bajo la piel y brillos alrededor de los ojos')
def potato(i,k,a):
    z=layers(('964B27','M2 65C2 45 20 42 31 26C52 0 94 14 97 38C101 64 84 90 49 87Q3 91 2 65Z'),
      ('D99043','M4 62Q6 48 30 32C53 -1 94 16 95 39C97 74 69 92 21 81Q3 78 4 62Z'),
      ('F4B961','M5 61Q19 40 30 37C46 10 80 12 90 34C90 68 40 80 12 73Q3 70 5 61Z'),
      ('FFDD93','M12 56Q23 38 44 34Q64 9 80 30Q59 26 45 42Z'))
    for x,y,r in [(17,62,3),(33,50,2),(39,68,4),(60,30,3.8),(67,52,2.5),(78,45,2),(73,69,3.5),(46,33,1.6)]:
        z+=D('FFD486',x,y+1,r,r*.75)+D('AC5D2F',x,y-1,r,r*.56)
    return z

@change(2815,2815,'La barra se afina en los extremos y muestra una greña abierta en cada corte de la corteza')
def bread(i,k,a):
    z=layers(('983D17','M1 49C4 20 96 23 99 48Q102 71 54 71Q1 73 1 49Z'),
       ('D9761D','M3 47C18 23 93 25 97 47Q97 67 56 68Q6 70 3 47Z'),
       ('F4AB33','M4 47C17 24 97 27 95 48Q80 66 19 60Q7 60 4 47Z'))
    for x in [25,42,59,76]:
        z+=at(layers(('B55317','M40 35Q47 34 60 57Q46 56 40 35Z'),('FFEBAC','M41 34Q52 29 60 53Z'),('FFCC5B','M52 37L57 38L59 41Z')),x,51 if x in (42,59) else 55,.91,.85)
    return T(z,50,50,1.02,-42)


@change(2900,2900,'Cubiertos de acero con cuatro púas, mangos redondeados y reflejo del filo')
def cutlery(i,k,a):
    return layers(('344662','M14 6H18L19 28H23L24 5H28V28H33L34 5H38L39 28H43L44 6H48L49 32Q49 40 36 45L39 89C39 100 21 100 22 89L26 45Q12 42 13 32Z M62 53C62 31 69 6 84 4L86 91Q78 103 71 91L73 56Z'),
      ('98AFC9','M15 8L17 30H45L46 8L47 33Q46 41 34 43L37 91Q30 99 24 90L28 43Q14 39 15 33Z M64 51Q67 14 82 8L84 91Q77 97 73 91L75 54Z'),
      ('DFEEFF','M17 33L44 32Q37 43 29 40L30 90L26 90L30 41Q20 39 17 33Z M64 51Q69 23 80 13L75 52Z M77 56L80 56L78 91H75Z'),
      ('FAFEFF','M18 32H41L25 35Z M66 49Q70 27 79 16Q70 38 69 49Z'))

@change(3032,3032,'Avión bimotor visto desde arriba. Los motores cuelgan de las alas en flecha y se distinguen cabina y estabilizadores')
def jet(i,k,a):
    z=twin(layers(('3D577D','M46 35L4 57L3 68L45 56L48 74L32 88L32 94L50 90Z'),
        ('90AFD2','M46 38L7 58L6 65L46 53L47 74L34 88L34 92L50 88Z'),
        ('E3F3FF','M45 37L7 58L6 61L46 47Z M45 78L34 89L48 84Z'),
        ('1D80CB','M10 56L4 57L3 68L9 66Z M29 57L42 50L44 53Z'),
        ('354F71','M19 54L18 41Q24 35 29 41V50Z'),
        ('91BCD7','M20 53V42Q24 40 27 42V49Z'),('296AAA','M20 46L27 43V47L20 50Z')))
    z+=layers(('264774','M50 -7C69 -5 57 77 53 89L50 99L46 88C41 72 33 -3 50 -7Z'),
        ('ACCDE7','M50 -5Q66 -1 51 90L48 88Q34 1 50 -5Z'),('F5FBFF','M50 -5Q57 -1 49 76Q37 6 50 -5Z'),
        ('114F89','M42 13Q49 4 58 13L57 19Q50 12 43 19Z M47 68H53L51 95H49Z'),
        ('3486C5','M42 21L58 21V25H42Z M44 54H56L55 59H45Z'))
    for y in range(28,53,5):z+=D('345675',43,y,1.1,1.5)+D('345675',57,y,1.1,1.5)
    return T(z,48,54,1.09,43)

@change(3038,3038,'El helicóptero lleva un fuselaje continuo, cabina envolvente, patines curvos y rotor de cola')
def chopper(i,k,a):
    z=layers(('577294','M4 23L13 24L21 43L43 44Q46 35 55 35L56 22H64V35C89 31 100 51 100 66Q94 77 83 77L86 83Q95 84 99 77Q97 88 90 89H33L31 84H42L48 74Q40 69 35 56L10 48Z M49 84H80L78 77H54Z'),
      ('7694B7','M13 29L19 44L43 46Q48 29 73 38L59 65L76 74H54Q41 71 38 54L13 46Z'),
      ('F0434F','M10 31L17 36L20 45L42 47Q51 31 76 41Q61 64 95 69Q86 78 54 72Q43 69 39 53L13 46Z'),
      ('BD2043','M44 56Q64 68 93 69Q54 81 44 56Z'),
      ('D9E7F4','M17 45L41 49L40 51L19 48Z M44 55Q65 67 92 66L94 69Q61 71 44 59Z M55 33V24H60V33Z'),
      ('23374D','M49 55Q48 41 58 41H78Q92 44 98 65Q61 67 49 55Z'),
      ('41B6D7','M52 54Q50 42 63 44L62 58Z M67 44Q88 41 94 63L66 59Z'),
      ('BEF8FF','M53 51Q55 44 62 45L54 53Z M68 55L75 45L84 48L78 58Z'),
      ('677F9E','M14 19Q28 14 56 18Q61 12 65 18L100 19L99 23L65 22L60 25L54 22L14 24Z'))
    z+=D('374460',12,40,12)+D('D2F5FF',12,40,9)+D('C12F3C',12,40,3)+P('C5E6FC','M17 19L57 19L18 21Z M62 19L95 20L65 21Z M35 85H89L79 87H37Z')
    z+=P('33465E','M7 31L15 41L18 49L9 40Z M3 45L11 38L21 35L13 42Z')
    return z

@change(3112,3112,'El arcoíris asoma entre dos nubes. Las franjas siguen el mismo radio y se ocultan bajo la espuma')
def rainbow(i,k,a):
    def cloud(x,y,r):
        return at(layers(('769DCE','M3 63Q0 42 19 40Q26 8 55 26Q71 19 81 42C103 40 104 76 79 76H19Q8 76 3 63Z'),
          ('BBDDF5','M7 61Q3 45 22 44Q26 11 55 30Q75 24 78 46C99 40 100 72 79 72H18Q9 72 7 61Z'),
          ('FFFFFF','M8 57Q8 43 26 47Q25 23 43 25Q54 24 61 39Q75 37 81 51Q71 47 59 58Q41 70 21 65Q11 65 8 57Z')),x,y,r)
    return T(a,50,42,.96)+cloud(20,80,.404)+cloud(79,78,.44)

@change(3132,3132,'El globo se estrecha en el nudo y la cinta gira bajo él. Brillos grandes sobre el látex')
def balloon(i,k,a):
    return layers(('535978','M52 66C78 79 28 82 59 97C20 87 69 75 49 70Z'),
      ('A71641','M49 67C11 54 1 3 43 1C91 -2 96 44 58 66L63 71L46 73Z'),
      ('F82951','M51 66C14 52 6 4 44 3C88 -1 93 45 55 65L59 70H50Z'),
      ('FF5564','M18 32C10 1 73 -15 76 28C71 60 33 65 18 32Z'),
      ('FF8991','M24 33C16 9 52 -2 64 14C37 10 38 26 24 33Z'),
      ('FFE9D9','M24 27Q21 15 38 10Q31 16 24 27Z M27 32L29 27L31 32Z M71 40Q72 50 59 58Z'),
      ('9C1740','M48 65Q54 68 60 64L61 67L48 69Z'))

@change(3198,3198,'El palo de diamantes comparte bisel, brillo superior y sombra inferior con corazones')
def diamonds(i,k,a):
    return layers(('781733','M50 2L87 50L50 98L13 50Z'),
      ('CA2145','M50 6L84 50L50 94L16 50Z'),('F33956','M50 7L78 46L50 88L18 49Z'),
      ('FF7382','M50 7L73 39Q52 19 22 48Z'),('FFDEE4','M47 16L26 42L45 26Z'),
      ('991739','M81 50L53 89L57 74Z'))

@change(3225,3225,'Los pliegues del sari caen desde la cintura y la cenefa dorada cruza el hombro')
def sari(i,k,a):
    return layers(('57285E','M14 36L28 11L43 7Q48 19 57 9L75 13L89 38L74 45L69 38L81 95H19L30 38L24 45Z'),
      ('993E93','M16 35L31 12L42 10Q48 21 59 11L74 15L86 36L75 42L69 33L78 91H22L31 31L23 42Z'),
      ('EA5489','M22 90L32 50L54 17L45 91Z M53 91L61 36L70 90Z M17 35L32 13L39 20L23 41Z'),
      ('FFD265','M19 37L29 30L26 40L23 42Z M73 39L86 33L86 37L75 43Z M21 89L78 87L80 94H20Z M26 55Q46 42 56 7L70 12Q58 39 24 64Z'),
      ('C2225A','M28 56Q48 42 58 8L66 10Q54 40 26 61Z M50 74L52 50L45 89Z M60 56L68 88H61Z'),
      ('FFE79D','M28 90L67 90L65 92H29Z M56 25L60 14L62 16Z'))

@change(3226,3226,'Bañador de una pieza con tirantes curvos, escote abierto, costuras y ribete en los laterales')
def bathing(i,k,a):
    return layers(('572878','M21 7L31 5Q39 36 50 37Q64 34 69 5L79 7Q74 22 84 33Q71 51 78 73Q62 76 56 95H43Q37 77 21 73Q28 53 16 33Q26 23 21 7Z'),
       ('A542BD','M24 9L29 8Q34 41 50 40Q65 37 71 8L76 9Q73 22 81 33Q67 57 75 71Q61 76 54 93L45 92Q37 76 24 71Q31 53 19 33Q28 23 24 9Z'),
       ('E953A4','M28 13Q39 59 74 31Q56 43 32 78L25 71Q32 58 24 42Z M46 90L68 43L68 71L55 91Z'),
       ('FF9AA4','M27 69Q49 39 80 34L75 42Q54 41 28 75Z M28 42L37 49L32 63Z'),
       ('FFE2BF','M28 67Q46 42 73 37Q50 45 28 71Z M23 29Q27 18 26 11L30 25Z'))

@change(3253,3253,'El casco de rescate gana visera, arnés, ventilación lateral y una cruz blanca sobre el frontal')
def helmet(i,k,a):
    return layers(('655770','M12 58L26 62C38 97 63 96 75 62H87C69 106 33 106 12 58Z'),
      ('98213A','M9 55C8 -11 91 -14 91 56Q104 66 96 72Q47 64 5 73Q-3 68 9 55Z'),
      ('D82944','M11 56C19 -10 87 -3 89 56Q99 62 96 69Q54 60 4 70Q2 64 11 56Z'),
      ('FF5750','M13 49Q18 14 42 12L39 52Z M58 14Q80 21 83 47L64 47Z M11 59Q53 51 91 57L94 64Q54 57 6 66Z'),
      ('841D3C','M13 51H27L25 35Q14 39 13 51Z M74 32Q84 36 85 51H76Z'),
      ('FFD37A','M22 32Q27 18 39 17L36 24Z M14 61Q43 55 66 59L20 63Z'),
      ('FDFBEE','M45 23H55V32H64V42H55V51H45V42H36V32H45Z'))

@change(3456,3456,'La trampa tiene una base de madera en perspectiva, un arco de alambre, un muelle y queso apoyado en la palanca')
def trap(i,k,a):
    z=layers(('61362D','M1 63L40 40L99 65V79L58 98L1 75Z'),('BB6A31','M3 63L40 43L97 65V77L58 95L3 74Z'),
       ('EDAF66','M3 63L40 43L96 65L58 86Z'),('FFCD83','M3 64L58 84L96 65V69L58 89Z'),
       ('253553','M20 66V21L58 5L62 7V50L55 52V14L27 24V68Z'),
       ('ACC2CE','M22 64V22L59 7V50L57 49V11L25 24V66Z'),
       ('855334','M21 65L57 49L74 67L60 75Z'),('AC580F','M45 65L48 46L75 53L78 69L59 76Z'),
       ('FFE064','M47 65L49 48L73 54L76 68L59 73Z'),('FF9E31','M59 73V61L73 54L76 68Z'))
    for x,y in [(52,56),(55,64),(66,65),(69,60)]:z+=D('CB701E',x,y,1.9)
    for n in range(5):z+=at(layers(('263650','M45 46Q57 37 57 57H51Q52 48 45 46Z'),('EBF9FF','M46 45Q54 43 54 51Z')),24+4*n,66-2*n)
    return z

@change(3521,3525,'Flechas de navegación con un contorno claro sobre fondos oscuros y letras en azul pizarra sobre fondos claros')
def arrows(i,k,a):
    # All contours in the existing master are retained. The final fill
    # should stay between the contrast limits of the two test surfaces.
    return [('B1D7F2' if c=='ABBFD7' else '637C98',d,t) for c,d,t in a]

@change(3600,3600,'El distintivo japonés de principiante gana borde, pliegue central y luz suave en los dos campos de color')
def beginner(i,k,a):
    return layers(('214839','M7 4L50 29L93 4V65L50 98L7 65Z'),('16AE74','M50 33L90 10V63L50 93Z'),
       ('FFCC3D','M10 10L50 33V93L10 63Z'),('FFF093','M13 15L48 36V45L18 27L15 61Z'),
       ('5DEE9C','M54 35L87 16V23L54 42Z'),('D88919','M11 61L47 82V90Z'),('097457','M53 91L89 63L89 49Z'))

