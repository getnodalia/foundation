# SPDX-License-Identifier: OFL-1.1
"""Nodalia 0.999 R6. Vector masters in the original 100-unit design space."""
from art import layer as P, put as T, dot as D, box as B, star, heart, mix, shade, stroke, ink, cyan, teal, sky, blue, snow, mist, gold, coral, red, rose, mint, plum, coal, skins
from inventory import rows,tones
from edition999 import tones as ramps
from math import sin,cos,pi
ids={k.replace('\ufe0f',''):i for i,k in enumerate(rows,1)}
edits={}
notes={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes
            notes[i]=why
            edits[i]=f
        return f

    return register

from revision3 import both,skin,rim,navy,ice,dark,honey,extra as previous_extra
def revise(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    return edits[i](i,k,a) if i in edits else a

from revision5 import flat_master as base_flat,extra as base_extra
from revision5 import hoop,metal,deep,tire,silver,slate,frost
def extra(k,a):
    return base_extra(k,a)
def flat_master(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    if i in notes:
        # Keep the contour, hands, eye highlights and every accessory in v0.
        # Small reflections have no paint gradient in that edition.
        if 859<=i<=1224:
            glints=('M46 51Q46 48','M12 18Q23 9','M58 88L78 68','M25 14L31 21','M80 64Q84 54','M41 91L94 87','M20 26Q44','M25 20Q25','M5 26Q25','M69 94L86','M19 40L30','M46 51Q46','M29 8L32','M19 41L25')
            return [(c,d,t) for c,d,t in a if not d.startswith(glints)]
        return a
    return base_flat(k,a)

# Side views. The heel of the hand and the wrist share the same outline.
# Only the dorsal faces on fully visible distal phalanges get nail plates.
@change(227,238,'Empuje de perfil con peso sobre el talón de la palma y pulgar en escorzo')
def pushing(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M82 61Q65 67 59 59C56 55 58 47 59 41Q60 31 51 31L49 16Q48 9 44 9C43 0 33 0 31 8Q24 6 22 17L21 48Q21 60 17 70C13 85 22 95 35 95Q44 95 55 91Q67 89 81 94Q88 83 82 61Z')
    z+=P(m,'M80 64Q56 72 56 53Q56 40 51 38L47 16Q46 10 41 13Q41 2 35 6L34 16Q30 7 26 12Q22 14 23 48Q23 58 19 70Q14 91 33 93L52 89Q65 85 80 91Q85 81 80 64Z')
    z+=P(c,'M30 54L31 16Q31 10 27 12Q23 13 24 48C24 63 15 71 23 82Q29 88 47 84Q66 79 82 84L80 65C66 70 54 62 47 58L43 21Q43 8 38 7Q33 5 34 19L36 45Z')
    z+=P(b,'M31 13Q36 13 35 25L34 44Q31 57 30 55Q33 38 31 13Z M41 13Q46 18 45 34L43 42Z M23 49Q29 46 32 50Q26 49 23 50Z')
    z+=P(l,'M25 42Q22 12 28 14Q30 15 28 24Z M35 13Q35 6 39 9L40 23Z M21 76Q20 69 26 57Q27 69 21 76Z')
    z+=P(b,'M23 77C35 73 38 57 42 43Q47 27 56 34Q61 37 58 49Q55 60 62 68Q60 78 46 81Q32 86 23 77Z')
    z+=P(c,'M23 76Q35 74 44 44C48 31 59 29 57 42Q53 58 60 66Q48 81 34 80Z')
    z+=P(l,'M43 57Q49 29 55 36Q49 42 43 57Z M64 68Q73 69 80 65L81 69Z')
    z+=P(m,'M45 51Q50 55 55 52Q52 58 45 51Z M62 67Q59 80 67 86Q63 80 62 67Z M24 26Q27 24 31 26Q25 26 24 27Z M25 36Q28 34 31 36Z')
    z=rim(z,j)
    return z if i<233 else T(z,mirror=True)

@change(215,220,'Palma hacia abajo con falanges en profundidad y yemas flexionadas')
def lower(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M35 42Q39 54 28 67C23 76 32 81 41 73L55 59L64 58Z')
    z+=P(m,'M38 52Q37 58 30 68Q25 78 36 74L51 58Z')
    z+=P(l,'M30 69Q33 72 40 65L34 74Q28 77 30 69Z')
    z+=P(e,'M4 19C30 24 39 17 57 26L84 39Q97 44 98 57C98 61 95 64 91 62Q91 74 82 70Q80 82 69 76Q66 87 56 81L37 66C28 61 22 55 18 55L4 53Q0 37 4 19Z')
    z+=P(m,'M5 22C26 27 43 19 58 29L86 43Q95 47 96 58Q95 62 91 59Q87 65 85 66Q79 67 75 66L67 72Q68 84 58 79L40 66Q33 63 26 56L5 51Z')
    z+=P(c,'M6 22C29 27 40 20 57 28L84 41Q92 45 94 52L80 47L61 43L68 55L51 61Q61 70 65 76Q65 81 59 78Q42 65 38 63C28 57 29 48 6 47Z')
    z+=P(b,'M39 54L65 67Q70 78 77 75Q82 72 76 62L69 54L54 46Z')
    z+=P(c,'M38 51Q51 56 67 68Q78 81 78 71L71 59L55 47Z')
    z+=P(b,'M49 46L75 58Q84 73 89 67Q93 61 82 50L66 43Z')
    z+=P(c,'M46 42Q54 44 71 49Q79 51 84 57Q92 69 86 68L75 56L50 47Z')
    z+=P(l,'M8 24Q22 28 48 26L59 32Q28 29 21 32Q8 32 8 24Z M39 39Q52 39 71 48L52 43Z M55 33Q82 40 89 47L67 38Z M48 54L64 61Q73 69 65 64Z')
    z+=P(m,'M19 48L20 33Q23 41 19 48Z M44 54L57 62Q49 60 44 54Z M67 52L75 56Q69 56 67 52Z M52 72Q56 67 58 69Z')
    return rim(z,j)


@change(203,214,'Mano tendida con palma en tres cuartos, pulgar en oposición y dedos de longitud desigual')
def offered(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M5 38C27 42 39 36 51 24L61 14C69 7 78 19 70 27L61 35L83 32C91 31 94 38 90 43C101 42 102 55 94 58L88 59Q94 69 83 72L76 73Q80 82 68 84C49 87 36 81 25 77Q16 74 5 76Q0 57 5 38Z')
    z+=P(m,'M6 40Q34 43 53 24L64 15C71 12 74 22 68 26L56 38L84 34C92 34 92 44 82 44L93 45C99 46 99 55 91 56L75 58Q91 57 88 65Q88 72 66 71C78 71 79 82 63 82Q41 82 27 75L6 73Z')
    z+=P(c,'M6 41Q36 43 54 24L65 15Q75 16 66 25L54 37C46 44 52 43 58 40L83 34Q90 34 87 40C85 44 67 43 58 48L91 45C98 45 100 52 91 54L59 58L82 59C89 60 90 66 82 68L55 69L69 73Q78 77 68 79Q43 82 27 72L5 69Z')
    z+=P(b,'M26 56Q38 44 54 42Q37 47 26 56Z M50 46Q61 56 48 73Q58 54 50 46Z M61 47Q73 43 89 44L82 46Z M62 57L85 56L83 59Z M57 68L76 69L73 72Z')
    z+=P(l,'M6 42Q40 44 57 24L64 18Q71 14 67 20C46 46 29 40 14 47L6 46Z M30 50Q39 44 44 46Q39 47 30 50Z M59 41L84 35L86 37Z M61 50L93 46Q98 48 93 49Z M60 61L82 60L84 62Z M61 73L70 75L70 76Z')
    z+=P(m,'M66 37L68 42L67 43Z M73 47Q76 51 73 54Z M70 59L72 66L70 67Z M58 71L59 77L57 78Z M22 48Q15 58 21 68Q17 57 22 48Z')
    z=rim(z,j)
    return z if i<209 else T(z,mirror=True)

@change(221,226,'Palma hacia arriba con los dedos curvados y el pulgar en primer plano')
def receive(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M5 51L19 51C33 50 39 40 50 41L58 43Q66 40 72 34Q77 29 82 33Q89 28 93 37Q100 36 98 44Q94 53 86 58L64 70Q53 76 41 76L9 85Q3 74 5 51Z')
    z+=P(m,'M7 54C36 53 37 40 52 44Q66 48 75 35L81 34L75 43L87 34Q94 33 90 41Q97 36 97 43Q89 58 60 69L43 73L10 82Z')
    z+=P(c,'M6 54C30 56 34 45 45 44Q56 42 64 50L76 46L90 35Q95 37 85 45L70 54L81 51L94 40Q100 41 92 49Q84 58 62 68Q53 70 43 70Q33 74 8 79Z')
    z+=P(b,'M54 46Q66 50 81 35Q67 54 54 46Z M55 57Q75 54 89 42Q73 57 55 57Z M58 65Q76 55 84 54Z')
    z+=P(e,'M14 54C33 49 29 26 42 24Q52 23 48 36L44 45Q57 47 58 55L50 62L34 62Z')
    z+=P(c,'M12 56C34 52 32 27 43 26Q50 26 45 37Q41 42 41 47Q53 48 56 55L48 65L27 64Z')
    z+=P(l,'M8 55Q24 59 34 40Q43 22 46 29Q40 30 35 44C30 57 18 62 7 61Z M60 65Q82 51 93 44L81 56Z')
    z+=P(m,'M34 65Q51 66 58 55Q54 66 34 65Z M36 39L44 39L41 40Z M22 62Q20 69 25 73Q21 72 22 62Z')
    return rim(z,j)

@change(287,292,'Gesto de llamada con el meñique curvado, tres dedos plegados y pulgar de perfil')
def call(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M11 49Q23 50 34 44C41 39 41 31 41 17C41 7 51 6 55 14C60 21 60 31 57 39Q75 37 79 47Q85 51 81 60Q85 65 79 72L95 78C102 81 97 92 90 91L57 83C42 83 30 79 24 78L8 80Q3 67 11 49Z')
    z+=P(m,'M12 51Q45 50 43 17C44 7 55 13 56 26Q58 35 54 41Q79 38 77 50Q82 55 79 61Q84 65 75 73L94 80Q100 83 93 89L56 81L34 78Q20 74 9 78Z')
    z+=P(c,'M12 52C40 52 45 35 44 16Q46 9 53 18Q60 33 51 42L64 49L64 68Q77 76 94 80Q99 84 92 87L53 79C29 79 22 70 8 74Z')
    for x,y,s,angle in [(65,46,1,-9),(66,57,.97,-1),(64,67,.84,9)]:
        z+=T(P(b,'M61 43C66 51 62 55 55 56Q38 60 36 53C33 45 42 40 47 41Q54 39 61 43Z')+P(c,'M61 45Q64 53 54 54L44 55Q36 55 38 49Q41 43 47 43Q56 42 61 45Z')+P(l,'M39 50Q39 44 50 45L58 45Q44 48 39 50Z')+P(m,'M46 43Q49 51 44 54Q47 49 46 43Z'),x,y,s,angle)
    z+=P(l,'M12 54Q38 54 44 32Q39 55 11 58Z M46 21Q46 10 51 17L52 22Z M68 76L92 81L94 84Z')
    z+=P(m,'M22 58Q19 68 26 73Q22 67 22 58Z M33 53Q48 54 47 66Q43 56 33 53Z M46 33Q53 36 55 32Q50 34 46 33Z')
    return rim(z,j)


# Portraits share the same face landmarks as before. Place the uniform under the
# neck, then the headgear. Badges, tools and collars follow the shoulder line.
def jacket(c,lapel=None):
    a=P(shade(c,.29),'M6 94C6 79 15 73 33 69H56C70 72 82 78 82 94Q48 100 6 94Z')
    a+=P(c,'M8 92Q8 74 35 71H57Q78 74 80 92Q46 98 8 92Z')
    if lapel:
        a+=P(lapel,'M26 73L33 69H56L64 74L45 95Z')
    return a
def overall(col):
    z=jacket(col)
    z+=P('2C4763','M22 74L28 72L34 85H54L60 72L66 74L62 95L26 96Z')
    z+=P('54799B','M29 94L30 86H58L59 94Z')
    z+=B(gold,28,82,6,3,1)+B(gold,55,82,6,3,1)
    return z
def portrait(a):
    end=next(t+1 for t,(_,d,m) in enumerate(a) if d.startswith('M69.07 44c0'))
    return a[2:end],a[end:]
def visor():
    z=P(tire,'M12 37Q25 32 41 36L47 36Q64 32 76 37L74 43L71 53Q64 60 51 55L45 46L42 46Q39 58 26 57Q15 57 15 45Z')
    z+=P('279DB1','M17 39Q27 36 40 39Q40 56 23 53Q17 52 17 39Z M48 39Q62 36 71 39Q72 55 60 54Q48 54 48 39Z')
    z+=P('97EDFD','M19 40L30 39L20 48Z M23 51L35 39H38L26 52Z M52 40L61 39L53 49Z M57 52L67 39H69L60 52Z')
    return z
@change(931,948,'Agricultura con sombrero trenzado, peto y espigas')
def farmer(i,k,a):
    h,p=portrait(a)
    z=overall('58B58A')+h+p[:4]
    z+=P('C6892B','M29 8L32 14L30 14Z M34 6L37 14L35 14Z M40 5L42 14L40 14Z M46 5L47 14L45 14Z M54 5L52 14H50Z M60 6L57 14H55Z M66 9L62 15H60Z')
    z+=P('FFE08B','M5 26Q25 18 45 21Q73 18 84 26Q46 20 5 26Z')
    return z+p[4:]
@change(949,966,'Cocina con gorro de pliegues, chaquetilla de doble botonadura y cuchara de madera')
def kitchen(i,k,a):
    h,_=portrait(a)
    z=jacket('E8EFF7','ADBFD0')+P(snow,'M34 72L57 76L36 89V96H22V80Z M38 92L58 77L66 82V94H38Z')
    z+=P('DE3D4B','M29 75L45 79L60 75L50 84L54 92L44 88L37 94L39 84Z')
    for x in (24,59):
        for y in (85,91):z+=D(slate,x,y,1.8)
    z+=h+P(metal,'M20 31L18 24C5 21 8 2 24 4Q33 -1 42 2Q54 -2 65 5C80 3 82 21 70 25L68 32Z')
    z+=P('E3EAF1','M21 29L20 23C8 21 10 5 25 6Q33 0 42 4Q57 0 65 7C79 5 79 20 68 23L67 30Z')
    z+=P(snow,'M13 18Q10 6 24 6L27 17Q24 1 43 4Q55 0 63 9Q52 5 49 17L45 11L40 18Q32 17 28 20Z M23 23L64 22V28H23Z')
    z+=P(silver,'M25 14L31 21L28 21Z M36 9L39 20L36 20Z M55 8L52 20L50 20Z M66 13L62 21H59Z')
    z+=P('884728','M65 92L78 69C69 56 87 40 94 52C101 64 87 74 83 72L71 96Q64 99 65 92Z')
    z+=P('D98C43','M67 93L80 69C74 54 90 45 94 56Q95 67 82 70L70 95Z')+P('A76031','M80 66C76 57 88 47 91 56Q94 66 80 66Z')+P('FFCD83','M80 64Q84 54 90 54Q84 50 80 59Z M70 91L79 73L78 78Z')
    return z
@change(967,984,'Mecánica con mono, gafas curvas y llave de acero con boca abierta')
def mechanics(i,k,a):
    h,_=portrait(a)
    z=overall('7285A1')+h+visor()
    z+=P('39445E','M53 87L74 67C72 57 81 47 91 50L83 58L87 64L97 57C100 68 95 76 84 76L63 97Q51 101 53 87Z')
    z+=P('A9C3DA','M55 88L76 68Q74 55 87 52L81 58L86 67L96 61Q94 76 83 74L62 95Q53 97 55 88Z')
    z+=P(ice,'M58 88L78 68L76 62L80 57L79 66L82 69Z M87 69L95 62L93 67Z')+D(deep,60,90,3)
    return z
@change(985,1002,'Fábrica con casco, gafas elevadas y ropa de alta visibilidad')
def industry(i,k,a):
    h,_=portrait(a)
    z=jacket('295570')+P('F48B35','M11 92L20 75L29 72L35 96Z M55 96L60 72L68 74L77 93Z')
    z+=P(gold,'M19 78L23 76L29 95H24Z M63 75L68 77L66 95H61Z')
    z+=h
    z+=P('A75224','M9 31Q12 23 16 22Q20 4 38 3Q44 -1 51 3Q70 4 73 22Q80 25 80 31Q53 35 9 31Z')
    z+=P('EE9326','M12 29L19 24Q22 5 42 5H49Q67 7 71 25L77 29Z')+P(gold,'M25 20Q25 9 38 6L36 18Z M40 19V5Q45 1 49 5L50 19Z M55 7Q63 9 66 21L57 19Z M13 28Q42 22 75 28Z')
    return z+T(visor(),49,25,.83)+star(silver,78,79,16,10,.79)+D(slate,78,79,9)+D(ice,78,79,5)


@change(1003,1020,'Oficina con camisa clara, americana de solapa y maletín de cuero')
def office(i,k,a):
    h,p=portrait(a)
    z=jacket('425A7B',snow)+P('243450','M20 74L28 71L41 95L22 82L26 80Z M66 74L60 71L48 95L65 83L61 80Z')
    z+=P('CC3B51','M40 77H49L47 82L49 90L44 95L40 89L43 82Z')
    return z+h+T(p[1:],53,51,.93,-7)

@change(1021,1038,'Laboratorio con lentes transparentes, bata y microscopio óptico')
def lab(i,k,a):
    h,p=portrait(a)
    z=jacket('E4EDF6',teal)+P(snow,'M25 73L34 73L43 94L23 82L28 80Z M56 72L65 74L61 80L64 82L46 95Z')
    z+=h+P('22506A','M14 37Q28 33 41 37H47Q61 33 74 37L74 43L71 51Q68 59 59 59Q48 59 46 45H42Q40 59 29 59Q17 59 16 42Z')
    # Restore the eye artwork behind the two anti-reflective lenses.
    z+=P('A3DFED','M18 40Q29 36 40 40Q39 57 29 57Q19 57 18 40Z M48 40Q63 36 71 40Q70 57 59 57Q49 57 48 40Z')
    z+=h[-7:-5]+h[-4:]+P(snow,'M19 41L25 40L20 46Z M49 41L56 40L50 47Z')
    return z+T(p[3:],62,58,.81)

@change(1039,1056,'Programación con capucha, portátil abierto en perspectiva y terminal en pantalla')
def terminal(i,k,a):
    h,p=portrait(a)
    z=jacket('197275','122D48')+P(teal,'M12 80Q7 67 22 64L33 69L42 87Q20 78 12 80Z M43 88L59 69L69 69L63 81Z')
    z+=h+B(ice,29,81,2,11,1)+B(ice,52,81,2,11,1)
    z+=P('293D5D','M51 92L54 57Q54 54 58 54L96 50Q99 50 99 53L96 88L91 94H46Z')
    z+=P('176789','M57 58L96 54L93 84L55 87Z')+P('2095AC','M57 58L94 55L56 77Z')
    z+=P(snow,'M63 63L72 69L62 78L60 75L67 69L61 66Z M73 75L85 74L85 77L73 78Z')
    z+=P(metal,'M40 91L96 86Q97 93 93 94L47 97Q41 97 40 91Z')+P(ice,'M41 91L94 87L90 89L45 94Z')
    return z

@change(1075,1092,'Pintura con boina asimétrica, delantal, pincel y paleta con empastes')
def artist(i,k,a):
    h,p=portrait(a)
    z=jacket('FFF2D6','244869')+P('2C5783','M20 74L27 72L31 85H56L64 73L69 77L65 95H25Z')+h
    z+=P('92213F','M12 27C-3 15 24 6 46 4C69 0 83 11 74 19L65 24Q35 21 16 31Z')
    z+=P('DF2E48','M10 24C3 11 55 -1 70 9Q81 16 65 21Q34 17 10 24Z')+P('FF7881','M12 18Q23 9 44 8Q28 11 12 18Z')+B('932842',44,0,4,7,2)
    z+=P('863C30','M62 88L83 48L89 50L66 91Z')+P(silver,'M80 53L83 45L90 48L86 56Z')+P(tire,'M82 46Q80 41 95 31Q96 48 89 49Z')+P('EA505F','M84 43L95 31L93 41Z')
    z+=P('934B2C','M79 93Q80 85 88 84C101 81 98 68 87 62C64 50 42 73 51 89Q60 102 75 98Z')
    z+=P('F4AF62','M77 92Q77 84 87 82C101 77 91 65 81 62Q60 57 52 78C49 94 67 99 75 95Z')
    z+=D('884131',71,85,4)+D(tire,72,86,3)
    for x,y,c in [(59,85,plum),(61,74,blue),(71,67,red),(83,71,gold)]:
        z+=T(P(c,'M44 51Q45 46 53 45Q60 55 49 55Q44 55 44 51Z')+P(mix(c,snow,.52),'M46 51Q46 48 52 47L48 51Z'),x,y,.85)
    return z

@change(1093,1110,'Piloto con visera, alas en la gorra, charreteras y corbata')
def captain(i,k,a):
    h,p=portrait(a)
    z=jacket('283F66',snow)+P(tire,'M39 77H50L47 82L49 91L45 96L40 89L42 82Z')
    z+=P(gold,'M13 80L25 75L26 78L14 83Z M16 84L27 79L28 81L18 86Z M62 75L75 80L73 83L61 78Z M60 79L72 84L70 86L59 81Z')
    z+=h+p[:5]+P('141E32','M17 24Q44 29 72 24Q65 39 44 36Q20 35 17 24Z')+P('506590','M20 26Q44 31 68 26Q52 36 33 32Z')
    z+=P(gold,'M23 13L38 15L42 19L29 18Z M48 19L51 15L65 13L60 18Z M18 24Q44 21 70 24Q42 29 18 24Z')
    return z+D('FFEF99',45,14,2)

@change(1129,1146,'Bomberos con chaqueta reflectante, casco con insignia y hacha de rescate')
def brigade(i,k,a):
    h,p=portrait(a)
    z=jacket('93704C','483C35')+P('4D443F','M13 78L24 70L42 85L32 92Z M72 78L62 71L47 86L56 92Z')
    z+=P('F1E347','M9 85L39 89V94L7 90Z M48 89L80 85L81 90L48 94Z')+B(tire,42,81,5,15,2)+h+p[:8]
    z+=P('8B432A','M67 93L85 50L91 52L74 96Q68 100 67 93Z')+P('EEB077','M69 94L86 51L89 52L72 94Z')
    z+=P('AB293E','M75 41Q80 48 98 51L96 63L87 58L73 61Z')+P('F83C41','M76 43L97 52L96 60Q86 55 75 58Z')+P(ice,'M75 41Q70 49 73 61L78 59L80 45Z')
    return z

@change(1147,1164,'Policía con gorra de plato, escudo e insignias en el uniforme')
def patrol(i,k,a):
    h,p=portrait(a)
    z=jacket('3375CE','173464')+P('204581','M23 72L34 70L41 83L28 85Z M54 70L65 73L60 85L47 83Z M42 83H46V96H42Z')
    z+=h+p[:4]+P(gold,'M37 12L44 9L51 12C51 19 50 21 44 24Q36 21 37 12Z M59 82L64 80L69 82Q69 90 64 92Q59 90 59 82Z')
    z+=star('995123',44,16,5,5,.45)+B(metal,18,84,12,4,1)+B(ice,19,84,7,2,1)
    return z


# Quadrupeds. Distant limbs are darker and break at a different point in the
# stride. Draw the nearer shoulder and the flank across the tops of the legs.
def eye(x,y,r=2):
    return D('271F30',x,y,r)+D(snow,x-r*.28,y-r*.35,r*.39)
@change(2614,2614,'Gorila de espalda plateada, con hombros altos y apoyo sobre los nudillos')
def gorilla(i,k,a):
    c='524C60';u='817887';b='302B41';p='AA8791'
    z=P(b,'M46 46Q39 65 34 71L32 83Q34 89 17 87Q13 83 19 80Q17 60 23 55L31 43Z M79 55L88 59Q89 71 96 76Q100 83 91 86H81L84 77L69 66Z')
    z+=P(c,'M28 34Q43 10 66 32C78 40 95 36 94 52Q92 62 81 70Q74 76 81 82L78 91H62Q57 87 65 82L61 71Q61 66 65 62Q46 66 34 56Z')
    z+=P('9892A2','M35 32Q51 15 70 36Q95 36 92 55C82 46 66 60 52 50Z')
    z+=P(b,'M68 62Q79 44 91 57Q83 56 74 68Q71 76 74 82L78 88L64 88L69 83L65 72Z')
    z+=P(b,'M51 31C66 43 53 60 49 69L48 82Q56 90 45 93H32Q25 89 31 81Q24 61 34 52Q24 35 33 31Z')
    z+=P(c,'M47 29C66 31 54 54 46 63L42 81L33 84Q26 64 37 56Q24 40 47 31Z')
    z+=P(u,'M39 34Q52 29 54 44Q46 34 35 52Z M32 72Q30 62 39 59L35 74Z')
    z+=P(b,'M9 34Q8 23 15 21Q20 5 31 11Q43 13 44 37L41 49L36 45L33 51Q18 57 10 47C1 46 0 38 9 34Z')
    z+=P(c,'M11 31Q15 20 24 13Q34 9 38 24L35 31L32 28L30 35Z')
    z+=D(u,36,32,5)+D(b,35,33,3)
    z+=P('1F1A2C','M7 32Q12 24 18 27Q25 24 31 29L27 36L24 42L11 38Z')
    z+=D('645365',15,40,11,8)+P(p,'M7 42Q16 47 24 43L20 46L10 45Z')
    z+=D(b,12,37,7,4)+D('181623',8,37,1.9)+D('181623',14,37,2)
    z+=D('DEAE5C',21,31,3,2.4)+eye(21,31,1.7)
    for x in (34,39,44):z+=D('59495C',x,88,2,2.6)
    return z

@change(2638,2638,'Bisonte de perfil con joroba, barba y mechones sobre la cruz')
@change(2640,2640,'Buey con cornamenta, musculatura del cuello y pezuñas separadas')
@change(2641,2641,'Búfalo de agua con cuernos largos curvados y patas en movimiento')
@change(2642,2642,'Vaca con manchas irregulares, hocico y ubres bajo el vientre')
def bovine(i,k,a):
    bison=i==2638;buffalo=i==2641;cow=i==2642
    c,b,h,t={2638:('89553F','432F35','BE8152','533337'),2640:('BC7243','79412D','E7A463','A75C35'),2641:('55566A','2C3044','9695A0','404257'),2642:('F3ECE2','948F92','FFFEFA','3C3742')}[i]
    hoof='352838';horn='DAAE7B'
    z=P(b,'M32 46L44 51L47 67L41 83L44 86L33 87L39 66Z M62 49L77 50Q71 66 82 67L76 85H69L73 71L62 61Z')
    z+=P(hoof,'M33 83L42 82L43 87H32Z M69 82L76 81L78 86H67Z')
    z+=P(b,'M86 34Q95 37 94 53Q94 59 98 62L95 71Q90 66 91 59Q93 41 83 40Z')
    if cow:z+=P('EF90A2','M56 59H78Q77 69 70 69V74H67V69H62L60 74L58 72V67Z')
    z+=P(b,'M24 37Q32 24 44 29Q59 34 74 31C90 26 97 41 89 56Q86 61 89 68L90 85L81 87L82 71L73 61Q54 69 35 64L28 85H20Q25 68 23 59Z')
    z+=P(c,'M24 38Q32 25 43 30Q60 36 76 32C91 29 94 40 87 56L87 67L88 83H84L84 70Q76 63 75 58Q54 68 35 61L27 82H23Q28 64 24 59Z')
    z+=P(h,'M35 33Q59 38 76 33Q84 31 87 37Q66 36 60 46L53 39Z M78 57Q72 50 81 42L78 50Z')
    z+=P(shade(c,.24),'M73 40Q65 55 78 63Q60 57 73 40Z M30 78L33 58Q41 55 38 45Q45 57 37 62Z')
    if cow:
        z+=P(t,'M29 33C43 23 53 33 54 38Q51 49 40 45Q37 58 26 49Z M60 34L75 32Q90 28 90 42Q86 51 84 44C76 36 73 55 63 52Q56 48 60 34Z M43 62C41 52 54 49 59 58L60 63Z')
    if bison:
        z+=P(t,'M14 39C20 22 32 12 46 17Q59 18 68 34L61 34L62 43L56 40L55 52L50 49L45 62L41 58L36 71L31 65L27 70L25 61L18 60Z')
        z+=P(c,'M20 33Q31 12 48 20Q57 21 64 32L54 29L59 36L48 32L43 43L42 36L33 47Z')+P(h,'M30 25Q42 11 57 27L46 23L42 27L41 23Z')
        z+=P(b,'M7 51Q8 61 16 70L16 65L20 70L22 59Z')
    z+=P(hoof,'M21 82L28 82L29 88H18Z M82 82L90 82L92 87H78Z')
    z+=P(t,'M13 31Q25 23 37 34L45 40L41 55L35 51L32 60L23 53L16 61Q4 60 4 52Q12 43 13 31Z')
    if cow:z+=P(c,'M17 33L23 30Q25 43 18 54L9 52Z')
    z+=P(h,'M11 48L16 32L20 31L16 41Z M24 36Q30 27 41 36L33 40Z')
    z+=P(b,'M27 37Q35 30 42 35Q37 45 27 40Z')+P('E39580','M29 38Q34 35 38 36L32 39Z')
    if buffalo:
        z+=P('B6A690','M14 36Q3 35 4 17Q8 29 20 30Z M23 29Q47 26 48 11Q55 28 30 35Z')+P(snow,'M26 30Q41 27 46 20Q40 30 26 32Z')
    elif bison:z+=P(horn,'M14 31Q5 29 9 21L18 27Z M27 31Q34 30 35 23Q39 32 29 36Z')
    else:z+=P(horn,'M13 33Q6 29 7 19Q10 26 19 28Z M24 29Q32 25 34 17Q39 28 30 34Z')
    z+=eye(20,41,2.6)
    z+=D('F3A5A2' if cow else '604350' if buffalo or bison else 'E4A067',12,54,9,6)
    z+=D(hoof,8,53,1.6)+D(hoof,15,53,1.6)+P(hoof,'M8 57Q12 58 16 56Q14 60 8 57Z')
    return z

@change(2644,2644,'Cerdo de perfil con morro levantado, orejas hacia delante y cola en espiral')
def piglet(i,k,a):
    b='AF4F64';c='F58FA0';h='FFD0C7'
    z=P(b,'M34 59V81L43 82L45 61Z M69 61L75 83H82L80 60Z')
    z+=P(b,'M84 38C88 29 99 30 99 38Q99 45 93 44C87 43 90 34 95 36Q96 29 89 27C99 25 100 38 94 38Q91 38 92 41Q95 44 97 38C96 33 90 33 86 41Z')
    z+=P(b,'M12 41Q14 27 30 31C55 12 100 26 91 57Q89 64 87 68L90 83H80L71 67Q53 74 36 68L31 84H21L23 68Q12 64 9 59H3V43Z')
    z+=P(c,'M11 44Q18 27 30 33C50 16 100 24 89 56Q83 64 85 70L87 81H81L75 65Q51 71 33 65L30 82H24L25 65Q14 63 9 57V46Z')
    z+=P(h,'M25 42Q54 10 83 33Q56 23 40 40Z M14 41L18 34L21 36Z')
    z+=P('DB657B','M29 63Q49 70 68 63Q42 75 29 63Z M75 40Q64 53 76 62Q59 54 75 40Z')
    z+=P(b,'M11 41L13 24L25 32Z M24 37Q33 21 43 23L38 42Z')+P('FCABAC','M13 37L14 27L22 33Z M26 36Q31 27 41 25L37 39Z')+P('CF637C','M31 35L39 28L36 37Z')
    z+=eye(20,45,2.5)+D('DA607F',9,52,7,9)+D('FFAFB2',8,51,6,8)+D(b,5,50,1.5,2.5)+D(b,10,51,1.5,2.5)
    z+=P('703648','M21 81H31V85H20Z M35 79H43V83H35Z M75 80L82 79V83H75Z M80 81H89L90 85H80Z M12 58Q16 61 22 56Q20 63 12 58Z')
    return z


@change(2654,2654,'Elefante de perfil con oreja plegada, colmillo, trompa y patas en movimiento')
@change(2655,2655,'Mamut con frente abombada, mechones largos y colmillos curvados')
def elephant(i,k,a):
    wool=i==2655
    b,c,h,s=('592D28','98502E','CC8044','71382A') if wool else ('394467','7C8BA9','B9C9E0','546786')
    z=P(b,'M36 51H52Q58 67 53 73L50 87Q42 91 40 86L42 70Z M64 60L77 50L83 67Q87 71 91 78Q92 82 83 84Q70 72 64 60Z')
    z+=P(s,'M86 34Q96 33 97 55L99 61L96 65Q92 62 94 57Q95 40 86 39Z')
    z+=P(b,'M28 34Q38 13 67 21Q92 22 92 44Q93 54 86 65L86 88Q77 93 71 89L70 63Q57 69 43 65L39 72L37 91Q26 95 22 91Q25 84 25 72L20 50Z')
    z+=P(c,'M28 34Q40 15 69 23Q92 25 90 45Q91 52 84 64V87Q79 90 74 87L71 60Q59 67 42 61L37 70L35 89Q29 92 25 89L27 70L23 47Z')
    z+=P(h,'M41 25Q73 13 86 36Q72 22 57 31Z M81 61Q90 50 86 38Q86 48 81 53Z M27 72Q30 72 32 68L29 85Z')
    z+=P(s,'M73 40Q64 56 77 69Q59 55 73 40Z M31 60L52 39Q48 62 36 69Z M74 75Q80 78 84 73Q80 80 74 75Z')
    if wool:
        z+=P(s,'M30 30C35 7 62 8 72 22Q84 22 90 39L93 59L88 56L87 72L81 67L77 74L72 69L67 72L64 63L59 69L55 63L49 67L44 65L39 74L35 68L29 75L24 72L24 56Z')
        z+=P(c,'M31 33Q48 1 71 25Q87 25 91 45L85 37L88 58L78 45L74 57L67 37L62 53L54 37L51 48Z')
        z+=P(h,'M40 23Q56 8 72 29L62 24L61 29L56 22L49 29L50 23Z M75 29L82 39L75 35Z')
    z+=P(b,'M12 42Q10 19 29 18Q44 17 51 35Q49 59 32 61L25 61Q21 61 19 73C16 93 0 84 2 72Q4 68 8 76Q12 77 11 67Z')
    z+=P(c,'M14 41Q12 20 29 20Q44 20 49 36Q43 60 31 58L24 59Q19 60 17 72Q14 88 4 77Q2 72 6 76Q13 82 13 68Z')
    z+=P(h,'M15 38Q18 19 38 24Q22 21 15 47Z M14 52Q16 62 13 74L17 58Z')
    z+=P(s,'M13 54L18 55L13 56Z M13 59L17 60L13 61Z M12 64L16 65L13 66Z M27 53Q32 58 34 66L41 58Q50 56 52 40L30 32Z')
    if wool:
        z+=P(b,'M13 43L9 47Q11 20 27 15Q43 14 48 28L35 27L32 36L25 31L20 40L18 35Z')
        z+=P(c,'M12 35Q22 10 39 22L25 24L20 31L20 27Z')
    ear=P(b,'M31 32C42 17 63 22 60 38Q57 48 54 57Q47 64 39 56Q31 51 31 32Z')
    ear+=P(c,'M32 33Q46 18 57 30Q61 35 52 55Q43 64 33 47Z')+P('7D382B' if wool else '9D8FA6','M35 36Q44 24 54 32Q53 49 47 54Q36 51 35 36Z')
    ear+=P(h,'M34 38Q39 23 54 28Q38 29 34 38Z')
    z+=T(ear,38 if wool else 46,45 if wool else 42,.56 if wool else 1)
    z+=eye(23,43,2.7)+P('FFE9BF','M26 54Q18 77 1 51Q12 85 32 56Z' if wool else 'M26 54Q23 64 15 66Q26 69 30 55Z')
    for x,y in [(30,89),(79,87)]:
        for t in [-4,0,4]:z+=D('DFBD91' if wool else 'B6CADF',x+t,y,1.65,2)
    return z
@change(2656,2656,'Rinoceronte con dos cuernos de distinto tamaño, pliegues y patas escalonadas')
def rhino(i,k,a):
    z=P('424D68','M37 53L54 55L49 84H37L40 72Z M64 53L76 54Q81 71 96 77L87 83Q70 77 64 53Z')
    z+=P('3B4661','M12 48Q26 26 39 28Q51 17 70 28C86 22 102 37 92 55L83 68L83 86H70Q68 77 71 65Q54 73 41 65L35 86H22L28 63L17 70Q5 72 2 64Z')
    z+=P('8795AB','M5 61Q23 30 38 31Q51 20 69 31C89 22 101 41 90 55Q81 64 81 72L80 83H72L74 62Q61 70 41 62L34 83H25L32 60L14 68Q5 69 5 61Z')
    z+=P('B7C7DA','M32 37Q50 22 65 30Q48 29 40 41Z M71 34Q89 22 93 44Q87 31 71 34Z M10 59L22 44L26 47Z')
    z+=P('536784','M39 32Q29 48 41 64Q34 43 39 32Z M71 30Q58 48 74 68Q64 49 71 30Z M74 64Q75 49 85 47Q80 53 74 64Z M41 64Q49 55 45 42Q53 57 41 64Z')
    z+=P('475570','M23 39Q17 33 20 25Q31 27 30 39Z M29 38Q33 28 43 28Q41 38 29 38Z')
    z+=P('D1A8AE','M22 28L28 36L23 35Z M32 36L40 30L36 36Z')
    z+=P('B49A7F','M8 58Q0 45 3 26Q8 44 21 47Z M18 45Q13 38 15 30L26 41Z')
    z+=P('FFF0CB','M10 55Q3 45 3 27Q7 42 18 48Z M19 43L15 31L24 41Z')
    z+=eye(27,45,2.4)+D(tire,10,60,2,1.6)+P(tire,'M7 65Q18 67 23 58Q20 67 7 65Z M24 82H35V86H22Z M71 82H83V86H70Z')
    return z


@change(365,370,'Puño frontal con nudillos en arco y pulgar recogido por debajo')
def punch(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M14 39L17 32Q18 20 33 23Q39 10 54 18Q66 9 78 22Q95 18 95 39L95 62Q101 75 91 81L71 85Q57 87 49 75Q42 80 34 75Q18 77 17 70Q2 73 3 55Q2 31 14 39Z')
    z+=P(m,'M13 44L21 33Q24 23 37 29Q45 13 54 23Q69 12 78 27Q91 22 93 37L93 62Q98 78 88 79Q65 88 50 71L19 67L10 62Z')
    z+=P(b,'M15 45Q23 29 32 33L44 25L71 22Q85 17 90 44L88 71Q70 83 63 71L46 74L28 71L13 67Z')
    for x,y,s,tilt in [(14,51,.80,3),(31,48,.94,-2),(52,45,1.05,-1),(75,46,1.04,-3)]:
        digit=P(b,'M39 59L40 34Q40 24 51 24Q61 24 61 39L62 66Q62 76 52 76Q39 76 39 59Z')
        digit+=P(c,'M41 57L41 34C41 23 58 22 59 35L59 65Q59 73 51 73Q42 73 41 57Z')
        digit+=P(l,'M42 43Q41 22 55 28Q46 28 45 45Z')
        digit+=P(m,'M43 66Q51 72 56 65Q54 73 47 71Z')
        z+=T(digit,x,y,s,tilt)
    z+=P(c,'M83 29Q95 29 91 62Q98 73 87 78Q76 81 65 79L60 76L79 73Q88 70 86 55Z')
    return rim(z,j)

@change(371,382,'Choque de puños de perfil con índice arqueado, pulgar cruzado y muñeca alineada')
def bump(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M96 16Q83 20 61 19L24 21C10 22 6 28 5 38L4 57Q2 70 14 71L19 71C18 79 25 86 34 82L58 74C73 70 76 52 93 52Q100 36 96 16Z')
    z+=P(m,'M94 19C69 23 50 20 25 23Q7 24 7 39L6 58Q5 69 16 69L22 68C20 79 25 83 34 80L56 72C72 69 76 50 92 50Q99 35 94 19Z')
    z+=P(c,'M94 20L65 23Q53 22 23 24C12 24 8 30 8 42Q6 60 11 65Q18 70 24 63L45 51L63 63Q81 45 94 45Z')
    z+=P(b,'M17 37Q28 44 43 41Q42 56 33 62L20 71L17 67Q29 62 25 50Q22 45 17 37Z')
    z+=P(m,'M29 45L40 44Q39 51 35 54Z M20 46Q25 55 18 62Q21 55 20 46Z')
    z+=P(e,'M48 42Q50 55 31 62C11 68 20 88 36 81L60 73Q75 65 78 55L63 62Z')
    z+=P(c,'M42 39Q49 55 30 64C13 71 24 85 35 79L57 71Q65 67 77 53L64 58Z')
    z+=P(l,'M10 44Q6 24 30 25L76 23C55 29 38 26 23 30Q15 31 10 44Z M24 73Q24 67 44 60L34 68Z M77 27L94 21L94 25Z')
    z+=P(m,'M17 36Q21 47 25 48L20 38Z M50 33Q65 37 77 31Q68 39 50 33Z M38 64Q41 68 40 73L39 68Z M80 29Q76 39 82 44Q81 40 80 29Z')
    z=rim(z,j)
    return z if i<377 else T(z,mirror=True)

@change(471,476,'Pierna con volumen continuo entre muslo, rótula, gemelo y empeine')
def leg(i,k,a):
    j=skin(k);e,b,m,c,l,w=ramps[j]
    z=P(e,'M59 3Q77 4 86 17C86 28 68 43 61 53C64 70 51 74 53 86Q58 98 48 98H16Q7 97 12 90L26 86L39 78C41 69 32 56 36 45L49 11Q52 4 59 3Z')
    z+=P(m,'M59 5Q74 5 84 17C82 28 63 43 59 52C62 66 48 79 51 87Q56 96 46 96L16 95Q9 92 20 90L31 86L41 78Q40 63 37 54Q36 47 51 12Z')
    z+=P(c,'M57 5Q77 6 82 19Q75 30 61 41Q55 48 53 56L45 81Q49 88 49 92L16 93Q34 87 42 79Q42 69 38 54C36 47 47 32 49 21Z')
    z+=P(b,'M56 49Q57 41 75 30L59 51Q63 62 50 73Q56 60 52 56Z M41 81Q45 81 45 87L42 85Z')
    z+=P(l,'M40 43Q46 33 53 14Q57 4 67 10Q57 10 55 20L48 35Z M40 52Q39 48 46 47Q47 52 40 52Z M40 57L45 62L44 77Z M22 90L38 84L32 89Z')
    z+=P(m,'M40 53Q46 56 50 51Q47 58 40 53Z M16 90Q22 90 20 95Z M24 91L26 95H25Z M32 85L41 81L38 84Z')
    return T(rim(z,j),50,50,1,mirror=True)


# Instrument and tool silhouettes follow the working edge, neck or grip.
walnut='652D27'
oak='AF5125'
maple='E68737'
amber='FFBC62'
@change(3282,3282,'Violín con cintura excavada, efes, cordal, puente, clavijas y arco independiente')
def violin(i,k,a):
    z=P(walnut,'M46 35L47 10Q41 2 50 1Q59 2 53 10L54 35Z')
    z+=P(oak,'M47 29L48 7Q44 3 51 3Q54 3 51 9L52 29Z')+D(amber,49,5,2,1.2)
    for n in range(4):
        x=43 if n%2 else 57;y=10+3*n
        z+=B(walnut,min(x,50),y-1,8,2,1)+D(tire,x,y,2.4,1.8)
    z+=P(walnut,'M50 29C33 28 28 38 32 49Q41 50 34 60C17 73 27 96 50 96C73 96 83 73 66 60Q59 50 68 49C72 37 67 28 50 29Z')
    z+=P(maple,'M50 30C36 29 30 39 34 47Q43 51 35 62C20 73 29 92 50 92C71 92 80 74 65 62Q57 51 66 47C70 36 62 29 50 30Z')
    z+=P(oak,'M36 64C25 78 35 89 47 90Q32 86 36 64Z M53 91C76 88 77 70 63 63Q60 82 53 91Z M57 32Q70 39 62 47L57 47Z')
    z+=P(amber,'M35 44Q36 34 45 34L43 48L42 61Q41 68 31 73C45 56 41 52 35 44Z M34 78Q37 85 43 85Q38 83 34 78Z')
    z+=both(P(walnut,'M41 54C36 56 44 66 37 66C33 66 36 61 38 64C40 61 37 57 39 53C41 49 45 54 41 54Z'))
    z+=P(tire,'M47 16L53 16L55 52L45 52Z M46 72L55 72L52 91L48 91Z')
    z+=B(walnut,42,62,16,5,2)+B('FFE1A2',42,61,16,3,1)
    for dx in [-2.4,-.8,.8,2.4]:
        z+=P(silver,f'M{50+dx*.6} 17L{50+dx*1.35} 74h.78L{50.7+dx*.6} 17Z')
    z+=D(tire,38,83,8,5)+D(slate,37,81,5,2)+P(coal,'M42 91Q50 94 58 91Q54 97 42 94Z')
    bow=P(walnut,'M47 2Q46 1 43 2L44 8L46 8Q50 45 47 94Q48 98 51 95Q54 51 48 3Z')
    bow+=P(amber,'M46 4Q51 46 49 77L48 81Q49 37 45 5Z')+B('FFDD98',43,6,2.4,81,1)
    bow+=B(tire,42,81,9,10,1.2)+D(snow,46,87,1.2,1.2)+B(silver,47,77,5,4,1)
    return T(z,45,52,1.09,39)+T(bow,67,50,1,-25)
@change(3292,3292,'Auricular con empuñadura cóncava, cápsulas acústicas y rejilla en perspectiva')
def receiver(i,k,a):
    z=P(coal,'M5 18Q8 9 23 5Q30 2 34 10L43 29Q45 34 37 38L31 42Q37 59 58 69L64 60Q67 54 73 57L93 68Q99 72 92 84Q85 97 76 96C48 92 9 55 5 28Z')
    z+=P(slate,'M7 19Q9 11 25 7Q30 6 33 12L40 28Q41 32 31 36Q23 39 30 49Q45 69 59 73L67 60Q69 57 74 60L92 70Q96 74 87 85Q83 91 77 91C47 85 7 47 7 19Z')
    z+=P(tire,'M12 30Q44 75 82 87Q71 102 28 57Q14 39 12 30Z M26 37L41 29Q44 33 29 40Z M60 73L68 59L72 61L65 77Z')
    z+=P(metal,'M9 22Q9 13 24 9Q29 8 30 12Q18 14 9 22Z M21 29L33 23Q36 23 37 27L23 34Z M28 48Q40 67 59 74Q44 73 28 48Z M69 64Q72 61 75 63L91 72Q92 76 88 77Z')
    z+=P(ice,'M11 18Q16 10 25 11Z M72 63Q75 62 87 71Z')
    for x,y in [(27,29),(31,27),(35,25),(77,70),(81,72),(85,74)]:z+=D(tire,x,y,1.3,1)
    return z
@change(3417,3417,'Destornillador de punta plana biselada con mango acanalado y virola')
def driver(i,k,a):
    z=P(deep,'M46 50V17L44 12L46 0H54L56 12L54 17V50Z')
    z+=P(silver,'M47 50V16L45 11L47 1H52L54 11L52 16V50Z')+P(snow,'M48 46V16L47 12L49 2L50 12V46Z')
    z+=B(tire,42,39,16,7,2)+B(metal,43,39,9,6,1)+B(snow,45,39,3,5,1)
    z+=P(navy,'M37 46Q37 42 43 42H57Q63 42 63 46Q63 49 59 52L63 62V88Q63 99 50 99Q37 99 37 88V62L41 52Q37 49 37 46Z')
    z+=P(blue,'M38 46Q38 43 44 43H56Q65 44 57 51L61 62V88Q61 95 50 95Q39 95 39 88V62L43 51Z')
    z+=P(sky,'M39 46Q39 44 56 44Q49 46 47 54L45 63V86Q45 94 40 88V62L44 51Z')
    z+=B(navy,47,59,6,31,3)+B(sky,47,60,2,28,1)+B(navy,56,60,3,29,1.5)
    z+=P(ice,'M40 46Q41 44 48 45L43 47Z M41 64Q42 57 43 62V80L41 85Z')
    z+=B(tire,38,49,24,3,1.5)+B(cyan,40,49,8,2,1)
    return T(z,50,50,1.13,45)


@change(3405,3405,'Hacha con filo curvo, veta del mango y refuerzo del ojo')
def axe(i,k,a):
    z=P(walnut,'M43 7Q48 1 57 7C48 44 66 66 59 96Q57 101 44 98Q41 96 44 89C49 61 36 57 43 7Z')
    z+=P(oak,'M44 9H54C48 46 63 67 56 94L45 96C55 63 36 52 44 9Z')
    z+=P(maple,'M45 32L49 32C45 56 61 80 46 94C55 61 40 56 45 32Z')
    z+=P(amber,'M44 39L46 40Q46 61 52 68Q44 60 44 39Z M46 94Q54 86 55 89L56 92Z')
    z+=P(walnut,'M44 36H53L54 40L44 45Z')
    z+=P('892B2B','M7 6Q30 11 57 7L69 11L67 34Q48 29 36 36L12 49Q0 34 7 6Z')
    z+=P(red,'M9 8Q28 13 55 9L63 12L61 29Q45 27 33 33L12 45Q6 28 9 8Z')
    z+=P(coral,'M13 10L45 12L41 26Q30 24 11 38Z')+P('FFD2BE','M15 11L50 12Q37 17 15 11Z')
    z+=P(deep,'M7 6L17 9Q13 30 23 43L12 49Q0 34 7 6Z')+P(silver,'M7 6L15 9Q10 30 21 43L13 47Q2 34 7 6Z')
    z+=P(snow,'M8 9Q6 35 17 44Q3 36 8 9Z M11 20L14 17L14 25L10 30Z')
    z+=P('9E2539','M53 9L61 10V30L53 29Z')+D(amber,57,18,2,2)
    return T(z,50,53,0.96,32)
@change(3430,3430,'Pala de punta con nervio central, casquillo y asa calada')
def shovel(i,k,a):
    z=B(walnut,45,24,10,52,4)+B(maple,46,24,7,51,3)+B(amber,47,24,2,46,1)
    z+=P('8B2432','M34 5Q34 1 38 1H62Q66 1 66 5V15Q65 19 56 27V31H44V27Q35 19 34 15ZM41 9V14L49 21H51L59 14V9Z')
    z+=P(red,'M35 6Q35 2 38 2H62Q65 2 65 6V14L54 25H46L35 14ZM40 7V14L49 22H51L60 14V7Z')
    z+=B(coral,36,2,27,4,2)+B('FFDDC4',39,2,14,1.5,.75)
    z+=B(tire,44,26,12,6,1)+B(metal,46,26,4,5,1)
    z+=P(tire,'M29 60L44 61V52H56V61L71 60L70 79Q69 88 50 100Q31 88 30 79Z')
    z+=P(metal,'M30 61L46 64V54H54V64L70 61L68 78Q65 87 50 98Q34 87 32 78Z')
    z+=P(silver,'M34 65L46 67Q46 76 50 96Q34 82 34 76Z M58 69L69 64L66 79L57 89Z')
    z+=P(deep,'M44 57L49 57L50 86L44 74Z M54 60L56 74L51 84L52 59Z M61 65L68 63Q63 80 55 89Z')
    z+=P(ice,'M47 54H50L49 79L47 73Z M32 66L35 66L36 78L43 90Q31 81 32 66Z M51 97Q69 81 68 75Q70 83 51 97Z')
    z+=B(slate,28,59,16,5,2)+B(slate,56,59,16,5,2)+B(silver,29,59,13,2,1)+B(silver,57,59,13,2,1)+D(tire,51,58,1.5,1.5)
    return T(z,50,50,1.1,39)
@change(3165,3165,'Palo de hockey con cinta textil, pala curvada y disco de goma')
def hockey(i,k,a):
    z=P(tire,'M13 60Q15 58 20 61L40 74L84 6Q86 3 93 9L48 85Q44 93 36 89L9 74Q5 71 13 60Z')
    z+=P(slate,'M15 61L41 77L85 6L90 9L44 85Q41 88 36 86L10 72Z')
    z+=P(silver,'M41 78L84 7L86 8L44 78Z M11 70L15 62L34 74Q14 65 11 70Z')
    z+=P(red,'M69 27L84 4Q86 2 94 9L79 33Z')+P(coral,'M70 27L85 5L88 7L74 29Z')
    for j in range(3):
        x,y=14+j*6,61+j*3.65
        z+=P(ice,f'M{x} {y}l4 2.4l-4.9 13l-4 -2.5Z')+P(metal,f'M{x-5} {y+13}l4 2l-.9 2l-4 -2Z')
    z+=B(coal,62,77,32,14,5)+D(coal,78,89,16,5)+B(slate,63,77,23,11,4)+D(tire,78,77,16,6)+D(deep,78,76,15,5)+D(slate,77,75,13,4)
    return z+P(metal,'M65 76Q72 69 89 75Q76 72 65 76Z M65 82L69 83L69 90L65 88Z')
@change(3166,3166,'Lacrosse con bolsillo tejido, garganta, cinta de agarre y pelota en volumen')
def lacrosse(i,k,a):
    z=B(navy,46,31,8,68,2)+B(metal,47,31,5,65,2)+B(snow,48,31,1.5,60,.75)
    z+=B(tire,45,75,10,24,2)+B(deep,46,75,4,23,2)
    for y in range(76,98,5):z+=P(slate,f'M46 {y}l8 3v2l-8 -3Z')
    z+=P(navy,'M45 43Q19 10 34 4Q50 -3 66 4Q81 10 55 43ZM36 10Q32 17 49 37H51Q68 17 64 10Q50 4 36 10Z')
    z+=P(teal,'M46 41Q21 9 35 5Q50 -1 65 5Q79 9 54 41ZM35 10Q31 17 49 38H51Q69 17 65 10Q50 4 35 10Z')
    z+=P(cyan,'M32 17Q26 2 52 4Q30 5 32 17Z M53 39Q68 18 68 10Q71 18 53 39Z')
    for flip in (False,True):
        net=[]
        for x,y,u,v in [(35,11,45,6),(36,17,55,6),(38,23,64,8),(41,28,67,13),(44,33,64,21),(48,38,61,30)]:
            net+=P(metal,f'M{x} {y}L{u} {v}v1.8L{x} {y+1.8}Z')
        z+=T(net,mirror=flip)
    z+=B(tire,44,40,12,5,2)+B(cyan,45,40,6,3,1)
    z=T(z,47,52,1.16,42)
    return z+D(slate,78,78,14,14)+D(silver,78,77,13.3,13)+D(ice,76,75,11,10)+D(snow,73,71,6,5)


@change(3366,3366,'Lápiz de madera con mina, tres planos de esmalte y goma engastada')
def pencil(i,k,a):
    z=P(walnut,'M40 11Q40 1 50 1Q60 1 60 11V77L52 98Q50 102 48 98L40 77Z')
    z+=P('FFDC95','M41 66H59V77L51 97H49L41 77Z')+P(maple,'M55 73L59 77L51 96Z')+P('FFF3D1','M43 69L48 75L50 95L45 84Z')
    z+=P('D77911','M41 18H59V77L55 74L51 76L47 73L41 77Z')+P(gold,'M41 18H55V74L51 76L47 73L41 77Z')
    z+=P('FFEC83','M41 19H47V73L41 77Z')+P('F7A198','M41 11Q41 2 50 2Q59 2 59 11V15H41Z')+P('CC4052','M52 2Q59 3 59 11V14H54Z')
    z+=B(tire,39,12,22,10,2)+B(metal,39,12,21,8,2)+B(ice,42,12,6,8,1)+B(slate,39,16,22,1.3,.5)
    z+=P(coal,'M46 91H54L52 98Q50 101 48 98Z')+P(slate,'M47 91L50 97V91Z')
    return T(z,50,50,1.16,45)
@change(3428,3428,'Imán de herradura con polos en acero pulido y radio interior continuo')
def magnet(i,k,a):
    z=P('871C32','M7 47C7 -11 93 -11 93 47L90 91Q90 96 85 96H65Q61 96 61 91L66 48C68 20 32 20 34 48L39 91Q39 96 35 96H15Q10 96 10 91Z')
    z+=P('D72C3B','M9 46C9 -9 91 -9 91 46L89 72L65 72L68 45C69 15 31 15 32 45L35 72L11 72Z')
    z+=P(red,'M10 48C8 3 70 -12 87 30Q46 -3 25 35Q20 59 24 72H11Z')+P(coral,'M14 54C7 17 45 -7 75 13C33 2 18 27 14 54Z')
    z+=P('FFB4A8','M17 29Q25 9 47 8Q28 12 17 29Z')
    z+=both(P(deep,'M9 68H37L39 92Q39 96 35 96H14Q10 96 10 92Z')+P(silver,'M10 69H34L36 91H12Z')+P(ice,'M13 69H19L21 91H14Z')+P(metal,'M30 69H36L38 91H32Z')+P(slate,'M12 92H37L35 95H14Z'))
    return z
@change(3130,3130,'Petardo con mecha trenzada y chispa separada de la envoltura')
def firecracker(i,k,a):
    z=P('862037','M16 21C16 9 55 9 55 21V87C55 99 16 99 16 87Z')
    z+=P('D52633','M17 22H51V88Q46 100 17 89Z')+P(red,'M20 22H40V92L20 90Z')+P(coral,'M23 25H30V92L23 90Z')
    for y in [28,79]:
        z+=P('CD6215',f'M16 {y}q19 10 39 0v5q-20 11 -39 0Z')+P(gold,f'M17 {y}q15 9 32 2v4q-14 7 -32 -2Z')+B('FFF4B0',23,y+3.4,8,4,1)
    z+=D('A3222B',35.5,20,19.5,8)+D(coral,35.5,19,18.5,7)+D('AB242E',35.5,19,14,4)+D(walnut,35.5,19,5,2.4)
    z+=P(walnut,'M33 20C33 -7 74 -8 75 32Q74 37 71 33C69 1 41 1 38 20Z')+P(amber,'M34 19C36 -6 72 -5 74 31C70 3 40 -6 36 20Z')
    z+=star('EF4029',74,38,19,8,.35)+star(gold,74,38,15,7,.37)+star(snow,74,38,8,6,.45)
    z+=D(maple,89,27,2,2)+D(gold,85,56,2,2)
    return T(z,48,54,.98,23)
@change(3470,3470,'Cigarrillo con ceniza irregular, brasa, filtro y doble hilo de humo')
def cigarette(i,k,a):
    z=P(slate,'M5 51Q2 54 4 66L94 78Q99 75 97 63Z')+P(ice,'M7 51L96 63Q99 66 96 75L6 63Z')+P(snow,'M8 52L95 63L93 67L8 57Z')
    z+=P(walnut,'M70 59L95 62Q101 68 94 78L68 75Z')+P(maple,'M72 59L94 62Q98 67 95 76L70 73Z')+P(amber,'M72 59L94 62Q97 65 96 68L71 65Z')
    z+=P(gold,'M66 59L68 59L66 74L64 74Z')+P(red,'M4 52Q6 48 18 53L16 57L18 60L15 67L4 66Z')+P(gold,'M8 52L16 53L12 58L14 64L6 61Z')
    z+=P(tire,'M4 50L13 52L11 55L14 57L10 62L13 67L3 66Q0 57 4 50Z')+P(metal,'M4 51L10 52L8 56L11 58L3 60Z M6 62L10 64L4 65Z')
    z+=P('8B9DAF','M8 51C-4 34 36 35 20 15C46 37 6 36 8 51Z')+P('BBC6D1','M12 49C20 37 41 41 38 22C51 42 21 40 12 49Z')
    return z


# Links interleave. The opening is a counter, never a disc of opaque paint.
def link():
    z=P(tire,'M30 37C30 9 70 9 70 37V63C70 91 30 91 30 63ZM39 37V63C39 78 61 78 61 63V37C61 22 39 22 39 37Z')
    z+=P(metal,'M31 36C31 10 69 10 69 36V62C69 88 31 88 31 62ZM37 36V62C37 81 63 81 63 62V36C63 17 37 17 37 36Z')
    z+=P(ice,'M32 43Q29 15 52 17Q35 21 35 37V56H32Z M35 65Q44 87 62 70Q47 82 35 65Z M64 33Q68 35 68 41V53L64 57Z')
    z+=P(slate,'M30 48L38 44V52L30 55Z M62 59L70 56V60L62 65Z')
    return z
def crosslink():
    return B(tire,44,31,12,38,6)+B(metal,45,31,9,36,4.5)+B(snow,46,34,3,28,1.5)+B(slate,51,47,3,15,1.5)
@change(3423,3425,'Eslabones de acero entrelazados, con hueco real y unión visible')
def chain(i,k,a):
    if i==3423:
        z=T(link(),50,30,.86)+T(link(),50,70,.86)+P(tire,"M32.8 39H40.6Q40.6 47 46.5 49.5L43 56Q32.5 52 32.8 39Z")+P(metal,"M33.6 39H38.8Q38.5 48 46 51L44 55Q33.5 50 33.6 39Z")+P(ice,"M34.5 39H37Q36.6 46 42 51Q34 48 34.5 39Z")
        return T(z,50,50,1.14,43)
    if i==3424:
        z=T(link(),50,21,.61)+T(link(),50,79,.61)
        z+=T(crosslink(),50,14,.62,-8)+T(crosslink(),50,86,.62,8)
        z+=P(tire,'M43 40L46 31L53 32L49 42L53 46L46 48Z M46 68L51 53L56 52L59 60L55 60L53 69Z')
        z+=P(silver,'M44 40L47 32L51 33L47 42L51 46L47 46Z M47 66L52 54L55 53L57 59L53 57L50 68Z')
        z+=P(red,'M35 44L14 33L18 44Z M35 53L11 56L20 63Z M65 44L84 33L83 43Z M64 53L89 57L80 63Z')
        z+=P(gold,'M29 49L20 46L16 51Z M68 49L81 45L85 51Z')
        return T(z,50,50,1.08,32)
    z=[]
    for y in [22,50,78]:z+=T(link(),50,y,.53)
    for y in [9,36,64,91]:z+=T(crosslink(),50,y,.59)
    return T(z,30,50,.96,-5)+T(z,70,50,.96,5)
@change(2927,2927,'Dos troncos con corte en perspectiva, vetas, nudos y anillos de crecimiento')
def timber(i,k,a):
    bark='5B3328'
    z=P(bark,'M6 48Q6 24 22 24L79 25Q99 36 90 61L82 72L19 72Q7 69 6 48Z')
    z+=P('854832','M8 47Q11 25 23 25L79 26L71 67L14 66Z')+P('AC6640','M8 42Q11 24 27 25L80 27L65 42Q39 36 8 42Z')
    z+=P(bark,'M9 49Q32 37 63 46Q37 44 24 49Z M24 58Q48 52 67 55Q61 63 45 58Z M31 30L68 30L56 33Z M16 64L57 64L61 70L47 67Z')
    z+=P('D18C52','M16 33Q25 23 48 28L28 30L23 34L56 36Z M11 51L39 49Q29 55 11 51Z M34 62Q45 57 53 60Z')
    z+=P(bark,'M36 40L28 21L39 18L47 38Q44 44 36 40Z')+P('AC6640','M36 38L29 21L34 20L40 39Z')+D(amber,34,20,5,2.4)
    for r,c in [(17,bark),(15.5,'DC995D'),(13,'FFE0A1'),(11,'B86936'),(10,'FACA83'),(7,'C46D35'),(6,'FDBA68'),(3,oak)]:
        z+=D(c,76,48,r,r*1.41)
    z+=P(walnut,'M84 28L79 42L81 33L79 34Z M64 61L73 56L67 62Z')
    return T(z,59,38,.85,-33)+T(z,46,63,1.03,20)
@change(3158,3158,'Balón oval con costura tensada y bandas en curva sobre el cuero')
def football(i,k,a):
    z=P(walnut,'M0 50C6 5 94 5 100 50C91 95 9 95 0 50Z')
    z+=P('934125','M1 49C8 8 90 5 99 49C82 87 14 84 1 49Z')
    z+=P('BC5C30','M3 46C14 9 85 10 97 48Q56 24 3 46Z')+P('DB793D','M14 37Q37 10 77 27Q37 25 14 37Z')
    z+=both(P('FFF4D9','M15 28Q21 23 27 23Q12 50 27 77Q20 76 15 70Q4 51 15 28Z')+P('D5B08B','M12 61L20 63L27 77L15 70Z'))
    z+=P(walnut,'M1 50Q48 29 99 50Q45 37 1 52Z')+B(walnut,28,37,44,8,4)+B('FFDDAC',29,38,42,4,2)
    for x in range(32,70,7):
        z+=B(walnut,x-1,33,6,16,3)+B('FFF6E5',x,32,4,14,2)
    return T(z,50,50,1.08,-38)


@change(3408,3408,'Martillo de uña y llave fija en planos separados, con biseles y ojo abierto')
def toolset(i,k,a):
    h=P(walnut,'M43 14H57L56 61L59 93Q58 98 50 98Q42 98 41 93L44 60Z')
    h+=P(oak,'M44 21H55L54 61L57 93Q51 97 43 92L46 60Z')+P(maple,'M45 25H50L49 91L44 93Z')
    h+=P(amber,'M46 23H48V53L46 47Z M45 75L47 91L44 91Z')
    h+=P(tire,'M22 8H34L36 12L43 8Q74 5 80 29Q69 21 59 23L57 30H41L40 25L35 24L33 28H22Z')
    h+=P(metal,'M23 9H33L35 14L44 9Q67 7 76 24Q65 18 58 22L55 27H43L41 23L33 21L31 25L23 24Z')
    h+=P(ice,'M22 9L31 9V16L22 18Z M36 15Q52 2 70 17Q55 11 43 17Z')
    h+=P(slate,'M35 14V22H31V12Z M46 21L56 18L56 27H44Z')
    w=P(tire,'M43 33C30 29 28 7 42 3L41 19Q50 25 59 19L58 3C74 7 70 30 57 33L60 87C61 102 39 102 40 87Z')
    w+=P(metal,'M44 32C32 26 31 11 40 6L39 20Q50 27 61 20L60 6C73 18 63 29 55 32L58 87C60 99 40 99 42 86Z')
    w+=P(ice,'M45 35L49 33L45 80L43 83Z M39 9Q32 21 45 30L39 19Z M55 28Q63 22 66 15Q67 24 55 28Z')
    w+=B(slate,48,38,5.5,39,2.7)+D(tire,50,87,6,6)+D(deep,50,87,4,4)+P(ice,'M44 89Q50 96 56 89Q51 99 44 89Z')
    return T(h,51,52,1.04,-43)+T(w,49,50,1.1,43)
@change(3304,3304,'Minidisco con funda translúcida, obturador y reflejos radiales')
def md(i,k,a):
    z=B(tire,4,5,92,91,9)+B(deep,6,7,88,85,7)+B(slate,8,8,83,81,5)+D(coal,49,50,40,40)+D(silver,49,49,39,39)
    for angle,c in enumerate([ice,'D7EFE5','FBDB9A','E1A5AD','B1A2D8',metal,ice,'CFEAE0','FFF9C2','E1A5AD','B1A2D8',metal]):
        z+=T(P(c,'M50 50L40 13Q50 10 60 13Z'),49,49,1,angle*30)
    z+=D(deep,49,49,14,14)+D(silver,49,49,12,12)+D(tire,49,49,7,7)+D(slate,48,48,4,4)
    z+=B(tire,58,33,38,33,2)+B(metal,59,34,37,29,2)+B(ice,60,35,35,19,1)+B(silver,60,45,36,13,1)
    z+=P(snow,'M61 35H93L61 43Z M12 9H78L19 12Z')+D(coal,12,85,2,2)+D(tire,86,85,2,2)
    return z

