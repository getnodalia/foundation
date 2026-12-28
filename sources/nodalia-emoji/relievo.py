# SPDX-License-Identifier: OFL-1.1
"""Original pictographs for 0.999. All paths in the same 100 unit design space."""
from repairs import (P,B,T,L,D,S,both,loop,star,mix,snow,cream,ink,pearl,
    steel,shadow,navy,gold,yellow,amber,coral,wine,red,walnut,tan,pine,leaf,sea,blue,
    plum,teal,mist,skins,tones,sin,cos,pi,rows)
artworks={}
titles={}
def draw(k,title,a):
    k=k.replace('\ufe0f','')
    assert k not in artworks and a
    artworks[k]=a
    titles[k]=title

def many(seq):return sum(seq,[])
sand='FBB453';ochre='CA5924';brick='A84135';lime='9DD856';sky='6DCDF9';ice='B1F0FF';water='1985CD';fir='12584B';paper='FBF6E7';grey='B4C7DC'
def cactus():
    return (P(fir,'M36 97V67Q7 67 7 43V31Q15 16 24 31V43Q24 50 36 50V12C36 -4 60 -4 60 12V61Q75 62 75 54V35C75 23 93 23 93 35V53Q93 78 60 78V97Z')
        +P(leaf,'M39 96V62Q11 62 10 43V29Q16 22 20 30V42Q20 54 39 54V10Q46 -3 54 9V65Q79 67 79 50V33Q84 25 88 34V51Q88 75 54 73V96Z')
        +B(lime,41,9,5,83,2)+P('D1EB80','M42 22L30 15L42 18Z M52 36L67 29L54 40Z M42 80L30 72L42 75Z M82 50L97 42L85 53Z M16 40L0 33L15 36Z')
        +S(fir,(49,28,2),(46,62,2),(53,49,2),(50,84,2),(82,58,2),(19,50,2))
        +P(red,'M72 30L67 15L78 21L83 9L89 20L98 14L92 29Z')+D(yellow,83,27,6,4))
draw('🌵','Cactus',cactus()+B(pine,23,92,51,7,3))
# Dunes, mesas and a distant trail.
a=B('F98D45',3,6,94,88,15)+B('FFBC68',3,6,94,59,15)+D(cream,65,30,16)
a+=P('CD593A','M3 51L18 43L23 24H36L40 44L47 48L52 39H57L62 50L77 54L85 42H97V70H3Z')+P(brick,'M23 25H30L26 49L9 54L18 43Z M53 39H57L55 52L46 50Z')
a+=P('FFDA76','M3 51Q45 73 97 48V80Q97 94 82 94H18Q3 94 3 80Z')+P('E97B2C','M3 71Q33 49 67 66Q85 71 97 63V81Q97 94 82 94H18Q3 94 3 80Z')+P(sand,'M3 75Q29 58 67 66Q43 68 35 81Q24 93 12 92Q3 89 3 75Z')
a+=T(cactus(),75,56,.48)+D(ochre,75,79,15,2)+S(brick,(24,77,5,3),(32,78,2),(58,85,4,2))
draw('🏜','Desierto',a)
def sunscape(bg,lo,where):
    a=B(bg,3,4,94,92,16)+P(lo,'M3 32Q53 51 97 23V70H3Z')+D('FFBC55',where,46,22)+D('FFEA97',where,46,17)
    return a+P(cream,'M12 27H43Q41 22 36 23Q29 13 22 23Q15 22 12 27Z M67 35H94Q90 31 88 32Q82 22 75 31Z')
a=sunscape('FF8172','FFA060',54)+P('7C79C1','M3 61H97V80Q97 96 81 96H19Q3 96 3 80Z')
a+=P('F7A89D','M3 58H97V65H3Z M26 73L76 69H32Z M42 81L64 78H34Z M48 88L58 85H45Z')+P(cream,'M34 59H75L67 62H38ZM41 68H64L54 70Z')
a+=P(navy,'M3 52L14 54L21 64L38 68H3Z M97 72L87 77L81 87L53 96H82Q97 96 97 80Z')+P(wine,'M44 21Q49 20 52 24Q55 20 63 21L52 28Z M67 15L75 17L81 13L75 21Z')
draw('🌅','Amanecer sobre el mar',a)
a=sunscape('FF9172','FFC764',64)+P('BA6260','M3 47L16 38L42 64L81 47L97 52V79H3Z')+P('66527B','M3 71L42 25L79 72L97 62V80Q97 96 81 96H19Q3 96 3 80Z')+P('BF7090','M42 25L34 64L48 58L60 76L79 72Z')+P(paper,'M23 47L42 25L60 48L47 42L40 48L36 42Z')
a+=P(navy,'M3 61Q41 98 97 58V80Q97 96 81 96H19Q3 96 3 80Z')+P('EBA290','M78 69Q51 76 63 80Q75 86 37 96H19Q46 89 52 84Q39 78 78 69Z')
draw('🌄','Amanecer en las montañas',a)
for k,title,bg,lo,lit,stage in [('🌃','Noche estrellada','375183','5367AA',gold,0),('🏙','Paisaje urbano',sky,ice,ice,1),('🌆','Ciudad al anochecer','9949A2',coral,'FFCB67',2),('🌇','Puesta de sol en la ciudad','FF8154','FFB85C',cream,3)]:
    a=B(bg,3,4,94,92,15)+P(lo,'M3 32Q54 45 97 26V80H3Z')
    if not stage:a+=P(cream,'M67 10Q58 27 79 28C65 44 44 16 67 10Z')+S(snow,(22,16,2),(42,23,2),(84,15,1.8),(51,37,2))
    elif stage==1:a+=P(snow,'M51 25Q55 17 61 19Q68 5 78 19Q87 18 90 25Z')
    else:a+=D('FFDE69',54,49 if stage==3 else 37,19 if stage==3 else 13)
    a+=P(['494F84','5288B2','AC5166','AE5261'][stage],'M3 59H13V43H26V56H38V51H45V63H60V48H76V31H88V47H97V82H3Z')
    a+=P(navy if stage==1 else '384976' if stage==0 else '27335B','M3 60H17V34H23V26H27V13H30V26H35V34H40V79H51V68H68V44L85 37V65H97V80Q97 96 81 96H19Q3 96 3 80Z')
    a+=P(steel if stage==1 else '464E79','M17 34H26V89H17Z M68 44L75 41V83H68Z M51 68H60V92H51Z')
    a+=many(B(lit,x,y,4,5,1) for x in (20,31,71,78,8,90,54) for y in range(40 if x<35 and x>12 else 48 if x in (71,78) else 72,89,10) if stage==1 or (x+y+stage)%3)
    if stage%2:a=T(a,mirror=True)
    draw(k,title,a)
# Fluted towers set back behind the front gateway.
a=B(brick,6,76,88,18,3)+B(ochre,9,60,82,25,2)
for x,s in [(23,.56),(77,.56),(50,1)]:
    g=P(ochre,'M26 76L40 24H60L74 76Z')+B('BA4C21',48,3,4,15,2)+D(gold,50,7,5)+D(amber,50,21,11,10)
    g+=P(cream,'M41 20Q44 13 50 13L45 20Z')
    for j in range(5):
        y=21+j*11;w=12+j*3
        g+=B(sand,50-w,y,2*w,10,2)+B('CD5424',50-w-2,y+7,2*w+4,5,2)+B(cream,50-w-2,y+6,2*w+4,2,1)+many(B(ochre,u,y+1,3,6,1) for u in range(49-w+4,50+w-1,6))
    a+=T(g,x,50+(1-s)*29,s)
a+=B('EF7F33',8,74,84,14,2)+B(gold,5,70,90,6,2)+P(brick,'M31 88V68L50 51L69 68V88Z')+P(sand,'M28 71L50 48L72 71H65L50 57L35 71Z')+B('462237',41,69,18,22,6)+both(B(cream,35,70,4,18,2)+B(walnut,15,78,10,9,2))+B(brick,2,90,96,7,2)+B(gold,32,87,36,5,1)+B(sand,27,92,46,5,1)
draw('🛕','Templo hindú',a)


# Stadium. Open roof, radial tiers, light towers, lines in perspective.
a=both(B(shadow,17,11,5,30,2)+B(navy,6,6,27,15,4)+many(D(cream,x,y,2.1) for x in (11,17,23,29) for y in (11,16)))
a+=P(shadow,'M2 50H98L89 76C78 99 22 99 11 76Z')+P(steel,'M7 56L14 76Q20 85 48 89V62Z')
a+=both(P(navy,'M17 61L20 80L25 83L22 61Z M31 65L33 86L38 87L37 67Z'))
a+=D(pearl,50,48,48,27)+D(navy,50,48,43,22)+D(wine,50,53,40,17)+D(coral,50,53,39,14)
a+=many(D(cream,x,33+.006*(x-50)**2,1.35) for x in range(19,84,6))
a+=D(fir,50,56,35,13)+D(leaf,50,56,31,11)+B(paper,49,45,2,22)+loop(paper,50,56,9,5,7,3)+both(B(paper,20,50,3,9,1)+B(paper,15,49,12,2)+B(paper,15,59,12,2))
draw('🏟','Estadio',a)
a=B(steel,6,86,88,8,2)+B(pearl,10,81,80,7,2)+B(shadow,15,36,70,44)
for x in [15,31,47,63,79]:
    a+=B(grey,x,35,9,45)+B(paper,x+1,36,4,43)+B(pearl,x-2,76,13,5,1)+B(grey,x-2,39,13,6,2)
a+=B(steel,7,33,86,7,2)+P('EDF6FD','M1 34L50 4L99 34Z')+P(navy,'M16 31L50 11L84 31Z')+D(steel,50,24,7)+D(gold,50,23,5)+many(B(cream,x,35,4,4,1) for x in range(12,89,9))
draw('🏛','Edificio clásico',a)
a=B(steel,12,42,76,49,3)+B(grey,13,44,74,40)+B(shadow,17,50,66,34)
a+=many(B(ice,x,y,8,9,1)+B(steel,x,y+7,8,2) for x in (21,34,58,71) for y in (54,69))
a+=B(navy,40,65,20,25,2)+B(gold,43,69,14,18,1)+B(walnut,49,69,2,18)+B(navy,7,85,86,8,2)+B(pearl,36,83,28,5,1)+B(grey,32,88,36,5,1)+P('216388','M3 47L50 14L97 47Z')+P(sky,'M9 42L50 13L91 42L50 20Z')+D('174664',50,34,23)
a+=P(gold,'M50 8L72 46H28Z M50 59L28 21H72Z')+P('174664','M38 27H62L67 34L61 41H39L34 34Z M50 17L47 22H53Z M50 51L47 46H53Z M34 25H40L37 30Z M66 25H60L63 30Z M34 43H40L37 38Z M66 43H60L63 38Z')
draw('🕍','Sinagoga',a)
a=P('384967','M4 71V26L59 11L96 26V71L59 90Z')+P('171C31','M59 40L96 26V71L59 90Z')+P(gold,'M4 35L59 49L96 35V41L59 56L4 41Z')+P('C88621','M59 49L96 35V41L59 56Z')+P(grey,'M4 26L59 11L96 26L59 40Z')+P(shadow,'M15 26L59 15L86 26L59 36Z')
a+=P(sand,'M35 51L51 55V82L35 75Z')+P(walnut,'M38 57L48 60V78L38 74Z')+P(gold,'M39 59L47 61V75L39 72Z M4 45L31 52V55L4 48Z M64 58L93 45V48L64 61Z')+P(cream,'M4 68L59 86L96 69V74L59 92L4 73Z')+S(ochre,(43,65,2),(43,71,2))
draw('🕋','Kaaba',a)
# Harbour monument with the tablet and a seven-ray crown.
patina='48BEA5';bronze='1D766E'
a=B(shadow,17,89,67,9,2)+B(steel,20,85,61,8,2)+P(fir,'M21 88L34 61L11 30L23 24L44 48L58 46L75 61L86 86Z')
a+=P(patina,'M25 86L36 60L17 35L23 30L48 53L64 52L74 88Z')+P(bronze,'M17 42L33 30L42 52L28 46L44 67L25 89L34 65Z M34 88L60 57L45 88Z M51 88L63 66V88Z')
a+=P('A3F2D5','M32 78L41 58L29 46L51 55Z M42 87L60 58L49 68Z')
a+=P(fir,'M37 40L24 36L38 33L26 20L43 26L38 7L51 22L57 1L61 21L77 6L70 26L91 19L76 33L98 35L76 41L74 59L63 49L44 55Z')
a+=D(bronze,56,37,18,16)+P(patina,'M43 32Q55 24 68 32L65 49L56 56L46 49Z')+P('9BE3C2','M43 35L55 33L51 44L56 45L55 54L46 49Z')+P(fir,'M46 36L53 37L51 40H47Z M59 37L66 36L65 40H60Z M52 48L60 47L57 50Z')
a+=P(patina,'M37 36V28Q56 16 75 28V36Q56 24 37 36Z')+many(B(fir,x,25+.02*(56-x)**2,3,5,1) for x in range(42,72,5))
a+=T(B(fir,38,34,24,32,3)+B('A8EDC6',41,34,21,30,2)+B(bronze,45,40,13,3,1)+B(bronze,45,46,10,2,1),78,72,1,16)+B(patina,73,71,15,10,4)
a+=B(fir,13,18,7,20,3)+B(patina,8,27,14,10,4)+P(bronze,'M3 17H29L23 26H10Z')+P(amber,'M8 17C2 8 18 10 16 0C18 6 30 9 23 17Z')+D(gold,15,13,5,4)+B(sand,4,17,24,3,1)
draw('🗽','Estatua de la Libertad',a)
a=B(sky,3,4,94,91,14)+P(leaf,'M3 41L23 26L49 45L78 25L97 38V70H3Z')+P(pine,'M3 47L29 37L56 51L97 37V80Q97 95 81 95H19Q3 95 3 80Z')
a+=P(shadow,'M41 40H59L95 87Q91 95 81 95H19Q9 95 5 87Z')+P(navy,'M48 40H52L60 95H40Z')+both(P(paper,'M42 40H44L13 94L8 91Z M47 44H48L46 55H44Z M44 61H46L44 72H40Z M39 79H43L40 95H34Z'))
a+=both(P(steel,'M4 68L38 45L4 73Z M12 64H16V76H12Z M26 55H29V60H26Z'))+B(navy,19,17,4,34,2)+B(navy,20,17,39,4,1)+B(paper,30,10,38,23,4)+B('25896D',32,12,34,19,3)+P(snow,'M39 28V22H36L41 15L46 22H43V28Z M51 27L57 21L54 18H62V26L59 24L54 30Z')
draw('🛣','Autopista',a)


a=both(B(shadow,17,14,24,16,6))+P(navy,'M5 43C7 17 20 15 37 19Q50 23 63 19C80 15 93 17 95 43L99 70C101 90 83 96 73 83L59 66H41L27 83C17 96 -1 90 1 70Z')
a+=P('506188','M5 67L9 39Q14 15 37 22Q50 25 63 22Q86 15 91 39L95 67Q89 83 74 66L61 56H39L26 66Q11 83 5 67Z')
a+=both(D(ink,25,40,17)+D(ink,39,61,11)+D(steel,39,60,8)+D(navy,39,61,6))+B(paper,21,27,8,26,2)+B(paper,12,36,26,8,2)+B(sky,44,31,12,4,2)
for x,y,c in [(75,30,gold),(85,40,coral),(65,40,sky),(75,50,'57DE9F')]:a+=D(c,x,y,4.6)+D(paper,x-1,y-2,1.3)
draw('🎮','Mando de videojuegos',a)
a=P(wine,'M26 27H33L39 66H31ZM66 27H73L78 66H70Z')+P(shadow,'M14 64H84Q98 62 91 50Q89 46 94 45Q108 66 87 70H14Z')
a+=P(brick,'M5 39L24 20H90V39L72 56H5Z')+P(sand,'M5 39L24 20H90L72 39Z')+P(tan,'M72 39L90 20V38L72 56Z')+P(ochre,'M12 32H79L76 35H9Z M19 25H86L83 28H16Z')
a+=P(red,'M13 55H21L25 79H16Z M58 55H65L70 79H61Z')+P('CA2448','M4 76H67Q84 76 81 60Q77 51 84 51Q92 51 91 65Q89 84 68 84H4Z')+P(pearl,'M4 82H72Q84 82 90 70Q87 87 70 87H4Z')+S(sand,(16,47,3),(60,47,3))
draw('🛷','Trineo',T(a,50,50,1,-9))
a=loop(teal,54,56,17,17,12,12)+P(navy,'M54 46Q50 57 59 61Q47 64 47 47Z')+T(B('195E75',40,32,20,46,6)+B('30B493',41,32,16,42,5)+many(B(teal,43,y,14,3,1) for y in (54,60,66)),76,64,1,-18)
a+=B(teal,48,15,20,19,3)+B('1BB098',18,28,78,25,8)+B(teal,15,44,80,11,5)+B(amber,3,28,17,26,4)+B(yellow,6,30,7,21,2)+B(blue,35,9,55,18,8)+B(sky,38,10,49,13,6)+B(ice,43,12,30,4,2)+B('EB394E',73,6,12,5,1)+B(yellow,25,34,41,12,4)+many(B(amber,x,36,4,8,2) for x in (31,40,49,58))+D(cream,81,39,8)+P(blue,'M81 33Q91 46 81 45Q72 44 81 33Z')
draw('🔫','Pistola de agua',T(a,50,50,1,-12))
a=B(navy,33,21,34,75,5)+B(steel,36,21,27,72,3)+B(pearl,39,25,8,67,2)+B(shadow,55,26,8,66,2)
for y in range(34,93,7):a+=P(shadow,f'M31 {y}l38 -6v4l-38 6Z')
for y in range(34,93,7):a+=P(grey,f'M31 {y}l38 -6v2l-38 6Z')
for y,w in [(4,34),(49,29)]:
    a+=P(navy,f'M{50-w} {y+6}l13 -6h{2*w-26}l13 6v18l-12 6h{-2*w+24}l-12 -6Z')
    a+=B(steel,50-w,y+6,w*2,16,1)+B(pearl,51-w,y+6,13,16,1)+B(shadow,36+w,y+6,14,16,1)+B(grey,64-w,y+6,w*2-28,13,1)+B(snow,60-w,y+3,w*2-20,3,1)
draw('🔩','Tuerca y tornillo',T(a,50,50,1,39))
# Clothbound books. Rounded spine, fore edge, raised bands, ribbon.
for k,title,c,g in [('📔','Cuaderno con cubierta decorada',tan,cream),('📕','Libro cerrado','E53250',gold),('📗','Libro verde','1E9B71',yellow),('📘','Libro azul','397BE4',ice),('📙','Libro naranja','EF8432',cream),('📓','Cuaderno','4A5E7B',pearl),('📒','Libro de cuentas',yellow,navy)]:
    dark=mix(c,'261D3A',.43)
    a=B(dark,11,8,78,88,10)+B('DBC7A9',15,71,71,20,7)+B(paper,16,76,68,11,5)+B('CEAD8C',24,82,60,1.6)+B(dark,11,3,78,75,9)+B(c,13,3,75,71,8)
    a+=B(dark,24,3,3,71,1)+B(mix(c,snow,.36),17,6,4,65,2)+B(mix(c,snow,.25),28,5,52,2,1)
    if k=='📒':
        a+=many(B(navy,3,y,18,6,3) for y in range(12,75,11))+B(cream,34,19,46,32,3)+many(B(navy,x,23,2,24) for x in [46,65])+B(navy,37,30,40,2)
    elif k=='📓':
        a+=B(paper,34,17,46,25,4)+B(shadow,40,24,34,3,1)+B(steel,40,32,23,3,1)+B(ink,69,4,7,72,2)
    else:
        a+=B(g,13,15,12,4,1)+B(g,13,60,12,4,1)+B(g,36,16,43,2,1)+B(g,36,60,43,2,1)
        if k=='📔':a+=P(wine,'M57 4H74V48L66 41L57 48Z')+P(gold,'M57 4H71V43L66 38L57 46Z')
        else:a+=P(g,'M43 40L55 27L55 36L69 36L57 50V41Z')+P(wine if k=='📙' else coral,'M61 79H73V99L67 94L61 99Z')
    draw(k,title,a)
a=P(navy,'M2 19Q27 12 50 23Q73 12 98 19V88Q74 80 55 92H45Q26 80 2 88Z')
a+=both(P('C8BEAB','M5 15Q29 9 50 19V85Q28 76 5 82Z')+P(paper,'M9 10Q31 5 50 17V81Q28 70 9 77Z')+P('EAD9BA','M39 12L50 17V81L39 76Z')+many(P(shadow,f'M15 {y}Q31 {y-2} 42 {y+3}v3Q30 {y+1} 15 {y+3}Z') for y in (42,51,60)))
a+=P(wine,'M15 20H27V24H24V33H20V24H15Z')+B(steel,29,25,13,3,1)+B(steel,29,33,13,3,1)+B(steel,58,25,26,3,1)+B(steel,58,33,26,3,1)+P(red,'M70 9L79 8V56L75 50L70 56Z')
draw('📖','Libro abierto',a)
a=[]
for x,y,c in [(47,75,blue),(54,49,red),(46,23,'22A677')]:
    a+=T(B(mix(c,ink,.42),8,38,84,29,6)+B(paper,14,44,75,17,4)+B(grey,26,54,63,2,1)+B(c,8,37,84,8,3)+B(c,8,42,17,24,6)+B(gold,14,40,4,23,2),x,y)
draw('📚','Pila de libros',a)
for k,title,curled in [('📃','Página doblada',True),('📄','Documento',False),('📑','Pestañas de marcadores',False)]:
    a=B(steel,16,4,65,90,6)+B('D8E5EF',18,4,61,87,4)+B(blue,25,17,25,6,2)+B(coral,25,29,17,3,1)
    a+=many(B(shadow,25,y,w,3,1.5) for y,w in [(40,46),(49,46),(58,29),(72,45),(81,21)])
    if curled:a+=P(grey,'M4 75H65Q71 90 77 91H16Q6 91 4 75Z')+B(pearl,6,75,56,4,2)
    elif k=='📑':
        for y,c in [(15,red),(32,yellow),(49,teal)]:a+=B(c,61,y,33,12,3)+B(paper,66,y+4,16,3,1)
    else:a+=P(steel,'M58 2L83 26H58Z')+P(grey,'M58 2H81V26Z')
    draw(k,title,a)


# Shell segments follow a curl. Tail fan and swimmerets remain separate.
a=P(wine,'M13 44C-1 75 29 99 66 84L70 70Q32 78 35 49Z')+P(coral,'M14 43Q8 80 46 85L63 82L66 74Q23 77 35 47Z')
a+=P(ochre,'M57 77Q76 52 93 66L84 77Q99 79 96 91Q78 95 57 81Z')+P(sand,'M62 78Q76 60 90 66L78 76Z M66 81Q90 76 94 89Z')
a+=P('FFAB63','M8 53Q3 32 19 21L39 35L33 52Z M20 66L33 56L40 66L31 78Z M40 81L46 70L56 73L54 84Z')
a+=P(wine,'M21 22Q39 5 64 22Q72 26 94 24L79 32Q84 61 47 60Q40 35 21 22Z')+P(coral,'M23 22Q46 4 69 26L90 25L76 32Q79 55 49 56Q41 35 23 22Z')
a+=P(cream,'M15 38L19 27L34 38L19 34Z M30 21Q46 13 54 21Z')+D(ink,66,34,6)+D(snow,67,32,2.4)
a+=P(ochre,'M76 36C98 43 90 -7 33 8Q6 13 5 39Q-2 8 38 4C92 -7 107 41 76 39Z M50 57Q45 61 53 67Q40 64 47 55Z M60 56Q56 63 65 67Q51 65 57 55Z M70 53Q68 59 76 61Q65 62 67 54Z')
draw('🦐','Gamba',a)
a=P(wine,'M25 92Q46 75 34 56Q12 54 10 42L4 24Q4 14 12 20L20 39Q26 47 35 43L30 13Q36 4 41 11L46 27L57 17Q67 17 64 27L48 42L53 64Q72 64 71 50L66 38Q69 29 76 34L81 42L86 21Q94 14 97 23L91 47L82 57Q80 74 58 76L66 92Z')
a+=P(coral,'M27 89Q46 70 35 53Q17 53 13 42L5 22Q7 16 11 22L20 40Q26 47 38 46L31 12Q37 5 40 14L44 31L59 18L63 24L46 41L51 67Q70 66 74 52L67 37L74 34L82 46L88 20L96 23L88 46L79 55Q79 72 56 73L62 89Z')
a+=P(red,'M40 89L21 80L9 81Q3 77 8 72L18 71L15 63Q18 57 24 61L28 73L41 79Z M50 73L53 51Q60 44 62 51L61 62Z')
a+=S('FFA876',(8,21,4,3),(36,12,5,3),(60,22,4),(92,22,5,3),(72,36,4,3),(19,64,4,3),(10,75,4,3),(58,52,4,3),(42,56,2),(47,71,2))
a+=S(wine,(8,20,2,1.3),(36,11,3,1.4),(60,21,2),(92,21,3,1.5),(72,35,2),(19,63,2),(10,74,2),(58,51,2))+P(brick,'M19 93Q48 81 72 90L82 97H11Z')+D(amber,67,90,8,5)+D(sand,78,94,5,4)
draw('🪸','Coral',a)
a=P(pine,'M3 52Q26 56 32 44C48 23 64 54 68 27Q71 5 86 8Q98 8 97 23Q95 31 84 30Q77 32 76 54Q73 68 77 86Q74 91 61 87L59 73L40 72L37 88H22L23 67Q7 64 3 52Z')
a+=P('2BB99E','M4 52Q22 58 32 44C48 23 64 54 68 27Q71 5 86 8Q98 8 95 23L82 26Q74 31 72 54Q68 65 73 84H63L61 64L40 69L32 83H24L26 64Q12 62 4 52Z')
a+=P('C8EB8A','M27 60Q67 76 71 44Q72 21 95 23Q92 29 84 29Q76 31 75 50Q70 72 41 70Z')+P(pine,'M41 62Q37 71 39 85H28L30 71Q31 61 41 62Z M61 61L57 76L58 85H48L47 68Z')
a+=S(fir,(82,16,3.8),(91,20,1.4),(42,46,5),(54,48,3.7),(32,52,3),(62,46,2))+D(snow,81,15,1.45)+S(cream,*[(x,85,2,2.6) for x in (24,29,34,49,54,64,69,74)])
draw('🦕','Saurópodo',a)
a=P('A76B80','M52 67C96 83 90 42 81 25C67 0 99 -1 97 17Q96 23 93 19C94 5 75 8 86 23C108 69 83 85 52 76Z')+P('E59197','M21 68L12 83Q26 88 33 74L45 80L37 86H60Q66 76 54 71Z')
a+=P(steel,'M5 64L17 43Q22 27 47 30C86 26 90 83 50 80Q-2 80 5 64Z')+P('E7EEF6','M6 62L18 42C41 17 74 35 71 59Q69 76 48 76Q-1 77 6 62Z')+P(grey,'M49 32Q75 32 72 62Q64 75 49 75Q74 46 49 32Z')
a+=D(steel,18,36,12,15)+D('EFABB1',18,36,9,10)+D(pearl,26,47,10,9)+D(steel,39,34,15,17)+D('F3BBC0',39,34,11,13)+D(ink,21,53,5)+D(snow,20,52,2)+D(wine,6,66,5,4)+P(shadow,'M14 62L35 59L15 64Z M16 66L36 70L15 68Z')+D('E89495',52,77,11,5)
draw('🐁','Ratón',a)
# Pleated dumpling, cut olive, cereal and glass jar
a=P(tan,'M3 63Q6 25 43 18Q82 12 98 62Q99 77 54 82Q2 85 3 63Z')+P('F6BA6C','M4 60Q6 24 41 21Q84 11 97 61Q94 75 49 76Q4 77 4 60Z')
a+=P('DA9245','M9 49Q40 7 87 36Q88 54 74 42Q74 53 59 38Q57 49 43 34Q39 47 27 40Q24 50 9 49Z')
for x,y in [(15,39),(26,26),(41,19),(56,21),(70,27),(81,38)]:a+=T(P('EDB568','M41 58Q34 34 50 37Q64 41 58 63Q51 49 41 58Z')+P('FFD59C','M41 56Q35 33 50 37Q60 39 58 59Q49 43 41 56Z'),x,y,.92,(x-50)*.96)
a+=P(cream,'M10 56Q25 37 45 45Q28 45 17 64Z M33 72Q64 72 90 61Q79 75 33 72Z')
draw('🥟','Empanadilla',T(a,50,53,1,-17))
a=P(fir,'M62 42Q37 5 1 32Q40 47 62 36L78 50L81 43Z')+P(leaf,'M4 31Q35 11 60 34L33 29L47 35Z')
a+=T(D('496022',50,50,31,43)+D('91A633',49,47,29,39)+D('BED652',41,42,18,30)+D('EDF79F',34,48,4,11)+D('56631D',50,25,22,16)+D('38411F',51,23,17,11)+D('D43425',51,23,13,9)+D('FF7B44',48,20,7,3),55,56,1,39)
draw('🫒','Aceituna rellena',a)
a=P(steel,'M20 20H80V31Q90 39 90 47V83Q90 96 77 96H23Q10 96 10 83V47Q10 39 20 31Z')+B(ice,15,36,70,55,12)+B(pearl,16,41,61,46,9)+P(snow,'M22 44Q34 30 72 38Q47 37 32 46V73Q21 76 22 68Z')+B('96B8CB',16,23,68,6,3)+B(grey,18,30,64,4,2)+B(navy,13,5,74,18,5)+B(teal,14,5,72,14,4)+many(B(ice,x,7,3,9,1) for x in range(19,84,7))+D(steel,52,62,18,17)+D('F3FCFF',52,62,16,15)+P('75B4C7','M43 69Q35 50 53 60Q59 50 65 52Q63 70 52 70L59 59L49 69L44 61Z')
draw('🫙','Tarro',a)

def wings(p,portrait):
    if p=='🧚':
        a=both(P('138CA8','M48 53Q24 -2 6 13Q-7 32 19 60Q-4 74 13 90Q34 99 50 68Z')+P('65E1E5','M47 58Q19 -4 5 19Q1 56 41 65Q5 53 9 78Q16 101 46 72Z')+P('CCFFEC','M10 19Q18 19 29 44Q14 39 10 19Z M9 39Q23 50 31 48Q26 57 16 52Z M13 77Q14 65 34 68Z')+P('4899DD','M13 30L41 58L34 56Z M9 79L37 67L25 79Z')+D(snow,17,85,3)+D(snow,14,56,2))
        return a+T(portrait,50,59,.65)+star(gold,21,11,11,4)+star('FF8EAA',84,17,14,4)+star(snow,82,16,6,4)
    if p=='🧜':
        a=T(portrait,36,35,.68)+P('087780','M9 61Q33 68 62 61Q77 90 81 53C72 57 67 44 66 40Q77 38 84 47Q84 29 98 25Q101 48 89 56Q86 97 55 96Q18 93 9 61Z')
        a+=P('36C99A','M12 63Q44 72 60 63Q76 92 84 52Q72 50 67 40Q81 42 85 51Q85 35 97 27Q94 52 87 52C83 106 23 98 12 63Z')
        a+=P('ABF4AE','M14 65Q36 70 60 62L59 69Q35 75 17 70Z M22 80Q49 97 76 81Q49 105 22 80Z M87 50L94 35L90 47Z')
        a+=P(teal,'M20 70Q25 78 30 71Q36 80 43 71Q49 78 55 70Q60 76 63 72Q61 80 55 74Q50 81 43 75Q37 83 30 75Q23 80 20 70Z M34 79Q42 84 48 78Q53 84 60 79Q54 87 48 82Q40 88 34 79Z')
        return a+D(amber,36,68,6)+star(gold,36,67,6)+S(ice,(93,66,5),(96,58,3.5),(80,88,4))
    a=P(wine,'M1 34L28 42L50 57L72 42L99 34L80 96H20Z')+both(P(red,'M2 36L31 48L42 75L20 89Z')+P('FF857B','M2 36L31 48L35 56Z'))
    a+=T(portrait,50,44,.8)+P(paper,'M40 53H46L43 61Z M54 53H60L57 61Z M34 74L50 81L66 74L50 95Z')
    return a+both(P('2A2141','M36 70L47 98H15L20 85Z M50 85L37 77V94Z'))+D(gold,50,86,7)+D(red,50,86,5)+D(snow,48,84,1.8)

for i,(k,title) in enumerate([('🔇','Altavoz silenciado'),('🔈','Volumen bajo'),('🔉','Volumen medio'),('🔊','Volumen alto')]):
    a=B(navy,5,33,30,34,6)+B(steel,7,36,22,25,4)+B(pearl,9,38,5,15,2)+P(shadow,'M22 33L53 9Q61 5 61 14V86Q60 96 53 91L22 67Z')+P(steel,'M24 34L54 11L43 25L31 52L24 48Z')+D(navy,56,50,12,42)+D(ink,57,50,8,35)+D(steel,55,50,5,12)+D(pearl,56,47,3,7)
    if i==0:a+=L(ink,11,(8,13),(87,90))+L(red,8,(8,11),(87,88))
    if i>=2:a+=P(blue,'M72 32Q94 50 72 68L70 61Q82 50 70 39Z')
    if i>=3:a+=P(blue,'M81 19Q116 50 81 81L78 74Q104 50 78 26Z')
    draw(k,title,T(a,63 if i==1 else 50,50))
a=[]
a+=B('D34274',5,33,90,59,18)+B('FC7DA4',5,27,90,56,20)+B('FFABB7',9,27,82,44,18)+B('F48299',22,36,55,26,12)+P('FFDCDB','M13 44Q14 29 36 31Q19 35 17 45Z M35 58Q44 62 70 54Q59 64 35 58Z')
for x,y,r in [(72,25,15),(49,20,10),(85,8,6),(90,45,7),(27,27,6)]:
    a+=D('4DA7C8',x,y,r)+D(ice,x,y,r*.84)+D(snow,x-r*.28,y-r*.32,r*.33)
draw('🧼','Pastilla de jabón',T(a,50,51,.93,-17))
a=B('E7A836',5,28,90,52,10)+B('FFD766',6,20,88,49,10)+P(cream,'M8 32Q10 20 24 22H80Q62 25 24 25Q15 25 8 32Z')
for x,y,r in [(18,40,6),(35,52,9),(43,32,4),(60,44,7),(77,33,5),(80,55,6),(52,59,3),(18,58,3)]:
    a+=D(ochre,x,y,r)+D('EFAC37',x,y+r*.25,r*.87)
a+=many(D('C67122',x,73,3,2) for x in (20,33,56,78))
draw('🧽','Esponja',T(a,50,50,1,-17))
# Basket formed of two open sides with the handle running to the chassis.
a=L(navy,5,(6,13),(18,13),(34,71),(85,71))+B(red,2,9,17,9,4)+L(steel,5,(22,26),(96,26),(86,57),(31,62))+L(steel,4,(27,44),(91,42))
a+=many(L(steel,3,(x,28),(x*.78+13,59-(x-30)*.054)) for x in range(32,94,12))+B(teal,22,23,76,7,3)
for x in [39,78]:a+=D(navy,x,82,10)+D(grey,x,82,5)+D(shadow,x,82,2)
draw('🛒','Carrito de la compra',a)
a=B(navy,11,45,78,43,9)+B('B76638',13,39,74,40,8)+B('EEA960',15,36,70,23,5)+B('8F4527',11,46,78,9,3)+B(gold,43,46,14,18,3)+D(walnut,50,54,3)+B(steel,19,42,6,36,1)+B(steel,75,42,6,36,1)+P(navy,'M32 36V30Q32 17 43 17H57Q68 17 68 30V36H61V29Q61 24 56 24H44Q39 24 39 29V36Z')
draw('💼','Maletín',a)


# Air, steam and mist have distinct boundaries.
a=D(shadow,50,73,48,20)+D('CF3451',50,70,47,19)+D('FF9371',50,69,40,13)+D(wine,50,68,35,10)+D('52CBDF',50,68,32,8)+P(ice,'M22 69Q53 75 78 68Q60 76 22 69Z')
for x,y,s in [(26,36,.82),(50,30,1),(74,36,.82)]:
    a+=T(P(wine,'M52 83C76 54 28 48 53 19C18 44 59 59 45 83Z')+P(coral,'M47 78C61 52 22 49 53 19C34 48 71 52 47 78Z'),x,y,s)
draw('♨','Aguas termales',a)
a=B('899FBF',4,7,92,86,17)+D('FFE3A0',69,32,15)+P('657E9F','M4 50L23 22L39 49L52 37L74 57L96 40V73H4Z')
a+=P(shadow,'M5 72L19 44L28 63L36 45L51 74L72 59L78 62L96 51V78Q96 93 79 93H21Q5 93 5 72Z')+B('CEDCEC',4,38,53,6,3)+B(grey,29,49,66,8,4)+B('E3F0F6',2,60,78,8,4)+B(grey,20,73,78,8,4)+B(steel,30,85,50,6,3)+B(paper,37,51,29,2,1)+B(paper,39,75,31,2,1)
draw('🌫','Niebla',a)
a=P(shadow,'M12 18H93C92 46 61 46 55 65Q51 76 68 90C35 89 47 68 33 51Q7 34 12 18Z')
for x,y,r in [(57,83,10),(50,72,12),(48,60,16),(49,47,24),(49,34,36),(50,19,47)]:
    a+=T(B(steel,50-r,43,2*r,16,8)+B(grey,51-r,43,2*r-5,10,5)+B(pearl,55-r,45,r,3,1),x,y,1,-10)
a+=P(navy,'M27 92Q46 83 63 89L80 96H20Z M10 53L20 58L13 63Z M71 57L86 46L83 54Z M24 78L32 75L30 84Z')+S(tan,(76,79,3),(16,69,2),(67,65,3))
draw('🌪','Tornado',a)
a=B(navy,3,14,94,76,6)
for i in range(4):
    for x in range(-16 if i%2 else 5,94,44):
        u=max(x,5);w=min(95,x+42)-u;y=16+i*18
        if w<4:continue
        a+=B(['CB4735','D95F3E','AC352B'][(i+x)%3],u,y,w,16,3)+B('FF9768',u+1,y+1,w-2,3,1)+B(brick,u+1,y+12,w-2,3,1)
a+=P('FFAA72','M14 24H30L21 26Z M48 65H57L51 67Z M65 40L80 42L67 43Z M29 82L42 78L38 82Z')
draw('🧱','Muro de ladrillos',a)
a=B(sky,5,4,90,90,12)+P('709554','M5 38L25 20L47 33L76 15L95 27V80Q95 94 80 94H20Q5 94 5 80Z')+P(shadow,'M36 28H64L93 87Q90 94 77 94H23Q10 94 7 87Z')
for y,w,h in [(32,15,3),(39,19,4),(48,24,5),(61,30,6),(78,39,9)]:
    a+=B(walnut,50-w,y,2*w,h,1)+B(tan,50-w,y,2*w,h*.5,1)
a+=both(P(navy,'M39 27H43L29 98H16Z')+P(pearl,'M39 27H42L24 96H16Z')+P(steel,'M39 27H42L27 97H22Z'))+P(cream,'M14 16Q22 6 30 14Q36 11 41 16Z')
draw('🛤','Vía férrea',a)
a=D(grey,80,11,11,7)+D(grey,90,8,8,6)+D(pearl,66,13,9,6)+D(steel,75,14,5,5)
for x,y in [(60,23),(79,17)]:
    a+=B(brick,x,y,13,44,2)+B(coral,x+2,y,6,40)+B(cream,x,y+7,13,7)+B(cream,x,y+21,13,7)+B(walnut,x-2,y-2,17,5,1)
a+=P(shadow,'M3 52L34 32V52L65 32V52H97V94H3Z')+P('627C9B','M6 55L31 39V58L62 39V58H94V89H6Z')+B(navy,2,88,96,7,2)
for x in [9,26,43,60,77]:a+=B(navy,x,61,13,13,1)+B('FFD276',x+2,62,9,9,1)
a+=B(navy,12,77,29,15,2)+B(grey,16,79,21,3,1)+B(grey,16,85,21,3,1)+B(steel,53,78,37,5,1)
draw('🏭','Fábrica',a)
a=P(walnut,'M1 91L26 53L35 25H65L70 48L99 91Z')+P('A65840','M3 89L27 54L35 26H51L31 88Z')+P(shadow,'M6 84L29 53L17 82L40 63L35 90H5Z M60 49L93 89H78Z')+P('F33A16','M34 22Q51 26 65 22L71 49L89 76L65 61L60 43L49 51L60 83L41 58L42 40L19 68Z')
a+=P(gold,'M36 25H64L67 41L57 31L46 42V32L31 43Z')+S(steel,(49,18,14,9),(35,15,11,8),(60,14,13,10),(75,11,11,7))+S(grey,(67,8,11,6),(42,10,10,6),(82,8,8,5))+S(coral,(21,23,4),(86,38,3),(77,26,3),(14,37,2))+P(amber,'M35 31L22 11L40 23L45 8L52 24L70 15L62 28Z')
draw('🌋','Volcán',a)

