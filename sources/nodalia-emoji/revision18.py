# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R18. Anatomy, actions, pictograms and emblems."""
import revision17 as prev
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
    if 1411<=i<=1428:return prev.flat_master(k,a[2:4]+a[6:])
    if 1165<=i<=1182:return prev.flat_master(k,[a[0]]+a[3:])
    if 2243<=i<=2248:return prev.flat_master(k,a[:-3])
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


def inset(a,j,*spec):
    return a[:j]+[(c,p,a[j][2]) for c,p in spec]+a[j:]
def recol(a,i,c):
    return a[:i]+[(c,a[i][1],a[i][2])]+a[i+1:]
def line(a,i,s):
    c,p,t=a[i]
    return a[:i]+[(c,p+" "+s,t)]+a[i+1:]
white='FFFFFF'
@change(22,22,'Beso con ojos cerrados, mejillas sonrosadas y labio en dos curvas')
def kiss(i,k,a):
    return a[:15]+D('FF9941',21,58,11,7)+D('FF9942',79,58,11,7)+a[17:19]+P('73223D','M41 62C53 54 63 63 56 69C63 76 51 84 41 77Q40 75 44 75C56 76 54 71 49 70Q46 69 49 67C56 64 51 61 43 64Z')
@change(37,37,'Saludo con la palma de canto, dedos juntos y la muñeca en línea con el antebrazo')
def salute(i,k,a):
    return a[:22]+layers(('963F19','M43 32Q53 25 68 18Q73 15 79 19L99 31Q102 39 96 51L75 34Q66 32 56 39Q51 42 49 37L43 38Q37 37 43 32Z'),('E98A1B','M43 34L70 19Q74 17 81 22L98 32L96 48L76 32Q69 30 55 38Q52 39 51 36L64 29L44 36Z'),('FFCA3E','M43 34L69 20Q74 18 80 22L98 32L97 42Q85 38 78 30Q72 26 65 29L44 35Z'),('FFF29A','M47 32Q66 20 73 20Q79 20 90 30L76 24Q72 22 47 32Z'),('BB6216','M52 32L68 24Q75 21 82 29Q73 24 69 26Z M70 32L79 32L74 30Z'))
@change(47,47,'Pupilas levantadas al mismo ángulo y margen blanco continuo sobre ambas')
def roll(i,k,a):
    e=D('E28622',32,42,14.4,15.4)+D(white,32,42,13.2,14.2)
    return a[:15]+twin(e)+sum((D(ink,x,36.4,6.1)+D(white,x-1.6,34,1.9) for x in (32,68)),[])+a[21:]
@change(56,56,'Burbuja de sueño redondeada con cuello estrecho a la altura de la nariz')
def sleep(i,k,a):
    return a[:18]+layers(('446CA8','M53 54C66 62 81 49 88 64C99 89 56 99 53 54Z'),('8CDAFC','M55 56C65 63 82 52 87 66C94 86 59 93 55 56Z'),('DDFBFF','M62 62C73 61 81 56 85 68Q78 62 72 66Z'))+D(white,81,73,3)
@change(62,62,'Venda adaptada al cráneo con una vuelta cruzada y sombra bajo el borde')
def bandage(i,k,a):
    return a[:20]+layers(('AB632C','M6 39Q38 22 93 35L94 39Q58 29 9 44Z'),('7187A4','M5 38C11 -9 86 -7 95 36L95 39Q44 26 5 44Z'),('F0F6FF','M7 39C16 -5 85 -5 93 36Q43 24 7 39Z'),('C1D2E5','M21 16Q59 7 86 25Q58 14 21 16Z M14 23Q63 16 93 32L92 36Q49 25 14 28Z'),('839CB7','M5 35Q30 12 70 10L87 22Q43 23 5 47Z'),('FDFEFF','M6 35Q32 13 70 11L83 20Q43 21 6 44Z'),('C5D8E9','M7 39Q33 20 75 17Q35 23 7 41Z M59 14L62 21H60Z'))
@change(67,67,'Ojos con reflejo frío, escarcha irregular y témpanos bajo la mandíbula')
def frost(i,k,a):
    z=a[:15]+twin(D('336796',31,37,13,14)+D('DAFAFF',31,37,11,12)+D('1F3053',31,37,6,7))
    return z+D(white,29,34,2)+D(white,67,34,2)+a[33:]+layers(('50BEE9','M23 81L32 86L29 98Z M37 87L45 89L41 95Z M69 86L78 80L73 98Z'),('CDF9FF','M24 82L29 86L29 95Z M69 86L73 84V95Z'))
@change(111,111,'Arco de los pómulos y mandíbula inferior con piezas dentales redondeadas')
@change(112,112,'Mandíbula clara y dientes separados del cruce de los huesos')
def skull(i,k,a):
    j=0 if i==111 else 28
    z=a[:9] if not j else a
    jaw=[('899AB4','M19 63Q28 69 39 64L34 73Q25 72 19 63ZM81 63Q72 69 61 64L66 73Q75 72 81 63Z M33 72Q50 77 67 72L65 90H35Z'),('F6FAFF','M35 74Q50 78 65 74V84Q65 89 60 89H40Q35 89 35 84Z'),('74849C','M41 75H43L42 89H40Z M49 76H51V89H49Z M57 75H59L60 89H58Z M35 81Q50 84 65 81V83Q50 86 35 83Z')]
    return z+[(c,p,a[j][2]) for c,p in jaw]
@change(127,127,'Gato asustado con pupilas centradas y almohadillas junto a las mejillas')
def cat(i,k,a):
    return a[:24]+sum((D(white,x,42,12,13)+D(ink,x,43,4,6)+D(white,x-1,41,1.4) for x in (32,68)),[])+a[30:]+twin(D('F68C56',17,70,6.2,5.6)+D('FB9255',11,60,2,3)+D('FB9255',17,58,2,3)+D('FB9255',23,60,2,3))
@change(166,166,'Borde de piedra en perspectiva e interior oscuro del agujero')
def pit(i,k,a):
    return D('667492',50,51,46,22)+D('BCCBE2',50,49,45,21)+D('2E384E',50,51,41.5,17.4)+D('141523',50,54,38,14)+P('F7F9FF','M11 45Q22 28 58 30Q27 31 11 45Z')
@change(173,178,'Saludo con dos arcos de movimiento más visibles y pliegues curvos en la palma')
def wave(i,k,a):
    # The darkest tones include a leading rim. Count from the motion mark.
    assert a[-1][0]=='3D88E4' and a[-2][1].startswith('M39.66 ')
    z=paths(a,len(a)-1,'M6 53Q14 79 35 90Q8 86 6 53Z M3 70Q12 87 24 95Q7 94 3 70Z M61 4Q91 5 92 34Q82 12 61 4Z M80 3Q96 6 98 21Z')
    return line(z,len(z)-2,'M47 55Q59 52 66 44Q63 53 47 55Z M51 77Q62 75 74 66Q70 75 51 77Z')
@change(293,304,'Relieve de los nudillos y unión del índice con la palma en los dos sentidos')
def point(i,k,a):
    assert a[-3][1].startswith('M39 36') and a[-4][1].startswith('M6 40')
    z=paths(a,len(a)-3,'M39 36Q48 31 56 32Q53 35 39 36Z M57 46Q61 47 62 52L53 48Z M61 46Q63 44 62 39Q66 43 61 46Z M76 46Q78 44 77 40Q80 43 76 46Z M40 52Q56 42 60 54Q56 47 40 52Z M37 63Q54 54 57 62Q52 59 37 63Z M36 71Q44 65 51 68Q44 68 36 71Z')
    return line(z,len(z)-4,'M30 50Q45 44 51 50Q39 47 30 50Z M36 60Q43 55 51 57L42 59Z')
@change(407,412,'Palmas en cuenco con hueco central, reflejos en los pulgares y muñecas curvas')
def cupped(i,k,a):
    z=paths(a,15,'M20 53C25 50 39 48 47 55L46 72Q45 80 34 83C42 69 34 57 20 53Z')
    return paths(z,32,z[15][1])


@change(457,462,'Módulo de cámaras con ópticas, flash y brillo en el canto del móvil')
def selfie(i,k,a):
    j=next(j for j,(c,p,t) in enumerate(a) if c=='253E60' and p.startswith('M52 11'))
    return inset(a,j+1,('80D8FF','M48 17A4 4 0 1 1 56 17A4 4 0 1 1 48 17Z M58 27A4 4 0 1 1 66 27A4 4 0 1 1 58 27Z M42 43V31L44 28V37Z'),('FFFBD3','M60 16A2 2 0 1 1 64 16A2 2 0 1 1 60 16Z'))
@change(469,469,'Falanges metálicas, fisuras de las placas y remaches alrededor del codo')
def mech(i,k,a):
    return a+layers(('183351','M27 27L36 12L33 24L44 32L38 30L48 13L44 24L53 29L47 28L42 34Z M57 64L69 45L63 62Z'),('E3FAFF','M27 21L36 8L34 16Z M37 26L44 14L41 23Z M56 71L90 63L82 68Z'))+D('FAC14D',63,54,2.4)
@change(470,470,'Pistón cromado y suela curva de goma para la prótesis de pierna')
def shin(i,k,a):
    return a+layers(('243C5B','M29 79Q48 74 61 85L65 95Q37 100 8 95Q8 86 29 79Z'),('1588AA','M12 91L33 82L58 86L61 92Z'),('E6FFFF','M21 89L34 82L49 84Z M40 56L47 58L43 76H39Z'),('38E4D9','M10 93H62L59 95H16Z'))
@change(502,502,'Ramas coronarias más finas y surcos que siguen el volumen ventricular')
def coronary(i,k,a):
    return a+layers(('A22B47','M30 50Q64 51 71 86Q58 61 46 58L54 75L45 68L29 69L42 65Z M59 63L74 57L68 62L79 69L68 65L63 68Z'),('FF9388','M28 52Q56 54 62 70Q50 56 42 57L34 62L39 56Z M43 66L55 77L51 79Z'))
@change(503,503,'Bronquios con ramificaciones curvas y separación de lóbulos pulmonares')
def lungs(i,k,a):
    return a[:4]+twin(P('D5556A','M10 65Q25 67 41 52Q23 70 10 69Z M20 44L38 45L20 46Z'))+a[4:]+twin(P('FFD2BE','M15 75L28 55L27 64L34 69L26 67Z M16 52L24 55L34 49L29 56Z M31 56L39 61L39 64Z'))
@change(504,504,'Corona dental asimétrica con esmalte y transición a dos raíces')
def tooth(i,k,a):
    return a[:3]+layers(('BDD3EA','M22 38Q21 14 42 20Q30 22 22 38Z M30 19Q49 22 55 27L71 18Q55 28 54 36Q49 25 30 19Z M31 79Q44 35 64 68Q47 47 35 84Z'),('FFFFFF','M22 29Q27 11 44 20Q31 20 22 29Z M56 19Q77 9 78 30Q71 18 56 19Z'))
@change(510,510,'Mordisco con labio inferior recogido y dos incisivos de bordes suaves')
def bite(i,k,a):
    return a[:2]+layers(('D9A4A4','M21 40L77 30L69 54Q61 63 48 58Q31 65 21 40Z'),('FFFCF1','M24 41L45 37L47 55Q37 60 30 53Z M47 37L72 34L67 54Q62 58 49 55Z'))+a[4:]+P('FF7397','M16 57Q31 57 40 65L33 64Q25 60 16 57Z M56 62Q71 60 83 51Q77 65 56 68Z')
@change(613,618,'Rizos laterales hasta los hombros y mechones detrás de las orejas')
def curls(i,k,a):
    return paths(a,2,'M13 81Q3 74 9 65Q1 55 9 47Q3 33 12 28C12 5 35 6 50 6C76 2 93 18 90 32Q99 41 91 51Q100 62 92 69Q96 84 80 82Q67 91 60 70H40Q33 87 24 82Q18 88 13 81Z')+twin(P('85556B','M13 54Q6 60 16 65Q10 59 13 54Z M15 71Q18 80 26 73Q20 76 15 71Z'))
@change(697,714,'Puchero de labios salientes con cejas tensas y mirada visible')
def sulk(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M36 68'))
    return paths(a[:j+2]+a[j+2:-6]+twin(P(ink,'M24 37Q37 38 44 41L44 38Q30 33 24 34Z')),j,'M35 69Q45 59 55 62L66 69Q49 67 35 69Z','M44 62Q50 63 56 62Q51 65 44 62Z')
@change(787,804,'Dos trazos de movimiento junto a la oreja y articulación del índice')
def sign(i,k,a):
    z=paths(a,len(a)-1,'M79 28Q93 30 94 46Q88 34 79 32Z M82 21Q100 26 99 42Q95 29 82 25Z')
    return line(z,len(a)-3,'M77 46L80 44L78 47Z M81 56Q87 54 91 59Q84 56 81 58Z')
@change(913,930,'Balanza con dos platillos colgados, fuste y base dorada')
def judge(i,k,a):
    j=len(a)-3
    return paths(a,j,'M72 95L76 88V57H81V88L86 95Z M55 64Q74 55 98 62V65L94 65L100 82H98L93 67L86 82H84L91 64L79 63L65 65L72 82H70L64 67L57 82H55L62 65L55 67Z','M78 56H80V91H78Z M56 64Q77 56 98 62V64Q73 61 56 66Z M55 81H72Q64 94 55 81Z M84 81H100Q94 94 84 81Z M68 92H90V96H68Z')
@change(1039,1056,'Pantalla más baja para despejar los dos ojos sin perder el símbolo de terminal')
def laptop(i,k,a):
    return a[:-8]+at(a[-8:],50,57,1,.84)
@change(1129,1146,'Cabeza del hacha de bombero más ancha con acero biselado y mango largo')
def fire(i,k,a):
    return a[:-5]+at(a[-5:],83,64,1.31,1.17,87,68)
@change(1165,1182,'Gabardina con solapas claras y corbata por debajo de la lupa')
def sleuth(i,k,a):
    z=recol(recol(a,0,'86543B'),1,'C89164')
    return z[:2]+layers(('F5E4CE','M34 71H63L50 95Z'),('94354B','M45 77H55L52 82L54 91L50 96L46 91L48 82Z'),('DBA876','M24 75L32 69L46 95L26 85L32 82Z M76 75L68 69L54 95L74 85L68 82Z'))+z[2:]
@change(1309,1326,'Pliegues de la camiseta y mano en reposo sobre el vientre')
def expect(i,k,a):
    z=line(a,2,'M39 62Q50 52 68 55Q50 56 39 62Z M64 83Q79 80 85 71Q84 80 64 83Z')
    return paths(z,len(z)-6,'M56 48Q74 42 84 54C91 64 85 66 80 62L71 57L64 55L59 57Z M'+z[-6][1].split('M',2)[2],'M58 49Q74 45 84 57Q90 66 79 59L74 56L76 59L68 55L60 55Z M'+z[-5][1].split('M',2)[2])
@change(1411,1428,'Cuello de capa violeta, broche de oro y ribete junto a la varita')
def mage(i,k,a):
    return a[:2]+layers(('362654','M12 61L48 74L90 61Q76 74 77 78Q85 81 86 95Q44 101 15 94Q18 79 27 81Z'),('9358E0','M12 61L50 77L89 61L69 84L50 90L28 84Z'),('FFC754','M17 66L50 82L85 66L50 87Z'))+D('FAD275',50,85,6)+D('14AFAB',50,85,3.8)+a[2:]
@change(1504,1506,'Zombi con dedos extendidos en primer plano y desgarros en las mangas')
def zombie(i,k,a):
    return a+twin(layers(('163648','M10 96L7 84C-1 75 4 71 8 74C6 62 12 62 14 70C17 58 22 69 21 75C28 65 29 74 25 80Q34 74 32 82L23 96Z'),('87AD87','M12 94L9 84Q1 73 9 77Q11 83 10 73Q10 62 14 76Q16 82 17 70Q20 64 20 80Q28 68 25 77L21 85Q38 72 22 94Z'),('506864','M11 81L16 84L13 89Z M18 83L22 77L19 87L23 86L18 91Z')))
@change(1527,1544,'Tijeras inclinadas hacia el pelo, con la punta alejada de la mejilla')
def shear(i,k,a):
    return a[:-9]+at(T(a[-9:],angle=-8),82,44,.77,.77,78,40)
@change(1635,1670,'Empuñadura del bastón blanco y contacto de los dedos con la caña')
def cane(i,k,a):
    z=line(a,len(a)-7,'M21 55Q20 48 26 45L31 47L26 58Z')
    return paths(z,len(z)-2,'M15 55Q18 49 23 50L26 52Q29 55 25 58L21 60L16 59Z','M16 55Q20 50 24 52L19 55L25 54Q28 56 21 58L17 58Z')
@change(1803,1880,'Zapatos de baile con puntera arqueada, apoyo de la planta y talón elevado')
def dance(i,k,a):
    for j in (5,10):
        a=paths(a,j,'M10 87Q14 90 19 88L20 96C11 98 0 98 1 95Q1 92 6 91Z M31 86L37 84L41 89Q48 92 44 95Q42 97 28 93Q29 88 31 86Z','M4 95Q8 91 12 92L18 91L18 94Z M31 92Q35 87 39 92L43 94Z')
    return a
@change(1917,1917,'Careta de esgrima con malla regular, reflejo lateral y cazoleta del florete')
def mask(i,k,a):
    z=paths(a,10,'M30 14L47 23L46 24L30 16Z M33 10L50 20L50 18L35 10Z M32 21L40 26L41 25L32 19Z M31 22L42 9L43 10L32 23Z M36 25L47 13L48 14L37 26Z M42 26L50 17V20L44 26Z')
    return paths(z,17,'M28 19Q28 3 45 10Q33 8 28 19Z M11 40Q13 34 21 33Z')
@change(2021,2038,'Discos de halterofilia dobles con casquillos metálicos y cantos redondeados')
def weights(i,k,a):
    j=next(j for j,(_,p,t) in enumerate(a) if p.startswith('M7 4Q13'))
    for b in (j,j+4):
        a=paths(a,b,'M1 7Q3 3 6 6V3Q11 -1 17 3V29Q11 34 6 29V26Q3 29 1 25Z','M9 4Q12 2 15 4V28Q12 30 9 28Z','M10 5H12V25L10 22Z M4 8H5V20H4Z','M2 7H7V25H2Z M0 14H9V18H0Z')
    return a
@change(2243,2248,'Bañera de borde curvo con rebosadero y espuma sobre el esmalte')
def tub(i,k,a):
    return a+D('447BA2',50,69,4.5,3)+D('ACD9EC',50,68,3.2,1.4)+D('F6FFFF',70,58,6)+D('DBF5FF',76,59,3.5)
@change(2359,2462,'Beso de perfil con dos labios que se encuentran bajo la punta de la nariz')
def couple(i,k,a):
    return [(('BD394D' if c=='A93A48' else c),('M45 63Q47 62 48 60Q50 59 50 62V65Q48 68 45 65L42 63Z' if c=='A93A48' and d.startswith('M45 63') else d),t) for c,d,t in a]


@change(2617,2617,'Perro con nuevas manchas sobre el lomo, articulación del corvejón y medalla')
def dog(i,k,a):
    return a[:25]+P('B46736','M19 54Q19 37 44 41C47 50 38 60 32 52Q26 47 19 54Z M46 42Q58 43 63 36C62 46 58 54 46 42Z M19 66L24 75L30 68L23 80Z')+a[25:]+D('9B5133',64,51,4.6)+D('FFD054',64,51,3.8)+D('FFF0B7',63,50,1.5)
@change(2625,2625,'Gato atigrado con rayas curvas en la cola y el costado, y bigotes de perfil')
def tabby(i,k,a):
    return a+layers(('BA4C25','M25 43Q26 49 34 52L31 41Z M37 40Q37 49 46 56L43 41Z M48 42Q48 47 54 49L54 41Z M10 31L17 35V39L10 36Z M11 22L17 26L19 22L13 19Z M18 61L26 63L18 65Z'),('81422B','M82 39Q92 38 98 43L82 40Z M82 41Q91 41 94 46L82 42Z'))
@change(2658,2658,'Ratón con hocico fino, nariz rosada, incisivos y tres pares de bigotes')
def mouse(i,k,a):
    return a[:25]+D('F5E9E8',40,65,13,10)+D('F5E9E8',60,65,13,10)+B('FFFFFF',45,72,10,8,2)+P('644255','M49 73V79H51V73L56 70L50 71L44 70Z M40 58Q50 53 60 58Q60 64 50 68Q40 64 40 58Z')+D('F488A4',50,60,8,4)+D('FFF4F3',47,59,2.4,1)+twin(P('51526A','M3 63L32 66L5 61Z M0 74L32 69L1 71Z M11 84L35 71L10 81Z'))
@change(2667,2667,'Nervaduras largas en la membrana del murciélago y garras en las alas')
def bat(i,k,a):
    return a+twin(layers(('B693EA','M8 22Q20 24 31 43Q21 30 9 28Q23 36 23 57Q16 36 8 22Z M22 33Q35 40 35 64Z'),('FAD4AB','M5 23Q0 14 8 12Q5 16 9 23Z')))
@change(2693,2693,'Flamenco apoyado sobre una pata, corvejón en flexión y dedos palmeados')
def flamingo(i,k,a):
    z=paths(a,0,'M38 52L44 52L42 73Q44 77 41 80L40 92Q54 92 55 98H36L38 79Q35 76 38 73Z M47 54H53L60 71Q61 75 55 74L30 68L25 76L18 72Q24 70 26 63L54 69Z','M39 59L41 58L39 74Z M28 65L54 70L56 72Z M40 93L52 96L40 95Z')
    return z+P('FFD2BE','M14 51Q24 36 44 39Q27 40 14 51Z M24 53Q36 42 48 48Q40 45 24 53Z')
@change(2696,2696,'Ala con plumas primarias escalonadas y raquis en abanico')
def wing(i,k,a):
    return a+layers(('95B6DC','M14 71Q22 38 69 28Q37 39 31 55Q60 42 76 40Q36 54 27 67Q53 55 65 56Q38 63 26 75Q42 70 54 72L20 81Z'),('F7FCFF','M15 76Q21 44 51 35Q28 46 25 61Q44 51 58 49Q32 61 24 72L40 67Z'))
@change(2721,2721,'Campana de medusa con cuatro anillos, canales radiales y filamentos ondulados')
def jelly(i,k,a):
    z=a[:10]+P('BB85F4','M25 49C45 56 6 80 37 86C13 77 45 60 25 49Z M60 48C82 72 45 83 77 92C56 80 86 65 60 48Z M44 50C64 70 33 76 57 98C37 76 68 72 44 50Z')+a[10:]
    for x,y in [(43,23),(56,22),(45,33),(58,32)]:
        z+=D('FFD6F3',x,y,6,5)+D('DC75D5',x,y,3.3,2.6)
    return z
@change(2753,2753,'Margarita con nervaduras de miel y centro de polen irregular')
def daisy(i,k,a):
    z=a
    for j in range(12):
        z+=T(P('F1CA75','M48 33Q49 21 51 10Q51 26 53 33Z'),angle=j*30+3)
    for j in range(16):
        t=j*2.4;r=3.25*(j+.5)**.5
        z+=D('B86A20',50+r*cos(t),50+r*sin(t),1.25)
    return z
@change(2758,2758,'Abeto con brotes claros, acículas en racimos y profundidad entre pisos')
def fir(i,k,a):
    z=a
    for y,m in [(34,.55),(54,.79),(75,1)]:
        z+=at(twin(P('60AF74','M49 28L38 46L41 38L29 48L32 42L18 53L24 51L14 56L32 52L26 58L43 51L40 55L47 50Z')),50,y,m)
    return z
@change(2766,2766,'Hoja de arce con nervios secundarios y variaciones otoñales')
def maple(i,k,a):
    return a+twin(P('FED561','M49 57L38 40L39 46L24 39L39 49Z M41 60L24 48L29 57L19 56L32 60Z M46 67L25 68L33 66Z M49 35L44 26L49 31Z'))
@change(2773,2773,'Racimo con hoja lobulada, zarcillo y reflejos en las uvas')
def grapes(i,k,a):
    return a+layers(('2D8051','M44 21Q30 5 17 10L20 14L10 16L15 24L13 27Q25 37 44 21Z M41 18Q44 4 57 4Q68 5 63 12C59 15 56 8 60 8Q55 13 61 10Q63 6 56 6Q46 6 44 20Z'),('8DC952','M41 20L19 14L25 21L17 20Q25 30 41 20Z'),('DFF59A','M39 21L26 19L21 23Z'))+sum((D('F7CCFF',x,y,2.3,1.6) for x,y in [(40,19),(23,34),(56,36),(38,51),(69,51),(50,68)]),[])
@change(2787,2787,'Cáliz curvo de fresa y pequeños hoyuelos alrededor de las semillas')
def berry(i,k,a):
    z=a[:4]+P('88BA41','M30 14Q46 13 49 23Q42 17 30 14Z M51 23Q66 9 77 12Q62 14 51 23Z M45 21Q33 22 27 36Z')
    for c,p,t in a[4:]:
        if c.startswith('FF') and p.startswith('M') and 'c0 ' in p:
            z+=at([(c,p,t)],50,51)
    return z+a[4:]+P('FFD89E','M17 53Q12 32 32 28Q17 36 17 53Z')
@change(2801,2801,'Pepinillo con piel moteada, pequeños relieves y curva longitudinal')
def pickle(i,k,a):
    z=a+P('537623','M11 81Q24 95 56 74Q90 50 86 15Q94 55 64 76Q26 102 11 81Z')
    for x,y in [(18,73),(29,65),(32,82),(49,74),(57,48),(66,65),(74,34),(60,23),(76,17),(80,38),(53,61),(66,39)]:
        z+=D('D3E76A',x,y,1.35)
    return z
@change(2824,2824,'Veteado ramificado y borde de grasa en la pieza de carne')
def steak(i,k,a):
    return a+P('FFD5BA','M20 31Q35 28 46 40L40 31L43 24L38 28L33 22L35 30Z M12 46Q25 40 33 51L24 48L19 56L20 48Z M32 66L44 51L39 61L43 69L38 65Z M59 51L72 62L69 56L82 57L68 53Z M65 30L68 19L69 28L81 24Z')
@change(2869,2869,'Cobertura de crema en gotas, relleno de fruta y textura del bizcocho')
def cake(i,k,a):
    return a+layers(('FCF3CE','M10 49Q47 64 90 49Q88 65 84 57Q78 53 73 64C65 74 61 54 57 61C53 77 46 69 45 62C40 56 31 71 26 60Q21 56 17 62Q10 66 10 49Z'),('FFFDF7','M16 54Q33 59 64 57Q31 65 16 54Z'),('C06629','M15 76l3 1v2h-3Z M25 80h3v2h-3Z M40 84h3v2h-3Z M66 82h3v2h-3Z M80 79h3v2h-3Z'))
@change(2888,2888,'Espuma con burbujas, reflejo en el cristal y asa con borde de luz')
def pint(i,k,a):
    return a+P('FFFBEC','M15 43Q18 32 21 40V73Q15 77 15 68Z M69 37Q83 35 85 48Q79 39 69 40Z')+sum((D('F1C897',x,y,r) for x,y,r in [(24,25,3),(30,28,2),(39,19,3.5),(48,28,2.3),(58,23,2)]),[])
@change(2925,2925,'Juntas de mortero alternadas y pequeñas fracturas en los ladrillos')
def bricks(i,k,a):
    return a+P('A44129','M14 22L24 23L26 27L23 24L18 26L21 24Z M71 14L62 21L63 26L59 20Z M19 47L26 45L33 49L24 47Z M50 64L58 65L55 70L56 66Z M77 76L74 79L80 85L70 79Z')+P('FFB579','M21 19H31V21H21Z M68 29H85V31H68Z M46 49H60L50 51Z M10 76H31L16 78Z')
@change(2947,2947,'Celosía y refuerzos laterales de la torre de Tokio')
def tower(i,k,a):
    return a+twin(P('F45132','M13 90L38 56L33 53L19 79L24 69L32 66L25 76L16 74L29 80L23 81L15 87Z M30 60L41 35H44L35 60Z'))+P('FFF5DE','M34 59L43 53H36L42 48H39L42 45L45 51L39 54L42 58Z M58 47L65 56H60L63 59L55 56L60 53L56 49Z')
@change(3001,3001,'Monoplaza con protección del habitáculo, alerón trasero doble y entradas de aire')
def car(i,k,a):
    return a+layers(('962240','M28 52Q45 50 48 38L56 37L43 52Z M85 45L89 30L93 32L91 47Z M36 60L62 53L56 61Z'),('E9364C','M77 26H98V30H79Z M30 55L53 50L60 52L34 59Z'),('FFF3DD','M40 54L46 53L42 61H39L43 55H40Z M80 27H94L88 29Z'))
@change(3094,3094,'Anillos concéntricos con división oscura, reflejo y sombra sobre Saturno')
def rings(i,k,a):
    return inset(a,7,('743F54','M20 54Q52 66 80 54L77 61Q51 74 24 60Z'))+[(c,p,a[7][2]) for c,p in [('95516A','M4 54C12 70 90 70 96 54C86 73 13 73 4 54Z'),('FFEBA3','M10 62Q44 79 90 62Q57 81 10 62Z')]]
@change(3127,3127,'Abeto navideño con adornos de cristal y destellos en la guirnalda')
def christmas(i,k,a):
    z=a
    for x,y in [(42,32),(60,43),(30,59),(58,67),(74,73)]:
        z+=D('A66B29',x,y,4.5)+D('FFD13C',x,y-1,4)+D('FFF9BC',x-1.6,y-2,1.8)
    return z
@change(3157,3157,'Balón de voleibol de seis paneles con costuras convergentes y cantos iluminados')
def volley(i,k,a):
    z=D('637893',50,50,46)+D('B3C9DB',50,50,43.5)+D('E9F3F9',48,45,41)+D('F8FDFF',45,41,33)
    for u in (0,120,240):
        z+=T(P('647E9B','M49 51Q53 18 27 12L30 10Q55 18 52 50Z M62 57Q70 19 42 7L48 7Q75 21 65 60Z M75 57Q84 36 66 10L72 13Q89 37 78 57Z'),angle=u)
    return z

@change(3239,3239,'Zapatilla con ojales, cordones en diagonal y suela segmentada')
def trainer(i,k,a):
    g=a[:18]+P('1F467B','M29 40L42 28Q46 27 50 32L65 43L46 53Z')+P('7BC2FE','M31 39L43 31L60 43L46 50Z M10 63Q45 70 87 64Q74 73 42 68L11 66Z')+P('1F467B','M15 68L18 64L17 69Z M23 69L26 64L25 69Z M60 71L63 67L62 72Z M69 71L72 66L71 72Z M78 70L80 65L81 69Z')
    for j in range(3):
        g+=D('1F467B',34+7*j,42+5*j,3.8)+P('FFFBEB',f'M{33+7*j} {40+5*j}l10 -9q4 -1 3 3l-10 10q-5 1 -3 -4Z')
    return g
@change(3267,3267,'Clave de sol de trazo continuo y espiral abierta sobre el pentagrama')
def score(i,k,a):
    g=[('8496B1',p,t) for c,p,t in a[:5]]
    return g+P('252D43','M44 69C24 51 68 35 71 59C75 87 25 86 25 58C25 36 66 23 54 7C46 10 46 23 48 32L58 80C63 99 32 102 34 85Q38 76 45 84Q48 90 40 92Q56 97 54 80L43 30Q39 9 54 1C80 23 32 43 32 60C32 80 66 82 66 61C66 45 38 53 44 69Z')+P('536788','M28 63Q26 51 48 35Q30 53 28 63Z M54 3Q44 9 45 22Q46 11 54 3Z')
@change(3276,3276,'Saxofón con mecanismo de llaves, abrazadera y reflejo del pabellón')
def brass(i,k,a):
    return a+P('974319','M53 67Q61 44 72 33L73 35L55 70Z M23 20L22 15L26 14L27 19Z')+P('FFEDA1','M54 68L71 34L56 68Z M25 42Q28 48 40 44Q31 51 25 42Z M23 16L25 15L26 18L24 19Z M33 52Q28 78 46 80Q31 77 33 52Z')
@change(3297,3297,'Enchufe con funda aislante, relieve y reflejos en las dos patillas')
def plug(i,k,a):
    return a+[(c,p,a[-1][2]) for c,p in [('99A9C6','M34 10L36 9L34 31Z M61 10L63 9L61 31Z M33 40Q44 36 65 40L63 43Q47 41 33 40Z M48 68V83L32 92L46 82Z'),('5E7295','M39 47Q49 45 61 47V49H39Z M39 52H61V54H39Z M39 57H61V59H39Z')]]
@change(3324,3324,'Lámpara de aceite con mecha, halo de luz y reflejos sobre el líquido')
def lamp(i,k,a):
    return a+P('FFC865','M18 64Q24 57 42 59Q27 60 18 64Z M58 62Q78 62 70 65Q67 64 58 65Z M28 66Q47 71 59 66Q53 73 28 66Z')+D('EC8031',49,64,9,2)+P('652E24','M45 65Q50 63 48 55Q54 59 51 65Z')+D('FF7D31',49,56,1.8)
@change(3444,3444,'Radiografía con arcos costales, vértebras y clavículas más naturales')
def thorax(i,k,a):
    g=a[32:34]+twin(P('193259','M45 24Q22 25 22 58T44 63Z'))+B('769DBE',47,10,6,75,2)
    for j in range(10):g+=B('D8F3FF',46,11+7*j,8,4.9,1.5)
    g+=twin(P('D6F4FC','M20 17C26 12 37 21 47 19L47 23Q44 25 36 22Q31 19 21 20Z M23 74Q37 66 48 79L45 87Q42 77 25 81Z'))
    for j in range(6):
        x=[30,26,23,22,22,24][j];y=25+7*j
        g+=twin(P('A3DEEC',f'M46 {y}Q{x} {y-2} {x} {y+15}Q{x+3} {y+4} 46 {y+3}Z'))
    return g
@change(3472,3472,'Lápida tallada en una sola pieza con canto, inscripción y zócalo')
def granite(i,k,a):
    return layers(('455677','M15 85V41C15 5 38 7 50 7Q85 6 85 39V85Z'),('879BBB','M18 83V40C18 1 77 1 77 40V83Z'),('BECCE0','M20 77V38C20 7 60 3 71 26Q30 3 20 77Z'),('68799A','M21 74L28 63L31 64L37 53L32 66L29 65L26 74Z M63 78L68 72L67 69L76 60L71 69L72 73Z'),('3B4B6D','M49 32H45V42H34V46H45V63H49V46H60V42H49Z M9 80H90L94 92H6Z'),('60799B','M14 78H85L90 84H10Z'),('BFD1E5','M15 78H83L17 80L12 83Z'))
@change(3519,3519,'Flechas en sentido horario con las puntas hacia arriba y abajo')
def spin(i,k,a):return a[:7]+T(a[7:],angle=90)
@change(3520,3520,'Flechas en sentido antihorario con las puntas en el eje horizontal')
def backspin(i,k,a):return a[:7]+T(a[7:],angle=90)
@change(3712,3712,'Andorra con volutas en la orla y ribete dorado en la cinta inferior')
def ad(i,k,a):
    return a+[(c,p,a[4][2]) for c,p in [('A96528','M15 25Q2 14 14 11Q28 8 25 16L16 15L18 32Q8 38 17 51Q2 40 15 25Z M85 25Q98 14 86 11Q72 8 75 16L84 15L82 32Q92 38 83 51Q98 40 85 25Z M16 83Q50 98 84 83V86Q50 101 16 86Z'),('FFEBA6','M16 14Q6 10 13 22Z M84 14Q94 10 87 22Z M26 13Q50 5 74 13Q50 10 26 13Z')]]
def rays(x,y,d,b,n,w):
    def xy(t,r):return f'{x+cos(t)*r:.2f} {y+sin(t)*r:.2f}'
    p=pi/n
    return 'M'+'L'.join(pt for i in range(0,n*2,2) for pt in (xy(i*p,d if i%4==0 else d*w),xy((i+1)*p,b)))+'Z'
@change(3721,3721,'Argentina con rayos alternos, ojos y boca del Sol de Mayo')
def ar(i,k,a):
    return a[:4]+P('EE9120',rays(50,50,10,5.6,32,.89))+D('BE701C',50,50,5.5)+D('FFD04A',50,50,4.9)+P('7C431D','M46 49Q47 47 49 49L47 50Z M51 49Q53 47 54 49L53 50Z M48 52Q50 53 52 52Q50 54 48 52Z M50 49L49 51H51Z')
@change(3909,3909,'Ruanda con los 24 rayos del sol separados del disco por un anillo azul')
def rw(i,k,a):
    return a[:5]+P('FFD045',rays(78,33,12,4.9,24,1))+D('469ED8',78,33,4.9)+D('FFD045',78,33,4)

@change(3428,3428,'Imán con bisel de acero en los dos polos y sombra en la curva interior')
def magnet(i,k,a):
    return a+P('A11D37','M31 49C24 14 77 10 69 47C68 12 30 21 31 49Z')+twin(P('FFFFFF','M12 70L32 70L15 73L15 85Z M23 75L30 71L24 79Z'))+twin(P('7893B2','M12 91L33 86L36 91Z'))

