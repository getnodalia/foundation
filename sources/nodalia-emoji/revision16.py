# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R16. Anatomy, actions, pictograms and emblems."""
import revision15 as prev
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


def paths(a,j,*ds):
    z=a.copy()
    for n,d in enumerate(ds,j):
        c,_,t=a[n]
        z[n]=c,d,t
    return z

@change(2,2,'Ojos altos con luz arriba para separar la sonrisa abierta de la sorpresa')
def joyful(i,k,a):
    return a[:15]+twin(D(ink,32,40,6.8,11.3)+D('FFFEFA',30,36,2.2))+a[21:]

@change(18,18,'Estrellas de cinco puntas más abiertas con arista inferior y reflejo dorado')
def stars(i,k,a):
    eye=star('BE4226',27,39,23,5,.54)+star('FF8E1E',27,38,21,5,.54)+P('FFE08C','M27 18L31 33L44 34L29 37L24 45L24 37L11 34L22 32Z')
    return a[:15]+twin(eye)+a[21:]

@change(37,37,'Saludo con dedos alineados en la sien y muñeca en perspectiva')
def salute(i,k,a):
    return a[:22]+layers(
    ('A24D1C','M94 50Q82 42 76 34L59 38Q54 39 54 35L46 37C40 38 39 34 43 31L61 19Q71 12 78 17L98 28Q100 43 94 50Z'),
    ('EA8419','M94 47L77 31L57 36L64 30L45 35Q40 35 46 31L67 18Q71 15 79 19L97 29Z'),
    ('FFCB3B','M95 41Q84 36 78 28L72 25L44 34L63 21Q73 14 81 21L97 29Z'),
    ('C96C19','M49 32L67 23Q73 21 80 27Q72 23 68 26Z M61 31L71 27L78 29L70 29Z'),
    ('FFF19C','M53 28Q68 15 75 19L87 25Q74 20 69 21Z'))
@change(65,65,'Pañuelo plegado de borde curvo con dos dedos sujetando la esquina')
def sneeze(i,k,a):
    return a[:25]+layers(
    ('8698B6','M7 72Q23 68 42 47Q47 42 54 46Q71 67 92 77L75 81L62 96L44 89L28 98L24 82Z'),
    ('F5FBFF','M11 72Q24 70 43 48Q48 44 53 48Q69 66 87 76L72 78L61 93L43 86L29 95L26 80Z'),
    ('CADBF2','M49 53Q56 67 77 76L68 78L60 90L61 79L48 60L43 83L31 91Z M31 72L43 60L37 74Z'),
    ('FFFFFF','M48 48Q51 46 54 50L68 66L54 58L50 51L35 63Z'),
    ('B25A1B','M11 80Q5 70 19 63C29 55 42 60 39 66Q45 70 39 76L27 87Q17 94 11 80Z'),
    ('FFC136','M13 79Q8 71 20 65C28 59 40 60 36 66Q44 68 37 75L26 85Q19 89 13 79Z'),
    ('D9791D','M15 80Q26 65 36 66Q25 70 15 80Z M22 84L38 71Q33 78 22 84Z'),
    ('FFEF9D','M13 74Q23 59 32 63Q22 65 13 74Z M28 74Q35 67 38 69Z'))+a[33:]

@change(70,70,'Boca ondulada para dar continuidad al mareo de los ojos en espiral')
def dizzy(i,k,a):
    return a[:15]+P(ink,'M27 74C38 57 53 83 68 69Q75 65 72 73C62 90 43 65 32 78Q23 83 27 74Z')+a[16:]

@change(102,103,'Mandíbula abierta en arco y labio tenso para mostrar el esfuerzo')
def groan(i,k,a):
    return a[:-1]+layers((ink,'M22 76C27 48 73 48 78 76Q80 82 73 80Q50 73 27 80Q20 82 22 76Z'),
        ('BA5263','M33 76Q49 63 67 76Q51 72 33 76Z'))

@change(105,105,'Párpados apretados y soplos descendentes desde ambas aletas de la nariz')
def huff(i,k,a):
    return a[:15]+twin(P(ink,'M14 23Q24 29 42 30Q42 36 34 35Q20 33 14 23Z M15 39Q29 46 41 39Q31 54 15 39Z'))+a[19:20]+twin(layers(
        ('BBC9E0','M43 54L30 81Q24 91 17 86C5 92 0 78 7 73Q7 64 18 65L40 52Z'),
        ('FCFEFF','M42 53L28 78C28 85 19 87 16 82C6 88 1 77 10 74Q9 65 18 67Z'),
        ('DBE6F7','M16 83Q21 76 26 79Q22 79 16 83Z M10 74Q15 70 19 75Q14 73 10 74Z')))
@change(125,125,'Mirada de reojo y ceja arqueada para la sonrisa irónica del gato')
def smirk(i,k,a):
    return a[:24]+twin(P(ink,'M17 39Q26 26 40 35Q27 32 17 39Z M18 46Q31 41 42 42Q37 54 27 49L23 46Z')+D('FFF6DA',33,46,1.4))+a[30:]
@change(134,134,'Flecha parcialmente oculta por el corazón y punto de entrada visible')
def cupid(i,k,a):
    return layers(('7F491E','M6 88L83 9L90 17L12 94Z'),('FFC54D','M7 89L85 11L87 15L10 92Z'),
        ('28799B','M1 83L15 69L15 82L29 82L13 98L3 96Z'),('7DE5FF','M3 83L13 73L12 83L5 91Z M9 94L18 85L24 84L13 94Z'))+a[:4]+layers(
        ('AA2548','M44 45Q60 43 60 60Q55 50 44 45Z'),('94502A','M47 48L78 16L84 22L54 54Z'),
        ('FFD664','M48 48L79 17L81 20L52 51Z M62 12L97 2L88 36L78 21Z'),('FFF2A5','M69 13L93 5L78 18Z'))

@change(138,138,'Corazón latiendo más grande con dos pulsos a ambos lados')
def beat(i,k,a):
    return at(a[:4],50,54,1.25,1.21,ox=50,oy=62)+twin(P('D92154','M1 36Q5 9 32 14Q11 19 1 36Z M10 39Q15 17 40 22Q20 26 10 39Z'))
@change(144,144,'Llamas envolventes con lenguas doradas que cruzan el borde del corazón')
def flame(i,k,a):
    return layers(('D33021','M50 98C8 88 0 58 11 29Q13 42 22 42C16 26 31 16 24 6Q42 11 42 28Q54 25 57 1C76 13 62 32 77 35L84 17C109 62 80 85 50 98Z'),
        ('FF8321','M49 96Q4 77 13 44L28 51Q19 35 31 18Q33 32 46 35Q59 27 60 12Q68 20 66 35Q79 47 86 31Q100 67 49 96Z'),
        ('FFD33C','M51 97Q17 80 19 55Q33 57 34 36L44 45L59 27Q71 54 84 44Q94 69 51 97Z'))+at(a[3:],50,54,1.23,1.13,ox=52,oy=62)+layers(
        ('FF841B','M51 97C34 87 20 74 24 59L37 74L39 59L53 79L68 63L66 74Q78 69 81 60Q82 81 51 97Z'),
        ('FFE25D','M50 97Q30 83 32 74L45 85L46 71L55 87L71 75Q66 89 50 97Z'))


def palmar_paths(a,count,*ds):
    # The darkest tone has an additional enlarged rim in front of the stack.
    assert len(a) in (count,count+1)
    result=paths(a[-count:],0,*ds)
    if len(a)>count:
        c,_,t=a[0]
        result.insert(0,(c,ds[0],t))
    return result

@change(215,220,'Pulgar bajo la palma en escorzo, con la yema visible y sin uña')
def down(i,k,a):
    return palmar_paths(a,12,
      'M17 42Q28 52 34 71C39 89 55 84 49 69L42 52L46 42Z',
      'M20 43L36 70Q39 83 46 80Q52 78 43 63L38 52Z',
      'M35 64C39 67 42 79 46 77Q42 82 38 74Z',
      'M4 20C30 24 39 15 58 24L85 38Q96 43 98 54C100 62 96 65 91 62Q91 74 82 70Q80 82 69 76Q66 87 56 81L37 66C28 61 22 55 18 55L4 53Q0 37 4 20Z')

@change(347,358,'Pulgar lateral más largo con arco tenar, pliegue de oposición y nudillos recogidos')
def thumbs(i,k,a):
    # Draw only the palmar surface. The two orientations share one hand.
    return palmar_paths(a,10,
      'M35 93C36 75 29 68 18 62C6 56 -2 57 1 48Q4 38 28 44Q25 23 37 19Q43 8 55 15Q64 4 75 17Q90 12 92 32Q102 45 87 70Q81 80 82 94Q59 99 35 93Z',
      'M37 92Q38 70 19 60C10 55 0 54 3 48Q7 39 33 49Q32 17 43 23Q47 11 56 18Q67 7 76 20Q89 16 90 34C104 58 76 67 80 92Q58 97 37 92Z',
      'M40 89C41 76 30 63 13 55C-4 49 10 39 33 50L90 39Q97 48 86 65Q74 76 77 87Q61 91 40 89Z',
      'M26 50C41 55 43 72 56 74Q48 74 44 67Q44 74 50 80C39 75 46 62 26 50Z M46 61Q65 67 85 55Q71 67 46 61Z M44 85Q58 89 73 84Q64 91 44 85Z',
      'M4 51Q4 40 25 46Q9 45 4 51Z M24 53Q42 58 39 74Q35 61 24 53Z M54 70L82 61Q68 73 54 70Z M46 81Q62 84 74 77Q64 86 46 81Z')

@change(395,400,'Muñecas en diagonal y dedos que cierran el corazón sin cortes planos')
def heart_hands(i,k,a):
    # Work from the seven actual hand inks, after any contrast underlays.
    assert len(a) in (14,70)
    left=paths(a[-14:-7],0,
        'M1 82Q9 67 6 53C4 40 12 26 23 18Q39 7 49 21Q53 26 51 36Q50 45 42 39Q31 27 24 39C20 48 29 55 37 60L49 69Q55 74 50 83C46 90 36 83 32 81L21 75L14 93Q4 91 1 82Z',
        'M3 82Q10 68 8 53Q4 36 24 20Q35 10 48 23Q51 28 49 37Q46 42 40 34Q26 24 22 38Q16 51 37 63L48 71Q53 78 47 83Q42 86 20 72L13 91Q6 89 3 82Z',
        'M5 80Q11 69 9 49Q11 28 32 20Q49 19 48 34Q48 39 42 33Q27 20 19 38Q17 54 35 64L47 72Q52 80 46 81Q41 81 26 71L18 67L12 87Z',
        'M8 57Q12 43 23 44L25 50Q17 44 8 57Z M8 46Q13 32 29 32L23 38Q14 35 8 46Z M11 35Q18 19 37 22Q23 24 11 35Z M9 64Q18 54 32 60Q20 57 9 64Z')
    hands=twin(left)
    assert len({c for c,_,_ in hands})>=5
    if len(a)>14:
        rim=[(a[0][0],left[0][1],a[j][2]) for j in range(0,56,14)]
        hands=twin(rim)+hands
    return hands
@change(517,522,'Flequillo de mechones redondeados y frente despejada para el rostro infantil')
def kid(i,k,a):
    return paths(a,8,'M16 45C9 42 8 33 12 28Q8 15 21 13Q23 6 36 7Q48 -2 61 6Q74 4 80 13C92 15 91 29 87 33Q88 41 83 46L78 32Q67 34 61 26Q54 34 41 27Q37 34 23 31Z',
        'M15 28Q10 15 29 15Q20 17 15 28Z M24 25Q25 12 39 13Q52 4 60 12Q48 10 42 20Q35 15 24 25Z M63 11Q80 10 84 26Q75 16 69 20Z')
@change(697,714,'Labios fruncidos y barbilla marcada para leer el mohín a escala de interfaz')
def pout(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M37.0 66.5'))
    z=paths(a,j,'M36 68Q39 61 50 64Q61 61 64 68Q59 68 50 71Q41 68 36 68Z')
    return z[:j+1]+P('E17970','M45 63Q50 62 55 63Q51 65 45 63Z')+z[j+3:]
@change(1183,1200,'Pelo del gorro de guardia con perfil de mechones y sombras en las sienes')
def sentry(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M15 43C6'))
    return paths(a,j,'M14 44L12 39L10 40L11 29Q7 22 14 15L12 14L21 7L20 5L32 3L30 1L46 1L50 -1L63 1Q80 -1 86 16L89 16L88 26L90 31L86 42L83 40Q61 48 14 44Z',
    'M15 40Q10 33 14 27Q10 19 23 9L21 8L36 4L34 3L64 2Q80 1 84 16L80 13L86 25L83 24L85 37Q49 32 15 40Z',
    'M16 31Q15 7 39 3L34 9Q47 2 62 3Q44 8 38 18L41 9Q23 20 16 31Z M21 37Q25 21 36 17L31 24L38 19Q30 27 29 35L27 29Z M41 31L50 14L46 26L59 11L57 19L65 14L51 31L53 24Z M63 3Q81 4 83 21L75 12L77 18Z',
    'M20 17Q21 9 34 6L27 12L27 9Z M36 9L46 4L57 3L48 6Z M16 24L20 18L19 23Z M32 14L28 21L38 12Z M51 10L63 5L57 11Z M69 8L74 10L78 16Z')
@change(1351,1356,'Aureola más próxima al rizo y una proyección más ancha sobre la cabeza')
def cherub(i,k,a):
    return a[:-4]+at(a[-4:],50,15,1.08,.87,ox=50,oy=7)
@change(1393,1410,'Cuello alto de capa, pliegues violetas y broche de rayo para el villano')
def villain(i,k,a):
    return twin(layers(('201B32','M4 96Q6 80 20 77Q8 64 4 47Q19 60 32 58L36 78L50 93L50 99Z'),
        ('673A89','M8 91Q9 81 26 79L10 56L30 61L35 79L47 95L24 84L29 90Z'),
        ('C454ED','M9 54L31 62L34 72Q26 65 9 54Z')))+a[:-6]+twin(P('221B39','M4 55Q14 72 39 80L51 94L50 98L5 95Q6 83 16 77L21 78Z')+P('653A93','M12 67Q22 78 39 82L48 93Z M20 81L38 86L31 87Z'))+P('A3F652','M47 78H59L52 85H57L44 98L47 89H41Z')
@change(1509,1526,'Palmas apoyadas en el cuero cabelludo, con muñecas que continúan hacia arriba')
def massage(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M11 -1L28 -1L32 8Q46 16 45 24Q44 29 38 25Q41 34 34 32Q33 40 27 37Q24 43 18 38Q13 40 10 34C6 28 5 19 10 11Z'),
       (b,'M13 0L26 0L30 9Q45 18 43 24L33 18L37 28Q37 34 32 29L30 20L31 33Q30 38 27 34L22 21L25 35Q24 41 19 35L15 22Q21 40 14 35C8 27 8 18 12 12Z'),
       (m,'M11 18Q10 29 17 34L16 38Q6 32 9 21Z M17 18L23 35Q25 39 20 36Z M23 15L30 34L27 34Z M30 12L37 28L34 27Z'),
       (h,'M15 2L22 2Q19 12 11 17Z M16 13Q19 12 21 20Z M23 11L26 13L28 20Z M30 10L35 13L38 18Z'))
    return a[:-8]+twin(z)

@change(1671,1706,'Unión visible de la rueda antivuelco al bastidor de la silla eléctrica')
def caster(i,k,a):
    z=paths(a,44,'M76 78Q82 82 85 87L93 88L93 92L84 92L74 86Z')
    return z
@change(1918,1923,'Galope en suspensión con carpos flexionados, corvejones y cascos separados')
def race(i,k,a):
    z=paths(a,0,
        'M27 53L40 58Q34 66 23 67Q21 74 31 80L29 85Q16 79 15 68Q13 63 17 61Z M61 57L76 54Q74 66 64 68Q60 69 63 72L73 80L70 85L55 76Q48 72 54 66Q62 64 61 57Z',
        'M68 45C82 28 87 46 99 38Q98 46 90 46L97 49Q89 53 81 47L89 54Q83 56 77 52Z',
        'M2 49L16 34Q22 25 28 26C39 25 41 44 55 44Q81 34 84 49Q87 56 81 61L85 69L97 77L95 83L79 74L70 63Q55 67 40 65L21 61L6 72L2 68Q13 56 19 55L27 55L31 44L24 42Q22 49 8 55Q1 56 2 49Z',
        'M4 48C12 41 20 28 27 28Q34 28 38 40Q46 48 65 44Q78 39 82 49Q84 54 78 60Q78 68 90 75L81 72L73 60Q53 67 32 60L20 58L7 67L19 57L29 57Q30 51 35 42Q24 35 20 44L6 52Z',
        'M28 34Q37 33 38 47L34 45Z M29 57Q34 48 39 54Q34 54 29 57Z M63 48C72 40 82 44 81 54Q75 46 63 48Z M19 34L14 42L6 49Q7 44 19 34Z M76 43Q83 36 94 43Q82 40 76 43Z',
        'M3 47L11 52Q2 60 2 51Z M20 30L21 20Q25 20 26 26Q42 22 46 35L41 34L46 42Q39 39 33 32Q28 29 20 30Z M1 67L5 65L8 70L2 75Z M26 83L30 79L35 83L32 88Z M69 84L73 79L79 83L76 88Z M92 81L95 76L100 79L98 85Z')
    return z[:21]+D('28273F',29,20,2.1,2.4)+D('FFFEFA',28.5,19,.65)+P('3D2630','M23 23Q28 25 32 23Q28 28 23 23Z M36 15Q45 13 45 20L40 25L40 18Z')+z[25:]
@change(2039,2074,'Agarre más bajo con guante, codo flexionado y hueco hasta la potencia')
def cycling(i,k,a):
    j=15 if i<2057 else 18
    z=paths(a,j,'M20 74L30 52L23 42Q19 42 20 49L16 50Q11 37 24 37L34 39L34 42H29L35 51L34 55L24 76Z')
    z=paths(z,j+10,'M34 28L42 32Q40 44 34 43L22 41L20 36L31 35Z',
        'M34 28L41 31L34 40L22 39L22 36L33 36Z')
    return z[:j+12]+P('1A324F','M18 36Q22 33 27 35L25 42Q21 44 19 41L16 43Q14 39 18 36Z')+P('65CADF','M18 37L24 36L24 39L17 39Z')+z[j+12:]


@change(2644,2644,'Cuatro patas con pezuñas escalonadas y sombra bajo el vientre')
def pig(i,k,a):
    return layers(('AE526B','M33 59L51 63L47 76L47 84H37Z M61 63L83 57L68 76L70 83L59 83Z'),
        ('763449','M36 80H47V85H35Z M59 79H70L72 84H59Z'))+paths(a,1,
    'M7 56L14 47Q19 34 31 33L27 19Q41 14 49 29C74 25 95 36 90 60Q86 68 85 71L85 86H72L67 72Q55 77 37 72L33 86L20 86L22 70Q11 69 7 56Z',
    'M11 56L17 48Q24 33 44 33Q82 22 88 49Q91 62 83 69L83 81H74L71 67Q53 75 34 68L32 83H23L25 66L19 67Z',
    'M20 46Q26 33 39 36Q31 38 20 46Z M47 37Q72 24 84 47Q70 36 47 37Z M73 61L82 57L77 67Z',
    'M30 22Q43 20 45 35L34 43Z M20 62Q27 69 36 60Q31 75 20 62Z',
    'M20 82H34L33 87H27L26 84L25 87H19Z M72 82H85V87H78L77 84L76 87H71Z')

@change(2645,2645,'Jabalí de perfil con pelaje erizado, colmillo, oreja y hocico alargado')
def boar(i,k,a):
    return layers(
    ('493034','M7 53Q22 51 24 37Q35 16 54 17L65 11L63 16L78 11L75 18L91 18L86 23L98 31L93 36Q101 51 92 69L92 78L79 74L72 87L63 79L54 89L51 79L37 85L38 78L28 80L12 78Q4 76 7 53Z'),
    ('86503A','M10 55Q24 54 28 36Q39 17 61 19L57 23L74 17L69 23L84 21L80 26L94 31L89 34L95 49L90 46L91 73L79 67L71 80L63 73L55 84L54 72L40 81L42 73L27 78L10 73Z'),
    ('673834','M10 62Q32 61 43 48Q57 54 70 44L66 59L83 52L77 64L69 65L63 72L58 65L41 75L25 77L9 72Z'),
    ('AB7049','M17 56Q24 52 30 37Q39 18 61 21L49 25L60 26L43 34L65 29L48 39L35 39L28 54L39 49Q26 61 17 56Z M72 32L84 31L74 38L83 35L70 48Z'),
    ('4A2A2D','M48 33Q56 24 76 23Q68 39 61 43L58 51Z M4 53Q17 45 23 73L14 82Q3 80 4 53Z'),
    ('B67954','M51 34L71 26L62 43L58 45Z M6 56Q13 50 18 70Q15 79 9 77Z'),
    ('673530','M56 35L67 30L59 41Z M11 59Q16 62 15 71Q9 69 11 59Z'),
    ('FFF5D4','M33 43Q38 38 48 38Q43 54 33 47Z M23 73Q38 72 43 55Q46 77 26 79Z'),
    ('271B24','M35 42L45 40C43 53 34 51 35 42Z M35 59Q47 64 58 54Q48 68 35 59Z'),
    ('FFFCF1','M36 43L39 42L39 45L36 46Z M25 74Q37 72 42 61Q37 75 25 76Z'),
    ('D2965C','M33 32Q39 23 51 22L40 29L45 28Z M47 51L63 45L54 51L61 49L55 54Z M81 26L87 29L77 28Z'))
@change(2677,2677,'Almohadillas con un borde azul más claro para fondos oscuros')
def paws(i,k,a):
    return [({'26314D':'465981','526885':'738EAD','8095AC':'A9BDCF'}.get(c,c),d,t) for c,d,t in a]

@change(2702,2702,'Caparazón abombado con placas, cuello curvo y patas apoyadas')
def tortoise(i,k,a):
    return layers(
    ('164C39','M4 63Q15 63 21 55H61Q75 57 74 35Q77 17 92 24Q105 30 96 44Q93 50 83 49Q81 61 73 66L74 82H61L56 73L43 74L37 83L27 83L27 75L17 82L12 80L14 68Z'),
    ('579E42','M6 64L22 60H66Q76 56 76 36Q78 20 91 26Q103 36 94 44Q89 47 82 45Q79 65 67 66L71 80L63 80L58 69L43 71L35 81H29L31 72L17 79L18 66Z'),
    ('B6D94E','M73 58Q79 50 79 40Q98 48 98 36Q98 27 88 26Q79 26 78 35Q78 49 73 58Z M17 66L33 71L26 74L19 73Z'),
    ('2A3D2B','M84 33Q91 27 91 36Q89 42 84 38Z M87 42L97 40Q94 45 87 42Z'),
    ('FFFEFC','M85 34L88 33V36H85Z'),
    ('365132','M7 62C11 4 68 4 76 61L65 70Q32 80 7 62Z'),
    ('86BE3E','M10 60C15 9 66 8 73 60Q43 72 10 60Z'),
    ('498537','M13 57Q14 44 22 39L30 44L28 58Z M24 36L29 25L43 22L47 33L33 41Z M35 44L48 37L56 46L53 60L32 60Z M50 24Q64 31 68 44L59 43L51 34Z M60 47L69 48L72 58L57 59Z'),
    ('BDE568','M17 49Q22 27 42 23L30 29L25 38Z M39 45L47 40L51 44L45 44L36 53Z M58 34L64 40L60 40Z'),
    ('E4BE54','M9 60Q42 68 74 59L68 66Q40 77 12 65Z M16 79L21 75L20 79Z M70 78L74 82L68 81Z'),
    ('FFF29C','M13 61L30 64L27 67L18 65Z M35 65H51L48 68H39Z'))
@change(2707,2707,'Cuello de saurópodo en curva, vientre claro, cola afinada y cuatro patas')
def sauropod(i,k,a):
    return layers(
    ('125559','M34 59L45 62L44 83L49 86L48 89H37Z M48 59H59L58 82L62 89H51Z'),
    ('0E555B','M1 34Q18 57 34 49Q47 42 58 45C74 51 62 5 82 6Q96 5 99 19Q98 27 84 25C75 30 87 52 72 69Q68 77 73 93H57L52 76L40 77L35 94H21Q28 79 25 65Q7 60 1 34Z'),
    ('21B59D','M5 42Q22 58 37 50Q47 44 60 48C77 50 65 7 83 8Q95 9 97 19Q96 25 82 23C73 30 85 52 70 67Q65 78 70 91H59L55 73L38 74L33 92H24Q30 76 27 63Q14 61 5 42Z'),
    ('8EE0AC','M6 44Q23 58 39 52Q50 46 61 51Q41 49 35 55Q17 58 6 44Z M66 49Q69 44 71 26Q73 9 83 9Q76 14 74 29Q73 48 66 49Z'),
    ('FBE589','M41 70Q51 72 60 67L55 73L41 74Z M68 65C81 48 70 27 83 21Q89 24 96 20L83 23C74 30 85 51 68 65Z'),
    ('117671','M24 91L28 86L28 91L31 87L32 91Z M59 90L61 86L63 91L66 87L68 91Z M32 55L39 54L37 58L32 59Z M45 54L51 51L55 55L50 60L45 58Z M60 55L64 53L64 58L60 59Z M53 74L49 65L57 69Z'),
    ('263949','M87 19Q98 21 97 16Q99 24 87 19Z M93 15H95V17H93Z'))+D('113749',83,15,3.8,4.2)+D('FFFFFF',82,14,1.3)

@change(2723,2723,'Langosta de pinzas dentadas, patas articuladas y abdomen segmentado')
def lobster(i,k,a):
    side=layers(
      ('A72A39','M47 58L21 52L12 66L15 56L20 49L45 54Z M45 63L25 61L18 74L19 65L23 57L45 59Z M44 68L30 70L24 81L27 67L42 64Z M44 49L22 39L17 32L23 27L29 36L45 42Z'),
      ('EF4B32','M40 56L22 51L15 59L20 49Z M39 62L24 59L20 67L23 57Z M38 46L24 40L20 34L26 33Z'),
      ('A32130','M25 35C7 43 -5 19 9 4Q9 16 20 21L20 18L25 19L24 12L19 4C36 9 43 28 25 35Z'),
      ('FF5334','M24 33Q2 36 8 10Q11 24 26 24L28 18L24 9Q43 22 24 33Z'),
      ('FF9A56','M9 16Q11 29 24 30Q6 32 9 16Z M29 14L33 19L33 25Z'),
      ('922433','M47 41Q43 19 32 1Q46 15 49 41Z'))
    return twin(side)+layers(
      ('8B2337','M43 79Q18 95 43 96L50 93L57 96Q83 95 57 79L64 49Q63 32 50 33Q37 32 36 49Z'),
      ('E14A35','M44 80L35 92L45 91L50 94L56 91L65 92L56 80L62 48Q59 35 50 35Q40 35 38 48Z'),
      ('FF7245','M42 54Q39 31 53 36L59 47L57 56Z M48 83L54 84L51 92L47 90Z'),
      ('9F2830','M38 52Q49 59 62 52L61 56Q52 61 39 55Z M40 61Q49 66 60 61L60 64Q49 69 40 64Z M42 70Q49 73 59 70L59 73Q50 76 42 73Z M43 78Q52 80 57 78L57 81H43Z'),
      ('FFB96D','M42 49L44 39L50 39Z M42 58H52L44 61Z M44 67H55L45 69Z M45 75H54L46 77Z'))+twin(D('331D33',41,35,3.8)+D('FFFFFF',40,34,1.2))

@change(2758,2758,'Ramas escalonadas con puntas irregulares y bordes verdes sobre fondo oscuro')
def fir(i,k,a):
    z=layers(('693D31','M42 69L59 70L60 96H39Z'),('B97845','M43 75L52 71L49 96H42Z'))
    for y,v in ((57,.98),(40,.81),(23,.63),(5,.46)):
        z+=at(layers(('0C523F','M50 0Q40 19 9 32L22 31L3 41L30 39L24 44L51 39L70 44L67 39L96 42L80 32L90 32Q62 20 50 0Z'),
          ('208559','M50 1L41 24L49 21L36 36L39 29L16 38L39 22L29 24Z M53 12L71 27L64 26L82 37L59 31Z'),
          ('64B968','M47 7Q41 19 22 29L40 23L35 28L48 20Z M56 21L62 30L67 31Z'),
          ('174F42','M51 25L62 40L52 36L38 41Z')),50,y,v,.84,50,0)
    return z

@change(2762,2762,'Panícula curvada con granos unidos al tallo, espiguillas y hojas finas')
def rice(i,k,a):
    z=layers(('4F8239','M8 96Q31 9 65 16L88 28Q46 1 23 62Q55 29 64 32Q32 47 13 96Z'),
      ('92B435','M16 87Q9 39 37 11Q16 47 16 87Z M19 79Q44 38 54 42Q27 64 19 79Z'),
      ('B2791E','M28 34Q62 1 95 43Q61 4 28 39Z M40 28Q69 14 88 64Q65 23 40 30Z M39 29Q60 31 67 72Q56 36 38 31Z'))
    for x,y,r in [(36,28,44),(49,19,66),(63,16,85),(78,21,115),(89,32,143),(55,32,135),(70,39,143),(81,54,151),(48,46,161),(61,56,160),(67,73,170)]:
        z+=T(layers(('BD7624','M50 37Q61 51 50 62Q39 56 50 37Z'),('FFD452','M50 39Q58 54 49 60Q42 55 50 39Z'),('FFF2A5','M49 44L48 55L46 53Z')),x,y,1,r)
    return z


@change(2787,2787,'Fresa con semillas en pequeños alvéolos, brillo de piel y cáliz abierto')
def berry(i,k,a):
    z=layers(('A12544','M48 94C26 91 -2 41 18 24Q34 10 69 17C112 27 70 98 48 94Z'),
      ('EF304A','M47 91C23 86 0 34 25 24Q45 13 71 21C97 36 62 96 47 91Z'),
      ('FD5460','M20 59C2 15 68 13 71 36Q49 21 20 59Z'),
      ('14844B','M48 23Q44 8 50 4L54 5L53 19Q65 9 83 11L63 21L78 25L55 28L52 39L44 27L23 34L34 22L17 19Q29 10 48 23Z'),
      ('83C346','M24 18L47 23L37 19L44 24Z M54 23L72 14L64 21Z M38 24L50 24L51 34L45 26L30 31Z'))
    for x,y in [(24,41),(39,37),(60,37),(74,34),(31,54),(47,50),(66,48),(42,66),(57,63),(49,79),(76,46)]:
        z+=D('CB2044',x,y,3.3,4.7)+D('FFD078',x,y+1,2.1,3.5)+D('FFFECD',x-.75,y,.74,1.3)
    return T(z,angle=12)
@change(2790,2790,'Tomate lobulado con sombra debajo de las hojas y luz en el hombro')
def tomato(i,k,a):
    return layers(
      ('A72A2B','M48 22C92 4 113 69  70 85Q50 98 24 83C-7 67 5 11 48 22Z'),
      ('EC3D28','M49 24C91 9 105 68 70 81Q49 94 27 80C-4 63 8 13 49 24Z'),
      ('FF6951','M36 28Q57 33 49 41Q68 29 82 40Q68 19 36 28Z M13 51Q16 29 35 29Q20 36 13 51Z'),
      ('D12614','M45 27Q33 41 54 46Q44 41 56 34L74 34L63 25Z M20 69Q48 90 76 74Q48 96 20 69Z'),
      ('167040','M43 23Q48 11 42 5Q54 3 52 21Q65 16 78 19L57 25L72 32L52 29L47 40L42 29L23 34L37 25L21 18Z'),
      ('7BBE41','M46 9L49 22L46 24Z M27 21L43 25L31 30L39 26Z M51 23L67 19L55 24L61 28L51 26L47 34Z'),
      ('FFC79F','M18 45Q17 51 24 48Q24 42 34 38Q25 36 18 45Z'))
@change(2814,2814,'Cruasán de puntas curvas con capas de masa y un centro más alto')
def croissant(i,k,a):
    return layers(('87392A','M6 80Q0 68 10 46Q6 35 26 27Q31 12 50 13Q70 12 74 27Q94 35 90 46Q100 68 94 80Q88 91 70 70Q63 71 59 64Q49 69 40 64Q34 71 30 70Q12 91 6 80Z'),
       ('E88625','M8 80Q2 64 13 45Q9 35 29 29Q33 15 50 15Q67 14 71 29Q90 35 87 46Q97 65 92 79Q88 87 72 67L62 65L56 61L42 60L30 67Q10 86 8 80Z'))+twin(layers(
       ('AB5121','M10 45Q24 42 27 52Q18 52 9 63L9 58L20 50Z M28 28Q42 36 38 63L31 66Q37 43 23 32Z M8 70L23 59L15 69Z'),
       ('FFBB48','M28 34Q37 50 30 66L25 61Q26 47 14 44Q14 39 28 34Z M10 65Q13 55 21 54L11 72Z'),
       ('FFDF86','M16 42Q21 35 27 37L24 40L28 43Z M12 64L21 57L20 61Z')))+layers(
       ('FFB338','M30 28Q40 7 70 24L59 60Q50 64 40 60Z'),
       ('FFE397','M33 28Q42 14 66 23Q52 21 39 32Z M37 35Q45 27 59 28L45 33L40 44Z'),
       ('D37921','M38 52Q51 56 62 47L59 53L40 57Z M42 47L59 44L51 48Z'))
@change(2832,2832,'Papel de aluminio con base redondeada, dobleces y sombra del relleno')
def tortilla(i,k,a):
    return paths(a,len(a)-3,
       'M19 48L42 58L70 48L79 54L74 85Q70 99 46 95Q30 94 26 85Z',
       'M21 51L43 60L73 50L76 54L68 62L75 61L72 85Q66 97 36 90L29 84Z',
       'M22 53L56 62L33 63L52 74L32 69L38 85L30 81Z M40 87Q60 89 71 80L64 90Z M55 57L71 52L67 56Z')
@change(2845,2845,'Salero de vidrio con cuello metálico perforado y cristales en el fondo')
def salt(i,k,a):
    z=layers(('526880','M25 35V17Q26 7 49 7Q76 6 76 17V35L82 44V83Q80 95 50 95Q19 94 18 83V44Z'),
       ('C6E2EB','M28 31H72L79 44V81Q79 92 50 92Q22 91 21 81V44Z'),
       ('F9FCFF','M24 49Q41 55 76 46V80Q70 88 47 87Q27 87 24 80Z'),
       ('A7C6D9','M59 85L74 81L75 47L68 43L63 48L68 53L65 77Z M27 70H30V73H27Z M45 62H48V65H45Z M50 78H54V81H50Z M35 57H37V60H35Z'),
       ('FFFFFF','M28 39L36 42L30 67Z M42 38L58 41L45 44Z'),
       ('798BA3','M27 17H74V34Q49 43 27 34Z'),
       ('DDE4EE','M27 17C27 7 74 7 74 17C74 29 27 28 27 17Z M31 24L41 27V35L31 33Z M55 27L65 26L58 36Z'))
    for x,y in ((36,17),(46,14),(57,14),(66,17),(50,20)):
        z+=D('364358',x,y,3,2)
    return T(z,angle=16)
@change(2873,2873,'Onzas de chocolate en relieve y lámina de plata con borde rasgado')
def cacao(i,k,a):
    z=layers(('532E2D','M24 8H77V86H24Z'),('945137','M26 10H75V62H26Z'))
    for x in (27,51):
        for y in (11,29):
            z+=at(layers(('56282A','M0 0H22V16H0Z'),('B86B43','M0 0H22L17 4H4V12L0 16Z'),('83452F','M4 4H18V12H4Z')),x,y,1,1,0,0)
    z+=layers(('96A6BD','M19 50L24 45L33 48L45 44L60 47L77 43L82 56V88H19Z'),('FFFCF1','M20 50L24 45L33 50L45 44L41 52L59 48L77 43L68 51L78 54L46 68Z'),
      ('A41F47','M19 53L50 65L81 51V95H19Z'),('EC3455','M21 55L50 67L79 54V89H21Z'),
      ('FF7382','M25 58L34 63L32 84L25 88Z'),('FFE88B','M38 76L51 71L63 76L51 82Z'))
    return T(z,angle=26)

continents={
2905:('M10 43L17 34L31 33L33 37L47 37L50 33L56 42L63 49L72 47L67 55L61 58L62 67L55 74L54 83L45 87L40 79L40 70L35 65L38 57L33 52L19 54L11 50Z M34 30L27 32L22 29L27 25L35 26L34 21L43 20L44 15L56 8L72 12L84 21L89 30L78 28L80 34L90 35L94 40L91 51L83 50L80 59L74 49L77 45L69 43L62 47L54 34L65 34L60 30L51 32L44 29L40 32L36 27Z M24 19L27 21L20 24Z M66 68L68 65L65 75L62 73Z','M14 43L21 35L32 36L40 42L25 40L19 47Z M45 21L56 10L64 14L55 16Z'),
2906:('M9 35L15 23L29 13L46 7L55 11L50 17L45 15L49 24L58 16L66 22L61 27L69 28L58 32L54 40L49 40L52 45L44 40L39 43L43 49L50 51L53 48L64 48L70 55L82 59L76 69L70 71L65 81L59 82L58 88L60 91L55 90L51 83L52 72L46 67L44 57L48 54L40 51L31 41L27 38L30 46L20 35L19 30L13 34Z M58 8L70 11L80 17L75 20L65 18Z M56 44L63 45L64 48L58 47Z','M16 30L28 16L43 13L32 23L39 26L23 25Z M48 59L55 50L66 54L54 57L51 64Z'),
2907:('M6 41L11 29L21 17L33 11L50 6L69 10L81 18L84 24L74 21L78 31L71 25L59 28L54 33L57 38L51 42L47 39L48 48L41 53L41 60L32 53L33 46L28 42L24 43L19 52L14 44L9 45Z M61 30L65 34L62 41L56 42L61 38Z M30 55L37 61L45 64L38 66Z M45 57L53 53L52 62L46 63Z M58 61L65 60L74 64L70 67Z M48 74L55 70L61 66L64 72L69 68L78 81L70 87L63 82L55 84L48 82Z M76 81L82 76L79 82L74 85Z','M15 28L27 17L42 12L47 17L61 15L50 22L33 20L22 29Z M51 76L60 69L58 77Z')}
@change(2905,2905,'Europa y África con Mediterráneo, cuerno de África y Madagascar separados')
@change(2906,2906,'América con istmo estrecho, Caribe y cono sur sobre el océano')
@change(2907,2907,'Asia y Oceanía con Japón, archipiélagos y Australia diferenciados')
def globe(i,k,a):
    d,h=continents[i]
    return paths(a,4,d,d,h)


@change(2947,2947,'Torre de Tokio con patas arqueadas, celosías y dos miradores en perspectiva')
def tower(i,k,a):
    z=twin(layers(('A03233','M48 13H51L48 55L39 77L32 83L21 96H5Q34 74 42 39Z'),
        ('F05238','M47 22L49 33L42 61L29 78L13 92L19 83L34 69L40 52Z'),
        ('FFFBED','M43 32L49 34L47 42H41Z M32 66H42L34 74L28 73Z M22 83L28 85L25 88L18 87Z'),
        ('AD3237','M46 34L51 46L42 53H51V56H39V52L49 45L44 36Z M34 60L51 71H45L31 63Z M34 72L50 62L51 66L34 76Z M20 85L40 74L35 81L15 91Z')))
    for w,y in ((11,28),(22,55)):
        z+=layers(('423149',f'M{50-w} {y}h{2*w}l-3 10H{53-w}Z'),('FCE4C1',f'M{50-w} {y}h{2*w}v4H{50-w}Z'),('77B6DF',f'M{54-w} {y+5}h{2*w-9}v3H{54-w}Z'))
    return z+layers(('862834','M23 74Q50 68 77 74L75 79Q50 73 25 79Z M47 6H53V27H47Z'),('FFFCF1','M47 12H53V18H47Z'))+D('FC4839',50,5,3)

@change(2968,2968,'Bastidor de la noria con patas abiertas, tirantes y anillo coral')
def ferris(i,k,a):
    z=paths(a,0,'M45 45L17 94H29L50 56L71 94H83L55 45Z')
    z[1]=('D84863',*a[1][1:])
    return z[:1]+P('8BA5C5','M48 45L25 91H22L46 45Z M52 45L78 91H75Z M25 85H75V88H25Z')+z[1:]

@change(3003,3003,'Carrocería de scooter con moldura, ventilación, retrovisor y piloto')
def scooter(i,k,a):
    return a+layers(('124E61','M57 69Q61 47 80 50Q95 51 96 63L72 66Z'),
        ('24AEB2','M60 67Q66 48 84 52Q92 54 93 61Z'),
        ('86E1D9','M66 59Q76 48 89 56Q79 53 66 59Z M26 36Q29 38 22 51L14 54Z'),
        ('304460','M63 64L69 59L77 58L70 61Z M71 64L77 60L83 59L78 62Z'),
        ('EF4450','M91 54Q98 52 98 58L95 61Z'),('CCD9E7','M33 73L62 71L57 75L37 76Z'))

@change(3032,3032,'Alas barridas simétricas, estabilizadores de cola separados y motores carenados')
def plane(i,k,a):
    w=layers(('244569','M44 32L6 55Q2 58 3 66L44 56L46 74L30 88L30 94L50 89L50 31Z'),
      ('A8C6DD','M45 34L6 56L4 64L45 54L47 76L32 88L32 92L50 87L50 33Z'),
      ('F9FEFF','M44 35L10 55L10 58L44 46Z M47 78L36 87L45 84Z'),
      ('038C94','M12 52L10 62L4 64L5 56Z M32 88L37 84L36 91L32 92Z'),
      ('264568','M21 45Q22 38 28 41L30 53L20 56Z'),
      ('BADEEF','M22 44L28 43L28 52L22 53Z'),
      ('487092','M22 50L28 48V52L22 53Z'))
    return [(c,d,a[0][2].transform(t)) for c,d,t in twin(w)]+a[14:]
@change(3106,3106,'Tres copos con ramas a diferente altura y núcleos luminosos')
def flurries(i,k,a):
    z=a[:5]
    for x,y in [(22,75),(49,84),(76,74)]:
        for j in range(6):
            z+=T(P('318FD1','M48 50V43L44 40L44 37L48 40V36H52V40L56 37V40L52 43V50Z'),x,y,.9,60*j)
        z+=D('A5EAFF',x,y,3)
    return z

@change(3137,3137,'Abanico plegado, tablilla ceremonial, mangas cruzadas y brocado en los kimonos')
def court(i,k,a):
    return a[:-2]+layers(
      ('FFC86D','M13 68L23 73L18 76Z M35 68L41 75L29 74Z M56 72L61 70L66 76Z M81 71L90 76L79 77Z'),
      ('AE4D2B','M57 64Q72 52 87 64L72 76Z M22 56L30 56L28 70H24Z'),
      ('FFF0C3','M59 64Q72 54 85 64L72 74Z M23 57L29 57L27 69H25Z'),
      ('F25A46','M62 62L71 72L67 60Z M69 60L72 72L74 60Z M77 60L73 72L82 62Z'),
      ('FFDD6F','M59 63Q72 51 85 63Q72 56 59 65Z M70 73H74L73 76H71Z'))

@change(3222,3222,'Calcetines de punto con talón, puño de canalé y puntera reforzada')
def socks(i,k,a):
    def sock(base,edge,heel):
        return layers((edge,'M32 9H72V65Q72 83 53 84L23 94C1 97 -2 73 16 66L32 59Z'),
        (base,'M35 12H69V66Q69 78 54 80L20 91Q9 92 8 81Q7 71 20 68L35 61Z'),
        (heel,'M35 14H69V23H35Z M35 27H69V31H35Z M35 35H69V38H35Z M8 80Q7 72 18 69Q32 74 30 88L18 91Q8 91 8 80Z M69 56Q51 56 51 81Q70 79 69 67Z'),
        ('FFFFFF','M37 18H39V23H37Z M42 18H44V23H42Z M46 18H48V23H46Z M12 79L17 73L20 74L14 81Z'))
    return T(sock('467DD9','284E9B','BCEAFF'),40,44,.85,9)+T(sock('DD3767','983558','FFE4D1'),68,54,.85,9)
@change(3269,3269,'Tres corcheas independientes en secuencia ascendente')
def notes3(i,k,a):
    z=[]
    for x,y,col in [(19,69,'394AB6'),(48,46,'6162E7'),(77,65,'943DC5')]:
        z+=at(layers((col,'M48 8H55Q55 13 65 21Q76 30 69 45Q69 35 55 31V61C55 77 23 78 26 62Q27 51 48 51Z'),
           ('C9CAFF','M30 63Q33 54 45 55L36 59Z M51 12L60 23L51 19Z')),x,y,.78,.85,41,52)
    return z
@change(3317,3317,'Cinta VHS con ventanillas, carretes y etiqueta central sin confundirla con un casete')
def vhs(i,k,a):
    z=layers(('1E2942','M4 23Q4 19 9 19H92Q97 19 97 24V79Q97 84 92 84H8Q4 84 4 80Z'),
       ('435470','M6 22H94V76H6Z'),('222E43','M8 30H92V65H8Z M12 71H89V77H12Z'),
       ('627795','M8 22H92L90 25H8Z M16 70H85V73H16Z'))
    z+=twin(layers(('E3EEF7','M11 36H28V60H11Z'),('2E354A','M27 37Q8 49 27 59Z'),('8097B0','M27 43Q16 49 27 54Z')))
    return z+layers(('F5E9D5','M32 34H68V61H32Z'),('DA4351','M32 34H68V41H32Z'),('71819C','M36 47H63V49H36Z M36 53H53V55H36Z'))
@change(3372,3372,'Punta de grafito sobre el último trazo manuscrito y goma con virola')
def memo(i,k,a):
    return a[10:13]+layers(
        ('617BA1','M20 27H62V30H20Z M20 36H50V39H20Z M20 45H43V48H20Z M20 54H37V57H20Z M18 77Q33 51 25 77Q41 67 35 77L42 74L42 77Q24 85 31 73Q20 88 23 73Z'),
        ('714127','M39 78L44 58L78 16Q83 10 92 18Q98 23 95 28L56 72Z'),
        ('FFD745','M45 59L77 21L90 31L55 70Z'),
        ('EF9522','M49 63L83 24L90 31L55 70Z'),('FFE4AB','M42 75L45 59L55 70Z M46 58L77 22L79 24L48 61Z'),
        ('25314B','M39 78L42 69L47 75Z'),
        ('93ADC7','M74 23L80 17L93 28L87 35Z'),('E83F56','M80 17Q85 10 92 18Q98 23 93 28Z'),
        ('FFFCFA','M76 22L80 18L83 20L79 24Z'))
@change(3459,3459,'Imperdible con alambre curvo, espiral y broche hueco')
def safety(i,k,a):
    z=layers(('324865','M27 81C19 100 0 84 10 70L57 15L66 21L19 73Q10 86 23 78L76 30L80 36L29 82Z'),
        ('AEC2D8','M27 77C18 98 1 84 12 70L58 17L62 21L16 73Q8 86 21 81L77 32L78 35L26 81Z'),
        ('E1F7FF','M12 72L53 24L17 70L14 79Z'),
        ('364965','M51 18L66 6C85 -2 101 19 88 34L72 43L65 33L74 23L61 25Z'),
        ('B4CADB','M55 18L68 8C83 3 95 18 86 32L73 40L72 35L81 24Q86 16 74 19L61 23Z'),
        ('F8FCFF','M61 17Q79 0 87 18Q80 8 61 17Z'))
    return z
@change(3468,3468,'Extintor con anilla, manómetro, manguera y etiqueta con pictograma de llama')
def extinguisher(i,k,a):
    return a+layers(('FEFCED','M36 47H71V78H36Z'),
      ('C42123','M52 73Q42 70 48 59L51 62Q55 58 53 54Q60 57 59 64L62 61Q65 71 56 73Z'),
      ('FFA829','M52 72L51 65L54 67L57 62Q62 71 52 72Z'))+D('EBB139',42,17,6.8)+D('5C3643',42,17,3.8)
@change(3570,3570,'Proyector de cine con dos bobinas, objetivo y soporte reconocibles')
def cinema(i,k,a):
    return a[:7]+P('FFFFFF','M19 48H59V70H19Z M63 54L83 43V73L63 63Z M32 72H44V76H55V79H21V76H32Z')+D('FFFFFF',28,34,11)+D('FFFFFF',53,34,11)+D('334F81',28,34,3)+D('334F81',53,34,3)
@change(3607,3607,'Bucle simple con extremos simétricos y cruce desplazado hacia el centro')
def single(i,k,a):
    return layers(('465978','M3 32C32 29 69 42 69 66C69 94 31 94 31 66C31 42 68 29 97 32V44C65 44 43 53 43 66C43 76 57 76 57 66Q57 44 3 44Z'),
     ('99B1C9','M6 33Q31 33 47 41Q25 37 6 36Z M35 63Q38 48 58 40L47 49Z M63 61Q69 79 50 82Q65 77 63 61Z'))
@change(3608,3608,'Doble bucle con dos ojos abiertos y tres arcos alineados')
def double(i,k,a):
    return twin(P('627C9B','M3 22Q29 19 40 43C56 83 19 96 13 70C8 43 28 24 50 24V35C30 35 21 50 23 65C25 75 38 71 32 51Q27 33 3 33Z')+P('A0B4CF','M6 24Q27 21 36 42Q22 28 6 27Z M18 68Q13 42 39 30Q17 46 18 68Z'))
@change(3612,3612,'Destello blanco con cuatro lados cóncavos para diferenciarlo del asterisco')
def sparkle(i,k,a):
    return a[:7]+P('FFFFFF','M50 12C55 38 62 45 88 50C62 55 55 62 50 88C45 62 38 55 12 50C38 45 45 38 50 12Z')
@change(3747,3747,'Ornamento bielorruso de rombos y contramotivos escalonados')
def by(i,k,a):
    motifs=''
    for y in range(23,84,11):
        motifs+=f'M4 {y}l2 -1v-2h2l2 -3l2 3h2v2l2 1l-2 2v2h-2l-2 2l-2 -2H6v-2Z M8 {y}l2 3l2 -3l-2 -3Z '
    return a[:5]+P('D71940',motifs)
@change(3844,3844,'Cedro libanés con ramas irregulares, claros interiores y raíces abiertas')
def lb(i,k,a):
    return a[:5]+layers(('008148','M50 33L55 37L53 38L62 42L56 43L66 46L60 47L71 51L66 52L76 56L61 55L54 53L54 59L58 64L65 66L50 64L35 66L44 63L47 59L46 54L39 56L24 57L33 52L29 52L41 47L33 47L44 42L39 42L47 38H45Z'),
        ('FFFFFF','M41 51L46 49L45 51Z M52 43L57 45H53Z M55 49L62 51L57 51Z M46 45L49 43V45Z M34 54L39 52H41Z'))
@change(3885,3885,'Luna creciente separada del sol de doce puntas en la bandera de Nepal')
def np(i,k,a):
    return a[:2]+star('FFFFFF',42,70,12,12,.73)+P('FFFFFF','M27 27Q38 40 49 27Q38 50 27 27Z')+star('FFFFFF',38,29,5.9,8,.64)
@change(3964,3964,'Silueta de Kosovo con entrantes y arco de seis estrellas más equilibrado')
def xk(i,k,a):
    z=a[:2]+P('F4CB66','M46 36L51 36L53 40L58 42L57 46L63 45L64 49L68 50L65 55L71 56L67 61L61 60L59 67L54 65L52 69L48 68L45 73L41 68L42 64L39 60L35 60L36 57L32 55L29 50L35 48L38 44L43 45L46 41L43 39Z')
    for x,y in [(19,35),(30,29),(43,26),(57,26),(70,29),(81,35)]:
        z+=star('FFFFFF',x,y,4.7,5,.45)
    return z

