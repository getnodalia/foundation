# SPDX-License-Identifier: OFL-1.1
"""Nodalia 0.999 — silhouettes, connected contours and details in 100 em."""
from repairs import (P,B,T,L,D,S,both,loop,star,sparkle,shade,mix,snow,cream,ink,pearl,
    steel,shadow,navy,gold,yellow,amber,coral,wine,red,walnut,tan,pine,leaf,sea,blue,
    plum,teal,mist,skins,tones,sin,cos,pi,rows)
from scene_symbols import label
from art import orb
designs={}
names={}
def add(k,title,layers):
    assert k not in designs and layers
    designs[k]=layers
    names[k]=title

def many(items):return sum(items,[])
dark='392436';rose='FE809B';ice='91DBED';blush='FBA28F';brown='994425';sky='4BB9E1'
def ray(c,w,x,y,r,R,t):
    t=t*pi/180
    return L(c,w,(x+r*sin(t),y-r*cos(t)),(x+R*sin(t),y-R*cos(t)))
def ring(c,x,y,r,w):return loop(c,x,y,r,r,r-w,r-w)
def gleam(c,x,y):return T(D(c,50,50,6,2.4),x,y,1,-29)

# Two different masks. Hair follows the crown. The nose projects in profile.
a=both(P(walnut,'M18 37Q4 19 14 2Q20 17 34 19Z')+P(cream,'M19 30Q11 19 14 3Q19 17 27 21Z'))
a+=B(dark,9,15,82,76,29)+P(wine,'M13 44Q14 19 50 20Q86 19 87 44L78 80Q69 97 50 97Q31 97 22 80Z')+P('E43A34','M14 39Q50 10 86 39L78 65Q70 90 50 93Q29 88 22 66Z')
a+=both(D(dark,22,25,11)+D(dark,36,19,12)+D(walnut,28,21,6,3)+P(coral,'M14 40Q26 26 44 38Q21 39 15 54Z')+D(yellow,32,49,10,9)+D(dark,34,49,5,7)+D(snow,32,47,2)+P(dark,'M14 30L45 42L44 50Q18 47 14 30Z'))
a+=D(wine,50,57,13,9)+D(coral,50,54,10,7)+S(dark,(44,58,3,2),(56,58,3,2))+P(dark,'M22 69Q51 62 78 69Q73 91 50 88Q27 90 22 69Z')+P(rose,'M39 85Q50 75 61 85Q50 89 39 85Z')
a+=both(P(cream,'M29 79L26 58Q31 69 38 72Z M40 68H48L44 76Z')+P(dark,'M21 71L10 75L18 60L15 53Z'))+D(dark,50,15,11)
add('👹','Ogro',a)
a=P(walnut,'M14 22L37 4L69 14L74 43L63 88L41 95L9 70Z')+P(wine,'M13 54Q8 15 44 16Q70 15 74 40L70 79Q65 97 45 93L21 80Z')+P('EF3E32','M17 49Q12 16 52 21L70 40V73Q56 93 38 83Z')+D(coral,18,55,11,14)+D(wine,18,55,6,9)
a+=P(navy,'M26 21L33 4L54 3L64 22Z')+B(shadow,26,16,38,7,3)+B(yellow,42,6,9,13,2)
a+=S(cream,(36,44,10,7),(61,39,7,6))+S(dark,(40,44,4),(64,40,4))+P(dark,'M17 26Q28 36 48 36L48 44Q27 44 17 26ZM54 40L70 24L71 31L55 45Z')
a+=P(dark,'M28 66Q32 55 49 59Q57 55 68 65L74 62Q71 77 51 65Q28 79 21 65Z')+P(wine,'M44 48L90 32Q102 36 93 47L56 61Q41 66 44 48Z')+P(coral,'M45 47L89 32Q98 32 94 41L53 55Q44 58 45 47Z')+L('FF9778',3,(53,47),(87,35))+P(cream,'M40 77Q54 69 63 77Z')+P(dark,'M35 86L66 82L58 96L49 91L43 98Z')
add('👺','Tengu',a)
a=P('A7B3CF','M6 48Q0 21 14 27L23 38C24 -8 75 -9 77 38L88 26Q102 19 94 49L81 64L85 93L66 84L51 96L34 85L15 95L19 64Z')
a+=P('F7F9FF','M10 44Q5 21 20 40L26 46Q25 7 52 7Q75 8 74 47L89 30Q99 41 77 62L80 85L65 77L50 90L36 79L19 87L23 62Z')
a+=D(dark,39,37,8,10)+D(dark,64,32,10,13)+S(snow,(37,34,3),(61,28,4))+P(dark,'M28 53Q51 60 74 47C74 72 35 81 28 53Z')+P(red,'M42 63Q54 58 67 61Q73 87 58 85Q45 85 42 63Z')+P(wine,'M54 63H58L57 75Z')+D(rose,62,77,4,2)
add('👻','Fantasma',a)
kiss=P('B51749','M3 47Q19 38 30 25Q38 17 50 29Q62 17 70 25Q81 38 97 47Q76 81 50 81Q24 81 3 47Z')
kiss+=P(red,'M4 47Q28 12 49 30Q67 14 96 47L76 45Q50 55 24 45Z')+P('E42B52','M10 50Q50 65 90 50Q68 77 48 77Q27 77 10 50Z')
kiss+=P('FE99A6','M20 40Q29 27 41 30L28 36ZM25 61Q43 69 66 65Q47 75 32 68Z')
add('💋','Marca de beso',T(kiss+P(cream,'M12 47L29 45L51 49L69 45L87 47L54 53H41Z M32 48L30 38L35 46ZM57 52L61 62L60 51Z'),50,50,.99,-20))
add('👄','Boca',kiss+P(dark,'M8 47Q20 50 34 42Q48 45 67 42L91 47Q64 66 34 58Z')+P(snow,'M23 45Q50 42 77 45L72 51H28Z')+P(rose,'M35 56Q51 52 66 56Q50 61 35 56Z'))
add('🫦','Labio mordido',kiss+P(dark,'M7 47Q28 39 54 43L92 49Q65 80 7 47Z')+P(cream,'M20 45Q39 38 73 44L70 58Q65 65 54 59L51 50L26 51Z')+P('F65370','M13 53Q38 66 53 56Q65 60 86 51Q77 76 48 79Q26 78 13 53Z')+P(rose,'M24 64Q41 72 54 63Q48 76 24 64Z')+P(wine,'M53 56L55 66L58 58Z'))

# Limbs retain a tapered wrist/ankle and a single contour at flexion.
def limbs(c):
    from hands import palette
    b,l,n=palette(c)
    muscle=P(b,'M4 71C6 52 21 37 19 24Q16 13 27 8Q39 0 49 9C60 16 59 32 48 36Q43 38 36 34Q33 41 35 53C49 40 68 39 77 57Q89 50 96 64Q99 73 96 81Q49 103 8 80Q3 77 4 71Z')
    muscle+=P(c,'M7 71C10 55 25 36 22 23C18 14 35 3 45 10C55 16 58 26 49 32Q44 36 35 30Q28 39 31 62C49 43 70 42 75 64Q88 52 94 67Q96 70 94 79Q49 99 11 78Q6 76 7 71Z')
    muscle+=P(l,'M12 69C12 61 24 48 26 31Q27 48 12 69Z M37 62C47 49 63 45 69 60Q59 52 37 62Z M23 19Q28 7 42 11Q29 11 23 19Z')
    muscle+=P(b,'M21 71Q44 80 67 65Q52 85 21 71Z M23 24Q28 28 29 19Q29 27 35 25Q34 16 43 18Q38 18 37 23Q44 21 50 27Q44 25 37 27Q44 34 52 27Q46 40 35 29Q27 31 23 24Z M75 59Q79 70 70 76Q76 67 75 59Z')
    leg=P(b,'M54 5Q64 -1 84 17C89 22 72 38 59 47Q56 49 57 53C59 63 49 71 48 82C48 87 54 97 41 97L12 96C2 94 7 86 15 85Q30 81 32 75Q36 61 33 53Q25 47 35 36Z')
    leg+=P(c,'M55 8Q61 2 82 19C86 22 64 41 56 46C52 49 60 51 49 68Q43 80 46 88Q48 95 38 94L12 93Q6 91 17 87Q33 83 35 77C36 67 38 59 35 52C27 44 43 34 55 8Z')
    leg+=P(l,'M58 10Q41 29 34 46Q44 42 56 23Q61 14 70 12Z M40 56Q40 69 36 79Q45 73 46 55Z M14 90L33 84Q26 90 14 90Z')
    leg+=P(b,'M36 50Q45 53 49 48Q45 56 36 50Z M46 46Q61 33 67 26Q54 44 46 46Z M33 81Q38 86 43 82Q40 90 33 81Z')
    foot=P(b,'M15 33C16 9 87 1 85 35C85 53 73 59 72 77C71 106 28 103 29 77Q31 62 22 54Q14 46 15 33Z')
    foot+=P(c,'M18 33C19 13 85 5 82 35C82 52 70 59 69 77C67 102 30 98 32 76C35 53 16 54 18 33Z')
    foot+=P(l,'M23 39Q27 23 63 29Q58 39 23 39Z M36 78C36 64 65 61 64 78C63 94 37 92 36 78Z')
    foot+=P(b,'M28 43Q47 47 73 37C64 44 61 55 64 62Q57 54 60 46Q44 50 28 43Z M33 53Q38 60 49 62Q37 63 33 53Z')
    for x,y,r in [(19,26,5.9),(29,19,6.6),(42,14,7.6),(56,12,8.2),(75,15,11)]:
        foot+=T(P(b,'M37 50C32 26 66 29 63 50Q62 64 50 66Q39 66 37 50Z')+P(c,'M39 50C35 29 64 31 61 50Q60 64 50 64Q41 64 39 50Z')+P(l,'M41 49Q41 35 54 38Q45 39 41 49Z'),x,y,r/13,(x-48)*.35)
    return muscle,leg,foot
for tone,c in zip(['',*tones],skins):
    for k,t,a in zip('💪🦵🦶',['Bíceps','Pierna','Pie'],limbs(c)):
        add(k+tone,t,a)

# Seated and standing figures. Join the sole to the ankle on the final layer.
def stride(p,style,c,head):
    running=p=='🏃'
    cane=p=='🦯'
    back='3B4D6B'
    if running:
        from athletics import shoe,glove
        a=L(shade(c),8,(50,39),(69,34),(81,50))+glove(shade(c),81,50,45)
        a+=P(back,'M42 54L55 52L68 74L84 61L90 67L71 85Q64 88 60 81Z')+P(steel,'M68 77L84 65L74 76Z')+shoe(style,89,66,74,False,.81)
        a+=P('526B92','M39 52L55 57L26 69L19 89L9 88L18 60Z')+P('7D9BBC','M21 61L43 53L26 64L16 78Z')
        a+=P(navy,'M29 56L48 48L57 50L65 63L52 70L47 63L34 71Z')+P(pearl,'M30 57L34 56L37 69L34 70Z M56 53L63 63L60 65Z M12 79L22 82L20 87L11 85Z')
        a+=shoe(style,14,90,6,True,.87)
        a+=P(style,'M27 42Q28 25 46 29Q58 35 61 54L39 61Z')+P(mix(style,snow,.52),'M43 32L56 52L43 55L50 51Z')
        a+=T(B(cream,43,43,14,12,1)+P(navy,'M46 46H54L50 53H47L50 48H46Z'),46,48,.85,-17)
        a+=L(c,9,(39,41),(24,53),(10,37))+glove(c,10,36,-32)+L(shade(style,.17),12,(40,40),(34,45))
        a+=head(35,19,.405)+P(style,'M20 14Q35 7 50 14L51 18Q38 12 20 18Z')+B(cream,29,12,6,2,1)
    else:
        a=P(shade(c),'M52 37Q55 29 61 34Q66 44 77 51Q84 59 75 62Q71 62 68 56Q54 46 52 37Z')
        a+=P(back,'M48 53Q49 45 63 51Q64 68 74 74L83 81L76 89Q56 78 54 71Z')
        a+=P(navy,'M75 78Q82 79 85 84L82 91Q81 95 76 94L63 90Q60 86 66 84Q72 85 75 78Z')+P(steel,'M62 88L81 92Q81 96 76 95L64 92Q61 91 62 88Z')
        a+=P('506889','M45 49Q57 44 63 55C62 63 46 70 34 90Q28 90 21 84C31 71 30 65 45 49Z')
        a+=P('759ABB','M46 57Q31 65 27 82Q34 73 46 57Z')
        a+=P(navy,'M24 82Q30 83 35 87L34 94Q22 97 12 94C11 88 20 90 24 82Z')+P(steel,'M12 92Q20 94 35 92V96H15Q11 96 12 92Z')
        a+=P(style,'M37 38Q38 22 54 28C65 32 59 44 65 56Q55 60 39 56Z')+P(mix(style,snow,.36),'M40 36Q43 30 54 32L45 37L43 49Z')
        a+=P(c,'M49 32Q55 32 54 38Q47 54 29 58L26 50Q39 47 43 39Z')+P(shade(style,.18),'M38 43Q47 26 54 35Q58 39 47 50Z')
        if cane:a+=L(navy,5,(30,48),(4,94))+L(pearl,3,(28,53),(4,94))+L(red,4,(11,82),(4,94))+D(navy,4,94,3)
        a+=D(c,26,54,5.5)+D(c,25,50,2.5)+head(47,17,.4)
    return a


# Wheels with transparent gaps between spokes and a visible hand rim.
def wheel(x,y,r):
    a=ring(navy,50,50,24,5)+ring(steel,50,50,19.5,2)
    a+=many(ray(steel,1.8,50,50,0,18,i) for i in range(0,360,45))
    a+=D(shadow,50,50,6)+D(pearl,49,49,3)
    return T(a,x,y,r/24)
def chair(motor):
    a=L(navy,6,(83,16),(70,16),(62,62),(26,62),(18,83),(8,83))+B(steel,5,80,19,6,3)
    a+=B(shadow,24,45,43,16,5)+B(blue,24,44,41,9,4)+P('3D7AD8','M60 12Q62 7 73 12L68 47H54Z')
    a+=L(steel,4,(32,47),(32,34),(59,34))+B(navy,26,29,34,8,4)+D(navy,26,83,10)+D(steel,26,83,5)+D(pearl,25,82,2.5)
    if motor:
        a+=B(shadow,35,56,52,22,6)+B(steel,39,59,39,12,2)+B(yellow,42,61,9,5,1)+L(ink,4,(29,34),(23,19))+D(red,23,19,6)+D(navy,70,76,19)+D(steel,70,76,12)+D(shadow,70,76,8)+D(pearl,70,76,4)
    else:a+=wheel(65,65,29)
    return a
add('🦼','Silla de ruedas eléctrica',chair(True))
add('🦽','Silla de ruedas manual',chair(False))
# Timepieces share the face, but the alarm has two separate bells and a striker.
def dial(x,y,r):
    a=D(navy,x,y,r)+D(cream,x,y,r-2)+D(snow,x,y-1,r-4)
    return a+many(ray(shadow,2.7 if j%3==0 else 1.65,x,y,r-(9 if j%3==0 else 6),r-4,30*j) for j in range(12))
a=both(L(navy,6,(30,78),(22,94))+L(steel,5,(31,32),(17,18))+T(P(wine,'M29 56Q30 24 50 24Q70 24 71 56Z')+P(red,'M31 51Q31 25 50 25Q69 25 69 51Z')+gleam('FFAC89',44,33),21,24,.87,-37))
a+=B(steel,47,10,6,17,2)+B(navy,41,9,18,6,3)+D(wine,50,56,39)+D(red,50,54,39)+dial(50,54,32)+L(navy,5,(38,45),(50,54),(65,38))+L(red,2,(50,54),(50,74))+D(coral,50,54,4)
add('⏰','Despertador',a)
a=B(shadow,43,8,14,13,2)+B(steel,38,3,24,9,3)+T(B(coral,43,44,15,12,2),80,20,1,39)+D(steel,50,55,41)+dial(50,55,37)
a+=P(coral,'M50 55V29Q76 29 76 55Z')+L(navy,4,(50,55),(69,38))+D(navy,50,55,5)+D(cream,50,55,2)
add('⏱','Cronómetro',a)
add('⏲','Temporizador',D(steel,50,52,44)+dial(50,50,40)+P(coral,'M50 50V17Q83 18 83 50Z')+D(shadow,50,50,14)+T(B(navy,43,18,14,49,6)+B(pearl,47,22,4,34,2),50,50,1,52))
# Map silhouettes have distinct seas and landmasses, even at 16 ppem.
for k,title,d in [
('🌍','Europa y África','M21 25L32 14L43 9L55 8L49 18L56 22L65 14L77 17L85 28L77 37L62 32L58 43L46 36L29 37L34 31L43 30L45 22L37 28L30 26L26 35Z M30 40L42 39L53 47L60 46L66 56L75 54L62 66L61 75L51 85L46 77L44 65L29 62L22 54Z M65 44L74 40L84 47L73 52Z M71 70L75 65L72 77L68 80Z'),
('🌎','América','M12 32L23 19L37 11L48 13L46 22L53 22L57 29L44 38L39 49L30 44L35 51L43 53L41 57L31 52L22 40L23 32Z M49 11L65 10L63 19L55 23Z M42 55L50 51L63 55L66 59L73 60L67 71L61 73L56 82L58 89L51 86L48 72L41 67Z M42 46L52 49L55 52L44 50Z'),
('🌏','Asia y Oceanía','M12 36L25 17L44 8L62 10L78 21L83 31L73 26L63 29L68 37L55 48L52 53L43 46L42 58L36 51L30 44L23 55L17 48Z M33 58L44 61L51 58L57 64L69 62L76 69L59 66L44 67Z M51 73L62 68L67 72L70 68L76 78L68 85L57 81L48 84Z M70 35L74 32L70 45L63 48Z M81 70L84 68L83 74L78 77Z')]:
    a=D('2052A3',50,50,46)+D('258BE0',49,48,44)+D('47A4E8',45,42,37)+P('186950',d)+T(P('69BB52',d),50,48)+gleam('B9F4F4',26,22)+P('A1E5F4','M32 86Q55 92 69 85Q54 96 32 86Z')
    add(k,title,a)


# Mixed materials. Preserve real openings in the shackle and the handle of a key.
def lock(opened=False):
    if opened:
        a=P(navy,'M15 52V27C15 -2 73 -6 73 25V32H57V26C57 11 31 12 31 28V52Z')+P(steel,'M17 51V27C17 0 71 0 71 25V30H60V26C60 8 28 8 28 27V51Z')+P(pearl,'M20 42V24Q22 9 42 9Q24 14 24 28V42Z')
    else:
        a=P(navy,'M19 54V34C19 -6 81 -6 81 34V54H65V32C65 13 35 13 35 33V54Z')+P(steel,'M21 53V34C21 -2 79 -2 79 34V53H67V32C67 10 33 10 33 33V53Z')+P(pearl,'M24 42V32Q25 12 46 10Q28 17 28 34V42Z')
    if opened:a=T(a,43,46,.93,-15)
    return a+B(brown,9,42,82,52,10)+B(amber,10,40,80,50,9)+B(yellow,10,40,74,45,9)+B(cream,16,44,58,4,2)+P(navy,'M46 66C32 55 48 45 56 53Q64 61 54 67L58 79H42Z')+D(shadow,48,57,3)
def key(old):
    a=ring(walnut,50,25,22,10)+ring(yellow,50,24,20,7)+P(amber,'M43 40H57V64H72V88H63V82H56V95H43Z')+B(yellow,44,41,9,52,3)+B(yellow,52,65,17,9,2)+B(cream,46,43,3,44,1)+gleam(cream,40,10)
    if old:
        a=ring(walnut,38,25,16,6)+ring(walnut,62,25,16,6)+ring(tan,50,15,14,5)+ring(tan,38,23,15,5)+ring(tan,62,23,15,5)+B(walnut,43,33,14,62,5)+B(tan,45,33,9,59,3)+B(cream,46,44,3,37,1)+P(tan,'M54 68H75V76H68V82H75V90H55Z')+B(walnut,37,38,26,8,2)+B(amber,37,38,26,4,2)
    return T(a,50,50,1.08,43)
add('🔐','Candado con llave',T(lock(),38,47,.80)+T(key(False),72,67,.67))
add('🔓','Candado abierto',lock(True))
add('🔒','Candado cerrado',lock())
add('🔑','Llave',key(False))
add('🗝','Llave antigua',key(True))
pen=T(B(navy,40,7,20,58,6)+B(blue,43,9,13,51,4)+B(yellow,40,21,20,6,1)+P(amber,'M41 62H59L63 76L50 95L37 76Z')+P(cream,'M42 63H49L47 85L39 76Z')+D(navy,50,76,3)+B(navy,49,76,2,18,1),50,50,1.05,38)
add('🔏','Candado y pluma',T(lock(),38,49,.81)+T(pen,70,62,.85))
add('🖋','Pluma estilográfica',pen)
add('📏','Regla',T(B(tan,4,34,92,32,3)+B(yellow,4,33,92,29,3)+B(cream,8,56,84,3,1)+many(B(walnut,x,33,2.4,16 if i%4==0 else 8,1) for i,x in enumerate(range(9,94,5)))+D(tan,88,54,4)+D(cream,87,53,2),50,50,1.11,-43))
add('🖍','Cera de color',T(P(wine,'M36 23L45 4H55L64 23V91Q61 97 36 94Z')+P(coral,'M37 24L46 4H53L60 23V91H37Z')+B(red,36,22,28,51,2)+B(wine,36,25,28,5,1)+B(wine,36,65,28,5,1)+B(rose,39,33,6,27,3)+D(cream,52,47,7,11)+D(red,52,47,4,7),50,50,1.1,39))
add('🪡','Aguja de coser',T(P(shadow,'M43 18Q44 3 50 3Q58 3 57 19L50 98Z')+P(pearl,'M44 21Q45 7 50 6L50 88Z')+D(navy,50,16,3,9)+P(coral,'M50 12C90 4 89 65 71 49C63 41 80 41 76 31Q72 14 50 18Z M48 13Q13 4 17 33C22 66 8 51 9 71Q11 85 29 86Q7 76 18 63Q27 57 22 31Q20 11 48 18Z'),50,50,.99,32))
add('🧷','Imperdible',T(P(steel,'M34 79C25 55 22 14 39 10H63V16H40Q25 23 40 77Z')+P(shadow,'M46 79L69 13L69 31L51 84Z')+ring(navy,42,82,13,6)+ring(steel,42,81,12,4)+B(navy,43,7,33,21,7)+B(steel,43,5,33,18,7)+B(pearl,48,8,22,5,2)+P(navy,'M60 25L71 15L70 30Z'),50,50,1.05,30))
add('🪝','Gancho',ring(navy,60,17,14,6)+ring(steel,59,16,13,5)+P(navy,'M54 25H66L82 57C96 99 23 114 14 65L14 44L35 59H26C28 95 82 85 68 59Z')+P(steel,'M55 25H63L78 57C90 93 23 109 16 65L16 49L29 58L23 57C26 99 86 83 70 57Z')+P(pearl,'M17 55Q17 87 49 89Q21 83 20 57ZM60 32Q84 65 73 68Z')+B(amber,49,24,21,9,2)+B(yellow,50,24,18,4,1))
# Sewing, crafts and toys
a=B(walnut,26,8,48,85,6)+B(tan,17,10,66,79,6)+B(walnut,16,77,68,16,7)+B(tan,17,77,66,10,5)+D(walnut,50,12,34,9)+D(tan,50,10,33,8)+D(walnut,50,9,14,4)+B(wine,20,20,60,58,6)+B(red,20,19,55,55,6)
for i in range(5):a+=L(rose,3,(23,25+9*i),(72,32+9*i))
add('🧵','Bobina de hilo',a+P(wine,'M22 24L77 50V57L22 30Z')+L(coral,3,(22,24),(76,51))+P(red,'M72 54C99 58 73 83 98 88Q77 93 82 70Q83 59 72 60Z'))
a=D(wine,47,45,41)+D(red,45,42,38)+D(coral,41,38,32)
for t in (-10,70,140):
    a+=T(P(wine,'M12 38Q48 3 82 34Q47 15 13 45Z M10 48Q40 15 84 42Q37 27 11 55Z M14 57Q41 29 84 51Q45 40 17 63Z')+P(rose,'M22 29Q49 8 76 29Q54 16 22 29ZM22 39Q50 17 78 39Q53 25 22 39Z'),47,45,.95,t)
add('🧶','Ovillo de lana',a+P(red,'M68 63C75 87 99 55 98 81C93 99 49 80 37 97Q36 84 84 82Q98 78 85 76C70 82 65 70 65 68Z'))
a=B(wine,25,32,54,44,5)+P(red,'M16 49H27V96H7V70Z M62 52H79L90 91H70Z')+P(blue,'M15 75H27V94H8Z M66 74H83L90 94H71Z')+P(sea,'M61 49V12L68 20L83 5L81 24L96 34L91 48L78 41L77 58Z')+P(rose,'M60 24L50 24L59 29L46 38L62 40Z')+D(snow,73,30,6)+D(dark,74,30,3)+P(yellow,'M13 46L4 33L6 19L12 31L17 23L18 44Z')
for y,c in [(41,plum),(51,yellow),(61,sea),(71,rose)]:
    a+=P(c,f'M15 {y}h62v13l-9 -5l-8 5l-9 -5l-8 5l-9 -5l-8 5l-8 -5l-6 4Z')
add('🪅','Piñata',a)
a=B(steel,21,5,58,90,6)+B(cream,22,4,55,86,5)+both(D(red,30,15,4)+P(dark,'M26 21L30 15L34 21Z'))
a+=P(plum,'M29 42L25 25Q36 19 43 29L53 15L60 30L72 25L71 45Z')+P(red,'M30 42L25 25Q46 21 47 43L53 17L61 43Z')+S(yellow,(25,25,4),(53,18,4),(72,25,4))+D(navy,50,51,21)+D(snow,50,51,19)+S(dark,(43,47,3),(57,47,3))+D(coral,50,53,4)+P(wine,'M39 56Q48 66 61 56Q49 76 39 56Z')+P(plum,'M49 73L33 66V80L50 75L67 80V66Z')+D(yellow,50,73,4)
add('🃏','Comodín',a)
add('🎴','Cartas de flores',B(wine,17,3,66,94,5)+B(red,20,6,60,87,3)+D(cream,50,32,21)+P(navy,'M20 73L59 35L80 49V93H20Z')+P('61668A','M21 71L57 37L43 67Z')+P(snow,'M25 51L44 45L63 25L58 42L76 45L54 50L44 61L42 51Z')+D(wine,51,46,2)+P(yellow,'M21 53L40 46L36 51Z'))


# Music and studio hardware
def panel():
    return B(navy,5,12,90,77,10)+B(shadow,6,11,88,72,9)+B('596C8A',9,14,81,66,8)+both(D(pearl,13,19,2)+D(steel,13,75,2))
a=panel()
for x,y,c in [(27,35,coral),(50,57,ice),(73,43,yellow)]:
    a+=B(ink,x-3,23,6,50,3)+many(B(steel,x-9,h,4,1.8,.7) for h in range(25,74,7))+B(navy,x-8,y-7,16,19,4)+B(c,x-8,y-8,16,15,3)+B(snow,x-6,y-2,12,3,1)
add('🎚','Deslizadores',a)
a=panel()
for x,y,t,c in [(32,32,28,ice),(68,32,79,coral),(32,64,-50,yellow),(68,64,7,ice)]:
    a+=D(ink,x,y,14)+D(navy,x,y-2,11)+D(steel,x-1,y-3,9)+ray(c,4,x,y-2,2,11,t)+D(pearl,x-3,y-5,2)
add('🎛','Mandos de control',a)
a=D(navy,50,78,43,13)+B(wine,7,35,86,44,2)+B(red,9,37,77,41,2)
for i in range(4):
    x=11+i*20
    a+=L(yellow,3,(x,39),(x+10,80),(x+20,39))+D(cream,x+10,80,3)
a+=P(navy,'M7 72Q50 88 93 72V79Q50 96 7 79Z')+D(navy,50,39,44,15)+D(amber,50,37,44,14)+D(cream,50,35,41,12)+D(snow,50,34,32,9)
a+=both(L(walnut,5,(6,7),(48,41))+L('E6A25B',3,(7,6),(44,35))+D(tan,47,39,5)+D(yellow,46,38,3))
add('🥁','Tambor',a)
a=P(walnut,'M22 37H78L63 59L76 89Q50 99 24 89L37 59Z')+P(tan,'M25 42H67L57 59L67 90H30L42 57Z')+B(navy,29,79,43,9,2)+B(amber,29,82,42,3,1)+B(red,33,56,35,7,2)+P(brown,'M10 19Q50 34 90 19Q88 54 50 58Q12 54 10 19Z')
a+=many(L(yellow,3,(x,23),(x+8,45+7*sin((x-15)/65*pi)),(x+16,23)) for x in range(16,79,17))
a+=D(navy,50,21,41,15)+D(tan,50,18,41,14)+D(cream,50,16,38,12)+D(snow,47,14,31,8)
add('🪘','Tambor largo',a)
a=B(navy,14,8,72,83,4)+B(steel,16,6,68,82,4)+B(shadow,21,11,58,72,3)
for y in [28,63]:
    a+=B(navy,22,y-13,56,27,3)+P(ice,f'M24 {y-11}h52v22H24Z')+P(pearl,f'M24 {y+10}l18 -15l12 10l10 -6l12 11Z')+D(cream,64,y-5,4)
for x in [17,78]:
    a+=many(B(snow,x,y,5,6,1) for y in range(11,83,10))
add('🎞','Fotogramas',T(a,50,50,1,-14))
a=B(navy,10,9,61,83,9)+B(red,11,7,58,80,8)+B(wine,16,19,48,38,4)+B(cream,18,21,44,32,3)+L(navy,5,(68,59),(86,53),(86,23))+D(wine,86,21,10)+D(coral,86,19,9)+D(cream,83,16,3)
a+=many(P(red,f'M{x} 27h12v5l-6 15h-5l7-15h-8Z') for x in [20,35,50])+B(wine,20,63,40,13,4)+B(navy,22,65,36,6,2)+B(yellow,28,70,23,4,1)+many(D(yellow,x,13,2.4) for x in range(20,66,10))
add('🎰','Tragaperras',a)
a=P(walnut,'M17 91Q15 77 30 68H70Q85 77 83 91Z')+D(yellow,50,74,30,7)+D('5A36A4',50,41,37)+D(plum,48,39,34)+D('857BE0',49,37,31)+P('75CEF0','M20 49Q41 62 62 46Q75 34 80 37Q75 67 52 69Q30 69 20 49Z')+P('EAD9FF','M22 34Q25 12 51 12Q34 16 31 33Z')+sparkle(59,34,15)+sparkle(31,53,7)+sparkle(83,15,11)+B(tan,18,82,64,6,3)
add('🔮','Bola de cristal',a)
# Sport. Contrasting net and stitching stay legible on a white page.
a=L(navy,8,(9,86),(46,49))+L(steel,4,(18,75),(46,49))+T(D(navy,50,50,27,35)+D(blue,50,50,25,33)+D(pearl,50,50,20,28)+many(L(steel,1.7,(x,30),(x,70)) for x in (38,46,54,62))+many(L(steel,1.7,(34,y),(66,y)) for y in (35,43,51,59,67)),60,38,1,39)
a+=T(P(steel,'M30 30Q50 23 70 30L58 65H42Z')+P(snow,'M33 31Q50 27 67 31L56 61H44Z')+P(steel,'M40 30L47 59L44 31ZM54 59L60 30L56 31Z')+D(navy,50,63,10)+B(red,40,57,20,6,2),75,71,.94,26)
add('🏸','Bádminton',a)
a=T(B(walnut,41,55,18,43,4)+B(tan,42,55,13,41,3)+B(cream,45,68,4,25,2)+D(navy,50,36,32,34)+D('EDAB65',50,34,32,34)+D(wine,50,33,31,32)+D(red,50,31,29,29)+P('FE8680','M25 30Q27 8 52 7Q34 13 32 30Z')+B(cream,39,60,22,6,1),44,48,1,39)
add('🏓','Tenis de mesa',a+D(shadow,80,78,15)+D(pearl,80,76,15)+D(snow,78,74,12)+D(cream,75,71,4))
# A single diamond and two spars give the kite its own flight direction.
a=P(navy,'M8 33L48 4L83 38L39 75Z')+P(red,'M11 33L47 7L42 36Z')+P(yellow,'M48 7L79 38L43 36Z')+P(blue,'M12 35L41 37L38 71Z')+P(sea,'M44 38L78 40L40 71Z')+P(navy,'M37 73C36 91 53 89 65 84Q85 76 90 96Q90 73 64 79Q41 91 41 71Z')+P(coral,'M47 76L57 94L44 95L56 77Z M68 73L79 89H67L79 69Z')
add('🪁','Cometa',a)
# Craft papers and festival dolls
a=T(B(tan,7,19,86,62,7)+B(yellow,8,18,84,59,6)+B(cream,13,23,74,49,4)+B(amber,17,28,43,9,2)+B(tan,18,58,39,5,1)+many(B(walnut,18+i*5,42,2+i%2,12,1) for i in range(8))+many(B(tan,64,y,2,4,1) for y in range(25,70,7))+star(red,76,47,10,5,.53),50,50,1,-23)
add('🎫','Billete',a)
a=B(navy,3,82,94,11,3)+B(wine,5,82,90,6,2)+B(amber,6,80,88,4,1)
for x,c,s in [(27,blue,1),(73,red,-1)]:
    figure=P(navy,'M26 42H74L97 82H3Z')+P(c,'M28 42H72L95 78H5Z')+P(cream,'M23 51L50 68L76 51L52 76Z')+D(dark,50,33,27,26)+D(cream,50,36,21,20)+P(dark,'M28 34Q36 9 56 13Q69 17 74 31Q57 31 49 23Q44 31 28 34Z')+S(dark,(41,37,3,3),(59,37,3,3))+D(coral,50,46,5,2)
    if s==1:figure+=B(navy,40,-4,20,22,4)+B(yellow,33,9,34,6,1)+B(tan,45,55,10,22,2)
    else:figure+=P(yellow,'M33 12L29 -1L44 6L50 -5L56 6L70 -1L66 13Z M30 65Q50 50 71 65L50 79Z')+D(red,50,65,5)
    a+=T(figure,x,57,.64)
add('🎎','Muñecos de Hinamatsuri',a)


# Office, print and retail. Give thin subjects a fuller silhouette.
a=B(walnut,6,9,88,82,6)+B(tan,8,8,84,80,5)+B(cream,14,16,72,64,3)
for j,(c,count) in enumerate([(red,2),(sea,3),(amber,1),(leaf,4)]):
    y=24+16*j
    a+=B(walnut,14,y-2,72,4,1)+B(pearl,15,y-2,70,1.5,.7)
    for i in range(5):
        x=17+i*11+(13 if i>=count else 0)
        a+=B(shade(c),x,y-7,10,14,4)+B(c,x,y-7,8,12,4)+B(cream,x+1,y-5,3,5,1.5)
add('🧮','Ábaco',a)
a=B(shadow,8,17,85,70,5)+B(steel,7,15,81,69,4)+B(pearl,6,13,75,68,4)+B(snow,10,16,67,61,2)+B(navy,14,20,58,10,1)+B(cream,18,24,46,2,1)+B(blue,14,35,27,21,2)+P(ice,'M14 54L24 42L31 48L36 42L41 54Z')+D(yellow,34,40,3)
a+=many(B(shadow,46,y,w,3,1) for y,w in [(35,26),(41,26),(47,26),(53,18)])+many(B(steel,x,y,26,2,1) for x in (14,46) for y in range(60,75,5))+B(navy,84,23,3,51,1)
add('📰','Periódico',T(a,50,50,1,-7))
a=P(steel,'M15 5L22 11L29 5L36 11L43 5L50 11L57 5L64 11L71 5L78 11L85 5V95L78 89L71 95L64 89L57 95L50 89L43 95L36 89L29 95L22 89L15 95Z')
a+=P(snow,'M18 11L29 15L36 10L43 15L50 10L57 15L64 10L71 15L82 11V88L72 85L64 90L57 85L50 90L43 85L36 90L29 85L18 88Z')
a+=B(teal,25,21,49,7,1)+many(B(steel,x,y,w,3,1) for y in range(35,57,9) for x,w in [(25,25),(60,14)])+B(navy,24,61,51,3,1)+many(B(navy,26+i*4,69,1.3+i%2,11,0) for i in range(12))
add('🧾','Recibo',T(a,50,50,1,-9))
a=P(tan,'M7 39L25 12L77 13L93 44L91 86H7Z')+B(walnut,11,38,77,39,4)
for i,c in enumerate([blue,yellow,coral]):
    y=21+i*12
    a+=B(c,14,y+6,72,23,4)+B(c,18+i*20,y,20,10,3)+B(cream,18,y+10,63,12,2)
a+=B(navy,6,58,87,31,5)+B(shadow,8,57,82,27,4)+B(steel,27,64,46,15,2)+B(cream,31,67,38,9,1)+B(navy,40,70,20,2,1)
add('🗃','Archivador',a)
a=B(navy,4,19,92,62,7)+B(pearl,5,17,90,60,6)+B(blue,5,17,90,13,4)+B(snow,12,34,34,35,4)+D(tan,29,45,9)+P(sea,'M16 65Q16 52 29 54Q42 52 42 65Z')+B(shadow,51,37,35,6,2)+B(steel,51,49,31,4,1)+B(steel,51,59,19,4,1)+S(cream,(13,23,3),(22,23,3),(31,23,3))+D(yellow,83,64,7)+star(walnut,83,64,5,5)
add('🪪','Identificación',a)
add('📇','Fichero de contactos',B(navy,7,62,86,20,7)+B(shadow,17,16,66,59,5)+B(pearl,20,13,60,47,5)+B(sea,24,9,21,9,2)+T(a[:8],50,49,.86)+both(B(navy,26,61,10,21,4)+B(steel,28,61,5,19,2))+B(steel,12,84,76,6,2))
a=B(shadow,5,19,90,62,6)+B(pearl,6,18,87,58,5)+P(steel,'M9 22L50 49L90 22L55 52L91 72L50 56L9 73L45 51Z')+P(snow,'M7 20L50 51L93 20Z')+D(blue,50,49,22)+ring(snow,50,49,15,3)+ring(snow,50,49,8,3)+B(blue,52,54,16,8,2)+L(snow,3,(57,42),(57,54),(62,54),(64,50))
add('📧','Correo electrónico',a)
add('📛','Placa de identificación',P(wine,'M13 44Q14 23 32 19Q50 -6 68 19Q86 22 87 43Q107 64 84 78Q79 99 53 89Q29 98 18 82Q-6 69 13 44Z')+P(red,'M14 44Q17 24 33 21Q50 0 67 21Q86 24 85 43Q104 63 81 76Q76 95 52 84Q26 94 20 77Q0 68 14 44Z')+D('FF7E73',49,24,8)+D(wine,49,24,4)+B(wine,13,35,74,35,6)+B(snow,14,34,72,32,5)+B(pearl,22,56,56,3,1))
a=B(wine,22,10,56,80,7)+B(red,24,10,50,76,5)+B(coral,26,14,9,62,3)+B(wine,16,10,68,11,4)+B(red,15,8,69,8,4)+B(wine,26,25,46,14,3)+B(navy,30,27,38,8,2)+B(cream,32,45,34,20,2)+P(tan,'M32 46L49 55L66 46L49 59Z')+B(navy,16,84,68,11,3)+B(shadow,17,84,65,5,1)
add('📮','Buzón de correos',a)
for raised in (False,True):
    a=B(walnut,43,56,14,40,2)+B(tan,43,56,7,37,1)+P(navy,'M7 69V34Q7 17 25 17H74Q92 17 92 37V69Z')+P(blue,'M23 18H73Q90 18 90 38V65H23Z')+P(ink,'M9 64V38Q9 21 29 21Q48 21 48 38V64Z')
    if raised:
        a+=B(snow,11,41,34,23,2)+L(red,2.4,(12,43),(28,54),(44,43))+B(wine,59,7,5,41,2)+B(red,59,5,24,15,2)
    else:a+=B(wine,60,45,34,5,2)+B(red,82,32,14,17,2)
    a+=D(wine,61,48,7)+D(coral,61,47,5)+P(steel,'M7 65H49L42 78H1Z')+P(ice,'M8 65H46L39 73H5Z')
    add('📬' if raised else '📭','Buzón con carta' if raised else 'Buzón vacío',a)
a=P(walnut,'M5 38L37 15L93 48L67 90L10 57Z')+P('E3AE61','M5 37L37 14L91 46L66 85L10 55Z')+P(cream,'M14 37L38 20L83 47L64 76L18 51Z')+D(walnut,27,37,6)+D(navy,27,37,3)
a+=P(tan,'M28 34Q0 22 10 10Q19 -1 52 16Q70 28 91 12Q84 36 49 19Q13 4 13 14Q13 23 28 34Z')
a+=many(L(walnut,2+i%2,(44+4*i,34+2.3*i),(35+4*i,49+2.3*i)) for i in range(8))
add('🏷','Etiqueta',a)
a=B(pine,9,12,83,78,8)+B('72BE52',9,10,80,77,7)+many(B('AED378',x,18,2,61,1) for x in range(24,85,15))+many(B('AED378',14,y,70,2,1) for y in range(29,78,16))
a+=L(snow,6,(15,70),(41,49),(55,59),(79,29))+P(snow,'M63 27L85 22L81 44Z')+D(pine,30,31,18)+D(cream,29,30,16)+L(pine,4,(21,20),(29,30),(37,20))+L(pine,3,(29,30),(29,41))+B(pine,20,29,18,3,1)+B(pine,21,35,16,3,1)
add('💹','Cotización del yen',a)
# Glass, chemistry and medical pictograms.
# A round retort with an angled neck and a receiving cup.
a=D(shadow,35,54,31)+D(pearl,35,52,29)+P(sea,'M9 53Q22 45 39 52T62 52Q57 78 35 78Q12 78 9 53Z')+B(steel,26,5,19,28,3)+B(pearl,30,5,11,29,3)+B(tan,23,3,25,11,4)
a+=P(steel,'M48 27Q57 10 68 28L91 60L84 64L61 32L56 35Z')+L(ice,4,(54,27),(61,25),(88,59))+P(shadow,'M69 68H97L93 95H73Z')+P(pearl,'M72 71H94L90 92H76Z')+B(sea,75,81,16,9,1)+S(snow,(22,57,3),(30,63,4),(43,57,3))+gleam(snow,21,38)+D(teal,87,65,3)+B(navy,16,81,39,6,2)+L(navy,4,(20,84),(15,94))+L(navy,4,(51,84),(56,94))
add('⚗','Alambique',a)
a=D(shadow,50,59,46,26)+B(steel,4,42,92,18,2)+D(ice,50,44,46,26)+D(pearl,50,43,44,24)+D(sea,50,44,40,20)+D('92DECC',50,46,39,17)
for x,y,c in [(29,45,pine),(61,39,plum),(75,49,coral),(46,54,leaf),(48,37,sea)]:
    a+=D(c,x,y,6,4)+D(cream,x-2,y-1,2,1.4)
a+=P(snow,'M10 40Q18 20 50 22Q20 28 10 40Z M14 62Q33 74 66 70Q44 80 14 65Z')
add('🧫','Placa de Petri',a)
a=B(navy,14,4,72,92,7)+B('39557F',18,8,64,84,5)+P(blue,'M23 74Q51 54 77 74V87H23Z')+B(pearl,47,13,6,68,2)
for y in [22,33,44,55]:
    a+=both(P(ice,f'M49 {y}Q20 {y-4} 25 {y+18}Q29 {y+3} 49 {y+4}Z'))
a+=many(B(snow,44,y,12,5,2) for y in range(15,86,9))+both(L(pearl,4,(25,16),(40,22),(46,20))+P(ice,'M23 74Q38 70 46 82L31 83Z'))
add('🩻','Radiografía',a)
a=B(wine,28,3,44,94,22)+B(steel,28,38,44,59,22)+B(cream,29,38,40,55,20)+P(red,'M28 49V25C28 -3 72 -4 72 25V49Q50 56 28 49Z')+P(rose,'M34 37Q30 12 49 9Q39 15 40 37Z')+B(snow,35,57,6,22,3)+P(amber,'M47 93Q65 85 67 60Q71 92 47 93Z')
add('💊','Cápsula',T(a,50,50,1,44))


# Architecture. Every use has its own massing, entrance and sign.
def window(x,y,w=10,h=12):
    return B(shadow,x,y,w,h,1)+B(ice,x+1,y+1,w-2,h-3,1)+P(snow,f'M{x+2} {y+1}h{w*.48}l{-w*.48} {h*.5}Z')
def doorway(x=50,y=69):
    return B(navy,x-11,y,22,93-y,1)+B('5C95B6',x-8,y+3,16,89-y,1)+B(pearl,x-1,y+2,2,90-y,1)
a=B(shadow,13,16,51,78,2)+B(steel,12,11,45,81,1)+B(navy,57,32,31,62,1)+B(pearl,16,5,39,7,1)+L(steel,3,(49,5),(49,1))
a+=many(B(ice,x,y,w,6,1) for x,w in [(16,37),(62,21)] for y in range(38 if x==62 else 16,83,11))+many(B(pearl,x,13,3,69,1) for x in (24,35,45))+doorway(69,73)+B(navy,6,91,88,5,1)
add('🏢','Oficinas',a)
for k,title in [('🏣','Oficina postal japonesa'),('🏤','Oficina de correos')]:
    a=B(tan,10,35,80,56,1)+B(cream,13,36,73,55,1)+P(wine,'M5 38L17 19H83L95 38Z')+P(coral,'M8 34L19 19H78L86 34Z')
    a+=both(window(17,45,14,17)+window(17,68,14,17))+doorway(50,62)+B(walnut,7,90,86,5,1)
    if k=='🏣':
        a+=B(steel,33,13,34,41,3)+B(snow,34,12,32,39,2)+B(red,38,19,24,5,1)+B(red,38,29,24,5,1)+B(red,47,31,6,15,1)+B(red,35,58,30,6,2)
    else:
        a+=D(walnut,50,33,21)+D(yellow,50,32,19)+B(snow,35,22,30,20,2)+L(wine,2.7,(36,23),(50,34),(64,23))+B(amber,35,58,30,6,2)
    add(k,title,a)
a=B(steel,6,38,88,55,2)+B(pearl,7,34,86,55,2)+B(navy,4,32,92,6,1)+B(steel,30,14,40,77,2)+B(snow,30,13,36,76,2)+B(coral,27,9,44,6,1)
a+=both(many(window(12,y,13,11) for y in [43,58,73]))+B(red,43,21,10,28,2)+B(red,34,30,28,10,2)+doorway(48,64)+B(red,30,59,36,7,2)+B(shadow,5,90,90,5,2)
add('🏥','Hospital',a)
a=B(tan,12,16,76,77,2)+B(cream,14,15,67,76,1)+B(navy,8,11,83,7,2)+B(tan,54,4,27,52,2)+B(blue,52,4,27,48,3)+B(snow,57,15,5,26,1)+B(snow,70,15,5,26,1)+B(snow,58,25,16,5,1)
a+=many(window(x,y,11,12) for x in (19,36) for y in [24,41,58,75])+doorway(65,67)+P(wine,'M44 70L50 57H80L91 70Z')+B(coral,44,68,47,6,2)+B(navy,8,91,84,5,2)
add('🏨','Hotel',a)
a=B(steel,8,29,84,59,2)+B(cream,9,28,80,57,1)+B(sea,6,22,88,11,1)+B(amber,6,32,88,5,1)+window(14,48,38,29)+doorway(71,56)+B(pearl,32,49,3,26,0)+B(shadow,5,87,90,6,1)
for x in range(6,94,11):a+=B(red if x%2==0 else snow,x,37,11,12,3)
a+=B(navy,36,10,28,24,4)+label('24',snow,50,22,22,18)
add('🏪','Tienda 24 horas',a)
a=B(steel,6,30,88,64,3)+B(pearl,7,31,81,60,1)+many(window(x,y,16,13) for x in (12,32,52,72) for y in (35,52,70))+B(plum,4,25,92,7,2)+B(navy,12,17,76,8,1)
a+=many(B(yellow,x,19,6,4,1) for x in range(17,85,11))+doorway(50,70)+B(plum,32,67,36,7,1)+B(shadow,4,91,92,4,2)
add('🏬','Grandes almacenes',a)
a=B(tan,7,42,86,50,1)+B(cream,9,40,78,48,1)+B(wine,4,37,92,7,1)+B(tan,30,27,40,63,1)+B('F9CF82',31,27,35,62,1)
a+=L(navy,3,(50,7),(50,21))+P(coral,'M51 3L69 8L51 13Z')+P(wine,'M22 35L50 15L78 35Z')+P(coral,'M25 31L50 15L72 31Z')+both(window(13,50,12,12)+window(13,68,12,12))
a+=D(navy,50,44,12)+D(snow,50,44,9)+L(navy,2,(50,38),(50,44),(56,44))+doorway(50,65)+B(walnut,5,90,90,5,2)
add('🏫','Colegio',a)
a=L(navy,3,(50,6),(50,24))+P(red,'M51 2L69 7L51 14Z')+B(steel,33,36,34,55,1)+P(blue,'M29 36L50 16L71 36Z')+B(navy,46,40,8,15,4)+B(pearl,9,57,82,35,1)+B(steel,6,54,88,8,1)
a+=both(B(shadow,8,38,22,56,2)+B(steel,9,39,16,51,1)+P(blue,'M5 40L18 16L32 40Z')+P(ice,'M8 37L18 16L15 37Z')+B(navy,15,46,7,14,3)+B(pearl,11,66,8,4,1))
a+=B(shadow,37,65,26,29,13)+B(walnut,40,69,20,25,10)+B(tan,49,72,2,20,1)+B(navy,6,90,88,5,1)
add('🏰','Castillo',a)
a=both(B(pearl,8,34,13,59,2)+B(tan,15,34,6,58,1)+B(sea,6,30,17,7,2)+P(teal,'M6 27Q5 21 15 13Q25 21 23 27Z')+B(navy,12,43,5,13,2)+B(navy,12,64,5,12,2)+B(yellow,13,8,3,7,1))
a+=B(tan,20,55,60,39,1)+B(cream,21,55,54,36,1)+P(teal,'M24 55Q11 36 50 17Q89 36 76 55Z')+P(sea,'M26 51Q16 36 50 17Q70 36 65 51Z')+P(ice,'M28 46Q26 32 48 22Q35 35 34 46Z')
a+=P(amber,'M55 3A8 8 0 1 0 59 12Q48 18 55 3Z')+B(yellow,48,15,4,7,1)+B(amber,20,52,60,6,1)+P(navy,'M40 94V77Q40 69 50 64Q60 69 60 77V94Z')+both(B(sea,26,66,8,16,4))+B(shadow,6,91,88,4,1)
add('🕌','Mezquita',a)
a=both(P(wine,'M21 27H30L26 93H15Z')+P(red,'M21 28H27L22 91H15Z')+B(navy,13,83,15,11,1))
a+=B(wine,8,43,84,8,1)+B(coral,8,42,84,5,1)+B(red,45,22,10,23,1)+B(yellow,44,26,12,14,1)+P(wine,'M9 17Q50 27 91 17L85 30Q50 35 15 30Z')+P(navy,'M2 9Q50 22 98 9L91 21Q50 30 9 21Z')+P(coral,'M8 20Q50 27 92 20L87 26Q50 32 13 26Z')
add('⛩','Torii',a)
a=P(wine,'M12 88L51 13L93 88Z')+P(amber,'M36 88L51 13L89 88Z')+P(yellow,'M6 87L51 13L59 87Z')+P(navy,'M23 87L49 31L53 88Z')+P('E19637','M49 34L52 88H72Z')+L(navy,3,(49,13),(4,88))+L(navy,3,(54,12),(96,88))+B(walnut,4,86,92,6,2)+P(red,'M51 12L75 18L51 24Z')
add('⛺','Tienda de campaña',a)
a=D(wine,50,73,47,18)+D(coral,50,70,47,17)+D(cream,50,70,40,11)+D(red,50,70,35,7)
a+=many(T(P(red,'M48 53C62 38 25 27 50 0C43 25 76 33 48 53Z'),x,51,.88 if x!=50 else 1.08) for x in (27,50,73))
add('♨','Aguas termales',a)
a=P(navy,'M29 81Q49 61 47 10H54Q52 61 71 81Z')+P(pearl,'M35 81Q46 66 50 17Q55 66 65 81Z')+D(shadow,50,81,46,13)+D(ice,50,79,45,10)+P(steel,'M13 44H87Q87 63 50 65Q13 63 13 44Z')+D(navy,50,44,37,8)+D(ice,50,43,35,6)+B(steel,45,17,10,30,3)+D(steel,50,16,22,5)+D(ice,50,15,20,4)
a+=both(P(sky,'M45 15Q16 -9 10 40Q21 9 45 21Z M29 44Q4 30 13 73Q15 48 29 49Z')+D(blue,14,74,3,6))+B(ice,47,2,6,12,3)
add('⛲','Fuente',a)


# Natural silhouettes. Wing membranes sit behind the joints, never over the eyes.
a=both(L(navy,3,(44,47),(21,42),(8,52))+L(navy,3,(47,54),(27,65),(23,86))+L(navy,3,(41,34),(27,22),(25,9)))
a+=D(navy,50,59,17,28)+D(teal,50,60,13,22)+P(pine,'M39 54Q46 60 61 54V60Q52 67 39 61Z M40 68Q50 73 60 68L57 75H43Z')
a+=both(P(steel,'M45 40C18 27 -3 69 14 75Q34 80 45 40Z')+P(pearl,'M41 42Q16 42 13 68Q25 82 41 42Z')+P(ice,'M41 42L18 65L21 55L19 61Z M38 46L31 63L31 57Z'))
a+=D(navy,50,37,15,17)+D(sea,47,37,10,12)+D(ink,50,20,16,13)+both(D(wine,38,21,10,12)+D(red,38,19,9,10)+D(cream,36,16,3))
add('🪰','Mosca',a)
a=both(L(navy,3,(44,39),(23,18),(9,20))+L(navy,3,(43,47),(24,49),(9,70))+L(navy,3,(42,55),(36,73),(21,91))+P(steel,'M51 47C67 -4 96 12 82 34Q70 49 51 47Z')+P(pearl,'M55 43Q74 5 82 22Q82 34 55 43Z')+L(ice,2,(56,43),(78,24)))
a+=P(ink,'M43 40Q31 74 50 96Q67 70 57 40Z')+P(wine,'M44 52Q40 77 50 87Q59 79 56 52Z')+B(coral,44,65,11,5,1)+D(navy,50,44,12,16)+D(shadow,48,41,7,10)+D(ink,50,25,11)+L(ink,3,(50,27),(50,1))+S(red,(43,24,4),(57,24,4))
add('🦟','Mosquito',T(a,50,49,1,-37))
a=both(D(pine,25,27,19)+D(leaf,25,26,17)+D(cream,25,27,13)+D(dark,26,27,8)+D(snow,24,24,3))
a+=D(pine,50,59,45,33)+D('6FBF46',50,55,44,32)+D('C9E774',50,69,34,17)+S(pine,(45,49,2.4),(55,49,2.4))+P(dark,'M19 58Q50 73 81 58Q49 87 19 58Z')+S('EEA757',(17,55,7,4),(83,55,7,4))+gleam('BFE975',32,42)
add('🐸','Rana',a)
a=both(P(pine,'M52 53C49 25 8 26 6 6Q5 53 52 53Z')+P(leaf,'M47 48L8 10Q11 38 47 48Z'))
a+=L(pine,4,(50,62),(50,20))+P(leaf,'M49 32Q28 21 41 3Q66 9 49 32Z')+P(pine,'M52 46Q75 25 92 52L62 47Z')
a+=P(walnut,'M20 60H80L71 93Q50 99 29 93Z')+P('CF6742','M23 60H76L66 91H31Z')+P('F29C66','M30 66H40L43 88H36Z')+B(brown,14,54,72,14,5)+B('E78C55',14,54,69,10,3)+D(walnut,50,54,34,6)+B(tan,29,53,22,3,1)
add('🪴','Planta en maceta',a)
a=P(walnut,'M37 95Q50 79 43 57L28 46L43 52L57 27L55 52L75 41L57 64Q54 81 64 95Z')+P(tan,'M42 93Q48 81 48 53L54 43L49 90Z')
for x,y,r in [(28,50,23),(71,46,22),(48,26,23),(52,48,20)]:
    a+=D(pine,x,y,r)+D('389849',x-1,y-3,r*.93)+P(leaf,f'M{x-r*.9} {y}q2 {-r} {r} {-r*.93}q{-r*.63} 4 {-r*.66} {r*.9}Z')
a+=S('93CD50',(37,26,5),(21,46,5),(27,39,3),(57,19,4),(68,41,5),(47,50,5))
add('🌳','Árbol de hoja caduca',a)
a=P(walnut,'M19 94Q54 58 47 28L57 24Q65 67 37 94Z')+P(tan,'M24 91Q52 57 52 30L57 32Q58 65 34 91Z')+P(walnut,'M38 71L49 76L47 79Z M46 53L56 58L56 61Z M28 84L41 86L39 89Z')
for angle in [-125,-82,-36,25,75,124]:
    a+=T(P(pine,'M50 50Q18 19 50 2L47 15L56 11L52 22L61 18Q63 34 50 50Z')+P(leaf,'M50 50Q25 24 48 5Q38 27 50 50Z'),51,33,.88 if abs(angle)>50 else .69,angle)
a+=S(walnut,(44,39,7),(56,39,7),(50,47,6))+S(tan,(43,37,5),(55,37,5),(49,46,4))
add('🌴','Palmera',a)
from repairs import fixes
fl=fixes['💮']
add('💮','Flor blanca',T([('98A0BB',d,m) for _,d,m in fl],50,50,1.055)+fl)
# Food. Outline a porcelain rim and preserve a separate knife and fork.
from kitchen import fork,knife
a=D(steel,50,51,28)+D(pearl,50,49,27)+D(snow,50,48,24)+D(ice,50,49,20)+D(cream,50,50,19)+gleam(snow,38,34)
add('🍽','Plato con cubiertos',a+T(fork,10,50,.52)+T(knife,93,50,.59))
a=P(brown,'M11 45Q8 35 18 27Q28 21 38 37L43 32L40 16Q52 3 62 12L65 26Q91 18 89 39L72 53Q77 71 91 71Q97 87 81 90Q60 89 55 69L42 73Q20 96 7 78Q-1 67 23 54Z')
a+=P('DC9649','M14 43Q9 30 25 27L36 42L47 33L43 16Q50 6 60 14L60 32Q87 19 87 38L67 51Q73 71 89 74Q91 88 78 87Q63 87 56 64L39 71Q17 94 9 76Q8 68 29 54Z')
a+=P('FFCC77','M15 37Q16 23 26 32L35 47Q57 26 83 32L58 46Q51 72 24 70L14 76L12 67L36 51Z M49 30L44 14H55Z M60 56Q69 77 84 78L79 83Z')
a+=P(brown,'M32 46L40 39L37 48Z M44 51L55 63L47 58Z M44 24Q53 28 62 23L61 27H49Z M67 68L75 62L72 69Z M67 40L80 49L72 46Z')
a+=T(D(tan,50,50,13,15)+D(cream,50,50,11,13)+D(yellow,50,50,8,10),17,72,.96,31)+D(cream,52,15,9,6)+D(yellow,52,15,6,4)
add('🫚','Jengibre',a)
a=P(tan,'M50 6C82 5 111 92 50 95C-11 92 18 5 50 6Z')+P('EECFA2','M50 7C78 8 105 91 47 91C-5 90 22 8 50 7Z')+P('FFF3D6','M48 9Q72 10 69 55Q65 80 35 82Q10 73 23 36Q35 8 48 9Z')+P(snow,'M26 50Q26 26 45 17Q35 30 34 45Z')+S('DBB691',(54,70,2),(47,74,1.5),(60,66,2),(69,68,1.5),(58,79,2),(65,75,1.5))
add('🥚','Huevo',a)
a=P(wine,'M20 29Q54 -1 88 28Q100 43 80 61Q60 81 26 78Q-3 72 9 49Z')
a+=P('75993C','M20 28Q55 -2 88 28Q99 43 78 58Q51 80 21 73Q3 67 9 49Z')+P('AAC846','M12 61C1 40 49 0 75 20Q35 20 12 61Z')+T(D(pine,50,50,18,14)+D(wine,50,50,14,10)+D(coral,50,50,11,8),70,32,1,25)+gleam(cream,28,34)+P(pine,'M56 21Q54 6 14 6Q33 24 56 21Z')+P(leaf,'M17 7Q48 4 56 21Z')
add('🫒','Aceituna',T(a,50,55,1,-21))


# Domestic objects and daily use
a=P(navy,'M24 49V20Q32 6 39 19V11Q49 -6 59 11V19Q71 5 76 21V48Q93 30 95 47L80 78Q51 113 20 78L4 48Q7 30 24 49Z')
a+=P(sea,'M26 50V21Q32 9 37 21V49H42V12Q49 1 56 12V49H62V21Q69 10 73 21V51L88 43Q96 44 87 55L75 79Q49 103 23 77L9 49Q8 38 26 50Z')
a+=D(teal,50,65,21)+P(cream,'M23 63Q50 34 77 63Q50 92 23 63Z')+D(blue,50,63,14)+D(navy,50,63,9)+D(snow,46,59,3.8)+S(yellow,(49,27,3),(32,34,2),(67,34,2),(50,84,3),(18,54,2),(82,54,2))
add('🪬','Jamsa',a)
a=both(B(shadow,14,72,8,19,3)+B(steel,13,74,7,9,3))+P(steel,'M5 46H95L83 75Q80 82 73 82H27Q20 82 17 75Z')+P(pearl,'M8 45H89L79 73Q76 78 69 78H27Q20 77 17 70Z')+P(snow,'M15 54H25L32 75Q20 73 15 54Z')+L(navy,6,(82,46),(82,19),(66,19),(66,25))+B(steel,58,22,17,7,3)
a+=S(ice,(22,42,11),(36,34,13),(52,41,12),(69,43,9),(20,21,6),(44,13,8))+S(snow,(31,30,4),(43,38,5),(21,19,2),(42,11,3))+B(shadow,3,44,94,10,5)+B(snow,3,43,92,7,3)
add('🛁','Bañera',a)
a=B(shadow,10,6,36,49,6)+B(pearl,11,5,32,45,5)+B(steel,8,7,39,7,3)+B(navy,16,19,11,5,2)+P(steel,'M19 48H93Q90 73 63 77L66 91H20L28 63Z')+P(pearl,'M21 51H87Q78 77 36 66L30 59L40 86H60L63 92H20L28 62Z')+P(snow,'M39 54H86Q78 70 52 66Z')+B(shadow,34,43,60,10,5)+B(pearl,33,42,60,7,3)+B(steel,19,90,49,5,2)
add('🚽','Inodoro',a)
a=P(navy,'M10 35H90L79 91Q49 101 21 91Z')+P(blue,'M13 34H87L76 88Q50 97 24 88Z')+P(ice,'M18 45L30 49L36 89L28 86Z')+D(steel,50,35,43,13)+D(shadow,50,33,39,10)+D(sky,50,36,35,7)+P(steel,'M11 45C3 -11 97 -11 89 45H84C88 -4 12 -4 16 45Z')+B(navy,33,3,34,8,4)+both(D(navy,14,46,6)+D(pearl,13,45,3))+P(snow,'M7 35Q20 46 92 37Q65 52 15 42Z')
add('🪣','Cubo',a)
a=P(walnut,'M4 62L50 30L96 56V68L54 96L4 71Z')+P(tan,'M4 62L50 30L96 56L54 89Z')+P('E7A761','M11 63L49 36L90 57L53 82Z')+L(navy,5,(27,52),(76,78))+L(shadow,6,(29,53),(30,8),(75,30),(74,77))+L(pearl,2,(30,50),(32,12),(74,32),(74,72))
a+=L(navy,3,(49,67),(54,53),(52,19))+P(amber,'M44 52L57 41L66 52V63L44 65Z')+P(yellow,'M44 52L58 42L66 52Z')+S(brown,(51,57,3),(61,59,2))+many(L(steel,3,(x-3,60+(x-43)*.55),(x+2,53+(x-43)*.55)) for x in range(38,63,5))
add('🪤','Ratonera',a)
a=B(navy,8,60,84,31,6)+P(shadow,'M7 70L21 48H79L93 70Z')+B(steel,12,70,75,8,2)+D(ink,48,59,14,7)+B(navy,43,23,10,37,5)+B(pearl,45,26,3,30,1)+D(wine,48,24,20)+D(red,46,22,18)+gleam('FFCCA4',40,14)+D(yellow,76,59,7,5)+B(blue,20,81,39,4,2)
add('🕹','Palanca de mando',a)
a=P(walnut,'M9 65Q55 74 94 27Q89 72 42 79Q20 79 9 65Z')+P('D08A4C','M7 61Q52 72 94 27Q72 81 7 67Z')+P(walnut,'M7 61Q61 34 94 27Q48 70 7 61Z')+L(cream,4,(11,61),(44,57),(68,47),(92,28))+L(tan,6,(42,47),(52,55))+L(yellow,5,(72,8),(23,80))+P(amber,'M29 62L40 70L21 93L9 86Z')+L(walnut,5,(67,5),(76,11))
add('🛶','Canoa',a)
a=B(navy,11,44,76,31,4)+B(yellow,12,41,74,28,5)+B(pine,12,57,74,12,2)+P(navy,'M11 51L14 25Q15 16 26 16H67Q78 16 90 55H73L66 29H53V56H46V29H21V51Z')+B(teal,19,32,22,17,3)+P(ice,'M55 29H66L73 50H55Z')+B(shadow,22,75,56,4,1)+B(yellow,72,51,17,13,3)+B(cream,82,52,7,6,1)
a+=both(D(navy,24,73,12)+D(steel,24,73,7)+D(pearl,24,72,4))
add('🛺','Autorickshaw',a)
add('🪧','Cartel',B(walnut,45,34,10,61,2)+B(tan,45,39,5,54,2)+B(walnut,4,9,92,52,4)+B(tan,5,8,89,50,3)+B(cream,10,13,78,40,1)+B('EBD5AB',13,17,71,3,1)+both(D(walnut,14,34,2.4)))
# Preserve post and arrow conventions for the road sign.
if '🚏' in {k.replace('\ufe0f','') for k in rows}:
    a=B(navy,45,5,10,88,4)+B(steel,46,7,4,85,2)+B(shadow,32,90,36,5,2)+B(red,15,8,70,54,6)+B(snow,18,11,64,47,3)+B(blue,27,18,46,32,5)+B(ice,31,22,38,14,1)+both(B(navy,31,46,7,8,2)+D(cream,35,42,3))+B(blue,48,22,4,14,1)
    add('🚏','Parada de autobús',a)


# Bent wire drawn as filled curves. A single contour avoids faceted elbows.
clip=P(shadow,'M21 21H29V70C29 95 71 95 71 70V24C71 3 43 3 43 24V69C43 76 52 76 52 69V27H60V70C60 86 35 86 35 70V24C35 -7 79 -7 79 24V70C79 106 21 106 21 70Z')
clip+=P('A3BCD0','M22 22H27V70C27 96 73 96 73 70V24C73 0 41 0 41 24V69C41 78 54 78 54 69V28H58V70C58 83 37 83 37 70V24C37 -4 77 -4 77 24V70C77 102 22 102 22 70Z')
add('📎','Clip',T(clip,50,50,.99,32))
a=T(clip,35,50,.75,33)+T(clip,66,50,.75,-32)
add('🖇','Clips unidos',a)
a=P(teal,'M3 9Q13 4 25 21L57 62Q78 83 76 59L67 37L78 28C116 79 77 104 48 73L4 22Z')+P(ice,'M6 17L17 14L52 58L48 60Z M83 72Q88 55 74 35Q97 58 83 72Z')
a+=P(wine,'M93 9Q101 17 89 26L45 80C16 105 -9 63 21 36L31 45Q8 79 34 71L80 14Z')+P(coral,'M92 10L92 19L41 79Q20 96 10 69Q6 58 22 38L29 45Q12 69 26 74L36 72L82 13Z')
a+=P(wine,'M22 37Q37 17 55 27L97 75L89 87L45 39Q38 32 29 46Z')+P(coral,'M22 38Q38 18 55 30L96 76L90 82L47 38Q35 30 28 44Z')+P(teal,'M3 80L55 26Q71 14 82 35L73 46Q66 32 60 41L12 90Z')+P(ice,'M5 80L53 31Q68 18 78 33Q66 25 58 34L8 83Z')+P(teal,'M20 34L24 21L44 46L34 56Z')+P(ice,'M18 22L25 25L39 40L33 41Z')
add('🪢','Nudo',a)
a=L(walnut,10,(53,44),(89,9))+L(red,7,(56,41),(89,9))+T(B(tan,35,22,30,65,6)+B('E9B56D',35,21,24,64,5)+B(cream,39,26,4,50,2)+P(walnut,'M43 22H57L50 40Z')+B(red,36,43,28,8,2),39,58,1,44)
a+=D(wine,78,79,14)+D(red,77,77,12)+P(cream,'M67 71Q82 71 85 85Q78 75 67 74Z')
add('🏏','Críquet',a)
a=both(P(steel,'M7 39L32 32L38 44L25 59L15 51Z')+P(rose,'M5 36L27 27L35 40L23 54Z'))
a+=P(wine,'M25 29L39 20H61L75 29L70 48L78 89H22L29 48Z')+P('EB6697','M25 28L38 19H61L74 28L67 48L74 85H26L33 48Z')+P(cream,'M32 23L40 17L50 31L60 17L68 23L57 39L50 32L43 39Z')+B(wine,48,36,3,48,1)+S(cream,(52,46,2.4),(52,59,2.4),(52,72,2.4))+B(rose,56,43,10,9,2)
add('👚','Blusa',a)
a=both(P(wine,'M38 9L19 17L2 40L9 77L34 68Z')+P(red,'M35 10L20 18L4 40L11 72L27 66Z')+T(star(cream,50,50,8,5,.55),17,52)+D(yellow,17,51,2))
a+=P(wine,'M29 15L41 8H59L71 15L68 48L75 95H25L32 48Z')+P(coral,'M32 12L43 7L58 34L44 50L50 90H30L35 40Z')+P(red,'M57 7L69 14L63 47L69 91H43L38 42Z')+P(cream,'M41 6L53 25L62 7L68 10L44 48L34 45L48 31L33 10Z')+B(tan,28,41,44,19,3)+B(yellow,28,40,44,16,2)+B(walnut,28,47,44,3,1)+D(cream,50,48,5)+star(cream,58,73,9,5,.5)+D(yellow,58,73,3)
add('👘','Kimono',a)
a=P(walnut,'M8 32L22 28Q39 65 62 63Q90 57 96 70Q98 82 52 80L25 56L21 82H10Z')+P(tan,'M7 34L20 31Q40 73 75 66L94 69Q97 78 57 75L23 50L17 79H13Z')+P('E38239','M10 19L36 15L39 25L25 27L33 41L26 47L17 28L10 30Z M55 64L69 45Q83 43 90 61L82 68L70 56L65 67Z')+B(yellow,25,15,12,11,2)+B(walnut,29,18,6,5,1)+B(walnut,9,79,14,4,1)
add('👡','Sandalia',a)
# Signs: avoid vanishing limbs and ambiguous diagonals.
walking=D(ink,53,27,6)+L(ink,9,(51,38),(46,52))+L(ink,6,(33,48),(42,37),(51,38),(62,48),(70,46))+L(ink,7,(46,51),(37,71))+L(ink,7,(47,53),(59,62),(61,75))
tap=B(ink,20,37,48,10,3)+B(ink,61,40,11,14,2)+B(ink,37,29,7,10,1)+B(ink,29,26,23,5,2)+B(ink,19,33,6,20,2)+P(ink,'M66 54Q55 67 66 69Q77 67 66 54Z M32 55H38L40 70H50L52 55H57L54 75H35Z')
for k,t,a in [('🚷','Prohibido el paso',walking),('🚱','Agua no potable',tap)]:
    add(k,t,D(snow,50,50,42)+a+ring(red,50,50,47,9)+L(red,9,(20,20),(80,80)))
# Reflections on the disc should radiate from a real spindle hole.
for k,title,c,l in [('💿','Disco óptico',steel,pearl),('📀','DVD','C77418',yellow)]:
    a=ring(shadow,50,50,44,35)+ring(c,50,49,42,32)+ring(l,50,49,39,24)
    a+=P('FFFBEC','M19 27L38 39L42 34L33 15Z M64 60L82 70L69 82L57 65Z')+P(ice if k=='💿' else cream,'M12 52L35 50L35 57L14 64Z M63 42L82 26L86 39L65 47Z')+ring(navy,50,50,16,4)+ring(l,50,50,12,3)
    add(k,title,a)


# Face-sized hands. The eyes and lips still need to read at 16 pixels.
from art import eyes,lips
from handforms import digit,fold,joint
from polish import gaze

a=orb(gold)+eyes('open')+lips('o')
a+=P(brown,'M38 88Q29 73 43 68L45 62L69 66Q85 81 66 96L47 97Z')
a+=P(yellow,'M39 87Q32 76 43 70L47 64L69 68Q80 82 66 94L48 95Z')
a+=digit(gold,(51,81),(50,49),7.2,-1,True)
for x,y,s,t in [(76,82,.48,18),(68,78,.55,10),(60,76,.56,4)]:a+=fold(gold,x,y,s,t,True)
a+=P(yellow,'M39 80Q49 77 63 85L66 91Q58 98 46 94L41 90Z')
a+=P('FFE596','M42 79L48 77L48 85Z')
add('🤫','Pedir silencio',a)
a=orb(gold)+P(walnut,'M14 30Q20 17 34 19Q41 22 35 24Q22 23 14 30ZM63 25Q73 29 84 26Q83 36 63 29Z')
a+=gaze(31,40,9,-3,-1)+gaze(67,43,9,-3,-1)+P(dark,'M31 67Q40 56 60 60Q66 62 61 65Q43 61 31 67Z')
a+=P(brown,'M19 93Q12 84 19 77Q23 70 35 72Q64 72 76 58C84 49 94 58 85 71Q77 90 53 97Q32 102 19 93Z')
a+=P(yellow,'M21 92Q13 83 21 78Q25 72 35 74Q64 74 77 59C85 51 91 58 83 70Q74 90 53 95Q30 100 21 92Z')
a+=P('FFE989','M25 79Q36 78 59 74Q49 80 25 81ZM68 72Q76 67 83 57Q83 65 68 72Z')
a+=P('D58A29','M21 85Q25 82 41 83Q39 87 21 85ZM22 91Q26 89 39 90Q32 93 22 91ZM52 91Q61 83 63 74Q65 86 52 91Z')

add('🤔','Pensando',a)
a=orb(gold)+T(eyes('open'),50,54)+lips('flat')
a+=P(brown,'M43 23Q63 10 76 9Q85 11 99 23V45L82 36L74 26L49 34Q37 34 43 23Z')
a+=P(yellow,'M44 24Q66 11 76 11Q85 13 98 24V42L83 34L75 24L48 32Q39 32 44 24Z')
a+=P('FFE989','M44 27Q52 20 76 13L96 24L76 16Z')
a+=P('D9892F','M50 29L75 18L91 30L75 21ZM81 26Q89 28 92 36L85 30Z')
add('🫡','Saludo militar',a)


# Side profile, pursed lips and two wind currents.
a=P('7186A7','M16 66C1 65 -1 46 10 39Q6 24 24 23C29 8 56 13 59 32L59 41L66 48Q69 53 60 53L61 58Q65 62 59 64Q61 76 48 76Q41 87 30 80Q15 84 16 66Z')
a+=P('BED3E7','M18 64C4 65 0 46 13 40Q9 25 26 25C31 11 55 18 57 33L57 43L64 50L55 52L57 63Q60 76 46 73Q39 85 30 77Q17 81 18 64Z')
a+=P('EFF6FB','M12 56Q2 48 16 41Q14 25 30 29Q42 8 56 34L56 43L63 50L54 51Q60 59 54 68Q39 77 25 59Q14 64 12 56Z')
a+=P('94AAC5','M40 23Q44 38 32 41Q15 45 21 55Q10 43 29 38Q39 35 40 23Z M15 67Q34 63 31 76Q26 69 15 67Z')
a+=P('384C6D','M40 41Q46 46 54 40Q50 51 40 41Z M41 36Q49 28 55 36Q49 33 41 36Z')+D('6489AE',37,54,6,3)+D('40577B',57,59,4,4)+D('ABCBE1',57,59,2)
a+=P('378CB4','M63 56C75 56 88 47 80 44Q75 43 76 49C66 39 85 32 87 44Q88 58 63 59Z M64 60Q98 52 96 65Q94 76 85 70Q93 68 90 64Q88 60 64 63Z M62 64Q85 63 81 78C78 89 63 84 69 75Q74 84 76 76Q78 69 62 67Z')
add('🌬','Cara de viento',a)
a=P('7087A7','M5 32L40 37C44 11 85 10 89 37C105 46 91 70 77 68Q60 90 40 68L12 77L28 59L3 51L32 46Z')
a+=P('ACD9EB','M14 36L43 40C49 14 84 17 86 39C102 47 89 68 75 65Q60 86 41 65L21 71L33 58L14 51L38 47Z')
a+=P('E7F9FF','M24 39L46 42Q53 19 70 25Q83 29 83 42Q94 45 88 56Q79 67 72 56Q68 76 48 66L41 58L24 52L48 48Z')
a+=P('84B8D1','M64 37C77 30 85 54 66 53Q79 47 64 37Z M48 62Q49 52 59 56Q53 58 48 62Z')
add('💨','Ráfaga de aire',a)
a=P('788CA8','M8 81Q3 10 52 18Q95 9 92 83Q70 78 59 51Q42 65 20 64L16 84Z')+P('D1DEEB','M10 80Q6 12 52 20Q92 13 90 80Q71 72 60 46Q44 62 18 62L14 81Z')
a+=P('F7FAFF','M14 56C16 26 33 21 56 23Q78 15 87 58Q70 49 64 30Q44 55 14 56Z')
a+=P('97AFCC','M24 56Q45 50 58 28Q54 51 24 56Z M63 28Q62 44 82 59Q66 41 63 28Z')
add('🦳','Pelo blanco',a)
from relievo import artworks,titles
designs.update(artworks)
names.update(titles)
from wild import artworks as wildlife,titles as animal_names
designs.update(wildlife)
names.update(animal_names)
from transport import artworks as fleet,titles as vehicle_names
designs.update(fleet)
names.update(vehicle_names)
from equipment import artworks as gear,titles as gear_names
designs.update(gear)
names.update(gear_names)
from finishing import artworks as edited,titles as edited_names
designs.update(edited)
names.update(edited_names)
from studies import artworks as studies,titles as studies_names
designs.update(studies)
names.update(studies_names)
