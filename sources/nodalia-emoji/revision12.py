# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R12. Paired poses and continuous contours."""
import revision11 as prev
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
    if i not in edits:return prev.flat_master(k,a)
    if 859<=i<=1200 or 1581<=i<=2002:
        return prev.flat_master(k,a)
    if 2093<=i<=2170:
        # Keep the contour, fabric panels and contact hands. A shared
        # palette lets symmetric details use a single layer in COLR v0.
        inks={'912543':'BC2449','234295':'1C4E9D','FF9E87':'F54256','74E2FE':'2785E5','FFFFFF':'E2F3FF','2D1C2A':'382839'}
        inks.update({r[1]:r[0] for r in ramps})
        return [(inks.get(c,c),p,t) for c,p,t in a if c not in {r[4] for r in ramps}]
    return a

def twin(a):
    return a+T(a,mirror=True)

@change(2093,2170,'Rodillas flexionadas, pies apoyados y brazos enlazados. Los dos luchadores ocupan más espacio en la celda')
def wrestling(i,k,a):
    ids=[tones.index(c)+1 for c in k if c in tones] or [0]
    female='👩' in k or '♀' in k
    male='👨' in k or '♂' in k
    z=[]
    def side(q,left):
        e,s,m,b,h,w=ramps[q]
        deep,dye,flash=('BC2449','F54256','FF9E87') if left else ('1C4E9D','2785E5','74E2FE')
        # Weight falls on the near bent leg. The far ankle extends back.
        z=layers((e,'M21 53C15 56 10 64 7 73L3 84L12 87L26 69L35 75L35 87L45 88Q49 75 46 69L33 54Z'),
          (b,'M21 57L31 57L45 71L43 85L37 85L36 73Q25 70 24 65L12 84L6 82Q12 65 21 57Z'),
          (deep,'M16 63Q18 45 30 36L41 40L30 57L43 63L35 75L23 68Z M6 73L16 77L13 82L4 79Z M35 77H46L45 82L35 81Z'),
          (dye,'M18 61Q21 40 31 37L38 42L29 55L41 64L35 70Q22 64 18 61Z'),
          (flash,'M20 53Q22 42 30 40L27 48Z M24 58Q32 58 38 63Q29 62 24 58Z'),
          ('E2F3FF','M24 49Q29 55 35 56L31 59Q27 58 22 54Z M32 72L40 61L43 63L35 75Z'),
          ('27334B','M6 80L14 83L13 91H-3Q-4 86 0 85Z M35 83L45 84L49 88Q51 92 46 92H34Z'),
          (dye,'M6 81L12 84L10 87H1Z M36 84H43L47 88H36Z'),
          ('E2F3FF','M-3 89H13V92H-3Z M34 89H49Q50 93 35 92Z'))
        if female:z+=P('382839','M25 25C8 16 17 42 6 39C18 51 24 36 25 25Z')
        z+=P(e,'M17 25Q21 13 37 15Q52 19 49 34Q47 47 37 49Q22 49 17 36Q12 29 17 25Z')
        z+=P(b,'M19 24L44 24Q52 40 38 47Q28 50 21 37Q13 35 17 30L21 31Z')
        z+=P(h,'M24 29Q27 39 33 42Q22 40 24 29Z')
        hair=['M17 33Q7 17 21 14Q23 6 35 12Q46 9 49 24L25 26L21 36Z','M18 34C9 10 26 9 34 12Q38 14 43 9L49 23L24 25L21 35Z','M17 34Q12 10 29 11C40 8 45 15 49 22Q29 20 24 31L21 38Z'][2 if female else 1 if male else 0]
        z+=P('382839',hair)
        z+=P(dye,'M15 25Q27 16 46 18L49 25Q32 23 16 32Z')
        z+=P('E2F3FF','M19 25L25 22L26 25L20 28Z')
        z+=D('2D1C2A',33,34,2,2.7)+D('2D1C2A',45,32,1.7,2.45)
        z+=P('2D1C2A','M28 27L37 30Q31 32 28 27Z M42 28L47 25Q47 29 42 28Z M36 42Q39 37 44 39L44 41Z')
        z+=D('FFFFFF',32.5,33,.8)+D('FFFFFF',44.6,31,.7)
        return z

    for idx,flip in [(ids[0],False),(ids[-1],True)]:
        z+=T(side(idx,not flip),mirror=flip)
    # The upper and lower arms meet at different heights.
    e,s,m,b,h,w=ramps[ids[-1]]
    z+=layers((e,'M70 45Q79 43 78 52Q74 66 64 65L40 55Q33 57 29 52Q26 46 31 44Q39 41 46 46L61 51Z'),
       (b,'M69 47Q76 42 76 52L69 61Q65 65 59 61L41 53Q32 55 30 50Q28 43 38 45L61 54Z'),
       (h,'M32 46Q39 43 52 51L38 48Z M66 52Q71 45 74 47L70 48Z'))
    e,s,m,b,h,w=ramps[ids[0]]
    z+=layers((e,'M24 46Q30 42 34 49L40 56L57 47Q62 42 68 44Q75 49 65 55L60 57L43 68Q39 70 32 66Q16 56 24 46Z'),
       (b,'M26 47Q30 45 34 52L38 58L54 51Q65 42 69 47Q71 52 61 54L41 66Q35 68 26 57Q21 51 26 47Z'),
       (s,'M31 62Q37 65 42 63L58 55L42 67Q35 69 31 62Z M62 48Q68 46 69 49L65 48Z M62 52L68 50Q67 52 62 52Z'),
       (h,'M25 53Q23 44 30 48Q26 48 25 53Z M40 59Q57 49 64 47Q49 57 40 59Z'))
    return z

# Palm facing the reader. Each contour continues into the thenar eminence.
def spread(q,joined=False):
    e,s,m,b,h,w=ramps[q]
    digits=[(29,52,22,43,14,30,6.6),(39,45,33,30,29,14,7.2),(50,44,47,26,47,8,7.5),(62,45,63,29,65,16,7.3),(67,62,81,55,89,43,8)]
    if joined:digits=[(27,52,23,41,20,28,6.8),(38,47,35,28,34,14,7.6),(50,45,50,24,51,8,7.8),(62,48,65,32,67,16,7.7),(68,64,80,54,86,40,8.2)]
    z=gesture('M22 48Q24 35 50 36L67 37Q74 39 74 53L85 48C82 72 69 75 66 88L65 96Q50 102 31 96Q32 86 27 77Q20 65 22 48Z',
        'M24 49Q25 37 51 39L67 39Q72 40 72 55L83 52Q78 69 65 82L63 94Q52 99 33 94Q34 86 29 76Q21 60 24 49Z',
        digits,'M32 46Q47 42 61 47Q42 47 32 49Z M30 54Q46 45 58 60Q45 50 30 54Z M51 76Q49 59 68 55Q54 59 51 76Z M36 86Q49 91 61 84Q49 93 36 86Z',
        'M24 49Q29 36 69 40L70 57L79 53C74 73 66 71 61 84Q46 90 35 83C29 76 24 63 24 49Z',q,1.9)
    z+=P(h,'M27 55Q26 67 34 71L40 81Q24 72 27 55Z M55 73Q53 62 68 58Q58 64 55 73Z')
    if joined:z+=P(m,'M27 56Q33 49 47 51C63 56 56 63 49 71Q44 65 32 63Z')
    return z

@change(389,394,'Palmas más grandes con muñecas visibles y dedos separados. Los trazos azules siguen el gesto de celebración')
@change(401,406,'Manos abiertas con pulgares enfrentados, borde continuo y dedos escalonados')
@change(407,412,'Palmas ahuecadas con los pulgares hacia fuera y los meñiques juntos en el centro')
def palms(i,k,a):
    q=skin(k)
    if i<395:
        z=T(spread(q),21,62,.595,-8)
        z+=P('218CEC','M8 16Q6 10 11 11L19 19Q20 23 16 22Z M32 9Q32 4 36 4L41 16Q40 20 36 17Z')
        return twin(z)
    if i<407:return twin(T(spread(q),24.5,53,.639,-27))
    e,s,m,b,h,w=ramps[q]
    cup=gesture('M15 49L45 42Q49 51 49 73L45 94Q33 98 21 93Q21 87 13 76L7 61L11 55L18 60Z',
        'M16 50L44 43Q48 52 47 71L44 92Q33 96 23 92Q22 86 15 75L9 60Q13 59 20 65Z',
        [(20,56,17,36,16,19,5.15),(28,54,26,32,25,11,5.35),(36,52,35,34,35,15,5.3),(43,55,43,41,44,26,4.85),(19,71,10,62,7,48,6.45)],
        'M16 52Q34 43 45 52Q31 47 16 54Z M14 57Q31 55 35 74Q30 62 14 57Z M26 83Q33 86 44 79Q37 88 26 83Z',
        'M16 48Q24 35 44 45L47 63Q44 76 33 82C24 82 18 73 12 62L20 65Z',q,1.3)
    cup+=P(m,'M21 56Q30 49 45 54Q46 66 38 72C36 64 28 57 21 56Z')+P(h,'M12 61Q25 61 29 71Q18 61 12 61Z M19 48Q24 45 32 46Q25 47 19 50Z')
    return twin(cup)

@change(383,388,'Las palmas se cruzan en diagonal. Una sombra separa los dos planos y los destellos quedan fuera de los dedos')
def clap(i,k,a):
    q=skin(k);e,s,m,b,h,w=ramps[q]
    back=T(spread(q,True),61,49,.837,13,True)
    digits=[(35,51,26,43,18,33,6.4),(43,46,33,29,26,18,7.1),(54,41,49,22,46,9,7.7),(67,42,66,23,65,12,7.5),(70,60,79,51,85,40,8)]
    front=gesture('M26 50Q26 43 48 36L70 35Q75 40 75 54L83 51Q84 65 73 79Q69 85 69 96Q49 103 34 96Q34 84 30 77Q23 63 26 50Z',
        'M28 52Q29 41 70 37L74 57L82 56Q77 73 69 78L66 95Q51 99 36 95Q36 86 31 76Q25 63 28 52Z',
        digits,'M31 51L43 65Q32 56 31 51Z M49 46L55 60Q48 52 49 46Z M66 52Q72 60 69 67Z',
        'M27 52Q32 40 70 38L74 58L80 57Q72 79 64 84Q38 95 31 72Z',q,1.9)
    return back+T(front,43,59,.86,-34)+P('2681ED','M1 22Q-1 16 5 17L15 25L14 28Z M13 7Q15 1 19 6L23 18L20 19Z M33 3Q36 -1 39 4L36 16L32 16Z')

@change(823,840,'La mano se apoya en la frente. Se separan las puntas del pelo y se curva la muñeca hacia la manga')
def forehead(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=a[:13]+a[15:-9]
    z+=P(m,'M30 33C30 24 63 17 75 29L77 50Q69 60 56 55L45 40Z')
    z+=gesture('M43 32Q45 24 60 21C70 21 76 34 76 41Q80 52 76 56L80 67L62 75L59 61C53 56 43 53 43 32Z',
         'M44 34Q45 23 61 23C70 23 74 34 74 43L74 53L78 66L64 72L61 59Q46 53 44 34Z',
         [(54,45,43,40,33,35,4.7),(56,38,43,31,31,26,5.1),(61,32,48,24,37,18,5.15),(65,29,58,21,48,14,4.8),(70,47,78,43,81,35,5.3)],
         'M48 40L58 46Q50 44 48 40Z M53 32Q62 35 64 41Z M59 24L69 32L67 28Z',
         'M44 37Q44 27 60 22C70 23 73 36 74 45L75 53L69 59Q58 56 49 48Z',skin(k),1.48)
    z+=layers((a[-3][0],'M56 64Q66 66 79 57Q94 73 93 89Q92 101 73 100Q58 100 59 89Z'),
       (a[-2][0],'M58 66Q68 68 79 60Q90 73 91 88Q91 98 75 98Q61 98 62 88Z'),
       (a[-1][0],'M60 67Q70 68 79 61L82 66Q72 74 60 73Z M63 78Q64 93 70 96Q64 94 63 90Z'))
    return z

@change(715,732,'Los codos se unen al torso. Los antebrazos se cruzan por delante y se ven los pulgares por fuera')
def crossed(i,k,a):
    edge,shirt,lit=[c for c,p,t in a[-3:]]
    q=skin(k)
    torso=layers((edge,'M13 84C15 74 18 65 29 63L71 63Q86 65 88 88Q77 97 50 97Q17 98 13 84Z'),
        (shirt,'M15 86Q15 70 32 65H69Q84 66 86 87Q80 97 69 96L29 96Q15 98 15 86Z'))
    arm=layers((edge,'M6 80L64 50L75 69L25 98Q7 106 4 89Q3 84 6 80Z'),
        (shirt,'M9 81L63 53L72 68L23 96Q8 102 6 89Q6 84 9 81Z'),
        (lit,'M7 86Q8 81 19 78L57 58L31 75Q15 80 7 86Z M59 56L64 53L72 68L67 71Z'))
    hands=twin(T(spread(q),82,45,.4,42,True))
    return torso+a[2:-16]+hands+T(arm,mirror=True)+arm

@change(46,46,'Mirada de reojo con los iris bajo ambos párpados. Las cejas se levantan hacia las sienes')
@change(59,59,'Las ojeras siguen el párpado inferior. Pupilas paralelas y reflejos a la misma altura')
def sleepy(i,k,a):
    tired=i==59
    z=a[:15]
    z+=twin(P('92442C',('M18 28Q31 27 38 20C45 16 45 26 35 28Q22 32 18 28Z' if tired else 'M15 29Q23 24 40 30C46 35 40 37 35 34Q22 29 15 29Z')))
    if tired:
        z+=twin(layers(('E7893B','M13 44Q31 42 45 46C46 67 17 70 13 44Z'),
            ('B75D38','M17 53Q29 62 43 53Q36 66 17 53Z'),
            ('FFB252','M22 61Q33 65 42 58Q35 67 22 61Z')))
    z+=twin(layers(('A94D32','M13 40H45C45 61 12 61 13 40Z'),
                   ('FFF9EF','M15 41L43 42C41 57 16 57 15 41Z')))
    # Use a truncated iris with a flat upper cap buried beneath the lash line.
    for x in (29,71) if tired else (24.7,66.7):
        z+=at(layers(('653442','M43 40H57Q58 52 50 52Q42 52 43 40Z'),
                     ('321F30','M44 40H56C58 55 42 55 44 40Z')),x,50)
        z+=D('FFFFFF',x-2.2,46.6,1.52)
    z+=twin(P('432036','M12 38Q25 41 43 39C47 39 47 44 43 44Q13 46 12 38Z'))
    z+=P('562233','M38 74C37 67 62 64 62 73Q62 75 58 74Q48 72 41 75Q38 76 38 74Z' if tired else 'M28 75Q38 60 63 71C66 73 66 76 62 75Q43 69 30 77Q26 79 28 75Z')
    return z

@change(48,48,'La arcada dental se adapta al gesto de tensión con comisuras curvas y separaciones discretas')
def grin(i,k,a):
    return a[:21]+layers(('672337','M19 69C20 52 79 52 81 69C84 87 70 78 49 79C25 79 17 86 19 69Z'),
       ('D9CCCE','M22 70C23 56 77 56 78 70Q79 80 67 77Q52 74 31 77Q21 79 22 70Z'),
       ('FFFCF6','M25 67Q48 54 75 67L76 74Q52 70 24 74Z'),
       ('B8A7B2','M22 70Q51 64 78 70Q52 67 22 72Z M34 62Q31 69 34 76L35 75L35 62Z M49 60H51V75H49Z M65 62Q68 67 67 76H65Z'))

@change(52,52,'Dos trazos laterales de grosor decreciente acompañan el giro de la cabeza de lado a lado')
@change(53,53,'Se distingue el asentimiento por las líneas de movimiento sobre la frente y bajo la barbilla')
def shake(i,k,a):
    z=a[:15]+T(a[15:18],47 if i==52 else 50,50 if i==52 else 54,1,-6 if i==52 else 0)
    if i==52:
        return z+twin(layers(('126BC6','M6 22C-5 34 -5 68 7 78Q-1 48 7 27Q10 19 6 22Z'),
                        ('50C6F3','M0 23Q-5 28 -4 47Q-3 31 1 27Z')))
    return z+layers(('1166B8','M17 8C36 -4 66 -4 82 8Q53 -1 20 11Q15 13 17 8Z M18 94Q48 104 80 93Q52 111 18 94Z'),
                    ('45BFF6','M35 -5Q53 -10 72 -2Q49 -6 35 -2Z M33 102Q47 107 62 104Q45 111 33 102Z'))


@change(1899,1916,'Perfil de roca irregular, presas de distinto tamaño y suelas apoyadas en salientes. La cuerda pasa por el arnés')
def climb(i,k,a):
    z=layers(('6C403B','M19 3Q28 -2 29 5L25 25L35 38L29 56L30 67L25 75L30 91L35 98L12 100L2 89L9 73L4 57L11 38L8 27Z'),
       ('B46843','M18 5L27 3L22 25L32 39L23 56L28 64L20 75L27 97L13 98L5 88L12 73L6 56L13 38L10 26Z'),
       ('DE9254','M18 6L27 3L21 23L13 29Z M13 39L22 28L29 37L9 54Z M11 75L23 57L25 65L13 83L6 88Z'),
       ('FFCA8D','M18 6L27 3L24 9L15 18Z M11 43L20 29L24 31Z M7 57L20 48L11 62Z M13 84L20 75L21 84L11 89Z'),
       ('8A4835','M10 31L22 25L14 34Z M10 68L23 55L19 64Z M11 95L21 87L23 96Z'),
       ('CF2247','M76 3Q82 -2 81 6C70 36 96 60 72 65Q61 66 66 71C78 78 90 84 78 99Q74 102 74 97C85 81 57 81 59 64Q61 60 72 59C87 56 66 36 76 3Z'),
       ('FF7281','M77 10C74 25 86 47 79 56C82 40 71 30 77 10Z M65 72Q84 82 79 91Q78 81 65 72Z'),
       ('2C3A56','M65 58Q69 74 56 82L40 95L28 89L46 72L41 65L36 65L31 77L20 73Q20 49 36 52L57 52Z'),
       ('506783','M48 56Q24 47 23 72L29 75Q31 61 39 62L51 67Q53 73 32 88L39 92L59 75Q63 69 61 61Z'),
       ('A7C9DD','M24 64Q26 51 41 55Q29 56 24 64Z M39 85L57 68Q56 74 39 85Z'),
       ('252738','M18 73Q25 70 33 73L32 81H12Q8 74 18 73Z M17 90L29 85L42 91Q46 98 37 98H17Q11 96 17 90Z'),
       ('FFDE5F','M12 78Q22 80 32 77V81H12Z M16 94Q33 97 41 93V97Q31 100 16 97Z'),
       ('187884','M13 18Q25 8 29 17Q30 24 19 23Z M7 80Q17 74 24 83L14 86Z'),
       ('FF685C','M16 48Q24 36 32 45Q33 53 24 52Z M12 97L19 95L28 98Q28 104 17 102Z'))
    e,s,m,b,h,w=ramps[skin(k)]
    z+=layers((s,'M38 43Q24 38 20 24Q9 17 10 12Q12 8 15 10Q19 5 24 11L26 21L42 34Z'),
       (b,'M36 40Q26 34 22 22L14 17L11 12L15 14L16 10L20 13L20 10L23 13L24 21L40 34Z'),
       (h,'M13 11L17 14L17 10L21 14L15 15Z M24 25L33 32L29 31Z'))
    return z+a[20:]+D('FFD04A',68,61,4.7,6)+D('5A3245',68,61,2.4,3.8)

@change(1779,1784,'Tutú con pliegues en abanico y zapatilla de punta sobre la pierna de apoyo. Las manos prolongan el arco de los brazos')
def ballet(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((s,'M31 91Q32 67 40 47L48 48L53 47Q69 51 92 65L89 71Q68 67 49 59L41 72L37 93Z M36 40C22 37 15 26 15 15L12 8Q16 6 19 11L21 8Q22 14 21 18Q23 29 40 31L50 32Q61 26 76 30L91 36Q101 41 96 43L88 41Q65 34 52 43Z'),
       (b,'M33 89L41 48L50 50L90 66L89 69L48 56C37 78 40 84 36 90Z M35 37Q16 30 16 14Q20 27 34 31Z M50 34Q66 26 91 39Q68 32 51 41Z'),
       ('B12D67','M30 87L38 89L38 98Q32 104 30 98Z M87 64Q98 67 100 71Q97 75 86 71Z M32 78L38 85L33 88L33 86L36 85Z'),
       ('FF9DBD','M32 89L36 91L35 98H32Z M89 66L98 71L88 70Z'),
       ('AC2767','M31 32L39 30Q44 35 50 31L57 33Q59 39 51 46C67 54 74 64 72 68C66 72 23 63 9 57Q14 46 36 44Z'),
       ('F05E99','M33 33Q44 38 55 33L49 47Q66 54 70 66Q46 50 12 55Q21 45 39 46Z'),
       ('FFA9CB','M17 53Q22 47 38 46L26 53Z M33 53L40 46L38 54Z M45 55L45 47L55 58Z M52 49L63 55L67 62Z M36 35L41 37L39 42Z'),
       ('FFDEF0','M36 43L51 45V48L36 46Z M13 56Q34 51 61 63Q36 56 13 56Z'))
    return z+P(b,'M88 37L97 37Q100 36 99 39L94 40Q100 43 97 44L88 41Z M14 16Q11 6 14 6L17 12L17 5Q18 2 20 7L20 17Z')+a[10:]

@change(1581,1598,'Hombros en caída y brazos ligeramente doblados. Los pulgares se separan de los bolsillos y los pies se asientan en el suelo')
def standing(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    hand=layers((s,'M26 39Q23 45 24 51L25 59Q22 65 29 68Q32 67 31 64Q36 65 31 57L32 41Z'),
                (b,'M27 41Q24 48 26 59Q23 64 30 67L29 61L32 63L29 57L31 43Z'))
    return twin(hand)+a[2:5]+a[7:15]+layers((a[15][0],'M22 43Q24 28 40 26H60Q76 28 78 43L67 47L68 58Q52 61 32 58L33 47Z'),
        (a[16][0],'M24 42Q28 29 40 27L60 27Q72 29 76 42L67 45L65 40L66 56Q50 60 34 56L35 40L33 45Z'),
        (a[17][0],'M27 39Q29 32 38 31Q32 33 31 41Z M35 46Q39 50 49 50Q39 54 35 46Z M53 54L64 49L64 52Z'))+a[18:]

@change(1917,1917,'La hoja de esgrima sale de la cazoleta. Se distinguen malla, guantes, chaquetilla y zapatillas')
def fencing(i,k,a):
    z=a[:7]
    z+=layers(('232E49','M34 4C51 -4 63 11 62 25Q60 33 51 36L40 34L29 38L29 29C21 19 25 9 34 4Z'),
       ('8BA3BE','M33 6Q53 1 57 23L52 32L37 30L29 34L32 27L29 15Z'),
       ('374969','M33 8Q45 3 52 19Q55 27 40 29Q27 30 27 18Q27 12 33 8Z'),
       ('839AB5','M32 11L40 28L42 27L34 10Z M38 8L47 26L49 25L40 8Z M28 19L46 11L47 13L28 21Z M32 25L51 17L52 19L33 27Z'),
       ('E8F8FF','M29 15Q31 6 41 8Q34 9 29 15Z M32 65L43 62L34 69L27 79Z M70 69L85 82L77 79Z M9 91H31V94H9Z M76 90H98V93H76Z'),
       ('344461','M-3 5Q-1 0 0 5L18 37L16 39Z M9 42Q10 30 24 31Q27 43 12 46Z'),
       ('B4E7F7','M11 41Q13 33 21 33Q21 41 12 44Z'))
    return z+a[12:]+P('136EC0','M46 41L54 46L65 40L66 45L53 52Z M83 13Q85 8 90 11L94 18L87 22Z')


@change(859,876,'El fonendoscopio se apoya en las solapas y termina en una membrana metálica con aro y reflejo')
def doctor(i,k,a):
    return a[:-11]+layers(('93ADB9','M6 94Q8 74 25 73L36 80L44 96Z M52 83L65 74Q83 81 82 94L49 96Z'),
       ('F4FAFF','M8 92Q10 77 25 75L32 83L26 84L37 95Z M57 83L63 76Q80 80 80 92L51 95L66 84Z'),
       ('214160','M22 65C10 72 8 90 23 90Q37 90 31 73L27 74C32 91 9 89 21 71L25 68Z M67 65Q77 70 73 84H68Q71 72 64 69Z'),
       ('13A1AD','M17 72C5 94 39 96 31 76H28C32 93 9 89 20 74Z M69 71Q73 75 70 82H72Q76 73 71 71Z'))+D('254766',70,84,10)+D('DBEEFA',69.5,83.5,8)+D('16718F',70,84,5.6)+D('F9FFFF',68,82,2.1)

@change(895,912,'Pizarra con travesaño, tiza y la mano alrededor del marco. El pulgar se apoya sobre la esquina')
def teacher(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return a[:-7]+T(a[-7:-3],47,48,1.015)+T(a[-3:-2],45,47,.995)+T(a[-2:],47,48,1.015)+layers((e,'M92 80C100 75 104 82 100 90Q98 99 86 99L84 96Q90 93 91 89Q82 91 85 85Z'),
      (b,'M95 81Q101 78 99 86Q98 94 91 96L95 86Q84 92 86 86Z'),
      (h,'M86 86L92 82Q97 80 96 83L93 83Z'))

@change(1057,1074,'La boca se abre al cantar. El micrófono lleva rejilla cruzada y un aro de metal bajo la cápsula')
def singer(i,k,a):
    return a[:-18]+layers(('492134','M34 61Q43 64 54 60C55 77 34 78 34 61Z'),
                          ('FC747C','M38 69Q44 65 51 68Q46 74 38 69Z'),
                          ('FFF7ED','M36 62L52 61L51 64Q43 66 37 64Z'))+a[-17:-6]+a[-3:-2]+layers(
                          ('435375','M67 59L86 77L84 78L66 61Z M70 53L94 70L93 73Z M79 50L94 61L94 64Z M68 68L81 49L84 50L69 70Z M73 75L90 53L91 55L75 76Z M81 77L94 61L94 65L83 79Z'),
                          ('FBD46E','M60 75L63 72L74 82L71 85Z'))

@change(1183,1200,'Se eleva la copa de piel del gorro y se separa la visera de la frente. Se conservan la cadena y las hombreras')
def guard(i,k,a):
    return a[:-15]+layers(('211D31','M15 43C10 33 12 13 19 6L19 9Q22 1 36 0L34 -3L46 -1Q63 -6 76 5L77 2C86 12 90 28 84 44L76 46Q56 42 21 46Z'),
        ('413B50','M16 38Q9 16 24 7L24 10Q39 -3 56 1L51 4Q68 1 79 11L76 8L81 21L75 16L73 31L69 22L69 36Q49 31 16 38Z'),
        ('6B6170','M18 29Q15 17 28 9L22 23L28 17Z M28 20Q30 5 42 4L36 13L38 8Z M48 4L56 2L50 10Z M76 31L81 21L80 34Z M49 31L55 19L55 30L63 12L60 27L58 23L57 34Z M30 32L35 25L33 32L44 15L37 33Z'),
        ('121B30','M16 39Q49 33 84 39Q76 45 64 47Q45 50 16 39Z'),
        ('757588','M23 41Q49 36 74 40L38 42Z'))+a[-10:]


@change(1985,2002,'El codo inicia la recuperación del brazo sobre el agua. La palma se relaja hacia abajo y aparecen gotas en la entrada')
def swim(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    return a[:-15]+layers((s,'M35 41C41 30 55 21 64 16Q70 12 75 20Q81 29 85 34Q94 39 95 50Q95 56 91 52Q89 57 84 49Q80 51 79 42L66 29L46 49Z'),
       (b,'M35 42Q45 29 65 18Q71 14 75 25L84 36Q94 41 93 51L88 44L90 52L84 44Q81 42 82 48L80 41L67 26Q55 40 46 48Z'),
       (h,'M41 38Q57 21 67 18L66 21L56 27Z M72 21L84 37Q76 32 72 21Z'))+a[-12:-7]+P(a[-9][0],'M15 27L29 25L40 30L23 34Z')+a[-7:-5]+layers(
       ('1360A3','M0 62C20 74 34 48 57 60C79 71 89 56 99 55Q94 70 84 73L99 70Q90 89 69 92Q50 93 47 88C28 100 10 90 3 81Q17 85 19 79Q6 77 0 62Z'),
       ('1AA5DD','M3 64C24 73 35 50 58 63Q81 72 97 57Q77 83 63 76C77 83 82 78 94 74Q81 94 49 82Q32 95 9 84Q20 86 29 76Q12 82 3 64Z'),
       ('97F6FF','M3 64Q16 68 32 60C59 48 63 81 98 57Q82 76 59 66Q50 61 40 66Q14 79 3 64Z M19 86L45 77Q35 87 19 86Z M55 82Q67 87 85 81Q71 91 55 82Z'))+a[-2:]

@change(2003,2020,'Zancada con piernas flexionadas, altura distinta en las rodillas y pliegues en la pernera del pantalón')
def hoops(i,k,a):
    return layers(('2B3957','M30 54L55 52Q73 59 80 74L90 86L79 90Q73 79 55 70L45 69Q33 74 27 89L16 87Q22 69 33 64Z'),
       ('55759A','M22 81Q23 70 40 64L43 68Q32 71 23 85Z M54 60Q64 59 77 74Q68 66 55 66Z M73 74L85 86L81 88Z'),
       ('233255','M34 51L58 49Q60 55 68 61L56 70L47 66L39 73L28 65Z'),
       (a[3][0],'M30 62L40 70L38 73L28 65Z M54 68L66 59L68 62L56 71Z M39 55Q52 53 60 59L51 58L43 62Z'))+a[4:]


@change(463,468,'Puño recogido con los dedos curvados hacia la palma. El antebrazo enlaza con el codo y el bíceps sin formar una esquina')
def biceps(i,k,a):
    e,s,m,b,h,w=ramps[skin(k)]
    z=layers((e,'M14 37Q16 31 12 23C10 18 20 8 28 6Q33 4 41 10L50 17Q55 22 51 27C53 34 46 36 42 35Q39 41 32 37Q33 51 38 55Q50 35 73 43Q81 38 90 48C97 56 103 76 98 82Q91 91 74 87Q42 95 18 93C-4 93 1 74 14 37Z'),
        (s,'M17 33L28 30L38 60C49 39 61 43 75 46Q85 38 94 63Q104 90 74 84Q39 92 14 90Q-3 87 17 33Z'),
        (m,'M16 33L30 33C30 52 33 65 43 66Q57 69 75 50Q89 40 95 71Q97 84 81 79Q61 86 31 87Q3 88 6 72Z'),
        (b,'M17 32L27 31Q25 54 34 68Q55 81 74 70C86 63 94 76 92 64Q84 39 73 47Q54 39 39 57L37 64Q26 39 28 34L22 30L16 32L7 72Q7 80 22 81Q15 70 17 32Z'),
        (s,'M35 64Q37 60 41 57Q41 55 42 55Q41 62 47 65Q61 69 75 54C71 64 58 74 35 64Z M68 45L80 49L84 56Q76 48 68 45Z M21 38Q21 60 14 67Q17 61 21 38Z'),
        (h,'M13 68Q12 54 19 39Q18 59 13 68Z M41 55Q56 37 74 49Q57 44 41 60Z M80 46Q88 46 91 59Q84 49 80 46Z M25 78Q42 83 63 77Q46 85 25 78Z'),
        (m,'M16 34Q12 23 16 17L25 10Q31 5 38 11L49 19Q52 22 48 25Q51 34 40 32Q39 39 30 33L24 30Z'),
        (b,'M15 23Q17 15 28 10L38 13L50 22L39 20L44 25Q50 28 46 30L35 25L40 31Q39 37 33 32L27 26L21 33L16 34Z'),
        (s,'M16 23C22 23 25 13 32 15L46 21Q47 27 40 23L31 20L26 25L32 23L45 31Q38 32 31 27L23 31L17 31Z'),
        (h,'M16 20Q25 7 32 10L43 17Q32 13 27 15L22 20Z M33 26L38 29L38 31Z'))
    return z

@change(503,503,'Lóbulos asimétricos, escotadura del pulmón izquierdo y ramas bronquiales que se afinan al avanzar')
def lungs(i,k,a):
    z=layers(('89314D','M43 32C42 5 21 13 10 39Q-2 68 4 88Q7 99 32 85Q49 76 45 58Z M57 33Q59 6 77 19Q98 35 98 76Q99 103 73 87Q61 79 65 67Q66 60 55 56Z'),
      ('C74968','M41 32Q38 8 21 27Q2 51 6 86Q12 96 35 80Q46 74 42 57Z M59 34Q61 9 77 24Q95 45 95 78Q95 94 77 86Q65 78 68 67Q69 61 58 54Z'),
      ('EE8091','M39 32C33 4 9 40 8 67Q31 63 41 59Z M59 52L61 29Q67 11 80 33Q90 47 92 67L71 60Z'),
      ('FFB3AA','M12 48Q26 11 37 26Q25 21 12 48Z M63 27Q72 12 86 45Q72 22 63 27Z'),
      ('AE375B','M7 68Q17 67 42 58L39 61L26 65L13 81L23 66Z M67 60L89 75L68 63Z'))
    for c,r in [('A34756',5),('FFC4AB',3.3)]:z+=stroke(c,r*2,(50,7),(50,32))
    for j in range(5):z+=B('FEF3D8',46,7+j*4.8,8,2,1)
    return z+twin(layers(('A9525E','M50 28L35 41L32 30L30 43L16 51L29 48L23 61L34 50L37 56L36 45L52 33Z'),
            ('FFF0D7','M49 27L33 41L31 32L31 43L17 50L30 46L25 56L33 47L36 52L34 44L51 31Z M21 40L30 44L26 40Z M24 51L18 57L23 50Z')))

@change(2701,2701,'Cocodrilo de perfil con cola levantada, escamas dorsales, mandíbula separada y cuatro patas a distinta profundidad')
def crocodile(i,k,a):
    z=layers(('153F3A','M23 60L20 72Q17 78 29 76L36 64Z M56 63L56 74L72 74L66 59Z'),
        ('0B5645','M1 21Q3 16 8 24Q16 43 35 37L34 30L46 35L50 27L57 34Q69 14 78 38Q95 40 99 38Q107 44 95 53Q77 57 70 55L83 62L100 56Q103 66 91 69Q75 74 60 67L30 68Q5 65 1 21Z'),
        ('288559','M5 25C24 56 42 26 58 38Q65 17 76 40L98 42L88 49L63 47L77 62L89 65Q72 69 57 64Q11 69 5 25Z'),
        ('75BC56','M12 36Q20 46 43 38Q52 36 60 40Q65 24 73 36Q66 32 64 43Q41 38 33 47Q23 50 12 36Z M66 45L96 42Q98 50 78 48Z'),
        ('BCD86A','M11 45C29 68 47 51 70 62Q82 68 98 60C92 75 65 62 50 66Q19 68 11 45Z'),
        ('452838','M66 49Q86 53 97 48Q79 55 70 54L81 62Q89 62 99 57C96 67 70 68 66 49Z'),
        ('FFFBD8','M71 50L77 51L74 57Z M82 51L88 50L86 56Z M90 50L95 49L93 53Z M80 62L83 58L86 62Z'),
        ('165945','M30 50C18 51 28 61 30 63Q21 79 37 80L44 78L38 73L39 60Z M60 53L64 68Q75 75 65 79H51L53 72Q45 57 60 53Z'),
        ('409D56','M26 56C28 46 39 53 37 61L33 72L39 77H29L32 62Z M56 55Q62 53 60 64L58 71L65 77H53L56 72Q49 61 56 55Z'),
        ('A4D85A','M30 52L33 58L25 56Z M52 60L55 55L57 57Z M34 39L39 44L46 38Z M19 45L25 50L28 44Z M44 42L49 47L55 41Z M49 30L52 35H46Z'),
        ('1D5A49','M36 48L40 47L40 50Z M46 52L49 51L50 54Z M92 43Q94 39 96 43Z'))
    return T(z+D('FFF8D6',68,36,6.6,7.2)+D('132838',69,36,4.7,5.7)+D('FFFFFF',70,34,1.9),50,50,.974,-5)

@change(2739,2739,'Las dos pinzas se abren hacia delante. Ocho patas articuladas y una cola segmentada terminan en un aguijón curvo')
def scorpion(i,k,a):
    z=[]
    for j in range(4):
        x=31+j*9;u=12+j*18;y=72+4*(j%2)
        v=u+(-7 if j<2 else 7)
        seg=P('64364A',f'M{x} 57Q{u-3} 65 {u-3} {y}Q{u-3} 84 {v} 93Q{u+4} 84 {u+2} {y+1}L{x+6} 61Z')
        seg+=P('CC733E',f'M{x} 61L{u-1} {y}L{u} {y+4}L{u+1} {y}Z')
        z+=seg
        X=15+j*19
        z+=P('583247',f'M{x} 54Q{X-7} 39 {X} 32L{X+10} 24Q{X+2} 32 {X+2} 36Q{X+5} 43 {x+6} 50Z')
        z+=P('CB7244',f'M{x} 53L{X} 36L{X+1} 40Z')
    z+=P('613447','M38 61C-13 57 -1 4 34 3Q67 -1 66 29L55 26Q51 5 30 16Q4 32 40 46Z')
    for x,y,r in [(56,15,7),(45,10,8),(32,11,8.5),(19,16,9),(12,27,9),(14,40,9),(25,48,10)]:
        z+=D('67343F',x,y,r+1)+D('B55737',x,y,r)+D('F29641',x-1.6,y-2,r*.66)+D('FFE2A3',x-3,y-3,1.75)
    z+=layers(('602943','M25 51Q32 37 55 43Q80 48 70 67Q62 84 33 71Q23 63 25 51Z M52 23Q63 16 67 22Q77 29 66 36Q68 29 59 30Q53 30 52 23Z'),
       ('AE4832','M28 52Q42 37 63 50L61 71Q29 74 28 52Z M54 23L62 21L69 26L61 27Z'),
       ('EC8937','M32 52L37 46L34 56L38 67Q29 60 32 52Z M43 47L47 45L44 58L48 71Q39 63 43 47Z M54 46L58 48L55 58L56 71Q49 63 54 46Z'))
    claw=layers(('633041','M58 54L70 34Q72 14 92 14Q80 23 82 30L101 17Q101 40 82 44L69 59Z'),
        ('C55730','M62 50L73 33Q73 21 86 17Q78 26 79 35L98 22Q95 37 81 42L68 54Z'),
        ('FFA147','M72 38Q82 38 96 25Q91 39 76 41Z M76 29L82 21L76 32Z'))
    return z+claw+at(claw,50,61,1,-.79,50,56)+D('2A2033',63,54,3.8)+D('2A2033',63,64,3.8)+D('FFFFFF',64,53,1.3)+D('FFFFFF',64,63,1.3)


@change(2758,2758,'Ramas de abeto de alturas y longitudes desiguales. Los brotes iluminados siguen la caída de las ramas')
def pine(i,k,a):
    z=layers(('693B32','M42 60H55L58 96Q50 102 39 97Z'),('BA7443','M44 74L51 88L48 96L43 97Z'))
    for x,y,r in [(48,49,1),(51,33,.88),(49,20,.72),(50,1,.59)]:
        sprig=layers(('143D42','M50 1C39 20 28 26 15 28L21 31Q15 36 4 38L13 43L10 47L30 43L25 49Q41 47 53 41L59 46L61 43L81 48L78 43L97 45L90 39L95 37Q83 34 79 29L85 28Q63 20 50 1Z'),
            ('136455','M50 4C45 18 27 31 16 28L28 30L15 38L39 35L33 41L52 33L60 39L59 34L77 40L74 34L90 39L71 28L79 28Z'),
            ('22876A','M47 11Q43 27 25 28L37 29L27 35L46 29L46 33L53 27L72 33L63 26L71 29L50 9Z'),
            ('69B966','M51 4Q45 21 29 26Q40 25 44 22L39 30L51 19L55 24Z'))
        z+=at(sprig,x,y,r,1 if y==1 else r,50,0)
    return z

@change(2772,2772,'Tronco retorcido, ramillas de grosor decreciente y raíces que se abren al nivel del suelo')
def tree(i,k,a):
    return layers(('5C3941','M7 95Q37 91 40 77L38 64L28 49L9 43L1 22L11 38L20 40L16 25L22 32L24 42L34 47L31 34L12 12L27 24L28 9L32 27L39 34L43 52L50 43L46 21L37 5L49 16L53 32L61 19L63 3L67 14L82 4L66 22L57 47L48 57L50 66L72 48L74 33L72 23L78 29L90 13L78 38L96 30L75 53L64 63L82 57L97 45L91 56L100 56L78 64L70 70L56 74L58 83L69 89L89 95L62 94L52 91L43 98L38 93Z'),
       ('955735','M15 94Q54 86 41 61L32 50L14 44L30 47L36 51L34 34L39 43L43 56Q54 47 54 38L62 23L55 49L46 58L48 70L74 49L57 69L72 65L53 75L56 86L70 92L51 88L43 94L44 88Z'),
       ('D6955D','M34 88Q46 81 42 68L45 66Q50 81 34 88Z M45 56L55 42L52 51Z M52 70L68 55L63 62Z M31 49L12 42L4 27L12 40Z M74 48L85 24L79 43Z M55 87L59 88L53 84Z'))

@change(2786,2786,'Cerezas a distinta altura y tallos curvos que entran en la hendidura de cada fruto. Hoja con nervio central')
def cherries(i,k,a):
    z=layers(('1A6445','M58 14Q46 19 39 33L29 62L24 61C22 46 45 12 61 10Q66 9 67 19L81 68L75 68Q60 44 58 14Z'),
        ('4D9D3A','M9 33Q26 -1 61 12Q38 44 9 33Z'),
        ('9ECE52','M10 31Q28 0 59 12Q27 11 10 31Z M59 13L27 26L40 19L33 15L44 17Z'))
    def fruit():
        return layers(('89213C','M49 32C24 18 9 45 16 67C25 96 63 96 80 68C93 36 83 21 62 28Z'),
           ('D91342','M47 35Q20 21 17 51C9 81 62 103 77 63C89 29 78 22 55 35Z'),
           ('F3324D','M47 37C22 22 6 59 33 73Q62 81 73 47Q78 29 56 37Z'),
           ('A52938','M32 33Q51 38 63 33Q54 44 32 33Z'),
           ('FFF5D4','M24 50C19 50 28 32 38 40Q41 43 34 44Z M35 48Q40 45 39 50Q36 53 35 48Z'))
    return z+T(fruit(),29,60,.75,-8)+T(fruit(),68,69,.729,5)

@change(2807,2807,'Alubias con hendidura, reflejo en la piel y tamaños desiguales. Dos se solapan y se proyecta una sombra de contacto')
def beans(i,k,a):
    bean=layers(('752B39','M10 55C5 10 75 -5 90 40C99 79 71 93 55 73C45 57 29 91 10 55Z'),
        ('B8493B','M12 52C19 10 81 5 88 45Q92 87 58 71Q48 56 34 64Q18 71 12 52Z'),
        ('DE6650','M14 48C29 8 81 15 81 47Q79 67 55 53C38 46 28 72 14 48Z'),
        ('823331','M32 57Q42 47 64 62Q48 57 32 57Z'),
        ('F7C997','M37 58Q46 50 58 60Q62 65 54 63Q41 58 37 58Z'),
        ('FFDBC1','M25 36Q32 22 54 25Q30 31 28 38Z'))
    return T(bean,62,27,.735,23)+T(bean,25,58,.65,-74)+T(bean,65,75,.787,151)

@change(2825,2825,'Lonchas de grosor irregular con bordes tostados, vetas de grasa y brillos en los pliegues')
def bacon(i,k,a):
    piece=layers(('93382D','M6 48C21 8 44 46 65 31Q76 20 87 29L99 50C81 43 85 77 51 65Q26 57 15 74Z'),
       ('D95830','M8 48Q14 26 39 36Q63 43 71 29Q87 20 95 47C77 42 83 75 47 61Q25 54 16 70Z'),
       ('FFBD84','M10 51Q18 32 40 40Q61 47 77 30L88 32C70 32 73 65 36 50Q21 45 12 58Z M17 64Q32 52 50 60T83 52Q71 71 48 62Q30 55 17 68Z'),
       ('AA3530','M12 46Q21 31 37 37Q22 33 12 46Z M28 53Q41 49 56 58Q39 54 28 53Z M65 57Q80 49 85 39Q83 52 65 57Z'),
       ('FFE2B3','M19 43Q29 36 41 42Q28 39 19 43Z M72 38L81 31L74 40Z M14 52L18 48L14 54Z'))
    return T(piece,40,33,.88,-21)+T(piece,61,69,.875,-26)

@change(2847,2847,'Caja de dos niveles con arroz, umeboshi, salmón veteado, tortilla y verduras en sus propios compartimentos')
def bento(i,k,a):
    z=B('292132',2,9,96,88,11)+B('A22432',2,5,96,86,10)+B('F54F4A',4,6,92,81,8)
    z+=B('451D2E',7,9,45,75,5)+B('451D2E',55,9,38,38,4)+B('451D2E',55,50,38,34,4)
    z+=B('FFF3D1',10,12,39,69,6)
    for x,y in [(15,22),(35,20),(42,28),(39,50),(20,57),(15,70),(33,68),(23,29),(24,75),(21,15),(35,75),(40,62)]:
        z+=T(D('DDBF9F',50,50,1.3,2.4),x,y,1,36 if y%2 else -52)
    z+=D('A02037',29,44,12)+D('EF334A',29,43,10.6)+D('FFAD92',26,39,3,2)
    fish=B('BB4623',34,33,32,35,6)+B('FF883A',35,33,30,30,6)
    for j in (0,8,16):fish+=P('FFDBA9',f'M36 {36+j}Q47 {43+j} 64 {37+j}L64 {40+j}Q46 {46+j} 36 {39+j}Z')
    z+=T(fish,73,28,.918,-22)+D('25914C',67,65,9)+D('80B93B',74,69,10)+D('AEE051',73,65,5,4)
    z+=T(B('FFB02B',45,37,11,26,4)+B('FFF491',45,37,10,22,4),84,65,.92,18)
    return z+D('EA4034',63,75,6)+D('FFC864',62,73,2)


@change(2974,2974,'Cabina de alta velocidad en tres cuartos. Se cierra la carrocería sobre los bogies y se curvan los reflejos')
@change(2975,2975,'El tren bala tiene morro largo, parabrisas envolvente y una línea ámbar que sigue la perspectiva de la vía')
@change(2981,2981,'Cabina del monorraíl con lunas continuas y soporte en T bajo la viga elevada')
def trains(i,k,a):
    mono=i==2981;bullet=i==2975
    stripe={2974:'266DC9',2975:'F39B1E',2981:'DE3556'}[i]
    if mono:
        z=layers(('31405A','M2 75L99 53V64L80 69V88L69 92L59 88V74L3 88Z'),
          ('869FB8','M60 72L76 69V85L68 88L60 86Z M2 78L98 56V60L2 84Z'),
          ('D1E4F6','M60 73L68 71V87L60 85Z M0 75L94 53L100 56L3 80Z'))
    else:
        z=layers(('374760','M0 81L90 57L101 61L101 67L14 93L0 90Z'),
                 ('8191AF','M1 82L90 59L100 62L11 90L1 88Z'),
                 ('CFE2F4','M0 81L90 58L93 59L3 84Z M12 88L101 62L101 65L14 91Z'))
        for x,y in [(26,77),(39,73),(78,63),(89,60)]:
            z+=D('1F304C',x,y,5.9,6.6)+D('758AA4',x,y,2.9,3.8)
    z+=P('2C4061',('M3 62Q3 45 14 35Q20 29 36 27L81 18Q98 16 99 30L98 53Q97 59 87 61L25 79Q4 80 3 62Z' if mono else
        'M1 72C1 65 21 55 31 44Q46 27 59 25L84 19Q99 17 100 30L99 53Q99 60 88 63L27 80Q3 84 1 72Z' if bullet else
        'M2 67Q4 53 24 33Q31 26 44 24L80 17Q99 14 100 28L99 51Q99 59 89 62L28 80Q2 85 2 67Z'))
    z+=P('B3C9DC',('M5 61Q7 34 31 30L85 20Q96 19 97 31L95 55L27 75Q5 81 5 61Z' if mono else
        'M3 72C3 66 22 58 34 44Q49 28 62 26L86 21Q97 20 97 32L96 55L22 78Q4 81 3 72Z' if bullet else
        'M4 66Q6 54 25 36Q32 29 45 26L81 19Q98 16 97 33L96 55L28 76Q3 82 4 66Z'))
    z+=P('EEF8FE',('M7 56L18 37L43 28L86 20L95 23L51 39L42 61L11 68Z' if mono else
        'M4 70Q29 55 39 40Q54 22 90 22L57 34L34 64L11 73Z' if bullet else
        'M5 63L23 38Q33 28 45 26L84 19L50 35L33 59L13 69Z'))
    if mono:
        z+=layers(('173658','M8 53Q12 36 22 35Q35 33 44 36L40 52Q34 57 8 53Z M48 35L96 25L96 39L45 51Z'),
            ('397AB1','M12 50L19 38Q33 36 39 38L36 50Z M51 37L95 28L95 36L49 47Z'),
            ('98E6FB','M13 49Q17 36 29 37L21 50Z M55 36L65 34L57 44L49 46Z'))
        for x in (61,73,85):
            y=34-(x-48)*.215
            z+=P('213954',f'M{x} {y:.2f}h2v13h-2Z')
    elif bullet:
        z+=layers(('263958','M26 52Q41 35 48 34Q57 33 60 36L48 49L36 54Z'),
          ('438CBE','M32 50Q47 32 56 37L44 48Z'),('B0EDFF','M34 48Q40 40 49 37L42 46Z'))
    else:
        z+=layers(('1D324D','M13 53Q19 41 29 35Q39 29 56 33L43 51Q36 55 13 53Z'),
            ('377BA7','M18 50Q28 32 51 35L40 48Z'),('A0EAFF','M21 48Q31 35 43 35L30 48Z'))
    if not mono:
        for x,y in [(61,35),(74,32),(86,29)]:
            z+=B('253F5E',x,y,10,12,2)+P('7BC7EA',f'M{x+1} {y+2}h8l-8 7Z')
    z+=P(stripe,'M6 57L34 59Q39 59 44 55L96 42V49L37 65L5 64Z' if mono else 'M5 67Q15 69 37 61L97 46V51L31 70Q13 76 5 71Z' if bullet else 'M6 60L30 60L95 44L96 49L34 65L5 66Z')
    z+=P('536681','M8 71L23 71L96 52L95 55L29 75Q12 77 8 71Z')
    if bullet:
        z+=P('1F4F92','M3 70L14 64L22 65L11 75Q4 75 3 70Z')+P('FFFFE2','M12 66L19 66L13 69H8Z')
    else:
        z+=P('20394D','M8 59L16 61L15 65L8 64Z M21 61L35 57L33 63L22 65Z')+P('FFF6B9','M9 61L14 62V64L9 63Z M23 62L33 59L31 62L23 64Z')
    return z

@change(2914,2914,'El terreno se quiebra en una cornisa irregular. Las rocas caen en diagonal entre rastros de polvo')
def slide(i,k,a):
    z=layers(('593945','M14 13Q23 3 45 9L39 26L47 36L32 44L44 63L56 61L65 80L90 92L18 96Q-2 88 4 66Z'),
             ('AD643D','M15 14L43 10L32 26L44 35L22 48L42 67L55 64L62 80L84 92L13 91L6 84L8 63Z'),
             ('E99F5D','M15 15L38 13L12 43Z M7 71L31 48L18 75L36 66L17 88L5 84Z M45 74L57 71L65 88L52 82Z'),
             ('79A746','M12 20Q17 1 46 8L42 14Q20 14 12 20Z'),
             ('B1D955','M16 13Q23 2 44 8Q28 7 16 13Z'))
    for x,y,r in [(58,85,11),(72,79,9),(83,87,9),(93,83,5)]:z+=D('EDCC94',x,y,r)
    for x,y,r in [(55,22,10),(74,34,6),(52,46,7),(72,59,15),(87,75,7),(46,73,6),(95,55,4)]:
        rock=layers(('573747','M6 51L35 9L73 7L97 56L76 86L31 95Z'),
            ('AE6032','M11 53L36 14L70 12L90 56L62 80L32 88Z'),
            ('F6B36A','M11 53L36 14L70 12L51 43Z'),
            ('733E32','M51 43L70 12L90 56L62 80Z'))
        z+=T(rock,x,y,r/45,(x*8)%90-45)
    return z+layers(('D3904A','M47 6L53 11L52 15Z M59 32L64 42L61 41Z M71 15L83 30L81 32Z M80 39L91 48L89 50Z'),
      ('FFF2CB','M66 79Q73 68 78 79L74 77Z M89 83Q95 76 98 83L94 82Z'))


@change(3090,3090,'Termómetro de vidrio con columna continua, escala alterna y reflejo del bulbo')
def thermometer(i,k,a):
    z=B('385075',31,2,27,85,13.5)+D('385075',44.5,76,22)+B('ABD8EE',34,5,21,79,10.5)+D('ABD8EE',44.5,76,19)
    z+=B('ECFAFF',37,7,15,66,7)+D('EEF9FF',44.5,76,17)
    z+=B('BD1F45',40,27,9,47,4)+D('BD1F45',44.5,76,14)+D('F93F53',43,74,11)+B('FF665C',42,28,4,43,2)
    for j in range(7):z+=B('4D688A',62,11+7*j,9 if j%2 else 16,3.8,1.8)
    return T(z+D('FFF9E5',39,71,3.8,3)+B('FFFFFF',37,14,2,39,1),50,50,.95,17)

@change(3116,3116,'Sombrilla inclinada con gajos curvados, costuras tensadas y sombra del mástil sobre la arena')
def beach(i,k,a):
    z=layers(('BC6538','M3 88Q15 72 43 76Q73 67 96 87Q97 97 50 96Q5 96 3 88Z'),
        ('FFC05B','M5 87Q15 74 43 77Q76 70 95 87Q81 96 24 93Z'),
        ('FFE6A5','M9 85Q25 72 49 79L30 81Z M51 76Q81 73 91 86L64 80Z'),
        ('D69045','M30 84L70 79Q77 83 54 86Z'))
    for x,y in [(21,87),(69,88),(83,86),(48,90),(78,89)]:z+=D('DF9540',x,y,1.6,1)
    shade=B('8D5539',47,4,6,86,3)+B('FFE0A1',48,6,2.4,83,1)
    shade+=layers(('BF3C31','M0 50C6 0 93 -10 100 50Q89 43 77 51Q65 44 50 50Q35 44 24 51Q11 43 0 50Z'),
        ('FB6630','M3 46Q8 14 49 9Q90 10 97 46Q86 40 77 48Q65 43 49 48L24 48Q17 41 3 46Z'),
        ('FFF4C9','M24 49Q30 11 50 9Q40 16 50 48Q36 42 24 49Z M50 9Q87 13 97 47Q87 40 77 49Q70 19 50 9Z'),
        ('FFAF45','M4 44Q14 15 43 11Q16 20 4 44Z M50 10C63 12 70 29 74 43Q63 23 50 10Z'),
        ('E25B2D','M48 9Q27 17 24 49Q22 21 48 9Z M50 9Q73 16 77 49Q78 16 50 9Z'))
    return z+T(shade,51,48,.931,19)

@change(3169,3169,'Guante con bóveda de cuero, pulgar cosido, pliegues en la palma y cierre acolchado en la muñeca')
def glove(i,k,a):
    z=layers(('731D3D','M20 70C7 58 7 28 20 15Q37 0 61 5Q83 10 80 38C95 35 100 55 88 69L78 80L75 94Q52 102 21 92Z'),
       ('B9153F','M24 73Q1 37 25 14Q39 2 61 8Q79 13 76 41Q92 32 92 53Q92 67 74 77L72 92H23Z'),
       ('EF2C47','M21 57C4 18 42 -3 65 14Q83 29 65 45C52 54 49 64 21 57Z'),
       ('FF6D69','M16 40C17 17 33 8 51 9C33 14 25 21 22 47Z M23 56Q48 62 57 51Q48 68 23 56Z'),
       ('FFC3A4','M22 24Q30 9 44 12Q29 15 22 24Z'),
       ('90183C','M24 60Q48 72 63 48L77 38L69 63L64 71L56 61Q47 67 24 60Z'),
       ('E5324F','M59 60C64 51 75 37 84 41Q98 52 77 67L71 70Z'),
       ('FF8378','M67 54Q79 35 87 46Q79 43 67 54Z'),
       ('861839','M21 67Q46 73 77 69L79 95Q54 104 20 93Z'),
       ('DF2142','M23 70Q48 76 75 72L76 92Q46 99 23 91Z'),
       ('FF6163','M25 73L56 76L27 76L27 89Z M69 74H72V90H69Z'))
    return T(z+B('A01836',31,77,34,16,4)+B('FCF1D2',32,76,32,14,3)+P('D5C7B5','M34 87L62 86L61 89H35Z'),51,51,.955,-16)

@change(3171,3171,'Portería en perspectiva, malla romboidal que se recoge al fondo y marco rojo con reflejos en los postes')
def net(i,k,a):
    z=layers(('425576','M2 81L16 23H83L99 70V78L17 91Z'),
       ('A7C6DA','M4 77L18 25L81 24L96 71L19 88Z'),
       ('476581','M8 76L20 27L79 26L94 69L21 84Z'))
    # Interpolate endpoints inside the visible net.
    def point(u,v):
        x=19+61*u+v*(28*u-13)
        y=24+v*(56-11*u)
        return x,y
    for j in range(-5,12):
        t=j/6
        for invert in [False,True]:
            u=max(t,0);v=max(-t,0);d=min(1-u,1-v)
            if d<=0:continue
            def pick(s):return point(1-u-s if invert else u+s,v+s)
            z+=stroke('C8DFEE',1.45,pick(0),pick(d*.5),pick(d))
    z+=layers(('32415C','M17 79L98 69V77L18 91L3 82L4 79L17 85Z'),
       ('BE1C40','M3 80V22Q3 16 9 16H76Q83 16 83 24V78L75 80V26H11V82Z'),
       ('FF4158','M4 80V22Q4 17 11 17H76Q81 17 81 23V76L77 77V23H9V80Z'),
       ('FFA38B','M6 57L6 21L11 19H76Q79 19 79 25L76 21H8Z'))
    return T(z+D('263546',68,82,13)+D('DFEFF8',68,81,11.3)+D('17253E',67,80,5)+P('1D3248','M57 81L59 74L62 75L60 82Z M72 71L78 77L73 76Z M70 88L77 83L75 88Z'),50,48)

@change(3186,3186,'Varita lacada con punta de marfil, dos aros y destellos de cuatro puntas a distintas distancias')
def wand(i,k,a):
    z=layers(('252540','M5 83L80 8Q87 1 94 13Q97 16 93 21L19 96Q13 102 6 94Q1 90 5 83Z'),
             ('544278','M4 88L79 11L87 17L11 96Z'),
             ('A993C4','M6 87L63 30L63 33L8 90Z'),
             ('A6C3D7','M63 27L82 8Q89 4 94 15L74 39Z'),
             ('F8F9FF','M64 27L83 9Q88 5 91 12L70 33Z'),
             ('EE9227','M58 31L62 26L75 39L70 44Z M8 80L12 76L24 89L19 94Z'),
             ('FFE484','M58 31L61 28L73 40L70 43Z M9 80L11 78L23 90L21 92Z'))
    for x,y,r in [(27,25,18),(73,75,17),(90,55,7),(48,9,5)]:
        z+=at(layers(('F8A619','M0 -50Q6 -8 48 0Q7 7 0 50Q-7 7 -48 0Q-7 -7 0 -50Z'),
                     ('FFF588','M0 -35L5 -6L31 0L5 5L0 33L-5 5L-32 0L-5 -6Z')),x,y,r/50,ox=0,oy=0)
    return z

@change(3190,3190,'Dado con esquinas pulidas. Las caras muestran cinco, uno y tres puntos en sus respectivos planos')
def dice(i,k,a):
    z=layers(('516988','M5 31Q5 22 15 19L53 5Q61 2 68 7L93 24Q98 27 97 35L93 72Q93 78 86 82L50 97Q43 101 36 96L9 77Q5 73 5 66Z'),
             ('B1CBE2','M8 26L59 7L94 28L90 76L43 96L8 72Z'),
             ('E5F2F9','M42 49L93 30L90 70Q90 78 84 79L45 95Z'),
             ('FFFFFF','M10 24L57 7L68 10L93 26L42 45Z'),
             ('7396B8','M9 28L40 48V93L11 74Z'),
             ('E9FFFF','M9 30L13 69L10 67Z M43 47L91 29L46 50L44 88Z'))
    for x,y in [(53,55),(82,44),(68,64),(53,83),(81,73)]:z+=T(D('243453',50,50,5.1,6.4),x,y,1,25)
    for x,y in [(17,44),(24,61),(32,78)]:z+=T(D('203455',50,50,4.2,6.2),x,y,1,-29)
    return z+D('354464',52,24,8.5,5)


@change(3134,3134,'La bola de confeti se abre en dos mitades de borde dorado. De la abertura caen serpentinas y virutas de papel')
def confetti(i,k,a):
    z=B('465C7E',48,0,4,22,2)
    cap=layers(('BB3047','M50 14Q5 1 4 51Q9 63 18 64Z'),
       ('FF9431','M48 13Q13 7 6 46L15 60Z'),
       ('FFCF35','M44 13Q28 10 16 24Q7 34 8 51Q24 38 44 13Z'),
       ('FFF389','M31 16Q17 22 13 32Q28 21 31 16Z'),
       ('C74443','M7 40L14 26L26 42L19 51Z M24 18L32 14L39 26L33 33Z'),
       ('8D2255','M48 15C60 21 32 68 18 65C5 60 39 12 48 15Z'),
       ('FFCD3D','M48 15Q34 16 18 52Q10 72 26 63Q18 71 15 62Q14 44 43 15Z'))
    z+=twin(cap)
    z+=layers(('ED3261','M48 20Q25 37 37 52C46 72 19 63 15 86L20 89C24 69 55 74 42 47Q35 38 50 26Z'),
        ('15ADD0','M55 23C49 48 94 46 69 69Q55 77 69 94L77 90C63 79 78 71 82 66C98 45 60 43 60 27Z'),
        ('FFD431','M52 32L59 42L53 72L50 64Z M7 12L15 14L13 22L5 19Z M79 8L86 4L91 12L84 16Z M83 82L90 76L96 85L89 90Z'),
        ('2AC5B2','M23 51L32 56L26 63L20 57Z M39 72L43 78L37 82L32 76Z M61 57L68 52L72 58L66 64Z'),
        ('A557D6','M3 66L11 62L15 69L7 73Z M42 87L53 84L54 93L45 99Z M86 63L93 59L99 66L91 70Z'))
    return z

@change(3147,3147,'Cinta con pliegues, pasador dorado y estrella de cinco puntas tallada en el medallón')
def medal(i,k,a):
    z=layers(('2A5186','M9 5Q8 2 14 2H86Q92 2 91 5L69 51H31Z'),
      ('418EE1','M13 5H87L66 50H34Z'),('F0EEDA','M21 5H79L58 47H43Z'),
      ('ED3956','M32 5H68L53 41H48Z'),('B93446','M13 10L47 37L43 43H33Z M87 10L53 37L57 43H67Z'))
    z+=B('934525',26,38,48,13,4)+B('FFB422',27,38,46,9,3)+B('FFF695',30,39,39,3,1)
    z+=D('A65922',50,72,29)+D('FFB924',50,70,29)+D('FFF58A',50,69,26.8)+D('D97725',50,70,24.5)+D('FFAF23',51,71,22.5)
    z+=star('AD5624',50,72,21,5)+star('FFF29A',50,69,21,5)
    return z+P('E89121','M50 50L50 70L58 65Z M50 70L68 64L58 72Z M50 70L61 85L50 79Z M50 70L38 85L42 73Z M50 70L30 63L44 62Z')

@change(3238,3238,'Zapato de cuero con empeine curvo, costura en la puntera, cordones cruzados y tacón separado de la suela')
def shoe(i,k,a):
    z=layers(('392337','M1 78L5 32Q6 26 11 31Q25 39 37 23Q44 18 50 27Q57 44 89 51Q104 56 99 72Q95 80 66 81L37 77L32 83H4Z'),
       ('6B3429','M4 71L7 32Q21 43 40 24Q47 21 52 35Q59 45 88 53Q100 56 97 66Q85 79 46 68Q30 64 4 71Z'),
       ('A45532','M7 64L8 36Q32 47 41 25L47 28Q57 50 88 54Q94 55 97 62Q79 70 46 63Q34 60 7 64Z'),
       ('D98B4B','M7 38L11 42L11 62L7 65Z M56 51Q82 51 90 59Q77 57 56 51Z'),
       ('512432','M7 31Q21 39 37 23L44 26Q21 47 7 31Z M30 41Q40 30 47 28L60 43Q43 48 40 60Z M66 52Q56 58 57 69L55 69Q54 54 66 52Z'),
       ('F6C484','M9 40Q22 45 33 37Q23 47 9 40Z M65 57Q77 54 86 59L67 59Z M4 71C44 63 66 81 99 65L97 69C61 83 39 66 4 73Z'),
       ('F6DBB6','M36 36L46 42L43 44L33 38Z M41 31L51 37L48 39L38 33Z M45 27L55 34L53 36L43 29Z'))
    return T(z,50,48,.986,7)

@change(3257,3257,'Gema con corona, facetas alternas, aristas de luz y reflejos en el pabellón inferior')
def gem(i,k,a):
    z=layers(('1A629D','M1 35L23 10H77L99 35L50 96Z'),
       ('42CBEA','M4 35L24 12H76L96 35L50 92Z'),
       ('2980DE','M4 35H96L50 92Z'),
       ('9AF2FF','M4 35L24 12L39 35Z M39 35L50 12L65 35Z M76 12L95 35L68 27Z'),
       ('1C8FBA','M24 12L34 32L50 12Z M50 12L70 35L76 12Z'),
       ('56BDFF','M4 35L30 35L50 92Z M50 92L70 35H81Z'),
       ('173C9A','M30 35L50 54L70 35L50 92Z M82 51L85 35L96 35Z'),
       ('88EFFF','M4 35L22 35L34 68Z M30 35H70L50 54Z'),
       ('F4FFFF','M23 11L48 11L28 16Z M17 35L31 31L44 35L31 39Z M29 34L31 17L34 32L31 46Z M84 32L89 32L87 29Z'))
    return z

@change(3476,3476,'Moái en tres cuartos. Se distinguen el arco de las cejas, la nariz, el labio inferior y la base de piedra')
def moai(i,k,a):
    return layers(('30374E','M24 18L60 2L83 9L86 77L96 95L18 95L24 78L12 72L13 60L18 55L13 53L21 37L16 34Z'),
       ('566683','M22 30L26 20L59 6L79 10L81 78L91 91L32 91L38 74L49 66L51 38L68 32Z'),
       ('879ABA','M23 19L59 5L68 31L55 70L34 84L15 72L15 62L24 57L18 51L27 36L17 32Z'),
       ('B1BED1','M24 21L58 9L62 21L24 31Z M27 37L14 51L29 52L36 33Z M17 63L39 62L45 71L33 79L17 71Z'),
       ('384460','M20 33L66 23L60 33L39 39L36 33L31 35L20 40Z M32 52L36 36L40 53L26 56Z M15 63L22 58L37 58L42 63L25 61Z M61 73L70 40L78 37L77 55L70 66L72 46Z'),
       ('657991','M47 38L62 35L48 63L42 52Z M20 66L36 65L28 67Z M68 73L79 81L66 79L45 87Z'),
       ('E4E9EF','M24 19L56 7L30 20L21 29Z M27 41L20 49L26 49Z M18 64H31L23 65Z'))

@change(3870,3870,'Cruz de Jorge en la bandera de Malta. Se refuerzan el borde rojo, los enlaces entre los brazos y el medallón')
def malta(i,k,a):
    cross=layers(('D1273C','M33 8H67V33H92V67H67V92H33V67H8V33H33Z'),
        ('A6ABBA','M37 12H63V37H88V63H63V88H37V63H12V37H37Z'),
        ('E4E7EF','M40 14H61V40H85V59H60V85H40V59H15V40H40Z'))
    for x in (34,66):
        for y in (34,66):
            cross+=D('79768B',x,y,5.5)+D('FAF7ED',x,y,2.1)
    cross+=D('737086',50,50,18)+D('F9F6EE',50,50,14)
    cross+=P('706D82','M41 54L44 44L50 46L55 40L61 47L54 48L56 54L59 59L50 55L44 59Z')
    return a[:3]+T(cross,16,29,.218)

