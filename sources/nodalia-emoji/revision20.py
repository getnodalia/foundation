# SPDX-License-Identifier: OFL-1.1
"""R20. Gaze, silhouettes, clothing and surface materials."""
import revision19 as ref
from revision11 import ident,P,T,D,B,layers
from fontTools.misc.transform import Transform
edits={}
notes={}
def change(first,last,why):
 def register(fn):
  for i in range(first,last+1):
   assert i not in notes and not 329<=i<=334 and i not in (15,35,104)
   notes[i]=why
   edits[i]=fn
  return fn
 return register

def apply(k,a,flat):
 i=ident(k)
 return edits[i](i,a[:],flat) if i in edits else a
def extra(k,a):return apply(k,ref.extra(k,a),False)
def flat_master(k,a):return apply(k,ref.flat_master(k,a),True)
def replace(a,prefix,d,add=False):
 b=[(c,(p+' '+d if add else d) if p.startswith(prefix) else p,t) for c,p,t in a]
 assert b!=a,prefix
 return b
def plus(a,prefix,d):return replace(a,prefix,d,True)
def shift(a,x,y):
 return [(c,d,Transform().translate(x,y).transform(t)) for c,d,t in a]
ink='392031'
white='FFFFFF'
from art import put
def hue(a,m):
 return [(m.get(c,c),p,t)for c,p,t in a]
def attach(a,c,d):
 ix=next(i for i in range(len(a)-1,-1,-1)if a[i][0]==c)
 color,path,t=a[ix]
 a[ix]=(color,path+' '+d,t)
 return a
@change(24,24,'Lágrima más larga con reflejo en el lado izquierdo')
def tear(i,a,f):
 return a[:22]+layers(('1A7ABE','M25 47C21 55 13 61 13 69C13 84 34 84 34 70Q34 61 25 47Z'),('56D1FF','M25 51C21 58 15 62 15 69C15 80 32 80 32 70Q32 61 25 51Z'),('EEFFFF','M22 58Q15 65 18 71Q20 74 21 70Q20 66 22 58Z'))
@change(38,38,'Cremallera con dientes anchos y tirador metálico hueco')
def zipmouth(i,a,f):
 return a[:21]+P('473342','M22 58H78Q81 58 81 63V68Q81 72 77 72H23Q19 72 19 67V62Q19 58 22 58Z')+P('E3E9F0',' '.join('M%d %dh5v6h-5Z'%(23+j*4,60+j%2*4)for j in range(12)))+P('57779D','M69 56H80L83 66L79 73H69L66 65Z')+P('D5F6FF','M70 57H79L80 60H69Z')+a[40:]
@change(58,58,'Tres zetas escalonadas con contorno azul y boca sombreada')
def sleep(i,a,f):
 z=[]
 for x,y,n in [(57,27,11),(66,14,15),(77,1,20)]:
  for c,s in [('173E8A',1),('55BAFA',.79)]:
   z+=put(P(c,'M4 13H96V32L48 68H97V90H4V71L53 35H4Z'),x+n/2,y+n/2,n*s/100)
 return a[:18]+D('AE4054',50,75,4,3)+z
@change(60,60,'Mascarilla con pinza nasal y pliegues azules más definidos')
def mask(i,a,f):
 return a+P('88B9D2','M23 63Q50 68 77 63L77 66Q50 72 23 66Z M24 71Q50 77 76 71L75 74Q50 80 25 74Z M36 56Q50 48 64 56L64 58Q50 53 36 58Z')
@change(66,66,'Sudor en las dos sienes y luz cálida sobre la frente')
def hot(i,a,f):
 return hue(a,{'FF9667':'FFCA52','FF7991':'FF9988'})+put(a[-3:],103,37,.58,8)
@change(78,78,'Una ceja levantada y labio inclinado para expresar duda')
def doubt(i,a,f):
 return a[:15]+P('864627','M14 30Q24 12 41 23Q44 28 38 27Q25 23 17 32Q14 34 14 30Z M59 26Q71 32 84 26Q87 30 84 32Q69 39 58 30Z')+a[17:23]+P('462031','M26 73Q47 64 70 60C76 59 77 65 71 66Q45 70 29 78Q23 78 26 73Z')
@change(87,87,'Mirada desviada hacia un lado con más blanco en los ojos')
def eyes(i,a,f):
 return a[:30]+a[30:33]+shift(put(a[33:39],50,50,.87),-8,0)+a[39:42]+shift(put(a[42:48],50,50,.87),-2,0)+a[48:]
@change(88,88,'Ojos grandes de súplica con doble destello y cejas altas')
def plead(i,a,f):
 z=D(white,31,49,17,17)+D('512C35',31,48,15,15)+D('27192B',31,47,13.4,14)+D(white,26,41,5,4.7)+D('FFE3BA',38,52,2.4)+P('C68059','M22 55Q30 62 40 56Q31 67 22 55Z')
 return a[:15]+shift(a[15:17],0,-3)+z+T(z,mirror=True)+P(ink,'M34 79Q50 59 66 79Q67 82 63 81Q49 73 37 81Q33 82 34 79Z')
@change(89,89,'Lágrimas contenidas al borde del párpado y sonrisa corta')
def happytear(i,a,f):
 z=D(white,31,48,16,15)+D('33202C',31,47,14,14)+D(white,26,41,4.7)+D('FFE8B4',36,46,2.2)+P('42B8F4','M15 50Q26 57 47 50Q46 64 31 64Q19 64 15 50Z')+P('D6FDFF','M18 53Q31 58 44 53Q38 61 23 58Z')
 return a[:19]+z+T(z,mirror=True)+P('472436','M34 70Q50 79 66 70Q69 72 65 75Q50 86 35 75Q31 72 34 70Z')
@change(95,95,'Lágrima de llanto unida al ojo con una gota más pesada')
def crying(i,a,f):
 return a[:20]+layers(('237CC3','M27 48C29 59 11 67 11 78C11 96 34 94 34 78C34 67 29 60 30 48Z'),('66D5FF','M28 54C26 62 13 70 13 78C13 92 32 90 32 78Q32 71 28 54Z'),('F0FFFF','M22 68Q11 76 19 82Q17 76 22 68Z'))
@change(105,105,'Ojos cerrados bajo las cejas y resoplido más azulado')
def steam(i,a,f):
 z=P('392031','M15 35Q27 44 43 40Q41 44 31 44Q19 44 15 35Z')
 return a[:17]+z+T(z,mirror=True)+hue(a[17:],{'BBC9E0':'86A8CC','DBE6F7':'BCEAFF'})
@change(166,166,'Borde de tierra iluminado y fondo de pozo más profundo')
def hole(i,a,f):
 return shift(hue(a,{'667492':'564336','BCCBE2':'B6977E','2E384E':'392E2D','141523':'18121A','F7F9FF':'F9D8AF'}),0,13)
@change(504,504,'Corona dental de esmalte cálido con dos surcos en relieve')
def tooth(i,a,f):
 return put(hue(a,{'788AAC':'8B8192','C8D9EE':'EADBC9','FBFCFF':'FFFFF5'}),50,50,1.055)+P('D2BFC1','M24 25Q31 21 45 29Q54 31 64 25Q57 35 47 34Q38 28 24 25Z')
@change(506,506,'Iris castaños y pupilas con un segundo reflejo')
def look(i,a,f):
 z=D('A8ADBF',26,50,22,35)+D(white,26,48,20,32)+D('502A23',23,51,16,21)+D('AB6736',23,52,14.4,18.5)+D('251A26',22,49,12,16)+D(white,17,42,4)+D('FFE4B2',30,58,2)
 return z+shift(z,48,0)
@change(547,552,'Bigote fino y curvado para distinguir el rostro masculino')
def moustache(i,a,f):
 return a+P('492731','M50 59C42 55 37 62 32 61Q37 66 50 62Q63 66 68 61C63 62 58 55 50 59Z')
@change(649,654,'Coleta rubia recogida con una cinta coral')
def blond(i,a,f):
 return layers(('C07B29','M42 25C24 -15 -3 13 9 44C19 27 31 15 42 25Z'),('FFDB62','M36 19C21 -5 3 12 10 39Q17 17 36 19Z'),('FFFAAD','M14 25Q12 7 28 12Q17 13 14 25Z'),('EA4969','M21 13Q31 11 36 19L29 24Z'))+a
@change(673,678,'Moño plateado más alto con dos mechones alrededor de la raya')
def grandma(i,a,f):
 return D('939AAE',50,14,20,13)+D('F3F4FC',49,13,17,11)+put(a,50,55,.91)+P('9AAABF','M28 26Q38 17 49 20Q34 22 28 26Z M52 18Q66 20 72 28Q63 22 52 21Z')
@change(859,876,'Bata con cuello turquesa y aro azul de estetoscopio')
def doctor(i,a,f):
 return hue(a,{'30A6B1':'26DDDB','256F8B':'0673B2','93ADB9':'648AAF','F4FAFF':'F9FFFF','BDF4FF':'EEFFFF'})
@change(895,912,'Pizarra verde con trazo de tiza y marco de madera oscura')
def prof(i,a,f):
 return hue(a,{'155059':'195039','187275':'27815B','824332':'542E26','E59250':'DE9249','FFFBDB':'FFFFFF'})
@change(1021,1038,'Gafas con patillas de color violeta y óptica aguamarina')
def scientist(i,a,f):
 return hue(a,{'22506A':'543672','A3DFED':'DBEAF8','3596CA':'0F928C','123555':'1C4853','96ECEB':'54F3C6'})
@change(1375,1392,'Antifaz azul cobalto con capa roja y estrella dorada')
def hero(i,a,f):
 return [(('163578' if c=='911534' else '2678EF')if p.startswith(('M12 33Q26','M15 34Q30')) else c,p,t)for c,p,t in a]
@change(1393,1410,'Antifaz violeta brillante y solapas color ciruela')
def villain(i,a,f):
 return hue(a,{'493975':'9434D0','653A93':'AF44B5','221D3F':'351143','A3F652':'CEFF40'})
@change(1447,1464,'Iris granates, capa azul noche y broche de rubí')
def vampire(i,a,f):
 return [(('A70039' if p.startswith(('M26.3 42','M62.3 42'))else {'21172E':'171D42','F33E5A':'EF0042'}.get(c,c)),p,t)for c,p,t in a]
@change(1483,1500,'Diadema con relieve dorado y gema verde en el centro')
def elf(i,a,f):
 return hue(a,{'186550':'BB7C1C','BDFAE7':'16FFBE'})
@change(1743,1778,'Cinta de atletismo roja y blanca en las dos direcciones')
def running(i,a,f):
 return [(('DA2148' if p.startswith(('M15 12Q26','M85 12Q74'))else 'FFF7DB' if p.startswith(('M16 12Q29','M84 12Q71')) else c),p,t)for c,p,t in a]
@change(1803,1880,'Orejas más largas con interior rosa y puntas separadas')
def costume(i,a,f):
 return [(c,'M17 17C-2 0 16 -2 22 9C33 -2 43 2 27 16Z' if p.startswith('M17 17C2') else 'M18 13Q4 -8 21 9Z M24 10Q38 -6 27 13Z' if p.startswith('M18 14Q6')else p,t) for c,p,t in a]
@change(2021,2038,'Discos de competición con cara azul y borde turquesa')
def dumbbell(i,a,f):
 return hue(a,{'EC3852':'1661D8','FF9E98':'3DEAFF','91B2C7':'D0DEE8'})
def clothes(a,colors,f):
 return hue(hue(a,{'344563':'202B44'}) if f else a,dict(zip(('0D7785','0A8290','62AFB8','885ED6','9565EC','BB9CF3'),colors.split())))
@change(2255,2280,'Pareja con camisetas verde bosque y coral')
def couple(i,a,f):return clothes(a,'03665E 0B9888 74C5AF B73749 E75266 FF9B82',f)
@change(2281,2306,'Dos mujeres con camisetas azul celeste y frambuesa')
def women(i,a,f):return clothes(a,'1A60AF 2B91E6 6EC9FF A02450 DB3774 FF80AC',f)
@change(2307,2332,'Mujer y hombre con camisetas violeta y ámbar')
def pair(i,a,f):return clothes(a,'5C42B9 8661EF B195FF C86717 EF8B1E FFC655',f)
@change(2333,2358,'Dos hombres con camisetas bermellón y azul marino')
def men(i,a,f):return clothes(a,'AA2536 DE3F37 FF8982 1A3976 2857B2 568CD7',f)
@change(2616,2616,'Pecas en el hocico y reflejo húmedo en la lengua')
def dog(i,a,f):
 z=D('B69378',32,60,1.5)+D('B69378',35,64,1.3)+D('B69378',29,64,1.1)
 return a+z+T(z,mirror=True)+P('FFADB6','M44 76Q41 84 48 86Q44 82 46 76Z')
@change(2624,2624,'Gato atigrado con barbilla clara y pupilas alargadas')
def cat(i,a,f):
 z=P('833A26','M37 16L44 15L46 28Z M47 15H54L51 32Z M58 15L64 17L56 28Z')+D('412530',31,46,5.3,8.5)+D('FFFDED',29,42,1.7)
 return a[:6]+a[8:11]+a[14:]+z+T(z[1:],mirror=True)
@change(2671,2671,'Panda con mejillas rosadas y un brote de bambú')
def panda(i,a,f):
 return a+D('F9AC9C',25,66,6,2.6)+D('F9AC9C',75,66,6,2.6)+P('337043','M51 74L92 82L90 86L51 76Z M66 77Q75 61 94 66Q85 81 66 77Z M68 80Q80 99 95 94Q87 81 68 80Z')+P('89C750','M70 76Q79 64 91 67L71 77Z M71 81Q89 84 92 92Z')
@change(2700,2700,'Manchas verde oscuro y pómulos a los lados de la sonrisa')
def frog(i,a,f):
 z=D('5F992B',17,48,3)+D('5F992B',23,46,2)+D('5F992B',21,52,1.6)+D('B5E854',10,57,3.7,2.7)
 return a+z+T(z,mirror=True)
@change(2709,2709,'Ballena con vientre estriado y espuma junto a la cola')
def whale(i,a,f):
 return a+P('559FC8','M17 64Q21 73 32 74Q23 70 20 64Z M25 66Q31 75 40 74Q33 72 29 66Z')+P('549FE7','M4 80Q16 88 34 83Q46 79 56 84Q70 89 92 77Q81 96 60 92L40 89Q21 96 4 80Z')+P('BCF6FE','M11 83Q22 88 38 83Q45 80 55 85Q42 83 34 87Q19 92 11 83Z M60 87Q69 89 87 81Q74 91 60 87Z')
@change(2728,2728,'Mariposa de dos tonos con nervaduras y ojos de ala más contrastados')
def wings(i,a,f):
 z=P('483571','M47 48L19 19L44 49L14 38L42 52L24 48L45 56L25 76L47 60Z')+D('FCF6A2',30,68,4)+D('472972',30,68,2.5)
 return [(('43C6EA' if c in ('B778E7','A773FF','B985EF') else c),p,t)for c,p,t in a]+z+T(z,mirror=True)
@change(2826,2826,'Pan dorado con base tostada y semillas de sésamo repartidas')
def burger(i,a,f):
 return hue(a,{'FFD269':'FFBE60','AD501F':'8F381C'})+P('AD5825','M8 35Q54 50 93 34Q79 51 9 41Z')+P('FFF4BE','M22 34Q26 29 30 34Q28 37 22 34Z M35 26Q37 22 42 25Q41 29 35 26Z M44 36Q47 30 51 35Q50 39 44 36Z M55 26Q61 22 64 26Q63 30 55 26Z M67 36Q70 30 74 35Q72 39 67 36Z')
@change(2828,2828,'Queso fundido en el borde y hojas de albahaca')
def pizza(i,a,f):
 return a+P('DB7721','M64 60Q64 68 62 77C63 84 71 81 70 74L71 59Z M45 81L46 92Q51 99 52 88L55 74Z')+P('FFCF57','M63 56L65 77Q69 82 69 70L70 54Z M45 77L47 92Q50 95 50 87L54 74Z')+P('3C993C','M42 45Q45 31 55 31Q56 42 42 45Z M28 69Q18 64 21 55Q30 58 28 69Z M57 52Q64 43 74 48Q71 56 57 52Z')
@change(2880,2880,'Crema en espiral sobre el café y vapor más visible')
def coffee(i,a,f):
 return hue(a,{'E0F5F9':'BAE8F4'})+shift(P('DA9758','M16 32C24 24 61 23 68 32C71 40 32 43 28 35C25 29 52 27 55 33C54 37 37 37 38 34Q49 36 50 33C36 29 27 35 41 36C62 38 74 30 49 28Q24 27 16 32Z'),-1,10)
@change(2905,2905,'África con franja del Sáhara y nubes del Atlántico')
@change(2906,2906,'Cordillera de los Andes y nubes curvadas sobre el Pacífico')
@change(2907,2907,'Asia con meseta de tonos ocres y desierto australiano')
def earth(i,a,f):
 ochre,cloud=[
 ('M14 43L20 36L31 36L36 40L46 39L52 45L57 50L37 49L22 51L14 49Z M44 74L52 73L48 82Z','M6 57Q16 61 28 58Q19 65 7 60Z M63 19Q76 18 86 31L74 26Z M56 80L80 71Q68 82 56 80Z'),
 ('M47 54L50 57L52 69L59 73L54 79L48 68Z M27 29L44 28L38 36L32 35Z','M10 40Q19 47 35 47Q21 52 10 43Z M55 20Q70 14 84 29Q68 20 55 23Z M56 79L75 74L67 80Z'),
 ('M16 29L32 26L45 31L38 35L20 36Z M50 74L65 68L72 74L67 79L57 77L51 81Z','M10 36Q22 29 42 34L22 35Z M68 42Q85 48 92 43Q87 53 68 42Z M32 66Q46 62 56 65L41 69Z')
 ][i-2905]
 return hue(a,{'77BC50':'74BB64','278DD5':'197DD1'})+P('E7BB65',ochre)+P('DEFFF9',cloud)
@change(3038,3038,'Rotor con marcas de punta y remaches bajo la cabina')
def heli(i,a,f):
 return a+P('FFD040','M16 18L24 17L25 22H17Z M89 18H96V23H89Z M20 46L26 47L23 53L17 52Z')+D('FFF9DB',48,60,1.5)+D('FFF9DB',54,62,1.5)+D('FFF9DB',60,64,1.5)
@change(3042,3042,'Satélite con paneles índigo y ondas de transmisión')
def satellite(i,a,f):
 return hue(a,{'6FCDE7':'91B5FF','CFF5F8':'EAF9FF'})+P('00A8DA','M1 22Q1 3 21 2Q5 7 4 22Z M7 23Q8 9 23 8L24 11Q12 11 10 23Z')
@change(3112,3112,'Arcoíris con destellos blancos y amarillos sobre las nubes')
def rainbow(i,a,f):
 return a+P('F7C136','M19 11L22 20L30 22L22 25L19 34L16 25L7 22L16 20Z M81 4L83 11L90 13L83 16L81 23L79 16L72 13L79 11Z')+P('F7FFFF','M74 32L76 41L85 44L76 46L74 54L71 46L63 44L71 41Z')
@change(3125,3125,'Cresta de espuma, remolino interior y pequeñas salpicaduras')
def wave(i,a,f):
 return a+P('1365B9','M6 81C33 78 33 37 52 35Q30 67 46 77L55 81L36 78Q27 80 6 81Z M51 77Q37 64 59 43Q43 68 65 79Z')+P('E7FCFF','M4 80Q26 82 33 74L32 79Q45 74 57 83L47 81Q59 88 75 83Q53 96 34 84Q15 90 4 80Z M65 72Q76 83 94 73L90 78L98 77Q92 86 70 80Z')+D('80DBFF',89,66,3.5)+D('BCFAFF',77,59,2.4)
@change(3257,3257,'Diamante con facetas índigo y reflejo de cuatro puntas')
def gem(i,a,f):
 return a+P('0A58AB','M5 36L30 38L49 91L14 44L38 67L26 41Z M53 85L69 38L92 36L73 44Z')+P('DBFFFF','M32 37L47 37L48 70Z M70 35L50 13L64 14Z')+P('FDFFFF','M74 1L78 15L92 19L78 23L74 37L70 23L56 19L70 15Z')
