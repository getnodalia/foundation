# SPDX-License-Identifier: OFL-1.1
"""Sport, stage and studio accessories."""
from transport import (P,T,L,D,B,loop,many,both,navy,tyre,glass,steel,snow,cream,grey,pearl,
    aqua,ice,crimson,coral,sun,orange,ochre,tan,sand,walnut,ink,blue,turquoise,pine,green)
artworks={};titles={}
def draw(k,title,a):artworks[k]=a;titles[k]=title
def ball(x,y,r):
    return D(steel,x,y,r)+D(pearl,x,y-1,r-1)+D(snow,x-r*.2,y-r*.25,.67*r)
a=P(tyre,'M20 53L40 72L84 10L92 16L45 82Q40 88 34 83L9 63Q6 58 13 52Z')+P(steel,'M44 70L82 15L88 20L47 77Z')+P(crimson,'M74 23L84 9L93 15L82 29Z')+P(pearl,'M15 66L21 55L24 58L18 69Z M21 71L27 60L30 63L24 74Z')
a+=B(tyre,63,71,29,13,4)+D(glass,77.5,72,14.5,5)+D(steel,77,71,10,2.4)
draw('🏒','Hockey sobre hielo',a)
a=L(navy,7,(14,92),(57,50))+L(blue,3,(13,91),(57,47))+L(tyre,8,(10,94),(20,84))
head=P(steel,'M38 85Q25 75 13 32Q8 4 50 5Q92 4 87 32Q75 75 62 85L50 95Z')+P(pearl,'M39 79Q27 69 19 29Q15 11 50 11Q85 11 81 29Q73 69 61 79L50 86Z')
head+=many(L(grey,2,(x,15+abs(x-50)*.23),(50+.42*(x-50),80-abs(x-50)*.35)) for x in range(20,81,12))
head+=many(P(steel,f'M{x} {y}Q50 {y+12} {100-x} {y}v3Q50 {y+15} {x} {y+3}Z') for x,y in [(19,23),(21,34),(24,45),(28,56),(33,67)])
head+=P(turquoise,'M45 95Q25 84 15 38L22 40Q30 72 50 83Q70 72 78 40L85 38Q75 84 55 95Z M13 30Q8 4 50 5Q92 4 87 30H80Q81 13 50 13Q19 13 20 30Z')
draw('🥍','Lacrosse',a+T(head,66,34,.64,45)+ball(77,75,14))
a=B(crimson,5,21,10,54,4)+B(steel,15,68,70,7,3)
for i in range(8):
    a+=B(steel,18+8*i,29,2,40,1)
a+=many(B(grey,18,y,65,2,1) for y in range(34,70,9))
a+=B(crimson,14,21,75,8,3)+B(crimson,81,22,9,54,4)+B(coral,10,22,77,3,1)+B(snow,8,30,4,36,2)+P(steel,'M83 76H13V71H83Z')+D(tyre,65,79,12)+D(pearl,65,77,10)+D(navy,64,76,5)
draw('🥅','Portería',a)
a=loop(ochre,45,56,30,17,22,9)+loop(sun,45,55,29,15,24,10)+B(ochre,6,36,68,11,4)+B(sun,5,36,70,7,3)+B(ochre,5,32,5,17,2)
a+=P(ochre,'M57 37Q83 35 92 20H96V65H91Q83 49 57 47Z')+P(sun,'M57 37Q83 35 92 20V59Q78 44 57 43Z')+P(cream,'M58 37Q80 37 89 27L86 36Z')+D(orange,93,42,6,23)+D(walnut,94,42,4,19)
a+=many(B(ochre,x,29,6,30,2)+B(sand,x,29,4,27,1)+B(steel,x+1,23,4,9,1)+B(glass,x-2,21,10,5,2) for x in (24,36,48))
draw('🎺','Trompeta',T(a,49,52,.97,-16))
a=P(ochre,'M14 16C39 1 88 0 81 31L65 77C54 108 11 91 18 62L34 56Q28 79 42 74L67 26Q74 8 18 24Z')
a+=P(sun,'M16 16C41 2 86 0 78 31L62 76C52 100 13 87 20 61L32 57Q27 80 44 75L68 27Q78 9 18 21Z')+P(cream,'M34 11Q59 1 74 13Q60 7 34 11Z M20 66Q19 80 35 85L26 76Z')+L(tyre,6,(9,22),(25,16))
a+=P(orange,'M17 70L6 46L41 40L33 66Z')+P(sun,'M17 67L8 46H28L30 65Z')+T(D(sand,50,50,21,8)+D(walnut,50,50,18,5),23,44,1,-14)
a+=L(ochre,3,(51,78),(76,24))+many(D(walnut,x,y,4.7)+D(cream,x-1,y-1,3) for x,y in [(56,71),(61,60),(66,49),(71,38),(75,27)])
draw('🎷','Saxofón',a)
a=B(navy,28,5,44,61,21)+B(steel,30,5,40,58,18)+B(grey,32,6,33,48,16)+B(pearl,34,11,6,39,3)
a+=both(many(B(tyre,31,y,15,4,2) for y in range(21,51,7)))+B(pearl,47,5,6,54,3)+B(navy,45,69,10,21,3)+B(steel,47,71,3,16,1)+P(navy,'M19 38H24Q21 68 50 68Q79 68 76 38H81Q84 74 50 74Q16 74 19 38Z')+both(D(navy,22,41,7)+D(grey,22,41,4))+B(tyre,25,86,50,8,4)+B(steel,33,85,34,4,2)
draw('🎙','Micrófono de estudio',a)
a=B(tyre,42,34,16,61,6)+B(glass,43,47,12,39,3)+B(steel,44,54,3,28,1)+B(navy,40,49,20,7,2)+B(crimson,48,59,5,10,2)
a+=D(navy,50,28,24)+D(grey,50,27,22)+D(pearl,45,24,15)
a+=many(L(steel,1.8,(x,8+abs(x-50)*.42),(x,46-abs(x-50)*.42)) for x in range(32,69,6))+many(B(steel,29+abs(y-26)*.4,y,42-abs(y-26)*.8,2,1) for y in range(10,46,6))+B(navy,26,29,48,6,2)+B(glass,29,29,36,2,1)
draw('🎤','Micrófono de mano',T(a,47,51,1.06,42))


for rugby in (False,True):
    a=P(walnut,'M6 50Q26 1 77 25Q89 33 94 50Q75 97 23 75Q12 67 6 50Z')
    a+=P(tan if rugby else 'A85331','M7 48Q24 8 73 24Q89 32 93 48Q71 77 27 68Q13 59 7 48Z')
    a+=P('E59651','M18 37Q37 11 70 25Q46 21 18 37Z')+P(walnut,'M7 49Q53 41 93 49Q50 46 7 51Z')
    if rugby:a+=P(pearl,'M8 46Q56 28 91 45Q62 44 31 50Q60 57 88 54Q46 81 8 51Z')+P(pine,'M13 44Q50 29 89 44Q44 35 13 48Z M15 55Q50 77 87 55Q60 79 15 58Z')
    else:a+=both(P(cream,'M20 30L26 26Q19 50 26 74L19 69Q14 46 20 30Z'))+B(cream,32,39,36,3,1)+many(B(cream,x,36,2,10,1) for x in range(34,68,5))
    draw('🏉' if rugby else '🏈','Balón de rugby' if rugby else 'Fútbol americano',T(a,50,50,1.07,-28 if rugby else 28))
for dive in (False,True):
    strap=P(navy,'M7 44C-4 3 104 3 93 44H83C96 15 4 15 17 44Z')+B(steel,4,38,92,24,7)
    a=strap+P(tyre,'M9 36Q10 26 26 26H74Q91 26 92 44V58Q91 74 75 74H63L50 64L37 74H25Q8 74 8 55Z')
    a+=both(B(turquoise if dive else blue,11,30,39,40,12)+B(glass,14,33,34,34,11)+B(aqua,17,35,29,28,9)+P(ice,'M18 49Q17 35 28 36H42L20 56Z M27 61L44 42L44 49L33 61Z'))+P(navy,'M43 67L50 49L57 67L50 73Z')
    if dive:
        a=T(a,40,47,.80)+L(ochre,9,(56,72),(59,82),(77,82),(85,70),(85,12),(94,12))+P(sun,'M81 63V9H98V14H88V63Z')+B(tyre,78,43,14,10,2)+B(navy,48,69,16,8,4)
    draw('🤿' if dive else '🥽','Máscara de buceo' if dive else 'Gafas protectoras',a)
a=P(steel,'M10 73Q25 6 82 10L82 56H80V13Q30 12 16 78Z')+P(walnut,'M4 88L18 48L24 51L12 92Z')+L(orange,4,(23,46),(32,34))+D(navy,30,60,10)+D(grey,30,60,7)+D(glass,30,60,3)+L(navy,3,(30,60),(38,67))
a+=P(turquoise,'M50 46L65 56Q72 44 84 53L92 64Q76 78 64 65L48 76Z')+P(aqua,'M63 59L73 54L88 65Q74 73 63 59Z')+P(sun,'M73 66L64 78L80 70Z M65 56L71 43L84 52Z')+D(navy,83,59,3.2)+D(snow,82,58,1)
draw('🎣','Caña de pescar',a)
for powered in (False,True):
    a=B(navy,26,51,13,32,4)+B(grey,28,53,7,27,2) if powered else loop(ochre,37,61,16,17,10,11)
    a+=B(tyre,6,33,35,26,7)+B(crimson,8,33,34,22,6)+B(coral,11,36,19,4,2)
    a+=P(blue if powered else orange,'M28 34Q58 29 78 15L78 77Q54 62 28 58Z')+P(pearl if powered else sun,'M30 34L75 18L75 64L30 50Z')+P(snow if powered else cream,'M33 36L64 24L60 32L34 41Z')
    a+=D(tyre if powered else ochre,77,46,16,34)+D(coral,77,46,13,30)+D(crimson,76,46,10,25)+D(walnut,72,46,5,11)
    if powered:a+=D(pearl,78,46,8,10)+D(steel,82,46,5,8)
    draw('📢' if powered else '📣','Altavoz portátil' if powered else 'Megáfono',T(a,50,52,.97,-20))


a=D(steel,50,86,31,9)+D(pearl,50,83,30,8)+B('CD9153',32,40,36,45,5)+B('FFDC93',34,40,30,43,5)+B(cream,36,45,6,29,2)+D(ochre,50,41,18,6)+D(sand,50,41,13,4)
a+=P(cream,'M32 40Q44 48 68 40V48Q62 44 61 54V64Q55 70 54 62V52Q50 46 47 51Q40 61 39 49L33 48Z')+L(walnut,3,(49,40),(52,29))+P(orange,'M54 2C54 12 70 29 49 37C31 33 32 19 54 2Z')+P(sun,'M52 11Q65 33 49 37Q36 29 52 11Z')+P(cream,'M51 23Q57 33 49 36Q43 30 51 23Z')
draw('🕯','Vela',a)
a=P(glass,'M14 22H86L76 85Q50 96 24 85Z')+P(grey,'M17 25H83L74 83Q50 91 26 83Z')+D(navy,50,23,37,11)+D(steel,50,22,35,10)+D('3C506F',50,21,30,7)
a+=many(L(glass,3,(x,39),(50+(x-50)*.71,80)) for x in range(23,78,9))
a+=many(P(steel,f'M{x} {y}q{50-x} 11 {100-2*x} 0v5q{x-50} 11 {2*x-100} 0Z') for x,y in [(19,43),(21,54),(23,65)])+P(pearl,'M15 25Q35 33 66 31Q25 37 15 25Z')
draw('🗑','Papelera',a)
a=B(navy,48,3,4,36,1)+B(steel,49,4,2,23)+B(blue,45,23,10,12,2)+B(glass,37,31,26,44,4)+B(ice,39,33,22,39,3)+B(turquoise,39,47,22,25,2)+B(snow,42,36,4,34,2)
a+=many(B(navy,52 if y%2 else 55,y,8 if y%2 else 5,2,1) for y in range(37,69,5))+B(navy,31,71,38,5,2)+B(grey,45,76,10,15)+B(navy,36,89,28,6,2)+B(steel,37,89,26,3,1)
draw('💉','Jeringuilla',T(a,50,50,1.13,44))

a=B(navy,37,35,26,60,6)+B(blue,39,47,19,44,4)+B(aqua,41,52,4,35,2)+B(tyre,35,87,30,9,3)+many(B(glass,38,y,24,2,1) for y in range(68,86,5))
a+=P(glass,'M29 15H71V36L61 48H39L29 37Z')+P(steel,'M33 18H48L43 45L33 35Z')+B(tyre,27,11,46,16,5)+D(grey,50,12,23,9)+D(sun,50,11,20,7)+D(cream,50,10,15,5)+D(snow,50,10,9,3)+B(glass,46,51,10,13,3)+B(coral,48,53,6,6,2)
draw('🔦','Linterna',T(a,50,52,1.02,43))

