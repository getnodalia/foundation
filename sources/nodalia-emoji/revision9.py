# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R9. Open counters, lighting and anatomy."""
from revision8 import (P,T,D,B,star,heart,mix,shade,stroke,ink,cyan,teal,sky,blue,snow,mist,gold,coral,red,rose,mint,plum,coal,skins,ramps,ids,both,skin,rim,navy,ice,dark,honey,hoop,metal,deep,tire,silver,slate,frost,walnut,oak,maple,amber)
import revision8 as prev
from math import sin,cos,pi
from inventory import rows,tones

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

def ident(k):return ids[k.replace('\ufe0f','')]

def revise(k,a):
    a=prev.revise(k,a)
    i=ident(k)
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    if ident(k)==92:return [a[1]]+a[12:]
    if ident(k)==97:return D('3167B5',50,51,46)+a[16:]
    return a if ident(k) in edits else prev.extra(k,a)

def flat_master(k,a):
    i=ident(k)
    if i not in edits:return prev.flat_master(k,a)
    if i in (92,97):return a
    if 3054<=i<=3077:return [(c,p,t) for c,p,t in a if c not in ('FAFFFF','95A8BE','FFE3A5')]
    # In the flat export share the two denim shadows, and fold the
    # reflected edge into the sole colour while preserving both profiles.
    if 1545<=i<=1580 or 1635<=i<=1670:
        inks={'2D415F':'273B59','182942':'273B59','91AACA':'CFEAFF','445D7B':'486481'}
        a=[(inks.get(c,c),p,t) for c,p,t in a if not p.startswith(('M40 36Q43','M41 37Q46','M25 86Q','M13 91L','M18 57Q22'))]
    if 2171<=i<=2188:
        a=[(c,p,t) for c,p,t in a if not p.startswith(('M59 39Q62','M59 39Q67','M81 31Q','M3 76Q10','M22 26h','M60 25h','M9 36c','M86 49c','M22 56c','M19.6 56','M92.4 54'))]
    if 1545<=i<=1580 or 1635<=i<=1670 or 1918<=i<=1923 or 2171<=i<=2188 or 2249<=i<=2254:
        return prev.flat_master(k,a)
    return a

def halo(warm=False):
    # The inner contour is counter-wound. Its aperture really is transparent.
    rim,core,light,hi=('CC6D14','FFB320','FFE568','FFFFE2') if warm else ('1174BD','22C4EF','8BFBFF','F4FFFF')
    z=P(rim,'M15 10C15 -2 85 -2 85 10C85 24 15 24 15 10Z M21 9C21 16 79 16 79 9C79 2 21 2 21 9Z')
    z+=P(core,'M15 9C15 -2 85 -2 85 9C85 21 15 21 15 9Z M20 9C20 16 80 16 80 9C80 2 20 2 20 9Z')
    z+=P(light,'M16 8C16 -1 84 -1 84 8C82 5 66 3 50 3Q22 3 16 8Z M16 9C24 16 76 16 84 9C82 19 18 19 16 9Z')
    z+=P(hi,'M19 6Q25 1 50 1Q29 2 19 6Z M20 11Q29 14 49 14Q27 16 20 11Z M65 14L74 13Q69 15 65 14Z')
    return T(z,50,50,1,-3.4)
    
@change(15,15,'Aureola azul con centro perforado, canto luminoso y separación real de la frente. Sonrisa y mejillas suaves')
def angel(i,k,a):
    assert len(a)==21
    z=T(a[:17],50,55.6,.956)
    z+=P(ink,'M36 69C44 75 55 76 64 69Q67 67 66 71C60 82 40 82 34 71Q33 67 36 69Z')
    z+=P('A34046','M42 76Q50 72 58 76Q50 81 42 76Z')
    z+=D('FF9941',25,66,8.5,5.1)+D('FF9942',75,66,8.5,5.1)
    from fontTools.misc.transform import Transform
    tilt=Transform().translate(0,.1).scale(1,1.155)
    ring=[(c,p,tilt.transform(t)) for c,p,t in T(halo(),50,45.55,.916)]
    return T(z,50,56.95,.967)+ring
    
@change(1351,1356,'Aro dorado calado con perspectiva y espacio sobre el rizo. Se mantienen los tonos y las alas')
def cherub(i,k,a):
    assert len(a)==32
    return T(a[:28],50,55.8,.884)+T(halo(True),50,47.5,.86)

@change(92,92,'La frente fría se funde con la cara. Ceño, brillo lateral y contorno continuo')
def fear(i,k,a):
    return a[:12]+P('A3DAFA','M15 26Q25 7 47 8Q28 12 15 26Z')+a[12:]

@change(96,96,'Lágrimas curvas que nacen en los párpados, gotas libres y reflejos a distinta altura')
def tears(i,k,a):
    z=a[:17]
    drop=P('167BC3','M15 40Q28 47 40 40Q32 47 31 57C30 71 23 84 15 85C6 86 5 78 10 71Q21 55 15 40Z')
    drop+=P('36C5FF','M17 43L35 44C28 49 32 68 20 80Q10 88 9 78C9 71 23 61 17 43Z')
    drop+=P('79E6FF','M19 44L33 44C26 48 30 55 23 66Q18 74 13 73C22 61 22 53 19 44Z')
    drop+=P('E3FAFF','M21 47Q19 50 22 54Q26 57 25 47Z M22 57C22 63 18 67 15 69Q18 62 22 57Z M11 77C12 82 18 80 20 78Q12 86 11 77Z')
    z+=drop+T(drop,50,53,.996,-2,True)+D('2EB9FC',7,60,2.8,3.8)+D('DCFFFF',6,59,1)+D('2EB9FC',91,89,3.5)+D('E8FCFF',90,88,1.3)
    return z+a[29:]

@change(97,97,'Transición fría sin corte en la frente, dedos curvos apoyados en la mejilla y pulgar acolchado')
def scream(i,k,a):
    p=P('9F461D','M9 96Q13 84 9 72C5 60 -1 37 4 35Q7 34 9 43C7 33 8 24 11 25Q14 24 15 36C15 26 18 24 20 27Q22 28 22 44C24 28 30 37 28 48L28 58C41 42 39 56 34 63C31 70 26 72 26 80L29 98Z')
    p+=P('F18A21','M11 95C15 76 8 74 5 50Q1 28 8 45L13 57Q8 23 11 27Q14 25 17 51Q15 23 19 29Q21 32 21 52Q25 29 27 39L26 62Q39 44 35 57C31 69 21 71 27 96Z')
    p+=P('FFBB31','M14 94Q16 80 12 69L6 46Q14 64 16 60L12 32L19 55Q17 26 19 33L22 56Q26 31 25 45L24 63C23 68 18 70 22 94Z')
    p+=P('FFD75B','M23 70Q23 63 34 54Q34 61 23 70Z M13 57C22 61 18 78 17 92Q17 72 13 57Z')
    p+=P('FFEA97','M10 31L12 34L14 47Q10 38 10 31Z M18 29L20 33L20 42Z M26 63Q31 54 34 54Z')
    return a[:22]+both(p)

@change(43,43,'Contraste uniforme de la circunferencia de trazos sobre fondo claro')
def dotted(i,k,a):
    return [(('CF801F' if c=='E8A637' else c),p,t) for j,(c,p,t) in enumerate(a)]

@change(117,117,'Brillos azules del borde, sombra bajo la lengua y rebote de luz en la base')
def spectre(i,k,a):
    return a[:4]+P('D3E5FD','M39 72Q55 80 73 66Q68 84 51 82Z M20 36Q20 9 46 7C31 13 27 21 20 36Z')+a[4:]+D('B4F7FF',67,36,1.8)+D('B4F7FF',39,38,1.1)

@change(407,412,'Palmas recogidas en cuenco con pulgares exteriores, dedos de longitudes distintas y pliegues tenues')
def cupped(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(e,'M19 95Q20 86 13 78C4 69 1 43 2 38Q4 33 8 37L9 39Q4 22 9 21Q11 20 14 26Q11 13 16 12Q20 11 23 20Q22 9 27 8Q32 7 34 23C35 11 42 12 43 21L48 47Q51 72 47 84L45 96Q32 100 19 95Z')
    z+=P(m,'M21 94Q22 85 15 77C8 71 3 50 4 40Q5 34 11 45L15 51Q5 22 10 23Q13 22 20 43C13 13 15 10 19 16Q23 25 28 42Q22 10 27 10Q30 9 35 42Q34 14 39 17Q42 18 46 49Q51 69 43 95Q34 98 21 94Z')
    z+=P(c,'M23 92Q24 82 22 77Q12 61 16 51C8 28 10 23 12 29L21 48Q13 11 18 17C24 30 23 38 30 46Q22 7 28 13Q31 21 36 45C34 13 39 11 40 24C42 37 48 50 47 69Q44 82 42 93Z')
    z+=P(b,'M9 47Q16 51 17 58Q24 69 38 62Q29 73 18 64Q25 77 40 73Q25 83 15 68Z M21 50Q35 44 43 54Q32 49 21 50Z M22 82Q33 86 43 82Q35 89 22 82Z')
    z+=P(c,'M9 63Q1 33 7 40C13 48 10 59 29 66Q19 70 9 63Z')
    z+=P(l,'M6 48Q3 36 7 41Q10 48 13 57Z M25 29Q24 9 28 14Z M37 33Q35 16 39 20Z M24 58Q38 54 42 60Z M21 91Q26 95 39 94Q29 97 21 91Z')
    return both(z)

@change(471,476,'Pierna con volumen en cuádriceps, rótula, gemelo y tobillo. Talón y arco plantar separados')
def leg(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(e,'M10 16Q16 4 35 3C47 8 56 26 60 41Q65 47 62 56Q56 74 58 80Q67 86 82 88C90 89 92 96 85 97L62 96Q55 95 49 97Q37 99 40 89L42 82C43 73 33 66 36 52Q37 49 32 46Q14 31 10 16Z')
    z+=P(m,'M12 16Q22 4 35 5Q48 12 59 43Q64 48 60 57L56 80C55 85 74 88 84 90Q91 95 84 95L62 94Q38 99 42 89Q46 81 41 71Q35 59 38 50Q18 31 12 16Z')
    z+=P(c,'M13 16Q24 5 34 6Q46 13 57 44C58 47 51 46 52 50Q55 53 60 50L54 81Q61 87 80 90L68 93Q60 90 49 93C44 91 47 81 44 74Q35 50 48 48Q23 37 13 16Z')
    z+=P(b,'M36 45Q45 50 52 48C37 54 37 61 44 75Q35 65 38 52Z M52 66Q52 83 57 85Q49 82 52 66Z M44 92Q47 87 50 90Z M76 92Q83 90 85 94Z')
    z+=P(l,'M18 14Q23 8 32 8Q42 12 51 34Q38 15 18 14Z M51 41Q60 43 59 48Q54 50 51 41Z M41 55Q41 71 46 73Z M50 83Q53 77 54 84Z M62 87L77 90L68 90Z')
    return z

@change(1545,1580,'Paso más corto, pierna de apoyo bajo el cuerpo y flexión del talón trasero. Se alinean suelas y muñecas')
@change(1635,1670,'Zancada que deja espacio para el barrido del bastón. Perfil del zapato y apoyo del talón')
def walk(i,k,a):
    flip=a[0][2][0]<0
    rear=P('2D415F','M47 48Q57 44 61 54L62 65Q65 71 79 82L73 90C66 86 55 80 51 75Q45 67 43 58Z')
    rear+=P('486481','M53 51Q60 51 60 58L60 66Q65 77 76 82L73 85Q55 74 53 69Z')
    front=P('273B59','M39 51Q59 45 60 55C60 65 44 69 41 74L33 91L22 89Q26 68 33 63Z')
    front+=P('587397','M40 52L57 53Q59 60 43 69C37 72 35 82 32 88L24 87C27 71 32 69 38 59Z')
    front+=P('91AACA','M25 86Q29 68 39 61L47 59L36 68Q30 74 25 86Z M62 74L76 83L72 84Z')
    shoes=P('182942','M23 85Q28 88 34 87L34 96Q23 97 10 93Q9 89 15 89Z M69 87L75 79Q78 83 82 82L87 87L75 98Q70 98 72 93Z')
    shoes+=P('445D7B','M13 91L23 87Q28 90 32 89L32 94Z M73 88L76 82L84 86L74 95Z')
    shoes+=P('CFEAFF','M11 91L33 94V96L11 93Z M75 98L73 97L85 85L87 87Z M20 88L21 87L24 90H22Z M24 87H25L28 90H26Z M72 91L75 90V92H72Z')
    near=a[12:14]
    b,c=a[15][0],a[14][0]
    arm=P(c,'M46 35Q54 31 56 39Q51 49 43 55L29 59C26 63 18 64 17 58Q16 55 20 54Q19 50 24 51L27 52Q41 49 46 35Z')
    arm+=P(b,'M18 57Q22 63 29 57L44 53Q40 56 29 60Q21 66 18 57Z M20 54Q25 52 26 56Z')
    pose=rear+front+shoes
    return a[:1]+T(pose,mirror=flip)+near+T(arm,mirror=flip)+a[16:]

@change(1918,1923,'Caballo al galope con corvejones, cascos y crin suelta. Brida, rienda y estribo con tensión')
def gallop(i,k,a):
    shadow=P('562635','M44 61Q41 70 33 74L23 86L17 84Q20 78 28 69L27 59Z M61 61L78 62Q85 69 92 83L87 85L77 74Q64 73 61 61Z')
    tail=P('3C2331','M68 45C84 32 96 48 99 68Q94 64 91 56Q91 62 94 68Q88 66 81 53L73 55Z')
    body=P('91412C','M2 49L16 34Q22 25 28 26C39 25 41 44 55 44Q81 34 84 49Q88 58 76 63Q71 65 69 68Q69 73 59 81L53 90L47 88Q51 78 57 74Q62 71 58 64Q49 68 38 65Q33 69 21 66Q17 65 11 76L7 84L1 81Q5 69 15 60Q17 58 24 59Q26 50 31 44L24 42Q22 49 8 55Q1 56 2 49Z')
    body+=P('BC5F33','M4 48C12 41 20 28 27 28Q34 28 38 40Q46 48 65 44Q78 39 82 49Q84 58 73 60Q66 62 66 70L56 80L64 68Q64 61 58 61C44 68 39 59 30 63L17 62Q10 68 7 73Q12 60 20 61L27 61C28 54 32 48 35 42Q24 35 20 44L6 52Z')
    body+=P('EC9052','M28 34Q37 33 38 47L34 45Z M28 59Q34 48 39 54Q34 54 28 59Z M63 48C72 40 82 44 81 54Q75 46 63 48Z M19 34L14 42L6 49Q7 44 19 34Z M80 43Q92 43 95 55Q88 45 80 43Z')
    body+=P('372431','M3 47L11 52Q2 60 2 51Z M20 30L21 20Q25 20 26 26Q42 22 46 35L41 34L46 42Q39 39 33 32Q28 29 20 30Z M1 80L8 83L6 88Q0 90 1 80Z M16 83L23 86L18 91L12 89Z M46 87L53 90L50 95L43 94Z M87 83L92 81L97 87L91 89Z')
    tack=P('452934','M9 42L17 48C24 50 33 44 39 40Q25 53 16 50L8 45Z M24 30L18 48L16 47Z M45 58Q56 68 57 53L59 52Q60 69 45 60Z')
    tack+=P('ED4149','M8 41L18 48L16 50L7 44Z M24 31L17 48L15 47Z M16 48Q21 52 39 40Q24 53 16 50Z')
    tack+=D('FFD685',17,48,1.8)+D('FFF6E0',6,49,.92)
    return shadow+tail+body+a[7:9]+tack+a[10:]+P('FFC270','M47 59Q55 61 54 55L56 55Q56 64 46 61Z')

@change(2171,2188,'En waterpolo se flexiona el codo que sujeta el balón, se ahueca la mano y se rompe la ola con espuma')
def polo(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(b,'M54 38Q62 34 73 37L80 26L90 22Q84 48 78 49Q67 51 55 46Z')
    z+=P(c,'M55 38Q68 35 75 39Q75 35 82 27L88 26Q83 43 78 47Q73 50 55 45Z')
    z+=P(l,'M59 39Q67 36 73 40Q65 39 59 41Z M80 42L84 30L86 29Z')
    left=[(c1,p.split(' M54')[0].split(' M55')[0],t) for c1,p,t in a[2:4]]
    hand=P(b,'M76 33Q66 28 71 25Q73 24 78 28C86 26 82 16 87 15L89 19Q92 10 94 14Q96 14 95 19Q95 27 87 33L83 36Z')
    hand+=P(c,'M78 32Q67 26 72 27L78 30Q86 27 87 17L87 26Q90 25 92 16Q98 18 85 34Z')
    hand+=P(l,'M81 31Q87 25 88 26L85 30Z M90 25L93 18L92 23Z')
    j=next(j for j,(d,p,t) in enumerate(a) if d=='C0611E')
    return z+a[:2]+left+a[4:j+4]+hand+a[j+6:]+P('D3FBFF','M3 76Q10 81 23 78L15 82Q6 82 3 76Z M59 73Q73 64 91 71Q77 68 59 73Z M39 88Q46 84 57 86Z')+D('78DFFF',22,56,2.4)+D('C5FAFF',94,54,1.6)

@change(2249,2254,'Edredón con ribete, costura y pliegues. Luz suave en los largueros de la cama')
def sleep(i,k,a):
    return a+P('E69B67','M5 32Q5 27 9 28L7 74Z M94 59L96 59L95 78Z M15 78H85L24 80Z')+P('1C56AA','M51 71Q55 60 66 54Q59 61 58 71Z M68 71Q77 61 82 61L77 71Z')+P('83CFFF','M38 61C42 37 58 39 65 41Q48 42 38 61Z M55 70Q62 61 68 62Q61 65 55 70Z M81 71L86 63L84 71Z')

@change(2640,2642,'Pezuñas hendidas, corvejones, luz del hocico y pelo de la frente según la especie')
def herd(i,k,a):
    c,b,h=[('743A26','AA5B2D','FFD394'),('24263F','46475B','B1B6CD'),('4B4052','B2A9A7','FFFAEF')][i-2640]
    z=P(b,'M26 56Q30 65 26 80Q34 67 34 56Z M43 60Q57 64 68 59Q57 68 43 60Z M76 61L82 57Q77 66 81 72Z')
    z+=P(c,'M23 51C27 61 39 61 39 44Q41 58 34 60L30 69L31 60L26 64Z M68 43Q66 55 77 60L75 65Q65 53 68 43Z M12 35L15 30L22 29L25 32L19 31L15 35Z')
    z+=P(h,'M6 50Q11 46 16 50Q10 49 6 50Z M39 37Q48 33 63 36Q48 36 39 37Z M16 31Q21 27 24 31L21 30L18 33L18 31Z M26 67L25 80L24 79Z M81 38Q92 43 88 55Q88 44 81 38Z')
    if i!=2642:z+=P('948794','M24 84L22 88L23 84Z M35 85L34 89L34 85Z M82 84L80 89L80 84Z')
    return a+z

@change(2654,2654,'Pliegues de la trompa y la oreja, hombro redondeado y plantas de apoyo del elefante')
def elephant(i,k,a):
    return a+P('445778','M15 48L21 47Q19 50 15 48Z M15 55Q20 56 21 54Q19 57 15 55Z M14 62L20 62Q17 65 14 62Z M13 67L17 69Q14 70 13 67Z M33 32Q39 16 53 26Q41 22 33 32Z M42 45Q45 57 51 41Q49 59 42 45Z M54 51Q48 64 45 64L43 72Q42 63 54 51Z M74 55Q84 50 87 44Q86 52 74 55Z')+P('C8D6EA','M35 32Q37 21 51 23Q40 25 35 32Z M16 45Q12 66 16 71L15 57L17 48Z M55 28Q76 22 85 43Q73 29 55 28Z M24 82L36 82Q30 84 24 82Z M72 81L83 81Q77 83 72 81Z')

@change(2656,2656,'Rinoceronte con articulaciones y placas curvas, arrugas en la base del cuerno y uñas')
def rhino(i,k,a):
    a=P('424D68','M37 53L54 55L50 74L51 84Q48 86 39 85L41 73Z M64 53L76 54Q79 67 90 72L94 78Q95 83 84 83L80 78Q70 77 64 53Z')+a[1:]
    z=P('425576','M27 48C34 44 35 37 37 34Q38 44 27 48Z M36 48Q40 62 47 64L38 64Q34 60 36 48Z M48 37Q49 55 61 56Q53 59 49 53Z M65 42Q66 57 80 46L74 57Q64 54 65 42Z M15 58Q18 59 24 54Q22 60 15 58Z')
    z+=P('BFCDDC','M38 43Q44 30 55 32Z M69 31Q84 25 90 42Q84 31 69 31Z M11 57L18 53L13 57Z M28 79Q31 75 37 79Z M70 79Q73 76 79 79Z')
    return a+z

@change(2667,2667,'Murciélago con membranas tensas, pelaje del pecho, orejas interiores, nariz y ojos brillantes')
def bat(i,k,a):
    wing=P('191C38','M44 44C34 36 27 13 2 17Q12 39 3 68Q22 54 30 76Q39 70 50 88L51 48Z')
    wing+=P('67549D','M42 47Q22 16 6 20Q15 36 7 62Q22 51 31 71Q38 67 44 76Z')
    wing+=P('9175C5','M9 21Q24 21 37 45Q27 30 12 33Z M12 36Q26 33 37 50Q23 40 11 51Z M10 57Q28 44 38 55Q26 51 24 60Z')
    wing+=P('33274E','M40 49Q30 34 11 33Q26 35 39 54Q27 42 10 54Q31 46 39 58Q32 57 30 72Q37 59 42 64Z')
    wing+=P('C8B3F9','M6 19Q20 14 33 37Q19 20 6 19Z')
    z=both(wing)+P('302941','M31 22Q29 15 40 25L45 31Q50 29 55 31Q73 10 69 28L66 44L69 51L63 50Q64 74 50 84Q35 72 36 51L30 53L34 43Z')
    z+=P('564565','M33 24L44 34Q51 31 57 34L67 23L63 42Q59 34 50 38Q44 35 37 43Z M40 54Q52 65 60 54Q60 67 49 76L47 70L45 72Z')
    z+=both(P('E48AA4','M34 25Q39 27 42 34L36 37Z')+D('FFC156',42,43,4)+D('251D34',42,43,2.4)+D('FFFFFF',41,42,1.05)+P(snow,'M43 52L47 53L46 58Z'))
    return z+P('C68095','M46 48Q50 45 54 48L50 51Z')

@change(2685,2685,'Mejillas perladas, vientre y plumas sobre los costados del pingüino')
def penguin(i,k,a):
    return a+both(P('91A8C6','M20 53Q22 70 37 78Q25 76 20 53Z M26 22Q30 14 41 13Q34 17 26 22Z M21 68L12 77L20 72Z')+D('FFBD9F',35,49,4.6,2.1))+P('DE6518','M41 49Q50 51 59 49Q50 54 41 49Z')

@change(2696,2696,'Primarias de ala solapadas, pluma secundaria y raquis finos')
def feather(i,k,a):
    return a+P('A3BEDF','M22 69Q32 52 53 44Q37 48 22 69Z M23 75Q47 64 67 57Q40 64 23 75Z M28 80L58 75Q48 82 28 80Z M22 52Q40 37 64 31L46 40L42 38Z')+P('F7FEFF','M23 58Q35 38 74 26Q36 43 23 58Z M25 70Q46 56 70 50Q40 61 25 70Z M26 78L61 70Q42 77 26 78Z')


@change(2701,2701,'Cocodrilo con hocico ancho, placas dorsales y patas abiertas en escorzo')
def croc(i,k,a):
    z=P('17443A','M21 57L19 69Q18 76 25 75L39 75L31 66L41 58L54 68L51 76L72 76Q69 69 62 68L63 60Z')
    z+=P('0A5441','M2 32Q1 24 6 27Q16 49 35 42L30 35L41 39L45 33L52 38L59 32L63 37Q64 23 75 29Q81 32 78 43L89 43Q98 35 98 48C96 67 81 71 60 67L25 66C10 64 1 50 2 32Z')
    z+=P('369E55','M5 32Q15 52 32 45Q48 42 61 43Q68 29 74 31Q80 34 75 46L93 44L94 49Q88 58 76 56L42 61C22 66 8 56 5 32Z')
    z+=P('C5E66C','M13 54C36 64 52 56 71 58Q90 62 95 50C91 73 66 62 33 63Q18 62 13 54Z')
    z+=P('153A3D','M63 51Q81 56 95 48Q94 64 70 60Z')
    z+=P('FFFFEA','M66 52L71 53L70 57Z M75 54H80L78 59Z M85 53L90 51L88 56Z')
    for x in (20,48):
        z+=T(P('14523E','M26 50C14 52 20 64 25 69Q17 74 23 76H40Q41 71 34 69L32 62Q38 49 26 50Z')+P('48AD52','M23 56Q24 50 31 54L29 64L34 71L27 69Q26 64 23 56Z')+P('A3DD62','M22 58Q21 52 30 53Z M23 74L28 71L26 74Z M30 74L34 71L34 74Z'),x+22,50)
    z+=P('96D854','M13 44L23 51L16 51Z M31 47L41 43L36 49Z M44 43L54 42L50 48Z M54 42L62 40L60 46Z')
    return z+D('CDE866',70,38,7)+D('112941',71,38,4.7)+D(snow,73,36,1.8)+D('134735',92,45,2)

@change(2703,2703,'Geco con cola recurvada, vientre más claro y dedos terminados en pequeñas almohadillas')
def gecko(i,k,a):
    z=[]
    for p,s in [('M33 59Q14 61 18 42L12 36L24 40L25 51L38 53Z',[(13,36),(21,34),(9,44)]),('M50 72Q43 82 31 70L39 63L49 66L58 65Z',[(50,79),(56,73),(53,65)]),('M58 31Q41 31 48 19L44 14L52 16L55 24L65 23Z',[(43,13),(53,10),(39,19)]),('M67 40Q77 53 83 40L89 40L88 48L78 57L61 48Z',[(91,37),(95,46),(90,53)])]:
        z+=P('256D56',p)
        x,y=s[0]
        for u,v in s:z+=stroke('256D56',2.4,(x+3,y+6),(u,v))+D('327D59',u,v,2.25)
    z+=P('174B43','M7 68C-1 104 22 107 40 77C48 63 67 59 70 37C88 36 96 24 91 5Q75 1 64 10C58 15 57 20 57 26C32 31 32 53 27 66Q8 102 7 68Z')
    z+=P('65BC48','M8 80Q19 96 31 65C38 47 35 39 61 27Q61 5 89 8Q94 33 68 33C60 61 46 58 36 78Q12 110 8 80Z')
    z+=P('B4E960','M14 88C38 83 27 35 63 30C63 12 74 10 87 10Q66 17 64 34Q48 37 40 54Q26 94 14 88Z')
    for x,y,r in [(36,67,2.8),(45,56,4),(51,45,3.8),(58,38,2.4),(31,75,1.7),(47,38,2),(39,48,1.9),(54,53,2)]:
        z+=D('1F8153',x,y,r,r*.79)
    for x,y in [(68,15),(82,28)]:
        z+=D('164145',x,y,4.8)+D('F2DA4B',x,y,3.6)+D('1F2038',x,y,2.4)+D(snow,x+.9,y-1,1)
    return z

@change(2716,2716,'Pez globo redondo con púas cortas, moteado y aleta translúcida')
def puffer(i,k,a):
    z=P('A25726','M64 49Q86 46 96 31Q92 48 98 66Q86 55 65 56Z')
    z+=P('FFB730','M72 50L93 37L89 47L95 61Z')
    for j in range(13):
        deg=j*360/13
        z+=T(P('A85E31','M44 15L48 5Q50 2 51 7L55 17Z')+P('FFCC5B','M46 14L49 6L53 17Z'),44,51,.93,deg)
    z+=D('AB5E26',44,51,36)+D('FFBD33',44,50,34)
    z+=P('FFF0B7','M11 57Q31 67 53 61Q65 58 76 51Q76 73 50 83C28 86 13 71 11 57Z')
    z+=P('FFE384','M16 40Q26 16 53 21C28 21 29 32 16 40Z')
    z+=P('DB7621','M51 52C57 42 71 42 69 51Q70 63 54 61Z')
    z+=P('FFCC50','M51 52L65 46L61 51L68 50L61 54L65 58Z')
    for x,y in [(34,27),(44,32),(48,41),(58,30),(64,37),(39,55),(36,48),(21,35),(54,24)]:
        z+=D('995227',x,y,2.25,1.95)
    return z+D('45213A',24,46,6.6)+D(snow,22,44,2.5)+P('DB7449','M14 52C4 48 -1 55 10 57C0 63 11 66 15 58Z')+P('FDA662','M5 54L14 56L9 52Z M7 61L14 58L13 61Z')

@change(2721,2721,'Campana luminosa y tentáculos ondulados a distintas alturas')
def jelly(i,k,a):
    z=[]
    for j,x in enumerate((21,35,48,64,78)):
        y=(83,92,98,87,79)[j];u=(9,7,10,8,7)[j]
        z+=P(('995FCB','CF60CC','7350CE')[j%3],f'M{x-5} 43C{x+u} 62 {x-2*u} {y-16} {x+4} {y}Q{x-4} {y-13} {x+4} {y-26}Q{x+12} 51 {x+5} 43Z')
        z+=P('F7A6F2',f'M{x-2} 51Q{x+5} 56 {x-3} 68Q{x} 57 {x-2} 51Z')
    z+=P('643DA3','M9 49Q9 4 50 4C79 4 90 23 91 50Q89 61 75 57Q64 64 53 58Q40 64 31 57Q9 62 9 49Z')
    z+=P('CF64D8','M11 50Q14 9 49 7Q85 6 89 49Q49 34 11 50Z')
    z+=P('F49BE2','M15 43C15 26 31 8 48 10Q30 19 29 41Z M35 40Q36 12 53 10Q62 27 56 39Z M61 12Q76 20 78 43L69 40Z')
    z+=P('FFD2FD','M12 48Q49 29 88 47Q78 55 69 49Q60 57 51 49Q41 56 32 50Q20 57 12 48Z M20 32Q27 14 42 14Q29 19 20 32Z')
    return z+D('FFF8FF',33,21,3.6)+D('FFF8FF',26,28,2.1)+D('FFF8FF',68,31,2.4)

@change(2769,2770,'Nido de ramillas entrelazadas y sombras de contacto de los huevos')
def nest(i,k,a):
    z=P('66362B','M3 52Q1 31 49 30Q96 29 97 52Q93 84 50 86Q12 85 3 52Z')
    z+=D('AC663A',50,49,46,19)+D('4A2323',50,49,39,14)
    if i==2770:
        for x,y,b,c in [(42,35,'69B0CF','B5EBF2'),(64,39,'E4B079','FFE6AF'),(49,50,'B77B53','F4CA99')]:
            z+=T(P(b,'M34 53C34 38 43 29 50 29C60 29 66 44 66 53C66 75 34 75 34 53Z')+D(c,49,49,13,17)+D('FFFBEC',44,42,3,5),x,y,1,22 if x==64 else -20)
    z+=P('874027','M5 53Q57 69 97 49Q79 84 51 84Q20 82 5 53Z')
    for j,p in enumerate(['M1 43Q45 73 93 51Q48 79 1 43Z','M9 66Q62 64 99 40Q80 63 9 66Z','M9 46Q31 73 86 75Q42 80 9 46Z','M14 73Q62 77 91 52Q75 74 14 73Z','M5 49Q44 75 78 84Q37 78 5 49Z','M4 63Q45 75 96 53Q51 76 4 63Z','M18 82Q58 75 89 61Q60 80 18 82Z','M30 58L6 35L15 51Z M78 58L99 26L90 51Z']):
        z+=P(('DE9251','99512D','F0BB72','C57635')[j%4],p)
    return z


@change(2735,2735,'Grillo en perfil con élitros, tibias plegadas, antenas y ojo facetado')
def cricket(i,k,a):
    z=P('205450','M70 53Q77 24 98 18Q82 27 72 56Z M72 46Q71 22 60 15Q73 17 75 45Z M61 57L75 73L89 76Q91 81 79 79L72 78L54 61Z M30 59L20 75L30 77L29 81L15 79L26 57Z')
    z+=P('2D5A37','M8 60C24 53 24 41 59 43Q66 39 71 42Q82 31 92 44Q98 58 83 63C66 70 27 72 8 60Z')
    z+=P('77B945','M14 59Q48 34 71 49C86 22 108 69 67 62L41 66Z')
    z+=P('376922','M13 60Q36 39 67 48Q40 64 13 60Z M69 47Q78 57 74 61Q72 55 69 47Z M45 56L50 77L58 79Q61 83 46 81L41 60Z M64 60L69 81L79 82Q83 87 66 85L59 60Z')
    z+=P('D1EB66','M14 60Q38 44 61 47Q35 48 14 60Z M31 58Q50 56 60 50Q47 59 31 58Z M73 46Q78 38 87 43Z M48 65Q65 67 81 61Q77 68 48 65Z')
    z+=P('245139','M26 76L36 33C40 22 46 29 60 56Q61 66 54 63L41 42L30 77L41 81Q38 85 22 80Z')
    z+=P('98CD36','M27 77L38 33Q41 23 58 60Q54 61 41 37Z')
    z+=P('E2F698','M29 68L38 34Q40 30 43 33L39 35Z')
    return z+D('132A36',86,49,4.7)+D(snow,87,47,1.9)+P('26452D','M86 57Q90 57 93 55Q90 60 86 57Z')
    
@change(2743,2743,'Microbio en perspectiva con membrana, vesículas y cilios de distinta longitud')
def micro(i,k,a):
    z=[]
    for j in range(11):
        z+=T(P('0A837C','M46 22L48 7H54L53 22Z')+D('19AE8C',51,9,6.6,5)+D('92DE50',50,8,4,3)+D('DFFF87',49,7,1.4),50,50,.92+.08*cos(4*j),j*360/11)
    z+=D('076A6A',50,50,35)+D('2DC597',50,49,33)+D('A4DE41',50,48,29)+D('70C841',50,49,26)
    z+=P('D6FA6C','M23 45Q28 21 51 21Q30 28 23 45Z M53 74Q67 70 77 48Q75 69 53 74Z')
    for x,y,r in [(36,41,9),(58,54,10),(58,32,4),(40,62,4),(69,42,3),(44,27,2),(31,53,2),(46,50,2)]:
        z+=D('248860',x,y,r)+D('0FBC87',x,y-1,r*.75)+D('C5FA75',x-1,y-1,r*.38)
    return z

@change(2773,2773,'Bayas con rebote violeta, brillos de cera y hoja nervada')
def grapes(i,k,a):
    z=a[:40]
    for j in range(40,64,3):
        z+=a[j:j+2]
        x,y=[(50,83),(38,65),(63,63),(24,45),(76,43),(49,42),(36,24),(63,22)][(j-40)//3]
        z+=T(P('E9B8FF','M39 46Q42 35 52 38Q44 40 39 46Z')+D('F5D6FF',41,43,1.7),.94*x+1.88,.94*y+5.98,.86)
    return z

@change(2780,2780,'Piña con corona de hojas curvas y escamas entrelazadas')
def pineapple(i,k,a):
    z=P('176C47','M37 42Q33 28 16 19Q23 15 36 21L31 7Q41 12 45 21Q44 8 53 1L58 22Q60 10 69 7L65 23Q76 16 82 20Q64 34 65 43Z')
    z+=P('5BA939','M26 21Q36 24 45 39L39 17Q48 23 50 32L52 7L57 31Q59 21 67 13L62 32L75 23L61 43Z')
    z+=P('BBE361','M35 28L46 36L40 19L50 35L54 23L56 35L67 27L57 43Z')
    z+=P('AC5416','M20 64Q20 32 49 31Q80 29 80 67C80 89 71 97 50 98C25 98 20 85 20 64Z')
    z+=P('E28A15','M22 64Q23 34 49 33Q78 31 78 66Q79 94 49 95Q21 95 22 64Z')
    scales=[];gloss=[]
    for y,count in [(40,3),(49,4),(58,5),(67,4),(76,5),(85,4),(91,3)]:
        for j in range(count):
            x=50+(j-(count-1)/2)*(10.6 if count>3 else 10)
            scales+=T(P('FFCF42' if y<75 else 'FFB125','M44 50Q46 46 50 43Q54 46 56 50L50 57Z'),x,y,.9 if y not in (40,91) else .71)
            gloss+=T(P('FFEA7D','M45 50L50 44L54 50L50 48Z'),x,y,.83)
    return T(z+scales+gloss,49,50,.98,17)
    
@change(2797,2797,'Granos convexos con reflejos y hojas de maíz con nervaduras')
def corn(i,k,a):
    z=P('BF6916','M26 65Q21 9 50 9Q82 8 74 65L53 92Z')
    kernels=[]; light=[]
    for j in range(6):
        for x in ([44,55] if j==0 else [33,44,55,66]):
            y=17+j*11+(1.6 if x in (33,66) else 0)
            kernels+=T(P('FFBC24' if x in (33,66) else 'FFDD48','M45 50Q44 44 50 44Q56 44 55 50Q55 56 50 55Q44 55 45 50Z'),x,y)
            light+=T(P('FFF48C','M46 49Q47 43 53 46L49 47Z'),x,y)
    z+=kernels+light
    z+=P('216E35','M47 98Q9 73 17 33Q38 46 48 69Q51 46 84 26Q86 78 47 98Z')
    z+=P('5BB92F','M18 37Q37 58 45 89Q23 72 18 37Z M48 94C49 61 66 46 82 32Q79 70 48 94Z')
    z+=P('B2E447','M47 94Q52 58 72 46Q54 70 54 86Q69 74 77 54Q73 79 47 94Z M21 44Q40 60 44 89Q38 65 21 44Z')
    return T(z,50,50,.98,32)

@change(2817,2817,'Lazo trenzado de pretzel con huecos transparentes, brillo de horno y sal gruesa')
def pretzel(i,k,a):
    # Crossing bread strands use real counters.
    z=P('8B3F14','M10 55C-15 12 35 3 50 27C72 0 112 19 92 53C79 84 39 103 10 55Z M18 45Q20 51 27 57L40 39Q13 11 18 45Z M58 39L74 56C98 26 74 21 58 39Z M39 65Q50 74 62 65L50 53Z')
    z+=P('E47C1D','M9 49C-7 14 36 6 50 30C73 4 107 20 91 49Q78 68 64 76C37 91 12 58 9 49Z M18 45Q20 51 27 57L40 39Q13 11 18 45Z M58 39L74 56C98 26 74 21 58 39Z M39 65Q50 74 62 65L50 53Z')
    z+=P('A84D13','M26 56L39 40L46 49L36 63Z M60 55L64 51L73 56L65 62Z')
    z+=P('F4A236','M22 32C42 5 61 67 82 59L77 66C58 72 39 23 22 32Z')
    z+=P('FFBF57','M9 42C3 23 27 12 40 27Q14 19 9 42Z M55 31C73 11 96 24 91 38Q82 16 55 31Z M34 68Q49 78 63 69Q50 82 34 68Z')
    for x,y in [(15,34),(27,21),(11,45),(41,35),(54,46),(62,32),(74,21),(85,29),(87,42),(72,61),(27,61),(43,72),(55,76)]:
        z+=T(B('FFEDC0',48,48,4.2,3.8,1.3),x,y,1,7*x)
    return z


@change(2912,2913,'Cordilleras con aristas rocosas quebradas y planos de luz que siguen la pendiente')
def peaks(i,k,a):
    cold=i==2912
    z=P('283F55','M1 91L18 60L30 47L37 53L55 21L63 9L75 31L82 39L99 91Z')
    z+=P('456288' if cold else '61756A','M5 89L19 61L30 51L38 57L53 28L63 13L73 33L80 41L96 89Z')
    z+=P('859FBA' if cold else 'ADB19A','M9 85L30 51L38 57L56 23L62 15L56 37L61 49L45 69L48 57L34 68L29 62Z M66 52L74 35L81 49L78 62L74 45Z')
    z+=P('223D60' if cold else '3B5850','M11 89L39 66L32 80L64 47L61 62L77 50L68 72L84 64L95 89Z')
    z+=P('C7E4FF' if cold else 'DEDABC','M18 61L30 49L38 55L53 27L63 11L73 32L81 40L84 50L75 43L68 50L62 34L56 44L54 37L41 58L43 50L34 62L30 56Z')
    if cold:z+=P('FCFEFF','M23 57L30 48L37 54L55 20L63 10L78 38L68 33L64 23L49 45L51 35L36 58L31 52Z')
    z+=P('1F575F','M2 91L10 81L21 82L36 74L49 79L62 75L68 80L87 72L99 91Z')
    z+=P('397D75','M4 90L19 82L25 84L34 77L53 84L72 88L85 74L95 90Z')
    return z+P('163E4C','M2 91Q26 83 44 87L53 91L79 81L96 91Z')
    
@change(2915,2915,'Coladas irregulares sobre basalto, humo en expansión y proyecciones incandescentes')
def volcano(i,k,a):
    z=P('4D3948','M2 92Q28 64 34 31L67 29Q75 62 98 92Z')
    z+=P('7A4540','M6 90Q22 73 37 36L64 35Q69 58 79 66L91 89Z')
    z+=P('442E40','M12 91L35 53L30 70L45 51L51 87L63 60L84 91Z')
    z+=P('B44D30','M10 88Q28 72 31 62L26 78L41 68L27 86Z M64 60L75 72L88 89L69 76Z')
    z+=P('F6431E','M34 32L66 32Q68 46 83 73C64 62 70 51 59 48C52 55 65 64 56 85C54 65 38 62 48 43Q39 46 36 58L22 72Z')
    for x,y,r in [(44,26,10),(58,24,12),(37,18,11),(50,15,12),(69,16,12),(81,12,8)]:
        z+=D('7F889D',x,y,r,r*.75)
    z+=P('CBD2DF','M27 19Q28 10 39 11Q46 -1 61 8Q56 19 47 15L41 21Q37 14 27 19Z M62 13Q69 4 76 8L81 11Z')
    z+=P('FF9417','M33 35L25 19L39 29L44 14L52 28L64 21L59 29L78 23L66 35L73 53L61 39Q48 44 55 63Q45 57 51 38L38 44L31 57Z')
    return z+P('FFEE70','M34 32L46 34L64 31L55 37L46 36L38 39Z M44 23L48 31L42 30Z')+D('FF5937',19,35,3.8)+D('FFAC44',80,40,3)+D('FF5B39',88,29,1.8)+D('FFA337',24,47,2)

@change(2917,2917,'Tienda montada con cremallera, doble lona, vientos y piquetas')
def camp(i,k,a):
    return a+P('A84D2A','M34 31L7 78L4 79L33 30Z M60 36L91 78L87 77Z M48 59L62 79L81 78L61 75Z M28 75L35 49L32 77Z')+P('FFF2A5','M34 34L52 41L66 61L49 44Z M16 71L31 39L27 53Z M43 53L55 69L45 58Z')+P('3C7364','M4 79L7 79L13 89Z M80 89L90 79L92 79Z')

@change(2920,2920,'Palmera de hojas hendidas, tronco segmentado, orilla y espuma')
def island(i,k,a):
    z=D('10789C',49,83,48,13)+D('2EC9D8',49,81,48,12)+D('FFF6D6',49,79,41,11)+D('EFB96C',49,76,38,12)
    z+=P('FFF1BF','M12 77Q35 53 73 70Q51 64 45 76Z M9 86Q43 97 91 83Q58 98 9 86Z')
    z+=D('FFA02E',83,28,12)+D('FFE878',82,26,10)
    z+=P('975028','M38 31Q59 45 54 74Q56 77 40 77Q50 55 38 31Z')
    z+=P('D58A45','M40 36Q52 53 46 72L42 74L53 71L47 69L52 62L47 63L49 44Z')
    for x,y,ang,s in [(40,32,-35,1),(40,32,24,1),(40,31,57,.83),(40,32,167,1),(40,32,135,.91),(40,32,212,.96)]:
        z+=T(P('137054','M49 50Q65 25 86 43L79 43L83 47L70 43L74 48L67 45L63 49L60 46Z')+P('7DCA3F','M49 50Q63 27 86 43Q67 36 49 50Z'),x,y,s,ang)
    return z+D('844628',37,35,5)+D('A66231',44,35,4)+D('D38E43',42,33,1.5)

@change(2955,2955,'Fuente de piedra con surtidor, gotas suspendidas y reflejos en los dos vasos')
def fountain(i,k,a):
    z=D('41597A',50,85,47,11)+D('80ADCF',50,81,47,11)+D('258BC8',50,81,42,8)
    z+=P('465D7B','M29 81Q49 73 41 52H59Q52 76 71 81Z')+P('A5C3D7','M36 80Q49 72 44 57H51L49 75Z')
    z+=P('4D7196','M19 48H81C79 77 21 77 19 48Z')+P('96B7D2','M23 51L67 55Q59 70 37 63Z')
    z+=D('C3E4F6',50,48,32,8)+D('238AC3',50,48,30,6)
    z+=B('517DA1',44,25,12,25,5)+B('A7CEDF',46,25,4,24,2)
    water=P('38AFF2','M50 30C24 0 7 28 11 67Q14 15 38 29Q44 32 48 42Z M32 48C14 46 6 65 13 83Q10 59 34 54Z')
    water+=P('B8F4FC','M13 44Q21 9 44 28Q21 18 13 44Z M15 71Q18 53 32 52Q20 57 15 71Z M5 81Q20 85 34 82Q17 89 5 81Z')
    water+=D('60D8FF',17,39,2.2,3.7)+D('51ADDC',11,69,2.6,4)
    return z+both(water)+D('49BCF2',50,21,5,14)+D('F2FCFF',49,17,1.5,7)

@change(2968,2968,'Noria con radios en perspectiva, eje, cabinas suspendidas y cristales')
def wheel(i,k,a):
    z=P('374A6C','M45 45L25 95H35L50 57L65 95H76L55 45Z')
    z+=hoop('3B5D89',50,43,33,4)+hoop('6C83A8',50,43,26,1.7)
    for j in range(10):
        w=j*36*pi/180
        z+=stroke('7390AC',1.7,(50,43),(50+32*sin(w),43-32*cos(w)))
    for j in range(10):
        w=j*36*pi/180
        x=50+34*sin(w);y=44-34*cos(w)
        c=['E33C51','FFBB26','15AA99','4376E3','F05B32'][j%5]
        z+=B('2B4360',x-8.5,y-7,17,16,4)+B('CAF6FF',x-6.5,y-5,13,9,2)+B(c,x-9,y,18,9,3)+B(c,x-9,y-7,18,3,1.4)+B('FFF6BD',x-6,y+1,8,1.6,.7)
    return z+D('233357',50,43,10)+D('FFA32B',50,43,8)+D('FFF3A1',50,43,4)+B('314263',15,92,70,6,3)

@change(3023,3023,'Ancla con ojo calado, caña redondeada y uñas afiladas. Canto de acero visible sobre azul oscuro')
def anchor(i,k,a):
    z=hoop('3B506D',50,18,14,7)+hoop('86A3BA',50,17,13,3)
    z+=P('324868','M44 29H56V77Q74 73 81 60L72 57L96 44L95 72L88 66Q80 82 50 97Q17 81 12 66L5 72L4 44L28 57L19 60Q26 73 44 77Z')
    z+=P('7899B7','M47 29H51V81Q23 77 15 59L22 57L7 49L9 64L13 61Q25 81 49 90L55 83Q80 76 86 59L78 56L94 48L88 62L87 60Q69 81 54 80L53 29Z')
    z+=B('2E4564',14,31,72,10,5)+B('6C8AAC',14,30,72,8,4)
    return z+P('C7E3FA','M18 33H81L23 35Z M46 43H48L48 73Z M39 14Q41 4 52 6Q43 7 39 14Z M8 50L17 56L10 55Z M23 73Q31 82 46 87L36 85Z')


@change(3029,3029,'Transbordador con rampa, acristalamiento del puente, barandilla y estela')
def ferry(i,k,a):
    return a+P('0A4F69','M19 73Q62 80 88 71L86 78L26 79Z M27 47L41 42L66 43L68 47Z')+P('E7FBFF','M4 79Q18 76 34 83Q17 79 4 84Z M49 84Q70 78 87 85Q71 82 49 84Z M25 40H62V42H25Z M20 52H55V54H20Z')+P('75CEDC','M27 44L35 44L30 48H27Z M42 44H51L45 48H42Z M78 72L89 66L85 74Z')

@change(3054,3077,'Relojes con bisel de acero, escala de minutos, pivote y aguja horaria desplazada a las medias')
def timepiece(i,k,a):
    z=a[:4]+P('FAFFFF','M9 33Q24 1 61 8Q25 6 9 40Z M75 80Q84 76 91 61Q86 78 63 89Z')
    for j in range(60):
        if j%5:z+=T(B('95A8BE',49.35,15,1.3,2.4,.62),angle=6*j)
    z+=a[4:16]
    z+=T(P('24304B','M46 51L47 31Q50 22 53 31L54 51Z'),angle=15*(i-3054))
    z+=T(P('007D8E','M47 51L48 21Q50 14 52 21L53 51Z'),angle=180*((i-3054)%2))
    return z+D('C33B32',50,50,5.6)+D('FF6E40',50,49,4.6)+D('FFE3A5',49,47,1.8)
    
@change(3113,3113,'Paraguas cerrado con pliegues radiales, cinta, broche y empuñadura curva')
def closedumbrella(i,k,a):
    z=P('2B253F','M47 3Q50 -2 53 3V87C53 103 29 101 29 86Q29 81 33 82Q36 82 36 87C36 94 47 94 47 86Z')
    z+=P('4E285E','M49 8C40 22 34 45 34 75L45 71L51 75L56 72L67 76Q67 44 52 8Z')
    z+=P('8B3AB1','M49 12Q36 37 36 71L44 68L51 73L56 69L64 72Q63 43 51 12Z')
    z+=P('BE80E8','M50 12Q38 45 38 68L43 66Z M51 16L54 67L49 71L47 63Z M59 42L62 70L56 68Z')
    z+=P('FFB335','M37 39H63L64 48Q50 52 36 47Z')+D('794332',56,44,3.8)+D('FFE9A7',56,43,2.45)
    return T(z+P('A0B1C9','M47 79H49V89L47 92Z M31 87Q32 95 39 96Q30 96 31 87Z'),50,50,.98,36)

@change(3137,3137,'Pareja de muñecos con cuellos cruzados, abanico y tocados sobre laca roja')
def dolls(i,k,a):
    return a+P('F7C462','M9 79H91V81H9Z M14 62L26 69L34 61L26 73Z M60 62L72 69L84 61L72 74Z')+P('FFF4D1','M60 66Q72 58 83 66L72 74Z M23 61L26 56L29 62L27 68H25Z')+P('F25656','M67 64L72 72L71 63Z M73 71L76 63L79 64Z')

@change(3169,3169,'Guante de boxeo, pulgar cosido al puño, pliegues de cuero y puño acolchado')
def glove(i,k,a):
    z=P('8B123A','M22 72C-7 38 13 5 41 5C64 4 76 18 74 40C88 31 94 44 91 56C89 64 79 69 75 78L74 96L20 95Z')
    z+=P('D72444','M25 73C1 45 11 8 42 8Q74 8 71 39L55 59Q60 62 70 49C86 28 97 55 74 70L67 77Z')
    z+=P('F84454','M18 48C12 8 53 -4 66 27C57 15 27 24 31 62Z M64 60Q78 33 87 46Q86 58 64 60Z')
    z+=P('9E1434','M22 51Q43 69 59 43Q46 60 65 64L50 62L54 68L37 63L33 66Z')
    z+=P('FF9394','M17 33Q23 11 42 12Q26 18 17 33Z M72 49Q80 39 85 45Q79 43 72 49Z')
    z+=B('60162C',17,70,61,25,6)+B('BB183B',19,72,57,20,5)+B('F9E5BB',34,75,27,13,3)
    z+=P('F0616A','M22 75H32V77H22Z M63 75H73V77H63Z M23 78H26V89H23Z')
    return T(z,50,50,.96,-10)
    
@change(3184,3184,'Bola ocho con cifra negra, esmalte oscuro, número en escorzo y reflejo del paño')
def eight(i,k,a):
    z=D('444B66',50,50,46)+D('12172A',50,49,44)
    z+=P('66748F','M14 30Q34 -6 75 17Q35 10 14 30Z M21 77Q56 99 87 60C78 91 40 104 21 77Z')
    z+=D('F3F4F2',50,40,22,23)+hoop('191828',50,33,9.5,4.8)+hoop('191828',50,47,10.8,5.2)
    return T(z+D('A4ADC3',26,22,5.6,3),angle=-14)
    
@change(3192,3192,'Osito con hocico bordado, orejas interiores, costura y almohadillas')
def teddy(i,k,a):
    z=both(P('9F5732','M17 56Q24 51 24 54Q19 63 21 70Q12 67 17 56Z M34 60Q22 64 27 75L31 74Z')+D('7C3A2C',25,85,7,7)+D('EFA679',25,84,5.6,5.6)+D('FFC990',23,82,2.4,1.6))
    return a+z[1:4]+T(z[5:],x=40)+P('9D5D3D','M49 58L50 61L51 58Z M49 64V67H51V64Z M49 69L50 72L51 69Z M44 33Q50 29 54 33L49 37Z')+D('FFE9BD',48,32,2,1.1)

@change(3276,3276,'Saxofón con tudel curvo, pabellón elíptico, llaves agrupadas y tubo de retorno')
def sax(i,k,a):
    z=P('7B401F','M6 18L41 6C68 -2 81 10 76 30L61 79C56 103 24 98 21 77L20 56L12 45L45 33L41 50L43 70Q44 77 48 69L65 23Q68 9 47 14L10 24Z')
    z+=P('F2A222','M7 19L44 7Q80 0 74 29L59 79C54 97 27 96 23 77L21 55L15 46L42 35L39 49L41 71Q44 80 50 70L67 23Q69 9 46 12L9 22Z')
    z+=P('FFDA60','M25 49L35 46C26 84 39 93 54 80Q28 103 26 72Z M44 8Q79 1 69 28Q76 3 44 8Z M50 76L69 25L54 70Z')
    z+=T(D('FFBB39',50,50,19,7)+D('713528',50,50,16,5)+D('B46029',50,52,10,2),28,39,1,-17)
    z+=P('232536','M4 20L19 13L23 19L4 24Z')
    for j in range(6):
        x,y=76-3*j,26+8.8*j
        z+=D('99551B',x,y,4.6)+D('FFEBAC',x,y-.5,3.2)
    return T(z,54,50,1,6)


@change(3195,3195,'Matrioshka con pañuelo bordado y cenefa de pétalos')
def doll(i,k,a):
    z=a+P('FFD581','M19 48Q24 10 54 12Q26 15 19 48Z M22 79Q49 82 78 79L76 82H24Z')
    for j in range(9):
        z+=D('FFEAAD',26+6*j,85-2*(j%2),1.6)
    return z

@change(3213,3213,'Máscara de buceo con junta nasal, cierres laterales y cristales marinos')
def dive(i,k,a):
    z=P('28324E','M3 39Q13 16 50 20Q89 16 97 39L94 69Q86 85 61 80L50 71L39 80Q17 84 6 69Z')
    f=P('607494','M5 42Q9 25 46 28L48 60Q45 80 22 75Q5 74 5 42Z')
    f+=P('0A2B49','M9 46Q9 28 39 31Q51 33 44 64Q41 75 20 71Q11 69 9 46Z')
    f+=P('1BBACF','M12 44Q14 32 37 34Q47 36 41 63Q35 72 22 68Q13 66 12 44Z')
    f+=P('73E7FA','M13 44Q15 33 35 35L16 57Z M17 59L37 35Q45 36 42 46L22 67Z')
    f+=P('E7FBFF','M15 42L25 36L15 48Z M19 60L37 37L24 58Z')
    return z+both(f+B('263A54',1,41,7,21,3)+B('9CBFDA',2,45,4,10,1.8))+P('94AAC4','M41 77L50 56L59 77L50 73Z')

@change(3256,3256,'Diamante facetado con engaste y aro fino de oro bruñido')
def jewel(i,k,a):
    z=hoop('AC5422',50,60,34,10)+hoop('FFBD33',50,59,33,7)+P('FFF4B5','M18 57Q21 39 32 35Q21 48 18 57Z M47 90Q70 89 79 72Q71 91 47 90Z')
    z+=P('BD6924','M26 27H74L63 47L50 52L37 47Z')+P('2D70BC','M17 23L30 7H70L83 23L50 53Z')
    z+=P('5BD9F7','M20 22L31 9H69L80 22L50 49Z')
    z+=P('338FE6','M20 22L42 23L50 49Z M60 23L80 22L50 49Z M30 9L40 22L51 9Z')
    z+=P('C8FBFF','M20 22L31 9L40 22Z M51 9L60 23L40 22Z M69 9L80 22L60 23Z M40 23L50 49L52 22Z')
    z+=star('FFFFFF',33,17,14,4,.28)+star('FFFFFF',76,26,6,4,.28)
    return z

@change(3285,3285,'Tambor con parche de cuero, tensores, aros de sombra y pie curvo')
def drum(i,k,a):
    z=P('652D35','M11 25Q15 53 37 62L27 88Q46 98 73 88L64 62Q85 54 89 25Z')
    z+=P('BD633B','M16 31C17 57 53 69 83 32L59 63L69 85Q50 91 31 85L41 62Z')
    z+=P('7E332B','M35 83L46 64L43 85Z M54 64L64 84L58 85Z')
    for j in range(6):
        x=14+j*12
        z+=P('FFC963',f'M{x} 31L{x+8} 48L{x+10} 31H{x+13}L{x+9} 53L{x+6} 52L{x-3} 31Z')
    return z+D('512B2E',50,26,41,16)+D('CF8654',50,24,41,15)+D('FFDA9D',50,23,37,12)+D('FFF0C9',46,21,30,9)+B('B4203B',33,57,34,9,4)+B('DE955C',27,82,46,5,2)
    
@change(3321,3321,'Bombilla con filamento curvo, contactos, rosca y reflejo del cristal')
def bulb(i,k,a):
    z=P('455371','M34 68H66V87Q52 106 34 87Z')+B('8396AE',35,68,30,21,5)
    z+=P('CF7524','M34 70C34 57 14 53 14 35C14 -8 86 -8 86 35C86 53 66 57 66 70Z')
    z+=P('FFBF27','M36 68C36 57 17 51 17 34C17 -5 83 -5 83 34C83 51 64 57 64 68Z')
    z+=D('FFE774',50,35,28)+D('FFF4B7',50,36,19)
    z+=P('E98126','M42 68L32 35Q33 28 39 35Q45 43 48 35Q51 30 55 35Q60 41 63 34Q69 30 69 37L58 68H54L65 38Q59 45 51 37Q45 46 36 38L46 68Z')
    for j in range(3):z+=T(B('D3E5F5',33,48,34,4.2,2),50,73+j*6,1,-7)
    return z+P(snow,'M22 30Q22 13 44 12Q29 19 26 31Z')+D(snow,24,36,2)

@change(3435,3435,'Microscopio con ocular, revólver de objetivos, muestra sobre platina y tornillos de enfoque')
def microscope(i,k,a):
    z=P('2B446D','M47 36C98 23 107 81 72 90H48Q78 76 68 56Q64 48 47 51Z')
    z+=P('397BD6','M48 38C86 27 101 66 72 83H65C86 50 60 43 49 48Z')
    z+=P('85C8FF','M55 36Q82 33 86 55Q78 37 55 39Z')
    z+=B('253852',14,68,51,7,3)+B('71ACCC',26,64,28,4,2)+D('EA6494',40,63,5,1.5)
    z+=T(B('23374D',40,23,20,48,3)+B('77B6C7',37,28,26,30,4)+B('D2F5FB',42,29,6,29,3)+B('425672',34,19,32,8,2)+B('25364B',31,56,38,10,4)+B('859FBE',35,65,10,11,2)+B('416898',53,65,12,8,2),34,33,1,-27)
    z+=D('1C304F',59,45,12)+D('0F919A',59,45,9)+D('96F5E9',58,43,4)
    return z+B('1D3D67',9,83,83,12,5)+B('218D9D',11,81,77,8,4)+P('95ECEC','M16 83H57L24 86Z')

@change(3465,3465,'Burbujas de jabón con reflejos nacarados, bordes de color y transparencia central')
def soap(i,k,a):
    z=[]
    for x,y,s in [(35,61,.68),(71,25,.46),(82,72,.25)]:
        bub=hoop('459DD1',50,50,45,7)+hoop('74E8F7',50,49,42,4)
        bub+=P('E9BFF7','M10 44Q16 9 55 10Q19 17 10 44Z M34 86Q65 91 84 66Q70 97 34 86Z')
        bub+=P('F4FDFC','M18 43Q19 26 38 21C46 20 46 26 39 28Q24 32 22 43Z M73 71L79 60Q85 72 62 80Z')
        bub+=D('FFCFAD',49,21,4)+D('90CCFF',20,54,4)
        z+=T(bub,x,y,s)
    return z

@change(3493,3493,'Señal escolar con dos niños caminando, manos unidas y margen de seguridad')
def school(i,k,a):
    z=P('A96C0D','M46 5Q50 1 54 5L95 46Q99 50 95 54L54 95Q50 99 46 95L5 54Q1 50 5 46Z')
    z+=P('FFCD34','M48 7Q50 5 52 7L93 48Q95 50 93 52L52 93Q50 95 48 93L7 52Q5 50 7 48Z')
    c='272638'
    z+=D(c,40,32,6)+D(c,65,42,5)
    z+=P(c,'M34 40Q41 37 46 40L55 52L60 48L68 48L76 58L72 61L68 56L72 65H68L67 72H62L63 65H60L56 72H51L55 65H53L57 55L53 58L45 50L44 56L50 69H44L38 59L30 69L25 65L33 55L34 48L28 56L23 53Z')
    return z
@change(3579,3579,'Símbolo trans con asta, flechas y crucetas separadas y hueco central limpio')
def sign(i,k,a):
    c='9152D5'
    z=hoop(c,50,46,22,6.6)
    z+=P(c,'M32 34L14 16V28H8V6H30V12H18L37 30Z M63 30L81 12H69V6H92V28H86V16L68 35Z M47 65H53V76H65V82H53V94H47V82H35V76H47Z M14 29L29 14L33 18L18 33Z')
    return z


@change(203,214,'Mano tendida con separación gradual de falanges, reflejo en las yemas y volumen tenar')
def extended(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(m,'M9 65Q23 70 38 68Q22 73 9 67Z M43 45Q48 31 63 21Q54 34 43 45Z')
    z+=P(b,'M15 45Q10 51 15 62Q13 53 15 45Z M35 68Q47 64 48 52Q50 63 35 68Z M59 50Q64 53 61 57Q63 52 59 50Z')
    z+=P(l,'M23 56Q33 41 48 47Q35 47 23 56Z M63 39L78 36Q88 34 87 40Q85 37 63 39Z M64 50L83 47Q94 46 94 51Q89 48 64 50Z M60 61L76 60L81 62Z')
    return a+T(z,mirror=i>=209)

@change(221,226,'Palma ofrecida con pulgar en oposición, pliegue interior y luz a lo largo de los dedos')
def offered(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    return a+P(b,'M12 56Q11 69 16 73Q13 64 12 56Z M23 55Q27 65 43 65Q27 67 23 55Z M39 36Q43 38 46 37Q43 40 39 36Z M45 58C49 56 55 54 57 51Q54 58 45 58Z')+P(l,'M32 58Q37 44 47 46Q39 47 32 58Z M64 53Q79 47 87 38Q82 46 64 53Z M41 31Q43 25 46 29Z')

@change(227,238,'Mano que empuja con pliegues en la base de los dedos y el pulgar, luz en el talón de la palma')
def push(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(b,'M26 30L31 31L26 32Z M36 26L40 25L40 27Z M45 29L48 28L48 30Z M38 42Q45 50 42 57Q43 50 38 42Z M46 46L54 46Q52 49 46 46Z M61 73Q66 76 63 86Z')
    z+=P(l,'M27 78Q41 81 52 68Q46 81 27 78Z M43 63Q49 51 51 57L48 59Z M49 39Q54 34 54 39Z')
    return a+T(z,mirror=i>=233)

@change(751,768,'Mano de presentación en escorzo con pulgar separado, cuatro puntas a distinta profundidad y muñeca apoyada en la bocamanga')
@change(841,858,'Encogimiento de hombros con el talón de las palmas sobre los puños y dedos en escorzo')
def openpalms(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    palm=P(e,'M80 61Q81 56 77 54Q72 50 73 47Q74 45 78 48L82 49Q86 48 87 46L92 40Q95 37 95 41Q99 39 98 43Q101 44 97 48Q97 51 92 54Q88 56 89 62Z')
    palm+=P(m,'M81 60Q82 56 78 53Q72 47 76 48Q83 53 90 45L93 41L91 46L97 42L94 48L98 45C96 51 87 52 88 60Z')
    palm+=P(c,'M82 60Q83 55 79 53L75 48Q80 52 84 50L91 47L95 45Q90 50 84 52L95 48Q92 52 87 53L87 60Z')
    palm+=P(b,'M80 53Q84 54 87 52L85 55Z M85 50L89 47L94 43Q91 48 85 50Z')
    palm+=P(l,'M77 50Q79 50 82 52Q77 51 77 50Z M83 56L85 57L84 59Z M84 51L93 46Q90 50 84 51Z')
    palm=T(palm,56.9 if i<769 else 58,50,.837)
    if i<769:
        assert a[-8][1].startswith('M80 60')
        return a[:-8]+palm+a[-3:]
    assert a[-16][1].startswith('M80 66')
    return a[:-16]+both(palm+a[-11:-8])

@change(805,822,'Reverencia con dedos relajados de diferente longitud y palma apoyada, sin uñas sobre las articulaciones')
def bow(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)]
    z=P(e,'M10 85C16 75 28 76 34 80L45 85Q50 90 43 90L38 89Q47 97 35 95Q30 101 24 96Q18 99 15 94Q9 94 10 85Z')
    z+=P(c,'M11 86C18 76 26 78 34 81L45 86Q48 90 40 88L32 84L40 92Q42 95 34 93L26 86L33 94Q34 98 26 95L19 87L23 94Q20 97 17 93L14 89Q11 94 11 86Z')
    z+=P(l,'M13 85Q21 76 32 82Q21 81 13 85Z M20 86L24 89L24 91Z M30 85L37 91L34 90Z')
    assert a[-12][1].startswith('M3 83')
    return a[:-12]+both(a[-12:-9]+z)


@change(3750,3750,'Palmera con frondas, cocos y tronco curvo dentro del disco de las islas Cocos')
def cocos(i,k,a):
    return a[:3]+P('844021','M15 43Q21 39 19 30L21 30Q24 38 20 42L24 44Z')+P('00663E','M20 31Q14 31 11 38Q11 31 16 30Q12 29 10 31Q13 26 19 29Q15 23 12 27Q16 22 20 28Q24 22 27 26Q24 25 22 29Q29 26 30 32Q26 29 22 31Q27 32 27 38Q24 32 21 32L18 37Z')+D('874226',19,32,1.3)+D('874226',21.5,32,1.3)+a[5:]

@change(3771,3771,'Corona insular con perlas, rubíes y arco central en la palmera')
@change(3823,3823,'Corona insular con perlas, rubíes y arco central en la palmera')
def crown(i,k,a):
    z=a[:22]
    base=lambda z:T(z,73,50,.534)
    z+=base(P('923142','M30 59Q34 51 49 58Q66 51 71 59L66 74H34Z')+P('FFC33B','M29 61Q33 49 47 57L50 49L53 57Q68 49 72 61L67 72H33Z')+P('A92338','M34 61Q35 55 46 60L46 66L35 65Z M54 60Q65 55 67 61L65 65L54 66Z')+P('E09118','M33 69Q51 72 68 69L66 75L34 75Z')+P('FFE388','M33 68Q50 70 68 68V71H33Z M48 49V45H45V42H48V39H52V42H55V45H52V49Z'))
    for x,y in [(33,57),(40,55),(46,57),(53,57),(60,55),(67,57),(50,52),(50,61)]:
        z+=base(D('FFFFFF',x,y,1.65))
    for x,c in [(39,'E43039'),(50,'224597'),(61,'E43039')]:z+=base(D(c,x,71,2))
    return z

@change(3803,3803,'Caña de azúcar con nudos separados y radios definidos bajo las flores de lis')
def cane(i,k,a):
    return a[:10]+P('0A8E56','M10 77Q44 67 88 43Q79 55 60 59Q80 52 92 56Q70 59 64 64L85 64Q72 71 53 67L14 80Z')+P('A0D23A','M10 78L79 48L13 79Z M15 78L82 57L13 80Z')+P('6B412C','M22 72L25 79L23 80L20 73Z M30 70L32 75L30 76L27 71Z')+a[13:]+D('FFCB30',50,61,11.4)+D('FFE572',48,58,8.5)

@change(3849,3849,'Sombrero mokorotlo con asa perforada, banda decorada y ala curva')
def lesotho(i,k,a):
    z=P('171924','M47 48C37 31 63 31 53 48L66 58Q50 66 34 58Z M50 46Q56 38 50 38Q44 38 50 46Z')
    z+=P('FFFFFF','M37 57Q50 63 63 57L62 56Q50 61 38 56Z M41 54Q50 58 59 54Q51 56 41 54Z')
    for x in range(42,59,4):z+=D('FFFFFF',x,58-abs(50-x)*.15,.64)
    return a[:4]+z

@change(3897,3897,'Buque dorado con casco, aparejo, velas y crestas de olas finas')
def ship(i,k,a):
    return a+P('A15B0F','M40 66L84 64Q75 75 54 74Z M45 62V35H46V63Z M61 65V23H62V64Z M78 62V30H79V61Z')+P('FFD745','M39 64Q60 69 88 61L84 65Q63 71 42 67Z M51 69L75 68Q62 73 51 69Z')+P('FFF9D1','M36 77Q44 72 54 75T71 76T93 74Q83 81 70 78Q50 76 36 77Z')

@change(3968,3968,'Águila de Zambia con alas abiertas, plumas primarias, cola y garras')
def eagle(i,k,a):
    z=P('FF872A','M73 33Q66 33 51 24L57 31L53 30L63 37L68 38L62 43L68 42L66 46L74 41L81 42L79 37Q87 34 94 21L87 26L89 22L81 29L83 25L74 33L71 30L67 31Z')
    z+=P('6A3A29','M54 26L70 36L59 32L65 34Z M76 35L91 24L84 31Z M73 38L65 43L70 38Z M75 38L81 44L76 42Z M71 31L68 31L72 33Z')
    z+=P('FFD266','M57 28L69 34L64 33Z M76 34L87 27L80 33Z M71 35L74 36L68 40Z')
    return a[:5]+z

