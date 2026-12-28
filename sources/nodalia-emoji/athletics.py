# SPDX-License-Identifier: OFL-1.1
"""Sport poses. Hand contact is placed after equipment and before foreground water."""
from wild import P,B,L,D,T,S,navy,ochre,ink,pearl,steel,shadow,teal,sea,gold,blue,cream,red,coral,ivory,walnut,sand,tan,plum,many,snow,both,mix,shade
aqua='45D6E6';surf='1B86D7';deep='204C89';ice='A6F4FA';slate='374566'
def cap(x,y,c,s=1,visor=True):
    a=P(c,'M30 48Q32 29 49 29Q68 29 71 48L52 44Z')+P(pearl,'M35 42Q37 33 51 31L44 36L59 33L50 37Z')
    if visor:a+=P(slate,'M26 45L53 42L66 44L57 47H26Z')
    return T(a,x,y,s)
def waves():
    return (P('185B9F','M2 68Q14 61 34 66Q53 74 75 66L98 64L95 87Q83 98 57 90Q45 86 31 93Q9 99 4 87Z')+
        P(surf,'M2 66Q16 59 32 66Q56 74 74 65L98 64L94 84Q80 94 60 87Q48 83 32 90Q12 96 4 85Z')+
        P(aqua,'M1 65Q10 55 31 64T67 65Q83 58 99 61L98 76Q84 71 69 77T31 76Q16 69 1 77Z')+
        P(snow,'M1 65Q13 53 34 64T74 62Q98 52 99 66Q88 60 73 67Q53 78 33 68Q13 59 1 68Z M6 81Q20 90 40 79Q20 97 6 81Z M57 81Q81 85 92 76Q87 90 57 81Z'))
def glove(c,x,y,theta):
    return T(D(shade(c,.3),50,50,5.8,5.6)+D(c,50,49,5.4,5)+D(c,46,46,2.5)+P(shade(c),'M48 49L52 54L50 54Z M51 48L55 52L54 53Z'),x,y,.92,theta)
def water(p,c,kit,head):
    lit=mix(kit,snow,.52)
    if p=='🏊':
        a=P(kit,'M28 66L49 42Q67 44 85 63L69 71Z')+P(lit,'M53 46L61 48L75 67L68 65Z')
        a+=P(shade(c),'M42 57Q45 42 65 21Q70 16 75 22L94 43Q97 48 93 51L71 34L56 61Z')
        a+=P(c,'M41 54L65 21Q70 16 74 21L92 42L98 48L89 46L70 31L56 55Z')+P(mix(c,snow,.45),'M56 38L68 22H72L63 34Z')
        a+=T(head(50,50,.51),31,46,1,-17)+T(cap(50,50,kit,1.22,False),30,44,1,-17)
        goggles=B(ink,29,44,42,10,5)+B(aqua,31,45,16,8,4)+B(aqua,51,45,16,8,4)+P(snow,'M34 46H41L36 51H33Z M54 46H61L56 51H53Z')
        a+=T(goggles,30,44,1,-17)+S(aqua,(83,54,4),(94,57,2.5),(7,48,3))
        return a+waves()
    if p=='🚣':
        a=waves()+P(walnut,'M2 56Q48 49 98 56L80 76L47 82L19 79Z')+P('773D35','M9 58Q48 52 91 58L78 62H19Z')
        a+=B(kit,36,33,32,31,11)+P(lit,'M42 38L51 48L60 38L57 48H46Z')
        a+=P('FF762B','M36 40L44 35L49 61H37Z M60 34L68 40V61H55Z')+B(navy,38,51,28,4,1)+B(pearl,48,51,7,4,1)+head(52,23,.46)
        a+=P('BE5427','M1 55Q50 68 99 55Q87 80 67 83H29Q11 78 1 55Z')+P(sand,'M2 55Q50 67 98 55L89 66Q57 81 13 70Z')+P(cream,'M2 55Q50 63 98 55L95 59Q57 69 5 59Z M59 73L89 66L83 72Z')
        a+=L(c,8,(39,43),(30,51),(45,60))+L(c,8,(66,41),(76,51),(64,43))
        a+=L(walnut,5,(72,34),(20,85))+L('E39A4D',2,(71,33),(19,84))+P('96402A','M10 87L26 71L36 79L19 95Z')+P(sand,'M11 86L28 73L32 75L18 92Z')
        return a+glove(c,45,60,-34)+glove(c,65,41,-33)+P(ice,'M4 88Q20 96 33 86Q25 99 5 94Z')
    if p=='🏄':
        a=P(deep,'M3 83Q28 74 43 48Q75 8 98 46Q85 38 77 57Q77 79 96 84Q68 98 40 88Q23 95 3 83Z')
        a+=P(surf,'M6 80Q34 70 42 49Q77 8 98 44C59 29 57 83 92 84Q63 91 42 85Q16 93 6 80Z')+P(aqua,'M15 81Q45 67 63 42Q52 72 15 81Z M84 44Q67 63 92 79Q62 71 75 44Z')
        a+=P(ice,'M37 54Q46 25 72 25Q92 22 99 46Q94 39 85 42Q80 32 70 39Q63 32 51 46Z')
        a+=P('F49923','M1 77Q35 81 94 66Q89 82 25 85Q11 85 1 77Z')+P(cream,'M2 76Q40 77 94 65L83 73Q25 86 2 76Z')+P(coral,'M14 79L82 69L72 73L24 81Z')
        a+=P(shadow,'M37 42L54 44L65 60L78 67L73 72L57 67L46 55L28 60L23 74L15 74L19 53Z')+P(ink,'M34 43L53 44L61 55L52 61L44 54L33 60L27 51Z')
        a+=P(c,'M15 70H23L26 77H9Q8 74 15 70Z M65 65L73 61L80 67L73 71Z')
        a+=L(c,7,(34,32),(20,37),(7,29))+L(c,7,(47,32),(61,28),(77,35))+glove(c,7,29,-18)+glove(c,77,35,90)
        a+=P(kit,'M21 32Q39 21 55 28L57 36L50 37L56 48L34 51L28 39L23 41Z')+P(lit,'M28 31L39 37L46 30L41 40Z M48 40L54 47L48 48Z')+head(36,18,.38)
        return a+P(snow,'M5 87Q24 93 46 84Q23 99 5 87Z M58 82Q73 80 80 75Q74 85 58 82Z')+S(aqua,(89,57,4),(96,66,2))
    a=P(kit,'M26 67L27 40Q41 29 57 39L66 72Z')+P(lit,'M33 42L44 51L53 39L46 56Z')
    a+=L(c,9,(33,44),(15,52),(7,45))+L(c,9,(57,41),(76,45),(83,27))+glove(c,84,27,-30)
    a+=head(41,28,.46)+cap(41,26,kit,1.15,False)+B(pearl,20,26,5,9,2)+B(pearl,58,25,5,9,2)
    a+=D('C0611E',80,16,15)+D(gold,80,15,14)+P(ochre,'M66 14Q80 15 79 1Q85 12 93 13L93 16Q85 14 80 9Q75 17 67 17Z M71 26Q79 19 91 20Q80 22 76 29Z')+D(cream,74,9,3)
    return a+waves()+S(aqua,(12,36,3),(90,49,4))


from wild import loop,pine
def climber(c,kit,head):
    a=P(walnut,'M1 1H30L26 24L32 44L25 63L33 88L25 98H1Z')+P(tan,'M1 1H28L20 30L29 43L20 60L27 83L16 98H1Z')
    a+=P('F4BB86','M1 1H18L10 19L1 26Z M1 42L19 29L25 44L11 51L1 67Z M2 80L16 65L21 80L8 95Z')
    a+=P(red,'M67 1Q60 51 77 73Q83 81 73 100H69Q78 81 72 74Q57 54 64 1Z')
    a+=P(navy,'M49 59L66 59L60 79L40 95L31 89L48 74Z M36 70L27 78L23 73L27 56L47 53L54 66Z')
    a+=P(steel,'M29 60L46 55L33 63L29 73Z M44 87L53 72L58 70L57 76Z')+P(ink,'M23 70H34L32 80H16Q12 75 23 70Z M32 85L43 92L40 97H21Q20 91 32 85Z')
    a+=P(cream,'M15 76L32 78V81H17Z M22 93H42V97H22Z')
    a+=B(teal,13,16,16,7,3)+B(red,17,46,16,7,3)+B(gold,11,80,17,5,2)
    a+=L(shade(c),9,(44,41),(29,29),(24,15))+glove(c,23,14,-37)
    a+=P(kit,'M34 34Q47 27 60 41L68 62L46 66L41 49L34 44Z')+P(mix(kit,snow,.52),'M43 40L49 55L56 53L46 59Z')
    a+=L(c,8,(50,42),(43,53),(28,46))+glove(c,27,45,-51)+L(navy,5,(43,55),(45,60),(68,57))+L(coral,4,(46,61),(57,70),(69,60))+loop(gold,66,59,5,7,2.4,4)+head(47,24,.4)
    a+=P('C74E22','M25 22Q27 -1 49 2Q68 3 68 19L50 17Z')+P('FFA137','M26 19Q35 -1 53 5L62 13L46 13Z')+L(cream,3,(34,13),(43,8))
    return a
def shoe(kit,x,y,theta=0,reverse=False,scale=1):
    return T(P(ink,'M41 43H53Q55 48 62 49Q67 51 64 57H39Z')+P(kit,'M41 43H52L62 51L41 53Z')+P(pearl,'M40 53H64V56H40Z M49 50L53 45L55 47L51 51Z'),x,y,scale,theta,reverse)
def golf(c,kit,head):
    a=L(navy,12,(53,56),(66,73),(74,87))+L('567094',12,(53,56),(38,72),(35,88))+P(steel,'M32 69L48 56L37 74L31 84Z')
    a+=shoe(kit,39,90,0,True,.77)+shoe(kit,76,89,6,False,.87)
    a+=P(kit,'M34 34Q38 24 54 32L65 56L43 62L38 44Z')+P(mix(kit,snow,.5),'M43 34L56 47L56 33L60 53L49 54Z')+L(navy,5,(43,58),(62,54))
    a+=L(shade(c),8,(39,37),(31,45),(34,55))+L(c,8,(53,39),(48,50),(35,55))
    a+=head(42,21,.4)+cap(42,20,kit,.94)+L(shadow,3,(37,51),(9,88))+L(ink,4,(37,51),(29,61))+glove(c,36,53,-53)+D(pearl,31,58,5)
    a+=P(navy,'M8 84L17 86L16 92H5Z')+D(steel,22,87,5)+D(snow,21,86,3.8)+P(pine,'M3 94L27 95L61 94L94 96L69 99H8Z')
    return a
def wrestling(c,head):
    def one(kit):
        a=P(shade(c),'M16 65L35 53L58 69L53 90H42L44 77L33 69L19 79L12 95H1L8 72Z')
        a+=P(c,'M16 69L30 61L51 71L48 87H44L46 75L30 68L16 78L9 88H4L9 74Z')
        a+=P(kit,'M25 43Q38 33 51 41L55 47L43 59L58 67L51 78L32 69L21 79L8 69L23 56Z')+P(shade(kit),'M11 68L35 53L49 47L40 60L54 70L51 74L33 65L20 76Z')
        a+=P(ice,'M25 43L30 42L31 55L24 63L17 66L26 54Z M11 68L22 76L20 79L8 71Z M56 66L59 69L52 79L49 76Z')
        a+=L(shade(c),8,(46,47),(63,38),(77,42))+glove(c,77,42,55)
        a+=head(49,27,.42)+B(kit,31,16,36,6,2)+B(pearl,36,16,9,3,1)
        a+=L(c,9,(39,43),(48,56),(70,49))+glove(c,70,49,10)
        a+=P(navy,'M3 79L14 82L10 89L0 87Z M42 81H55V88H42Z')+shoe(kit,4,91,0,True,.86)+shoe(kit,49,91,0,False,.90)
        return a
    return T(one(red),35,50,.79)+T(one(blue),65,50,.79,mirror=True)
def blades(p,kit,c,head,figure):
    ski=p=='⛷'
    if ski:
        a=L(shadow,3,(9,39),(31,85))+L(shadow,3,(79,35),(92,74))
        a+=figure(39,20,[[(21,46),(11,40)],[(64,42),(79,35)]],[[(27,65),(47,84)],[(44,65),(70,78)]],-13)
        a+=P(navy,'M54 46L60 57L33 65L51 80L42 85L22 67L27 60Z')
        a+=P(red,'M2 80Q7 87 18 86L85 82L90 87L15 93Q1 92 2 80Z M21 74L93 73L95 78L36 81Z')+P(cream,'M14 87L47 85L19 90Z M50 76L83 74L71 77Z')
        a+=shoe(coral,45,81,-6,True,.66)+shoe(coral,69,72,-5,True,.65)
        a+=L(navy,3,(21,76),(32,73))+L(navy,3,(84,66),(95,63))+D(navy,10,40,6.6)+D(navy,79,36,6.8)
    else:
        a=figure(39,20,[[(19,50),(7,43)],[(71,31),(89,17)]],[[(33,63),(24,78)],[(76,65),(67,76)]],-14)
        a+=P(navy,'M3 82Q6 77 18 81L81 79Q98 74 97 82Q96 95 78 96H20Q3 95 3 82Z')+P(plum,'M3 81Q7 75 17 81L81 79Q94 72 97 80Q96 92 78 92H20Q3 92 3 81Z')
        a+=P(pearl,'M28 79L39 79L24 92L16 91Z M70 78H76L64 92H57Z')+shoe(red,24,76,-2,True,.74)+shoe(red,67,75,0,False,.79)
        a+=D(slate,7,43,6.6)+D(slate,89,17,6.9)
    a+=P(kit,'M28 36L49 30L65 53L46 63Z')+P(ice,'M29 38L42 46L49 35L52 40L43 51Z M49 57L60 51L62 54L50 60Z')+L(shade(kit),2,(41,34),(53,58))
    a+=cap(39,21,red,.95,False)+B(navy,22,14,34,11,5)+B(aqua,25,15,28,8,4)+P(snow,'M34 16H40L33 22H27Z M42 16H46L39 22H36Z')
    return a


def finish(p,a,c,kit):
    lit=mix(kit,snow,.52)
    if p=='🏋':
        return a+both(shoe(kit,28,92,0,True,.85)+B(steel,3,7,5,18,2)+B(pearl,9,4,3,21,1)+B(slate,27,73,11,7,2)+L(shade(c),2,(24,20),(26,29)))+B(gold,46,68,8,4,1)+P(lit,'M40 54L50 60L60 54L57 62H43Z')
    if p=='🤸':
        return a+shoe(kit,13,12,-30,True,.8)+shoe(kit,88,14,12,False,.8)+P(kit,'M35 32L43 25L50 33L59 27L66 34L56 46H43Z')+P(pearl,'M35 31L39 27L49 39Z M62 28L65 32L54 39Z M40 48H60V51H40Z')+both(P(shade(c,.28),'M7 95H24L19 97H8Z'))
    if p in '🤾⛹':
        jersey=P(lit,'M40 36L48 42L56 36L48 47Z M45 49H57L51 58H48L52 52H45Z M38 66L46 71L45 73L36 68Z M68 70L74 65L76 67L69 72Z')
        if p=='⛹':
            return a+jersey+glove(c,15,44,32)+glove(c,89,31,60)+B(kit,9,37,8,4,2)+P(cream,'M23 90L28 86L31 88L27 92Z M83 88L86 85L91 91H87Z')
        return a+P(lit,'M34 38L44 44L54 38L45 48Z M41 50H52L46 58H43L47 53H41Z')+glove(c,9,34,-38)+glove(c,81,24,0)+B(kit,72,29,12,5,2)
    if p=='🤹':
        return a+glove(c,12,44,150)+glove(c,88,44,210)+B(navy,39,69,22,6,2)+B(gold,46,70,8,4,1)+P(lit,'M42 54L50 63L58 54L55 65H45Z')+both(shoe(kit,33,91,0,True,.86))
    if p=='🤺':
        return a+many(L(steel,1.2,(x,13),(x,29)) for x in range(38,52,4))+many(L(steel,1.2,(36,y),(52,y)) for y in range(15,30,4))+P(snow,'M34 22Q35 8 47 10Q39 13 34 22Z M51 37L62 42L66 49Z')+L(navy,3,(82,19),(87,22))+B(navy,30,40,5,9,1)+D(steel,85,13,5)+D(pearl,85,12,3)
    if p=='🏇':
        return a+P(cream,'M35 11L43 6L53 9L46 10Z M52 49L63 49L55 55Z M14 41L20 48L19 50L12 43Z')+P('E19650','M61 60Q78 47 81 59L72 56Z M27 47L33 60L28 58Z')+L(walnut,2,(19,49),(39,47),(46,41))+D(c,34,44,4)+B(navy,54,64,11,5,1)
    return a
def lotus(c,kit,head):
    a=both(P(steel,'M46 63L17 68Q5 79 21 86L55 90L55 79L26 76L47 73Z'))
    a+=P(navy,'M19 72Q24 68 35 73L75 81L64 91L18 84Q10 80 19 72Z')+P('50678D','M75 71Q88 70 88 80Q86 85 71 87L29 93Q16 93 20 85Z')
    a+=P(c,'M23 85Q16 78 28 79L41 82L42 87Z M61 73L77 69Q86 70 74 75L60 78Z')
    a+=both(L(c,8,(38,39),(28,58),(14,65))+P(c,'M4 61L13 64L17 60L19 66Q6 73 4 61Z')+loop(shade(c),10,62,4,4,2,2))
    a+=P(kit,'M38 31Q50 27 62 31L73 46L61 53L64 69Q52 75 36 69L39 53L27 46Z')+P(mix(kit,snow,.48),'M37 37L50 44L63 37L50 49Z M39 65Q49 69 61 65L55 69L40 68Z')
    a+=head(50,21,.48)
    return a+P(navy,'M35 73L65 73L47 79Z')+both(B(c,37,15,11,10,4)+P(ink,'M38 20L47 20Q43 24 38 20Z'))

