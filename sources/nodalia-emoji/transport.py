# SPDX-License-Identifier: OFL-1.1
"""Rolling stock, road traffic and aircraft. Shared wheel hubs, glass and lamps."""
from wild import P,B,L,D,T,S,navy,ochre,ink,pearl,steel,shadow,teal,sea,gold,blue,cream,red,coral,ivory,walnut,sand,tan,plum,many,snow,both,mix,shade,loop,star,pine
artworks={};titles={}
def draw(k,title,a):
    k=k.replace('\ufe0f','')
    assert k not in artworks
    artworks[k]=a;titles[k]=title
tyre='262C40';rubber='444861';glass='244360';aqua='6FCDE7';ice='CFF5F8';grey='9FB4C9';navyblue='244781';green='229369';crimson='DD2040';sun='FFC031';turquoise='1097AC';orange='F46D25'
def wheel(x,y,r=12,wire=False):
    a=loop(tyre,50,50,20,20,14,14)+loop(steel,50,50,15,15,12,12) if wire else D(tyre,50,50,20)+D(rubber,50,49,16)+D(steel,50,50,13)+D(shadow,50,50,10)
    a+=many(T(B(grey if wire else pearl,49 if wire else 48,37,2 if wire else 4,26,1),50,50,1,angle) for angle in (0,45,90,135))+D(navy,50,50,6)+D(pearl,50,50,3)
    return T(a,x,y,r/20)
def wheels(xs,y,r=12,wire=False):return many(wheel(x,y,r,wire) for x in xs)
def panes(x,y,w,h,n):
    a=many(B(glass,x+i*w,y,w-2,h,2) for i in range(n))
    a+=many(P('5785AC',f'M{x+i*w+1} {y+1}h{w-4}v{h*.43}l{4-w} {h*.28}Z') for i in range(n))
    return a+many(P(ice,f'M{x+i*w+2} {y+2}h{w*.46}l{-w*.46} {h*.51}Z') for i in range(n))
def headlamp(x,y,w=11):return B(navy,x,y,w,7,3)+B(cream,x+1,y+1,w-2,4,2)
def beacon(x,y):
    return B(tyre,x-13,y+4,26,5,2)+B(red,x-12,y,12,7,2)+B(blue,x,y,12,7,2)+B(snow,x-9,y+1,5,2,1)+B(ice,x+3,y+1,5,2,1)
a=P(tyre,'M4 35L16 32L20 58H88L98 64V70H5Z')+P(crimson,'M2 25H19L21 48H9Z M12 53L32 32L51 44H70L94 56V64H7Z')+B(coral,1,24,20,5,2)
a+=P('FF4F3B','M6 57L33 33L42 39L25 56L75 48L95 58L46 65H8Z')+P(snow,'M27 58L35 44L38 44L33 54L68 49L65 52Z M84 58L95 60V63H86Z')
a+=D(navy,51,38,12)+D(sun,51,36,10)+B(ink,48,33,16,7,3)+P(aqua,'M51 34H62L55 38H51Z')+P(tyre,'M41 44H61L69 40L74 43L63 50H46Z')
a+=B(red,24,51,32,14,4)+P(cream,'M38 52H51L43 63H39L44 55H38Z')+B(tyre,83,63,16,6,2)+wheels([21],63,16)+wheel(79,64,13)
draw('🏎','Coche de carreras',a)
for scooter in (False,True):
    a=wheels([20,80],68,17,True)
    a+=L(steel,6,(65,32),(80,68))+L(navy,5,(56,29),(66,28),(72,47))+L(tyre,4,(63,29),(56,17),(51,16))+D(steel,50,15,5,4)
    if scooter:
        a+=P(teal,'M4 60Q8 38 29 38L41 49L44 60L59 59L62 28H72L67 66H30Q26 47 4 60Z')+P('31CED0','M4 58Q7 42 27 40L38 48L41 59Q27 46 4 58Z M64 28H69L66 59L61 62Z')
        a+=B(tyre,14,34,29,9,4)+P(teal,'M62 64Q76 40 95 59Q77 54 62 68Z')+B(teal,58,22,17,11,5)+D(cream,73,27,6)
        a+=L(steel,4,(20,68),(46,63),(63,63))+B(red,6,45,7,5,2)+B(pearl,17,44,12,3,1)
    else:
        a+=P(tyre,'M8 34L38 43L59 30L68 45L51 70H33L28 50Z')+P(red,'M2 30L30 35L38 40L50 31L65 34L75 46L58 52L38 46L21 47Z')+P('FC6743','M44 38Q55 28 68 42L53 42Z M7 32L29 37L24 40Z')
        a+=P(pearl,'M7 34L27 40H12Z M49 42L66 45L52 48Z')+P(blue,'M57 30L58 17L76 32L80 41L67 39Z')+headlamp(70,36)
        a+=P(crimson,'M61 60Q77 38 98 57Q81 51 61 64Z')+D(steel,46,57,9)+D(shadow,46,57,6)+B(pearl,38,50,15,2)+B(pearl,38,55,15,2)+L(steel,5,(20,68),(53,65))+L(tyre,8,(7,53),(36,67))+L(grey,5,(8,52),(35,65))
    draw('🛵' if scooter else '🏍','Escúter' if scooter else 'Motocicleta',a)
a=wheels([21,79],68,20,True)+L(blue,4.8,(21,68),(38,41),(49,68),(21,68))+L(turquoise,5,(38,41),(69,39),(49,68))+L(steel,4,(79,68),(66,29))+L(ink,5,(74,24),(63,25),(66,31))+L(shadow,4,(40,48),(33,29))+B(tyre,24,25,19,6,3)
a+=loop(navy,49,68,8,8,5,5)+L(navy,3,(44,58),(54,77))+B(tyre,51,76,9,3,1)+B(tyre,37,57,9,3,1)+B(coral,26,31,5,4,2)
draw('🚲','Bicicleta',a)
a=B(navy,6,39,68,28,5)+B(green,25,20,37,39,3)+panes(30,24,16,23,2)+B(tyre,21,15,43,8,3)+B(sun,31,9,10,6,2)+B(steel,75,27,6,20,2)+B(tyre,74,22,10,7,2)
a+=B('4AA745',50,41,44,25,7)+B(gold,55,45,35,5,2)+B(tyre,82,52,10,12,2)+headlamp(85,43)+P(green,'M3 62Q20 26 50 54L45 62Z')+P(cream,'M5 57Q20 34 44 51L25 48Z')
a+=wheel(25,65,23)+wheel(78,70,16)+S(sun,(25,65,13),(78,70,8))+S(walnut,(25,65,5),(78,70,3))+many(T(B(navy,46,26,8,5,1),25,65,1,i*30) for i in range(12))
draw('🚜','Tractor',a)
# Articulated and rigid trucks. The gap below the trailer exposes the fifth wheel.
for long in (False,True):
    c=green if long else orange
    a=B(tyre,3,61,92,11,3)+B(shadow,2,21,55,43,4)+B('4F9B8B' if long else '98B9D0',3,20,53,40,4)
    a+=many(B('21796D' if long else '7094B2',x,25,3,29,1) for x in range(9,53,7))+B(ice,6,22,47,3,1)+B(red,3,57,6,6,1)
    a+=P(shade(c),'M59 29H82L96 48V69H59Z')+P(c,'M60 28H81L94 49V63H61Z')+P(glass,'M66 33H80L90 49H66Z')+P(aqua,'M68 35H79L84 42L68 46Z')
    a+=B(snow,66,54,8,3,1)+headlamp(88,56,10)+B(steel,90,65,9,5,1)+B(grey,38,65,20,8,2)+B(tyre,57,28,3,33)
    a+=wheels([14,34,76] if long else [18,76],73,10 if long else 12)
    draw('🚛' if long else '🚚','Camión articulado' if long else 'Camión de reparto',a)
for k,title,c in [('🚗','Coche',crimson),('🚙','Todoterreno',blue),('🚕','Taxi',sun),('🚓','Coche de policía','DDEAF5'),('🛻','Camioneta',teal)]:
    back=40 if k=='🛻' else 12 if k=='🚙' else 25
    a=P(shade(c),f'M3 44H{back-11}L{back} 25H63L78 43L94 49Q100 56 96 69L4 70Z')
    a+=P(c,f'M3 43H{back-10}L{back} 24H63L79 44L94 49L96 63H4Z')
    if k=='🛻':a+=B(tyre,2,41,35,5,2)
    if k=='🚙':a+=B(navy,12,20,49,5,2)+B(steel,17,16,38,4,2)+B(ink,1,37,7,22,2)
    if k!='🛻':a+=P(glass,f'M{back+2} 28H42V44H{back-5}Z')+P(aqua,f'M{back+4} 30H39V35L{back} 40Z')
    a+=P(glass,'M46 28H61L74 44H46Z')+P(aqua,'M48 30H60L65 36L48 42Z')+P(ice,'M50 30H57L49 39Z')
    a+=B(mix(c,snow,.35),9,45,71,3,1)+B(tyre,4,62,92,7,2)+B(grey,2,62,13,6,2)+B(grey,85,62,14,6,2)
    a+=B(red,3,48,8,8,2)+headlamp(84,49)+B(navy,49,50,7,3,1)+B(shadow,68,40,9,6,2)
    if k=='🚕':a+=B(tyre,34,15,21,10,3)+B(gold,37,18,15,5,1)+many(B(ink,x,54+(i%2)*4,4,4) for i,x in enumerate(range(28,66,4)))
    if k=='🚓':a+=beacon(44,16)+B(navy,8,50,73,10,2)+star(gold,51,56,10,6)
    a+=wheels([22,75],67,14)
    draw(k,title,a)


a=B(tyre,5,57,90,11,2)+B('BCCCE0',6,19,58,47,5)+B('E5EEF4',9,21,53,38,4)+B(shadow,64,33,5,27)
a+=P(steel,'M58 31H78L93 51L97 55V68H59Z')+P(pearl,'M60 32H77L92 52L95 55V61H60Z')+P(glass,'M64 37H75L86 51H64Z')+P(aqua,'M66 38H75L77 43L66 48Z')
a+=B(turquoise,6,50,53,8,2)+B(steel,55,26,2,34)+B(steel,13,28,2,30)+P(steel,'M20 32H48L43 37H20Z M25 40H38L34 44H25Z')+B(red,5,51,6,9,2)+headlamp(87,54)+wheels([23,75],68,13)
draw('🚐','Minibús',a)
a=B(green,5,50,79,22,6)+B(sun,4,43,78,15,4)+P(glass,'M5 52V24Q5 16 15 16H57Q66 16 82 56H71L60 28H44V60H37V29H13V52Z')+P(tyre,'M3 28Q0 13 14 13H57Q68 13 75 29Z')
a+=B(shadow,7,17,51,4,2)+P('9BE6F4','M45 29H59L69 49H45Z M14 29H35V46H14Z')+P(ice,'M16 30H26L16 43Z M48 30H57L48 42Z')+P(green,'M53 51L71 47L91 56V65H53Z')
a+=B(ink,38,52,16,12,2)+L(steel,4,(63,47),(80,68))+headlamp(82,50)+B(red,5,49,6,10,2)+wheels([23,80],70,13)
draw('🛺','Mototaxi',a)
for k,title,c in [('🚌','Autobús',sun),('🚎','Trolebús',blue),('🚋','Tranvía',orange)]:
    a=B(shade(c),3,23,94,50,7)+B(c,3,21,94,43,8)+B(tyre,6,60,88,10,3)+panes(8,28,14,29,6)
    a+=B(c,4,49,91,15,2)+B(cream,5,52,91,4)+B(steel,8,20,80,5,2)+B(red,3,51,5,11,1)+headlamp(87,57,10)
    if k=='🚋':
        a+=B(navy,36,26,25,42,2)+panes(38,28,11,31,2)+L(steel,4,(35,21),(56,12),(37,4))+B(shadow,26,2,42,4,2)+wheels([18,30,69,81],71,7)+B(navy,2,76,96,5,2)
    else:
        a+=B(navy,64,27,19,42,2)+panes(66,30,8,28,2)+wheels([21,54],69,11)+B(grey,66,63,14,4,1)
        if k=='🚎':a+=L(shadow,3,(11,4),(60,20))+L(shadow,3,(35,4),(78,20))+B(ink,7,2,39,4,2)
    draw(k,title,a)
# Passenger train shared infrastructure with platform and overhead connections.
def rail():
    return P(shadow,'M7 96L32 62H37L19 96Z M81 96L65 62H70L93 96Z')+B(steel,15,86,70,4,2)+B(grey,9,94,82,3,1)
def cab(c,arch=False):
    a=rail()+B(navy,16,62,68,22,8)+B(shade(c),13,15,74,63,12)+B(c,13,14,74,59,14)+B(glass,17,18,66,36,9)+B(tyre,29,19,42,9,3)+B(gold,37,22,26,3,1)
    a+=B('507FA8',20,30,60,21,4)+P(aqua,'M20 34Q20 30 25 30H78L75 35L20 46Z')+P(ice,'M25 31H39L24 45Z')
    if not arch:a+=B(navy,48,29,4,25)
    a+=both(headlamp(20,62,14)+B(tyre,19,77,13,7,2))+B(tyre,40,70,20,9,2)+B(steel,45,73,10,4,1)+B(cream,14,55,72,4)
    return a
for k,title,c in [('🚆','Tren',blue),('🚇','Metro',crimson),('🚊','Tranvía de frente',green),('🚞','Ferrocarril de montaña',orange),('🚉','Estación',turquoise),('🚃','Vagón de tren',teal)]:
    a=cab(c,k in '🚇🚞')
    if k=='🚇':a=P('6E829F','M3 84V46C3 -13 97 -13 97 46V84Z')+P('424D68','M10 84V46C10 -5 90 -5 90 46V84Z')+T(a,50,54,.88)
    if k=='🚊':a=T(a,50,55,.91)+L(shadow,3,(51,22),(35,13),(51,3),(66,13),(51,22))+B(navy,35,2,30,4,2)
    if k=='🚞':a=P(pine,'M1 80L16 28L24 43L67 2L97 68V88H2Z')+P(steel,'M31 39L67 2L92 65Z')+P(ice,'M50 20L67 2L78 29L66 19L62 25Z')+T(a,48,57,.8)
    if k=='🚉':a=both(B(steel,5,14,6,75,2)+B(shadow,1,79,18,11,2))+T(a,50,56,.85)+B(navy,1,9,98,12,3)+B(steel,4,7,92,6,2)+D(tyre,80,22,10)+D(cream,80,22,8)+L(navy,2,(80,17),(80,23),(84,24))
    if k=='🚃':a+=B(navy,33,9,34,8,2)+B(grey,26,7,48,4,1)+B(tyre,37,30,26,38,2)+panes(40,32,11,20,2)+B(c,39,54,22,11,1)+B(navy,49,54,2,12)
    draw(k,title,a)
for k,title,c in [('🚄','Tren de alta velocidad',blue),('🚅','Tren bala',sun),('🚈','Tren ligero',turquoise),('🚝','Monorraíl',coral)]:
    a=B(shadow,2,69,96,6,2)+B(navy,10,61,72,10,4)
    a+=P('9DB3C8','M3 25H58Q73 25 97 55Q103 65 87 65H3Z')+P(pearl if k!='🚈' else aqua,'M3 25H54Q72 25 95 54L90 57H3Z')
    a+=panes(5,32,14,14,3)+P(glass,'M51 31H66L83 46H55Z')+P('65BBDC','M55 32H64L75 41H58Z')
    a+=P(c,'M3 49H84L94 56H3Z')+headlamp(84,52)
    if k=='🚅':a+=P(ivory,'M45 31Q59 26 67 34L75 42H54Z M51 45Q69 44 89 51L98 56Q99 65 80 65L52 58Z')+P(navy,'M51 33H65L74 43L54 42Z')+D(blue,86,56,4)
    if k=='🚈':a+=B(navy,25,29,17,31,2)+panes(26,31,8,20,2)+L(shadow,3,(49,24),(28,15),(49,7))+B(tyre,25,6,32,4,1)
    if k=='🚝':a+=B(navy,2,66,96,14,2)+B(grey,2,68,96,6)+B(steel,44,77,12,19)+B(navy,32,78,36,6,3)
    draw(k,title,a)
a=B(navy,9,61,83,12,3)+B(red,9,22,38,42,5)+B(navy,4,16,47,9,3)+B(sand,13,28,26,24,4)+panes(16,31,21,18,1)+B('344B6C',43,40,48,25,8)
a+=B(grey,47,43,37,4,2)+B(gold,48,40,5,24,1)+B(gold,73,40,5,24,1)+P(tyre,'M61 41V28L54 17H80L74 28V41Z')+B(red,55,16,25,6,2)+D(sun,91,48,7)+D(cream,91,48,4)+B(crimson,5,61,93,9,2)
a+=wheels([23,53],74,15)+wheel(82,78,11)+L(steel,4,(24,74),(53,74),(82,78))+S(grey,(59,7,5),(44,9,6),(34,6,3))
draw('🚂','Locomotora de vapor',a)


# The two flight phases share the same fuselage. Wheels stay below their struts.
def engine(x,y):
    return B(steel,x,y,13,9,4)+B(blue,x,y,12,7,3)+D(glass,x+11,y+4,3,4)+D(aqua,x+11,y+4,1.3,2)
for k,label,angle in [('🛫','Despegue',-28),('🛬','Aterrizaje',23)]:
    a=P(steel,'M61 45L33 13L43 13L77 44Z M18 46L1 36L12 36L35 47Z')+P(pearl,'M61 42L35 13L42 13L75 43Z')+engine(55,28)
    a+=L(rubber,3,(70,56),(70,67))+L(rubber,3,(45,56),(45,67))+many(D(tyre,x,67,4)+D(grey,x,67,1.7) for x in (44,51,70))
    a+=P(steel,'M3 41L18 43H78Q92 43 98 54Q103 61 85 61H31L4 52Z')+P(snow,'M4 40L20 42H76Q87 42 95 51L96 55Q94 58 79 58H29L6 50Z')
    a+=P(blue,'M18 45L6 26L15 25L33 45Z M6 48L19 52L80 54L97 53L96 56L30 58L8 51Z')+P(aqua,'M10 28L15 27L23 38Z')
    a+=many(B(glass,x,47,3,4,1) for x in range(32,79,6))+P(glass,'M81 46H88L94 51H82Z')
    a+=P(grey,'M44 53H66L31 83H20Z M12 46H27L9 59H1Z')+P(pearl,'M45 52H61L28 80H22Z')+engine(45,64)
    draw(k,label,B(steel,6,83,88,7,2)+many(B(pearl,x,85,11,2,1) for x in range(12,82,17))+T(a,50,45,.94,angle))
for small in (False,True):
    wing= P(steel,'M49 32L4 53V64L46 53L49 55Z M48 78L30 89V95L50 90Z')+P(snow,'M49 30L4 52V59L48 49Z M48 77L30 88V92L49 87Z')+P(blue,'M4 52L10 49L9 59L4 60Z M30 88L37 84V90L30 92Z')
    if small:
        wing=B(steel,5,36,45,19,5)+B(snow,5,36,45,15,4)+B(red,7,37,6,14,2)+P(steel,'M48 75L30 81V91L50 88Z')+B(red,29,79,21,8,2)
    else:
        for x,y in [(22,42),(35,35)]:
            wing+=B(navyblue,x-5,y-7,10,19,4)+B(blue,x-4,y-6,7,14,3)+B(aqua,x-4,y-6,8,3,1)
    a=both(wing)+P(steel,'M50 4Q61 6 61 28L59 63L53 92H47L41 63L39 28Q39 6 50 4Z')+P(snow,'M50 4Q58 8 57 29L56 61L51 89H48L43 61L41 27Q41 9 50 4Z')
    if small:
        a+=D(tyre,50,11,6)+B(tyre,29,10,42,3,1)+D(coral,50,10,4)+B(red,40,16,20,13,4)+B(glass,42,31,16,24,7)+P(aqua,'M44 42Q45 30 55 35L44 48Z')+B(coral,48,69,4,24,2)
    else:
        a+=P(glass,'M42 20Q50 12 58 20V25Q50 20 42 25Z')+B(snow,49,15,2,7,1)+both(many(B(navy,42,y,2,3,1) for y in range(29,60,5)))+B(blue,48,74,4,21,2)
    draw('🛩' if small else '✈','Avioneta' if small else 'Avión',T(a,50,50,1.08,-38 if small else 43))
a=B(tyre,52,21,6,18,2)+B(steel,41,31,29,12,6)+B(glass,47,34,13,4,2)+B(navy,14,19,83,4,2)+D(grey,55,20,6,4)
a+=L(rubber,4,(45,64),(42,79))+L(rubber,4,(73,63),(77,79))+L(navy,4,(31,80),(85,80),(90,76))
a+=P(navyblue,'M9 49L4 29L13 29L23 43L46 45Q60 28 81 41Q95 52 96 60Q96 72 56 72Q41 71 33 56L9 54Z')+P(blue,'M9 47L6 29H12L22 44L43 46Q55 30 77 40Q95 51 94 60Q93 67 53 67Q38 66 34 53L9 51Z')
a+=P(snow,'M16 48L34 49Q48 62 94 60L90 64Q49 68 32 52L16 51Z')+P(glass,'M65 39Q82 35 94 58H65Z')+P(aqua,'M69 41Q82 41 90 55H69Z')+P(ice,'M70 42L81 46L70 54Z')
a+=B(navyblue,45,41,18,23,4)+B(glass,46,42,16,15,3)+B(aqua,48,44,12,11,2)+B(snow,49,59,6,2,1)+D(grey,13,45,11)+L(navy,4,(6,40),(20,50))+L(navy,4,(8,52),(18,38))+D(sun,13,45,4)
draw('🚁','Helicóptero',a)
for j,(k,label,c) in enumerate([('🚟','Ferrocarril suspendido',blue),('🚠','Teleférico de montaña',crimson),('🚡','Telecabina',sun)]):
    a=T(B(tyre,2,13,96,5,2)+B(steel,23,10,54,10,4)+many(D(navy,x,14,5)+D(pearl,x,14,2) for x in [30,70]),angle=-9 if j else 0)
    a+=L(navy,5,(39,16),(50,29),(61,15))+B(navy,47,25,6,12,2)+B(steel,19,29,62,7,3)
    w=6+j*5
    a+=B(tyre,w,34,100-2*w,51,12+j*4)+B(c,w+2,33,96-2*w,48,11+j*4)+B(snow,w+7,68,86-2*w,3,1)+B(glass,w+3,41,94-2*w,23,7)
    a+=panes(w+5,42,(92-2*w)/(4-j),21,4-j)+B(cream,40,35,20,3,1)+B(steel,26,84,48,3,1)
    if j<2:a+=B(navy,46,41,3,40,1)+B(pearl,52,65,6,2,1)
    draw(k,label,a)


panel=B(navyblue,5,33,27,34,2)+B(blue,6,34,24,30,1)+many(B(aqua,x,34,1,30) for x in (11,18,24))+many(B(ice,6,y,24,1) for y in (41,49,57))
a=B(rubber,26,46,48,8,2)+both(panel)+B(navy,36,26,28,53,6)+B(steel,38,27,24,42,4)+B(sun,36,33,28,29,2)+P(orange,'M54 33H63V62H44Z')+B(cream,40,36,4,22,2)+B(glass,42,70,16,12,3)+D(aqua,50,80,7,3)
a+=P(steel,'M29 13Q50 58 71 13Z')+D(pearl,50,13,21,6)+D(grey,50,14,16,4)+B(tyre,49,3,2,13,1)+D(red,50,5,4)
draw('🛰','Satélite',T(a,50,51,1.05,-39))
a=P(red,'M42 52Q15 48 15 86L42 74Z')+P(coral,'M33 55Q19 60 17 78L32 64Z')
a=both(a)+P(orange,'M35 74Q35 91 50 103Q67 90 65 74Z')+P(sun,'M41 77Q38 86 50 98Q63 86 59 77Z')+P(cream,'M45 77Q44 86 50 90Q55 85 55 77Z')+B(tyre,35,69,30,11,3)+B(grey,37,75,26,2,1)
a+=P(grey,'M35 73Q12 33 50 0Q89 33 65 73Z')+P(snow,'M35 70Q17 33 50 0Q75 29 55 70Z')+P(crimson,'M32 23Q39 9 50 0Q62 10 68 23Q50 17 32 23Z')+P(coral,'M32 23Q40 8 50 0L53 20Z')
a+=D(navy,50,42,14)+D(turquoise,50,42,11)+D(aqua,49,40,8)+D(snow,46,37,4)+B(red,48,59,5,22,2)
draw('🚀','Cohete',T(a,50,50,1.18,42))
a=D(navy,50,64,28,14)+D(aqua,50,72,17,5)+D(steel,50,54,47,15)+D(pearl,50,51,46,12)+D(glass,50,48,29,9)
a+=P(turquoise,'M25 49C25 7 75 7 75 49Q50 59 25 49Z')+P(aqua,'M28 47Q31 14 62 26Q47 27 52 50Z')+D(ice,40,32,5,4)+P(rubber,'M3 52Q48 74 97 52Q97 73 50 73Q4 72 3 52Z')
a+=many(D(sun,x,y,4,3)+D(cream,x-1,y,2,1.5) for x,y in [(15,62),(31,66),(50,68),(69,66),(85,62)])
draw('🛸','Platillo volante',a)
for k,label,c,v in [('🚔','Policía de frente',snow,navy),('🚖','Taxi de frente',sun,ochre),('🚘','Coche de frente',crimson,'8C2632')]:
    a=both(B(tyre,13,65,16,23,5)+B(navy,4,38,15,9,4)+B(c,5,38,12,6,3))
    a+=P(v,'M10 72L11 48L20 26Q23 19 34 19H66Q77 19 80 26L89 48L90 72Z')+P(c,'M13 57L21 28Q23 20 35 20H65Q77 20 79 28L87 57Z')
    a+=P(glass,'M18 45L25 28Q27 24 33 24H67Q73 24 75 28L82 45Z')+P('618AB2','M22 43L29 27H71L78 43Z')+P(ice,'M22 43L29 27H50L30 43Z M34 43L54 27H60L40 43Z')
    a+=B(v,8,45,84,34,10)+B(c,9,45,82,25,9)+P(mix(c,snow,.4),'M15 49L84 47L70 51H28Z')+B(tyre,31,54,38,15,6)+B(steel,34,57,32,2,1)+B(steel,34,62,32,2,1)
    a+=both(P(navy,'M12 52L29 56L31 64L15 63Z')+P(cream,'M14 54L27 57L29 62L16 61Z')+B(sun,14,65,8,3,1))+B(rubber,11,71,78,7,3)+B(pearl,39,70,22,7,2)
    if k=='🚔':a+=beacon(50,12)+star(sun,50,57,8,5)
    if k=='🚖':a+=B(tyre,37,11,26,10,3)+B(sun,40,13,20,6,1)+many(B(tyre,14+4*i,46+4*(i%2),4,4) for i in range(18))
    draw(k,label,a)


# Marine and street details
surf=P(blue,'M4 82Q14 76 25 81T48 81T70 81T96 81Q88 95 71 90T48 90T25 90Q12 93 4 82Z')+P(aqua,'M9 82Q17 78 25 82T48 82T70 82T91 82Q81 80 71 85T48 85T25 85Z')
a=B(walnut,43,9,4,62,2)+P(crimson,'M44 9L18 9L25 16L18 22L44 20Z M41 24L7 63H41Z')+P(coral,'M38 31L14 60H35Z')
a+=P(turquoise,'M50 12Q83 29 94 63H50Z')+P(snow,'M52 17Q81 34 90 60H52Z')+P(aqua,'M52 30Q70 46 86 52L89 58L52 44Z')+P('E2E9F6','M52 17Q63 43 53 60H52Z')
a+=L(walnut,2,(10,68),(10,60),(20,60))+B(glass,32,63,29,7,3)+B(cream,36,64,22,3,1)
a+=P(navy,'M4 67H96L79 85H21Z')+P(red,'M13 76L85 78L79 83H18Z')+B(tan,4,67,92,4,1)+many(D(pearl,x,74,2) for x in (29,43,57,71))
draw('⛵','Velero',a+surf)
a=P(walnut,'M4 62Q64 54 96 24Q91 62 48 78Q18 89 4 62Z')+P(ochre,'M7 64Q72 54 93 30Q72 76 28 78Z')+P(sun,'M8 65Q59 68 90 35Q64 69 14 69Z')
a+=P(sand,'M4 62Q32 33 96 24Q67 65 4 67Z')+P(walnut,'M11 61Q33 40 89 28Q63 56 11 61Z')+P(tan,'M25 51L32 47L47 55L39 57Z M56 37L63 35L72 42L66 46Z')
a+=L(walnut,6,(24,80),(69,16))+L(sand,3,(24,80),(69,16))+L(walnut,6,(62,12),(76,21))+P(ochre,'M8 86L27 64L38 71L22 96Z')+P(orange,'M10 85L27 66L34 71L20 92Z')
draw('🛶','Canoa',a)
a=B(tyre,21,79,56,9,3)+B(steel,30,69,39,13,2)+B(navy,19,10,62,65,13)+B(blue,22,10,56,52,10)+B('486FB5',30,21,40,44,7)
a+=many(B(navyblue,x,32,2,23,1) for x in (39,49,59))+B(steel,30,12,40,19,5)+B(pearl,30,10,40,17,5)+B(aqua,23,58,54,14,6)
a+=both(B(rubber,9,44,17,31,6)+B(steel,10,42,16,10,4)+B(pearl,11,42,14,6,3)+L(navy,6,(25,50),(50,61)))+B(snow,41,55,18,12,2)+B(red,45,58,10,6,1)
draw('💺','Asiento',a)
a=B(crimson,11,8,56,80,8)+B(coral,12,8,48,75,7)+B(red,19,30,40,53,4)+B(rubber,6,82,66,9,3)+B(glass,16,15,45,27,5)+B(ice,19,18,39,20,3)
a+=many(B(glass,x,22,6,11,2)+B(ice,x+2,24,2,7,1) for x in [29,38,47])
a+=P(snow,'M37 48Q16 72 37 74Q58 72 37 48Z')+D(coral,33,66,2)
a+=L(tyre,6,(66,46),(75,46),(75,71),(80,76),(87,75),(91,69),(90,33))+L(steel,5,(89,33),(87,18),(75,11))+B(tyre,79,24,16,24,4)+B(green,82,24,13,17,3)+B(ice,83,27,3,9,1)
draw('⛽','Surtidor de gasolina',a)
a=both(B(tyre,17,70,15,21,4)+B(glass,5,27,9,21,4)+B(steel,6,28,5,14,2))+B(navy,13,9,74,74,9)+B(blue,15,9,70,67,8)+B(tyre,18,13,64,44,6)+B(sun,31,15,38,5,1)
a+=B('5D92B2',21,23,58,30,4)+P(ice,'M22 25H51L23 45Z M72 24H78L42 52H34Z')+B(navy,49,23,3,29,2)+both(L(tyre,2,(24,50),(40,47)))+B(glass,33,62,34,11,3)+B(steel,35,65,30,2,1)+B(steel,35,69,30,2,1)+both(headlamp(18,64))+B(pearl,17,76,66,4,1)+B(sun,41,74,18,6,2)
draw('🚍','Autobús de frente',a)


for k,vertical in [('🚥',False),('🚦',True)]:
    a=B(rubber,34,68,32,14,4)+B(steel,38,77,24,7,2) if not vertical else B(rubber,43,69,14,27,3)+B(grey,46,74,5,21)
    a+=B(steel,4,27,92,42,10)+B('778CAB',5,25,90,42,10)+B('455C7D',7,27,86,38,9) if not vertical else B(steel,28,2,44,88,10)+B('485F7D',30,3,40,85,9)
    for j,(c,b) in enumerate([(crimson,coral),(orange,sun),(pine,'40DE83')]):
        x,y=(50,19+j*27) if vertical else (22+j*28,47)
        a+=D('24334F',x,y-1,13,13.4)+D(c,x,y,11)+D(b,x,y-1,9)+D(snow,x-3,y-4,2.6)
    draw(k,'Semáforo vertical' if vertical else 'Semáforo horizontal',a)
a=both(B(steel,17,28,8,56,2)+B(rubber,9,83,24,6,3)+B(tyre,14,22,14,9,3)+D(crimson,21,19,8)+D(sun,21,17,5)+D(cream,20,15,2))
a+=B(ochre,4,29,92,39,4)+B(sun,4,29,92,35,3)+many(P(tyre,f'M{x} 63l13 -34h9l-13 34Z') for x in (6,28,50,72))+B(cream,6,31,87,2,1)+both(D(pearl,10,46,2))
draw('🚧','Obras',a)
a=B(rubber,45,43,10,49,2)+B(grey,46,52,4,33)+B(navy,27,86,46,6,3)+B(navyblue,14,6,72,57,7)+B(blue,14,5,72,54,6)+B(snow,19,10,62,43,4)
a+=B(glass,25,17,50,26,4)+panes(27,19,12,14,4)+B(coral,26,34,48,5,2)+both(D(tyre,35,42,6)+D(pearl,35,42,2.6))+B(cream,28,54,44,3,1)
draw('🚏','Parada de autobús',a)
a=wheels([17,80],76,11)+L(steel,6,(80,74),(68,17))+L(aqua,3,(78,64),(71,26))+L(navy,7,(16,69),(54,69),(74,54))+B(turquoise,14,63,45,8,3)+B(ice,19,64,33,2,1)+L(tyre,6,(55,19),(80,14))+D(red,54,19,4)+D(red,81,14,4)+P(coral,'M4 74Q11 55 27 66L19 67Z')
draw('🛴','Patinete',a)
a=both(B(steel,23,49,8,14,2)+D(red,27,62,9)+D(coral,27,62,6)+D(cream,27,62,3))
a+=P(ochre,'M4 38Q21 46 31 45H69Q83 45 97 36Q98 52 79 55H21Q4 54 4 38Z')+P(sun,'M4 36Q27 46 49 40Q85 43 97 35Q95 53 73 51H21Q6 48 4 36Z')+P(teal,'M3 36Q0 24 31 35H70Q99 22 97 35Q90 47 70 46H30Q14 46 3 36Z')+P(aqua,'M10 33L44 39L18 39Z M68 39L91 32L85 37Z')+both(D(pearl,25,39,1.8))
draw('🛹','Monopatín',T(a,50,50,1.08,-25))
a=both(L(navy,2,(8,39),(46,73))+L(steel,2,(27,29),(47,71)))+P(crimson,'M2 42C8 -3 92 -3 98 42Q85 34 71 42Q49 34 29 42Q15 35 2 42Z')
a+=P(coral,'M4 38Q14 6 50 10Q32 14 29 38Q15 33 4 38Z M50 10Q79 7 94 37Q83 33 72 38Q70 19 50 10Z')
a+=P(sun,'M28 42Q30 8 50 9Q69 9 72 42Q51 33 28 42Z')+P(cream,'M32 37Q36 15 49 11Q43 21 43 35Z')
a+=L(navy,6,(43,90),(51,82),(59,93))+B(blue,44,68,14,17,4)+L(blue,5,(48,72),(38,65))+L(blue,5,(53,72),(62,65))+D(tyre,50,62,6)+D(sun,50,60,6)+B(navy,45,60,10,4,2)
draw('🪂','Paracaídas',a)
a=B(rubber,9,78,82,9,4)+B(ochre,14,71,72,9,3)+B(orange,18,68,64,7,3)+B(cream,24,70,50,2)+B(walnut,47,24,6,15,1)+B(sun,38,19,24,8,4)
a+=P(ochre,'M15 68Q16 32 50 31Q84 32 85 68Z')+P(sun,'M16 65Q18 32 50 31Q78 31 79 65Z')+P(cream,'M24 59Q24 38 47 36Q33 41 30 55Z M40 20H56V22H40Z')
draw('🛎','Timbre de recepción',a)


a=B(ochre,47,5,5,79,2)+P(crimson,'M52 5L77 10L52 17Z')+P(crimson,'M9 85L15 41Q38 32 50 17Q61 32 85 41L91 85Z')
a+=both(P(cream,'M18 84L24 40L45 22L37 40L33 84Z')+P(coral,'M10 80L16 43L20 42L16 78Z'))+P(navy,'M32 84Q49 70 50 44Q51 70 68 84Z')
a+=B(ochre,9,38,82,9,3)+B(sun,9,38,82,6,2)+many(D(cream,x,41,2) for x in range(15,90,10))+B(walnut,5,84,90,5,2)
draw('🎪','Carpa de circo',a)
a=B(ochre,47,8,6,81)+B(sun,48,9,2,79)+D(sun,50,8,6)+P(crimson,'M3 32Q26 31 50 8Q73 31 97 32V38H3Z')+both(P(cream,'M20 33L49 10L35 33Z'))+B(ochre,2,32,96,7,3)+many(D(sun,x,35,2.4) for x in range(9,94,10))
a+=P(walnut,'M22 51L25 39L31 46L41 49Q57 52 68 52Q85 51 84 78L78 69L72 66L73 76L66 82L63 79L66 71L57 64H42L34 73L27 80H20L30 66L34 58L21 62L16 57Z')
a+=P(tan,'M25 51L25 42L30 49L36 51L41 54L59 54L69 58L63 63L56 61H40L33 69L38 57L21 60L19 56Z')+P(walnut,'M42 60L45 64L45 80L39 80Z M65 61L72 66L79 80L74 80Z')
a+=P(blue,'M43 52H59L55 64H47Z')+B(sun,41,50,19,4,2)+D(tyre,27,53,2)+L(crimson,2,(22,52),(26,60),(42,52))+B(ochre,13,85,74,7,3)+B(sun,20,85,60,3,1)
draw('🎠','Caballo de carrusel',a)
a=many(B(steel,x,y,4,88-y,1) for x,y in [(9,60),(23,29),(39,15),(55,29),(70,56),(86,64)])
a+=L(grey,3,(11,82),(40,31),(70,82),(87,70))+L(glass,3,(27,82),(54,41),(38,67),(68,86))
a+=P(crimson,'M3 86C10 -2 48 -15 64 32Q76 73 97 56V64Q72 80 59 35C47 -4 16 11 9 88Z')+P(coral,'M3 85C10 -3 47 -16 65 34C47 -8 19 -1 5 87Z')
for x,y,t in [(61,16,56),(69,37,64)]:
    car= B(navy,36,43,28,12,3)+B(blue,37,42,26,10,2)+B(aqua,40,44,19,3,1)+both(D(tyre,42,56,4)+D(pearl,42,56,1.8))
    a+=T(car,x,y,.86,t)
draw('🎢','Montaña rusa',a+B(navy,5,86,89,4,2))

