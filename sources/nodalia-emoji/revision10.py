# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R10. Size the subject independently from its accessories."""
import revision9 as prev
from revision9 import P,T,D,B,skin
from fontTools.misc.transform import Transform
from math import hypot
from inventory import rows

notes={}
edits={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes and not 329<=i<=334
            notes[i]=why
            edits[i]=f
        return f
    return register

def revise(k,a):
    a=prev.revise(k,a)
    i=prev.ident(k)
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    if prev.ident(k)==92:return D('FCD046',50,51,46)+a[12:]
    return a if prev.ident(k) in edits else prev.extra(k,a)
def flat_master(k,a):
    if 1273<=prev.ident(k)<=1290:return prev.flat_master(k,a)
    return a if prev.ident(k) in edits else prev.flat_master(k,a)

def at(a,x,y,w=1,h=None,ox=50,oy=50):
    m=Transform().translate(x,y).scale(w,h if h is not None else w).translate(-ox,-oy)
    return [(c,d,m.transform(t)) for c,d,t in a]

def face(a,cx=50,cy=51):
    # The canonical disc is 92 units in the original 100-unit space.
    tr=a[0][2]
    x,y=tr.transformPoint((50,51))
    return at(a,cx,cy,1/hypot(tr.xx,tr.xy),ox=x,oy=y)

@change(15,15,'Cara de 828 unidades como en el 14. Aro abierto con reflejos y hueco sobre la frente')
def halo(i,k,a):
    assert len(a)==25
    z=face(a[:21],50,66.1)
    z[17:19]=at(z[17:19],50,79.8,1.14,1.09,50,80)
    return z[:1]+at(z[1:14],50,68,.962,oy=66)+z[14:15]+T(z[15:],50,46.6)+at(a[21:],51.9,39.76,1.08,.996)

def standard(a,cx=50,cy=51):
    z=face(a,cx,cy)
    # Keep one upright outer circle even when the expression is rotated.
    # This avoids overshoot from the control points of the quadratic curves.
    c,d,t=z[0]
    z[0]=(c,d,Transform().translate(cx-50,cy-51))
    return z

@change(7,7,'Se recupera el tamaño normal con la misma inclinación. Las gotas acompañan al giro')
@change(28,28,'Se corrige el exceso de tamaño del disco sin cambiar el gesto de los ojos ni la lengua')
@change(68,68,'Se igualan el diámetro y el centro de la cara mareada conservando el gesto torcido')
@change(87,87,'Se ajusta el tamaño del disco sin alterar la mirada ni las proporciones de los ojos')
def rolled(i,k,a):
    return standard(a)

@change(37,37,'Se centra la cara y se separa el saludo de la sien manteniendo el ancho de la mano')
def salute(i,k,a):
    z=T(round_base()+cheeks(),46.7,50)+at(a[10:15],46.7,51,828/753,ox=43.5,oy=54.41)
    z+=P('A8531B','M52 27L72 11Q80 4 87 10L102 24Q105 28 104 35L103 51Q101 54 96 50L83 38Q79 34 71 33L60 34Q56 34 57 31L55 32C47 36 45 30 49 27Z')
    z+=P('F18A1C','M50 29L74 12Q81 6 87 13L102 27L102 50L85 37Q78 30 59 32L74 24L52 31Q48 32 50 29Z')
    z+=P('FFBE36','M51 29L75 12Q79 9 84 12L101 28L101 45L85 31Q76 26 62 31L78 21Z')
    z+=P('FFDF6A','M51 29L74 13Q81 8 88 17L101 29L86 21Q81 16 75 19Z')
    z+=P('CD731D','M51 31L74 19Q81 15 86 23Q81 19 75 21Z M60 32Q74 25 78 25Q85 24 90 33Q82 25 74 28Z M98 36L102 39L102 42Z')
    z+=P('FFF3B5','M55 26L75 12Q81 9 84 13Q78 12 74 15Z M64 27L76 21Q79 20 82 22Q77 21 64 27Z')
    return z

@change(51,51,'Gesto de sacudida a escala completa con trazos de movimiento que siguen las mejillas')
def shake(i,k,a):
    p=P('AD5725','M9 19C-3 32 -5 66 8 81C2 69 1 36 9 19Z')
    p+=P('FA952D','M1 26C-6 34 -7 60 0 69C-3 58 -3 37 1 26Z')
    return standard(a[:23])+p+T(p,50,51,1,0,True)

@change(52,53,'Cara y ojos a la escala normal. Marcas de movimiento curvas con extremos suaves')
def nod(i,k,a):
    z=standard(a[:18])
    p=P('2565CF','M6 22Q10 19 9 24C5 32 1 41 0 51Q2 65 9 78Q9 83 5 80Q-4 64 -5 51Q-4 35 6 22Z')
    p+=P('4EA4FA','M6 22Q10 19 9 24C5 32 1 41 0 51L-4 51Q-3 37 6 22Z')
    if i==52:return z+p+T(p,50,50,1,0,True)
    return z+T(p,51,48,1,90)+T(p,49,54,1,-90)

@change(57,57,'Se alinea la cara con la sonrisa de al lado y se perfila la gota bajo el labio')
def drool(i,k,a):
    z=standard(a[:19])
    z+=P('286DA5','M55 71Q70 63 71 74C71 80 66 83 69 89C77 106 54 108 57 93C60 84 67 77 55 71Z')
    z+=P('65C4FF','M57 71Q69 66 69 74C69 80 64 83 67 89C74 103 56 105 59 93C62 84 68 77 57 71Z')
    z+=P('C6F2FF','M60 71Q71 69 66 78Q66 73 60 71Z M65 86C60 91 58 99 63 99Q66 98 64 95Q62 93 65 86Z')
    return z


@change(71,71,'Se amplía el rostro. Un destello y partículas separan el borde fracturado de la nube de humo')
def explosion(i,k,a):
    z=standard(a[:15],50,60)
    # Position the eyes below the rim and the open mouth in the lower third.
    z+=at(a[15:22],50,72,1.24,ox=51,oy=68.5)
    z+=P('A03E23','M11 36L29 37L24 23L40 30L53 23L68 29L84 25L80 35L94 31L82 48L72 42L60 48L49 42L36 48L27 41L18 45Z')
    z+=P('FF7321','M9 29L31 35L25 20L40 27L58 21L71 28L85 18L79 33L99 24L81 44L71 38L59 44L49 38L37 44L26 38L19 42Z')
    z+=P('FFC931','M19 31L37 36L32 16H67L65 32L83 28L76 37L70 35L59 42L49 35L37 40Z')
    z+=P('FFF9BF','M39 32Q53 19 37 10L63 9Q56 24 61 34L66 32L59 39L49 33L40 37Z')
    z+=at(a[25:29],50,42.4,1.055,.962,ox=50,oy=50)
    z+=P('FF7628','M-2 18L8 22L5 27Z M95 9L103 3L101 12Z M13 4L4 -4L14 -2Z M94 40L103 33L101 44Z M0 34L8 38L6 46Z')
    z+=D('FFBC33',90,1,2.1)+D('FFD866',7,10,3.8)+D('FF9D29',97,18,2.7)
    return z

@change(73,73,'La cara recupera su diámetro. Se recolocan el gorro, el confeti y la boquilla del matasuegras')
def party(i,k,a):
    z=standard(a[:17],48,54)
    z+=P('763792','M44 16Q70 19 81 40L94 -4Z')
    z+=P('A170F9','M49 15Q71 18 80 36L92 -2Z')
    z+=P('F48C1E','M54 12L61 10Q75 16 83 26L80 34Q70 19 54 16Z M72 6L79 3L87 12L85 19Z')
    z+=P('FFE078','M54 12L59 10L70 17L65 17Z M73 6L78 4L82 8L78 10Z')
    z+=P('EAD2FF','M51 15L88 1Q63 15 67 15Z')
    z+=P('572083','M44 14Q67 11 82 35Q82 42 79 39Q68 18 46 18Q41 18 44 14Z')
    z+=D('DB3670',93,0,6.8)+D('FF86AD',92,-1,5.7)+D('FFDCED',90,-3,2)
    z+=at(a[23:30],51,47,1.03)
    z+=P('13BDAE','M14 4L21 -1L28 5L20 11Z M91 52L101 48L104 55L94 59Z M14 84L8 90L5 85L11 79Z')
    z+=P('FFAF19','M-2 31L5 19L10 22L5 35Z M73 97L78 87L84 90L81 100Z')
    z+=P('FF4787','M1 59L5 64L12 62L8 68L11 75L4 72L-2 76L0 69L-5 64L1 64Z')
    return z+D('FF5C91',41,2,3.5)+D('FE5757',93,87,2.8)


@change(483,488,'Oreja a la escala del modelo con audífono, con todo el contorno visible')
def ear(i,k,a):return T(a,50,50,1.16)
@change(679,714,'Misma escala de retrato en los gestos de disgusto y enfado para todas las variantes')
def front(i,k,a):return T(a,50,52.4,1.205)
@change(1273,1290,'El retrato de esmoquin llena el mismo alto que los demás retratos de ceremonia')
def tux(i,k,a):return T(a,50,50,1.086)
@change(1527,1544,'Se recupera altura de cabeza en el corte de pelo, sin recortar la tijera')
def fringe(i,k,a):return T(a,50,50,1.066)
@change(1351,1356,'Se amplía el bebé entre las alas y se despega el aro dorado del rizo')
def baby(i,k,a):
    return T(a[:6],50,51.4,1.121)+T(a[6:28],50,52.8,1.22)+at(a[28:],52,45,1.075,1.034)

@change(823,840,'La mano se apoya en la frente. Quedan visibles el gesto y el arranque de la manga')
def brow(i,k,a):
    assert len(a)==27
    edge,low,mid,high,light,w=prev.ramps[skin(k)]
    trim,coat,gloss=[v[0] for v in a[-3:]]
    z=a[:18]
    z+=P(edge,'M61 75Q63 62 56 56C51 50 49 43 40 39L31 34Q25 30 29 27Q31 26 37 28L27 22Q22 18 26 15Q29 13 34 15Q30 11 34 9Q36 7 42 10L47 12C45 8 49 5 54 8L71 18Q76 21 78 28L79 33C83 26 88 28 87 34L84 45C83 53 73 57 77 70L66 74Z')
    z+=P(low,'M63 74C64 57 55 59 51 46Q47 41 31 32Q26 26 36 30L48 35L27 20Q24 14 33 17L45 23L35 14Q31 8 42 12L55 18L49 12Q47 7 55 11L71 21Q76 25 78 37Q83 25 85 32C84 51 71 50 75 69Z')
    z+=P(mid,'M65 70C65 60 59 57 55 49Q52 42 34 33Q26 28 35 30L53 37L28 20Q25 14 34 17L54 27L36 14Q31 8 43 13L60 23L50 12Q48 7 56 12L69 21Q75 24 77 40Q86 26 84 36Q82 45 76 51Q71 57 73 68Z')
    z+=P(high,'M69 62C68 49 53 39 40 33L52 37Q55 38 54 35L29 18Q40 20 57 30L36 12Q48 16 62 26L52 11L68 22Q76 28 74 42L83 34Q79 47 74 48Q69 53 69 62Z')
    z+=P(low,'M33 16L52 24L61 33L51 26Z M45 13L60 21L66 31L59 23Z M36 28L51 33L57 39L50 35Z M78 34Q73 39 73 46Q74 40 78 34Z')
    z+=P(light,'M35 12Q36 10 42 13L50 17Z M28 17Q31 15 42 21Z M50 10Q51 8 60 15Z M55 40Q62 43 66 54Z M63 31Q68 35 70 42Z M82 32Q85 29 83 36Z')
    z+=P(trim,'M58 67Q66 67 77 61Q89 76 91 89Q93 100 76 101Q57 102 58 95Z')
    z+=P(coat,'M60 69Q69 68 76 64Q86 78 89 90Q90 97 76 98Q61 99 60 94Z')
    z+=P(gloss,'M61 70L76 66L79 72Q69 77 61 76Z M62 79Q67 80 72 77Q65 81 64 96Z')
    return z


def round_base():
    import art
    return art.face('😀')[:15]
def cheeks(y=57,r=9.8,x=22):
    return D('FF9941',x,y,r,.59*r)+D('FF9942',100-x,y,r,.59*r)

@change(14,14,'Se suaviza el rubor de las mejillas para evitar que se junte con las comisuras')
@change(21,21,'Las mejillas se difuminan hacia la piel sin tapar la sonrisa')
@change(89,89,'El rubor se funde con la cara por debajo de las lágrimas')
def rosy(i,k,a):
    return a[:15]+cheeks(61 if i==89 else 56,11.4)+a[43:]
@change(16,16,'Se suaviza el rubor bajo los corazones')
@change(22,22,'Mejillas graduadas y luminosas, separadas del beso')
@change(101,101,'Se difumina el rubor bajo los ojos cerrados')
def soft(i,k,a):
    return a[:15]+cheeks()+a[17:]
@change(31,36,'Se unifican luz, contorno y mejillas con las caras de referencia. Se conservan las manos')
@change(104,104,'Se unifica el volumen de la cara que bosteza con el del resto de gestos')
def base(i,k,a):
    return round_base()+cheeks(56,9.25,20)+a[10:]


# Optical centers were measured from the prior alpha silhouettes. Only the
# entries below are adjusted, to keep small/medium symbols intentionally distinct.
fittings={
 118:(1.303,50,51,'Se reduce el margen vacío de la cabeza y se mantiene el contorno en forma de pera'),
 2628:(1.184,50,49,'La cara de tigre comparte escala con la del león y conserva las orejas'),
 2676:(1.137,50,49,'Se amplía el tejón conservando el contorno de pelo y sus franjas'),
 2726:(1.113,51.25,46,'La ostra se centra sobre la concha abierta, dejando aire alrededor de la perla'),
 2729:(1.177,50,51,'Se iguala la envergadura del insecto a la de la mariposa vecina'),
 2739:(1.181,38.2,42.4,'Se recupera el margen derecho del escorpión y se centra la cola curvada'),
 2741:(1.127,50,50,'Se da más tamaño a la mosca sin cortar los extremos de las patas'),
 2779:(1.174,60,61,'Se centra la curva del plátano y se equilibra el peso de los dos extremos'),
 2795:(1.19,53.5,46,'La patata gana presencia sin competir con el resto de hortalizas'),
 2797:(1.133,47.5,50,'La mazorca y las hojas comparten altura con las hortalizas cercanas'),
 2807:(1.17,48.5,49,'Se ajusta la huella conjunta de las tres alubias'),
 2813:(1.21,46,45,'El pan recupera escala y la corteza se lee mejor en tamaños pequeños'),
 2836:(1.182,50,49,'Se conserva la forma oval y se iguala la altura del huevo a la de otros alimentos'),
 3113:(1.19,56,52,'Se compensa la inclinación del paraguas cerrado y se centra el mango'),
 3286:(1.23,50,43,'Se centran las maracas por el cruce de los mangos y se amplían las cajas'),
 3353:(1.13,50,49,'El sobre ocupa la anchura de las cartas y los sobres vecinos'),
 3367:(1.308,47,50,'Se amplía el plumín. Se conservan el orificio y la ranura'),
 3369:(1.174,47,50,'Se iguala la diagonal del bolígrafo a la de los otros instrumentos de escritura'),
 3374:(1.122,50,46,'Se eleva el maletín por el asa y se corrige la escala del cierre'),
 3387:(1.14,43,55,'Se centra la chincheta inclinada por la diagonal del alfiler'),
 3389:(1.226,49,50,'Clip sencillo a escala de los accesorios de oficina'),
 3390:(1.12,50,50,'La pareja de clips mantiene su cruce y se aprovechan mejor los márgenes'),
 3429:(1.208,50,49,'Se recupera la altura de la escalera respetando el espacio entre peldaños'),
 3475:(1.144,50,53,'Se eleva el tamaño de la mano de Fátima manteniendo el ojo centrado'),
 3580:(1.202,50,50,'La multiplicación gana cuerpo frente a los demás signos aritméticos'),
 3604:(1.17,50,50,'Se alarga la diagonal de verificación sin cambiar el ángulo'),
 3605:(1.267,50,50,'La cruz roja queda compensada frente a la marca de verificación'),
}
for num,(_,_,_,reason) in fittings.items():
    @change(num,num,reason)
    def fitted(i,k,a):
        scale,x,y,_=fittings[i]
        return T(a,x,y,scale)

@change(117,117,'Se ajusta el fantasma tras aplicar su borde de contraste para conservar su tamaño')
def spirit(i,k,a):return a


@change(3206,3206,'Paleta de nogal con hueco real para el pulgar, veta y cinco manchas de pintura')
def palette(i,k,a):
    hole=' M55 52C55 63 71 60 71 51C71 41 55 42 55 52Z'
    z=P('854427','M52 5C77 4 97 23 97 46C97 74 75 73 66 71C55 69 47 72 49 83C51 98 32 102 17 87C-17 53 12 6 52 5Z'+hole)
    z+=P('BA6937','M52 6C80 5 96 24 96 44C96 70 76 72 65 69C50 65 44 72 46 83C46 96 31 98 19 85C-13 51 15 7 52 6Z'+hole)
    z+=P('E89A56','M50 6C75 3 94 21 94 44C94 65 80 70 65 65C52 61 39 69 42 81C44 91 33 94 21 82C-11 49 20 7 50 6Z M52 51C52 68 75 61 75 49C75 35 52 38 52 51Z')
    z+=P('FFD68F','M8 41Q19 8 55 7Q28 9 8 41Z M35 84Q48 52 77 63Q45 57 35 84Z M49 53Q50 37 68 38Q55 34 49 53Z M15 71Q18 61 33 54Q19 64 15 71Z')
    for x,y,c in [(24,64,'3BAE7B'),(20,41,'238DE3'),(35,24,'963AD7'),(57,20,'F13453'),(79,33,'FFC72C')]:
        dab='M-9 0C-8 -7 -5 -11 3 -9C10 -8 12 -1 8 5C4 11 -9 10 -9 0Z'
        z+=at(P(prev.mix(c,'361626',.4),dab),x,y+1.6,1,ox=0,oy=0)
        z+=at(P(c,dab),x,y,1,ox=0,oy=0)
    return z+sum((at(P('FFFEEF','M-6 0Q-5 -7 2 -6Q-3 -5 -6 0Z'),x,y,1,ox=0,oy=0) for x,y in [(24,64),(20,41),(35,24),(57,20),(79,33)]),[])

@change(3227,3227,'Cintura de punto, costuras curvadas y dos aberturas para las piernas')
def briefs(i,k,a):
    z=P('143670','M4 13Q50 18 96 13Q97 32 94 48Q71 52 62 85Q50 90 38 85Q29 52 6 48Q3 32 4 13Z')
    z+=P('2772C8','M6 17Q50 22 94 17L92 45Q69 49 60 82Q50 86 40 82Q31 49 8 45Z')
    z+=P('4494F4','M8 31Q50 37 92 31L91 41Q65 44 58 79Q50 82 42 79Q35 44 9 41Z')
    z+=P('9BE6FC','M7 16Q50 21 93 16L93 27Q50 33 7 27Z M10 44Q31 45 39 77Q26 48 10 44Z M90 44Q69 45 61 77Q74 48 90 44Z')
    z+=P('2772C8','M33 35Q48 62 43 79Q44 59 33 35Z M67 35Q52 62 57 79Q56 59 67 35Z')
    return z+P('E4FBFF','M8 17Q50 22 92 17L92 19Q50 24 8 19Z')+B('FAFCFA',44,21,12,6,2)

@change(3281,3281,'Teclado de siete notas con dos grupos de teclas negras y separaciones regulares')
def keyboard(i,k,a):
    z=B('233049',2,9,96,84,8)+B('475874',4,11,92,79,6)
    for x in range(6,95,13):
        z+=B('ACBECE',x,18,11.8,69,2.4)
    for x in range(6,95,13):
        z+=B('FBFFFF',x,17,11.8,65,2.4)
    for x in [18.5,31.5,57.5,70.5,83.5]:
        z+=B('93A8C6',x-4,17,10,42,2.5)
    for x in [18.5,31.5,57.5,70.5,83.5]:
        z+=B('111C31',x-4.5,16,9,40,2)
    for x in [18.5,31.5,57.5,70.5,83.5]:
        z+=B('36455E',x-3.8,17,7.6,35,1.8)
    return z+B('687DA0',6,12,88,2,1)

@change(3375,3376,'Carpeta con pestaña curva, documentos en el interior y tapa articulada en la versión abierta')
def folder(i,k,a):
    back=P('AC5D1C','M2 23Q2 14 11 14H33Q37 14 41 18L47 24H89Q97 24 97 33L97 81Q97 89 89 89H11Q2 89 2 80Z')
    back+=P('FF951C','M4 22Q4 16 11 16H33Q36 16 40 20L47 26H89Q95 26 95 33V80Q95 87 90 87H10Q4 87 4 80Z')
    back+=P('FFCB54','M6 24Q6 18 12 18H32Q36 18 39 22L45 27L34 23H11L6 27Z')
    if i==3375:
        return back+B('DA801D',4,33,91,54,6)+B('FFBA2A',4,31,91,54,6)+P('FFE275','M5 38Q5 32 11 32H89Q94 32 94 38Q49 36 7 47Z')+B('FFF0A3',8,33,83,2,1)
    z=at(back,42,53,.914,1)
    z+=B('8FAAC8',9,34,72,49,3)+B('DBE7F6',10,32,70,50,3)
    z+=P('FCFFFF','M17 33L86 23L91 66L19 77Z')
    z+=P('C3D9EF','M24 37L74 30L75 32L24 40Z M24 43L71 36L71 39L25 46Z')
    z+=P('B66717','M3 88L18 47Q19 43 25 43H96Q102 43 100 50L87 87Q85 92 79 92H9Q4 92 3 88Z')
    z+=P('FFBE31','M5 88L20 48Q21 45 25 45H95Q101 45 98 51L85 86Q84 89 79 89H8Z')
    return z+P('FFE178','M9 78L21 48Q22 46 26 46H95Q54 49 19 60Z M8 87H80L85 84Q83 89 77 89H8Z')


@change(3210,3210,'Nudo de dos cabos con cruces alternos, torsión de las fibras y huecos entre las vueltas')
def knot(i,k,a):
    def bight(edge,main,lit,glint):
        z=P(edge,'M3 9Q14 5 35 28C44 37 61 24 74 34C88 45 84 70 61 71C42 72 40 66 29 78Q17 91 5 93Q0 90 0 77C8 74 14 67 22 60C35 49 51 55 60 54C66 54 67 47 60 47C42 49 31 50 21 41Q6 26 0 25Z')
        z+=P(main,'M5 11Q12 10 34 30C44 39 61 26 73 36C88 50 78 69 60 69C44 68 39 64 28 76Q17 87 6 91L2 79C11 75 13 71 24 61C34 52 50 58 61 56C70 55 69 44 59 45C42 47 32 48 22 39Q8 25 2 23Z')
        z+=P(lit,'M6 13C20 16 28 36 42 36C57 36 71 28 77 48C67 34 58 41 43 41C27 42 19 24 5 19Z M5 79C19 71 22 56 39 57C49 56 61 61 67 55C62 66 44 59 33 63C24 67 16 80 7 83Z')
        z+=P(edge,'M15 14L18 16L10 28L7 26Z M27 24L29 26L21 38L19 36Z M42 34L45 34L41 46H38Z M58 31H61L56 45H53Z M73 36L75 38L65 47L63 45Z M80 53L80 56L67 53L68 51Z M69 67L66 68L61 56L64 55Z M51 69L48 68L45 56L48 55Z M33 72L30 73L25 61L28 59Z M20 84L17 85L12 73L15 71Z')
        return z+P(glint,'M11 17L14 18L12 23Z M22 23L25 25L22 29Z M30 31L36 34L35 38Z M47 36L55 35L52 38Z M61 35L67 36L64 39Z M9 77L13 75L11 80Z')
    red=bight('8F2B47','EE4451','FF9581','FFE3CB')
    blue=bight('125376','008FAD','59E1EB','E4FFFF')
    z=red+T(blue,50,50,1,180)
    # Both left exits pass over the teal bend. The opposite bend goes over
    # the red cord. The front joins use the very same curves as the back.
    z+=P('8F2B47','M3 9Q14 5 35 28Q40 32 48 31L46 47Q30 49 21 41Q6 26 0 25Q-1 16 3 9Z M48 54L46 69Q38 68 29 78Q17 91 5 93Q0 90 0 77C8 74 14 67 22 60Q31 52 48 54Z')
    z+=P('EE4451','M5 11Q12 10 34 30Q39 34 46 33L44 45Q30 46 22 39Q8 25 2 23Z M46 56L44 67Q37 66 28 76Q17 87 6 91L2 79C11 75 13 71 24 61Q29 55 46 56Z')
    z+=P('FF9581','M6 13Q13 13 31 30Q36 36 44 36L43 41Q33 41 25 34Q8 19 5 19Z M5 79C19 71 22 56 39 57L44 58L43 62C22 61 19 79 7 83Z')
    z+=P('8F2B47','M15 14L18 16L10 28L7 26Z M27 24L29 26L21 38L19 36Z M37 30L40 31L34 47L31 46Z M33 72L30 73L25 61L28 59Z M20 84L17 85L12 73L15 71Z M39 54H42L44 68H41Z')
    z+=P('FFE3CB','M11 17L14 18L12 23Z M22 23L25 25L22 29Z M30 31L36 34L35 38Z M9 77L13 75L11 80Z')
    z+=P('0F5973','M42 29Q56 30 63 29L67 45L40 48Q37 42 42 29Z M38 54Q47 52 63 53L64 70L42 71Q44 65 38 54Z')
    z+=P('0398AE','M43 32L61 31L65 43L42 46Q39 40 43 32Z M41 56L61 55L63 68L45 69Q46 64 41 56Z')
    z+=P('65DFEA','M44 34L61 32L61 36L42 39Z M44 58L60 57L60 61L46 63Z')
    z+=P('125376','M51 31L54 31L51 46L48 46Z M51 55L54 55L57 69L54 69Z')
    z+=P('8F2B47','M3 9Q13 12 0 25Q-5 15 3 9Z M0 77Q12 82 5 93Q-2 91 0 77Z')
    z+=P('FFAD92','M4 13Q7 17 2 22Q0 16 4 13Z M2 81Q7 83 5 90Q1 90 2 81Z')
    z+=P('125376','M95 7Q102 7 100 23Q94 26 91 17Q90 12 95 7Z M100 75Q104 87 97 91Q90 90 91 84Q92 77 100 75Z')
    z+=P('5ADDE6','M96 10Q99 11 98 20Q93 16 96 10Z M98 79Q101 86 96 88Q92 84 98 79Z')
    return T(z,50,50,.925,-8)

@change(3388,3388,'Chincheta vertical con punta afilada, eje centrado y esfera roja con reflejo')
def pin(i,k,a):
    z=P('344058','M46 39H54L52 88L50 99L48 89Z')+P('ACCBDB','M47 48L52 51L50 93L48 81Z')
    z+=P('F6FFFF','M49 55H51L49 81Z')+D('831F40',50,31,29)+D('CF1B42',50,29,27)
    z+=D('F0394D',48,26,24)+D('FF6661',45,21,18)
    z+=P('FFAAA0','M27 29Q27 8 51 6Q33 10 27 29Z M63 48Q74 37 75 27Q77 40 63 48Z')
    return z+D('FFF6E0',39,16,6.6,4.6)+D('FFDDD2',32,24,2.4)

@change(3597,3597,'Flor de lis con pétalos curvados y nervio central en relieve. Se abren los huecos laterales')
def lily(i,k,a):
    z=P('B3590E','M50 0C27 25 39 34 45 59C31 15 3 19 3 43Q5 60 25 63C13 42 32 42 38 62L37 71Q37 80 22 85Q40 92 44 76L50 99L56 76Q60 92 78 85Q63 80 63 71L62 62C68 42 87 42 75 63Q95 60 97 43C97 19 69 15 55 59C61 34 73 25 50 0Z')
    z+=P('FFB324','M50 3Q35 23 43 39L50 63L57 39Q65 23 50 3Z M49 64C31 17 6 18 5 43Q5 55 20 59C13 41 34 38 40 64Z M51 64C69 17 94 18 95 43Q95 55 80 59C87 41 66 38 60 64Z M41 70Q40 82 30 85Q42 85 45 70Z M59 70Q60 82 70 85Q58 85 55 70Z M46 70L50 92L54 70Z')
    z+=P('FFE275','M50 4L49 53Q33 25 50 4Z M6 45Q8 19 32 36Q12 29 6 45Z M66 39Q80 17 92 39Q80 29 66 39Z')
    return z+B('A7560F',30,59,40,13,5)+B('FFAF23',31,60,38,9,4)+B('FFEF87',33,61,34,3,1.5)


@change(3413,3413,'Arco con cuerda continua, empuñadura encintada, flecha encajada y emplumado simétrico')
def bow(i,k,a):
    z=P('939FBC','M13 18L17 18L20 80L84 82V85L17 83Z')
    z+=P('7E361A','M10 19Q28 9 49 16Q57 19 63 25L75 37Q83 45 86 58Q90 77 81 93Q84 71 74 53L64 42L57 34Q39 17 10 19Z')
    z+=P('DF8B38','M12 18Q41 7 65 30L73 37Q94 59 82 90Q87 60 68 42L53 28Q33 15 12 18Z')
    z+=P('FFCD78','M16 17Q35 10 55 22Q38 15 16 17Z M78 46Q89 60 85 77Q85 61 78 46Z')
    z+=P('54293A','M54 23L61 21L78 38L75 47L51 27Z')
    z+=P('BB6438','M54 26L59 24L75 40L74 44Z')
    z+=P('FFEAA2','M57 27L62 25L64 27L59 29Z M68 39L72 36L74 38L70 41Z')
    z+=P('633629','M5 91L85 11L90 16L10 96Q3 98 5 91Z')
    z+=P('C27844','M7 91L85 13L87 15L9 93Z')
    z+=P('EE3456','M3 76L22 57L25 74L8 92Z M9 92L28 73L43 78L23 97Z')
    z+=P('A82145','M7 92L29 69L31 72L10 94Z M4 77L22 59L23 63L5 82Z')
    z+=P('FF8991','M13 86L27 72L14 79Z M15 89L29 76L34 78Z')
    z+=P('354C72','M63 14L97 3L87 37L78 24Z')
    z+=P('B3CADB','M67 15L95 5L86 32L79 22Z')
    z+=P('F4F7FF','M67 15L95 5L79 21Z')
    return z
@change(3208,3208,'El hilo entra por el ojo de la aguja y continúa por detrás sin dejar un corte')
def sew(i,k,a):
    z=P('9F2546','M69 30C86 5 109 40 95 59C85 74 78 75 82 89C67 77 82 66 89 56C99 40 86 18 73 35Z')
    z+=P('FF5865','M69 30C85 6 105 38 93 58C84 73 79 72 81 85C72 73 84 66 90 55C98 41 86 16 72 33Z')
    hole=' M64 32C59 42 68 40 73 31L82 17C86 9 79 9 74 16Z'
    z+=P('354764','M16 99Q28 68 68 13C84 -8 100 2 85 23Q44 77 16 99Z'+hole)
    z+=P('9EB5CD','M19 95Q30 67 69 14C82 -4 96 2 83 22Q44 76 19 95Z'+hole)
    z+=P('F5FBFF','M21 91L68 16Q83 -4 86 10Q80 2 70 21Z')
    z+=P('536B89','M26 87L66 42Q75 37 81 26Q57 62 26 87Z')
    z+=P('B42C44','M76 24C55 7 32 5 25 26C18 51 9 36 3 56C-1 65 6 78 14 78C5 66 8 58 16 54Q31 50 34 31C39 12 55 21 72 31Z')
    z+=P('FF5661','M76 24C55 6 32 5 25 26C18 48 9 36 3 55Q-1 66 11 76C1 60 11 53 16 52Q30 46 33 29C38 11 57 19 73 29Z')
    return z+P('FFA996','M25 29Q33 -1 60 16Q35 6 25 29Z M3 58Q3 47 15 44Q6 49 3 58Z')

@change(169,169,'Se abre el volumen de la viñeta izquierda y se redondea la unión de la cola')
def bubble(i,k,a):
    z=P('354866','M16 71C-16 45 10 7 51 7C110 7 115 83 54 85Q46 85 38 82L13 94Q9 96 11 90Z')
    z+=P('D3E5F4','M21 70C-10 45 12 11 51 11C105 11 110 79 54 81Q45 81 37 78L17 88Z')
    return z+P('FFFFFF','M12 49C9 22 55 -2 82 29C52 11 19 29 12 49Z')


@change(92,92,'La frente fría usa el mismo círculo de 828 unidades en las dos versiones de la fuente')
def afraid(i,k,a):
    # The unmodified flat edition already has the full 92-unit circle.
    # extra() reuses its diameter instead of painting on the smaller inner disc.
    return a
