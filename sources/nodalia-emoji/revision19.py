# SPDX-License-Identifier: OFL-1.1
"""R19. Work on the actual R18 layers of each colour edition, after flat simplification."""
import revision18 as ref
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
@change(44,44,'Nubes a distinta altura para dejar los dos ojos a la vista')
def fog(i,a,f):
 return a[:21]+shift(a[22:25],2,-2)+shift(a[25:28],1,14)+shift(a[28:31],1,0)+shift(a[31:],0,-1)
@change(83,83,'Sorpresa con ojos más pequeños y boca ovalada de borde suave')
def surprise(i,a,f):
 return a[:15]+sum((D(ink,x,39,5.6,7.5)+D('FFF6E0',x-1.3,36.4,1.9) for x in (32,68)),[])+D('AC4B28',50,68,13,16)+D('532437',50,68,11.8,14.7)+P('D35863','M41 76Q50 69 59 76Q50 87 41 76Z')
@change(84,84,'Cejas levantadas, mirada redonda y labios entreabiertos')
def hush(i,a,f):
 return a[:15]+P('883824','M16 28Q24 12 41 21Q42 26 37 25Q26 20 18 30Z M84 28Q76 12 59 21Q58 26 63 25Q74 20 82 30Z')+sum((D('FDFDF9',x,43,11.4,11.7)+D(ink,x,44,5.7,7.2)+D(white,x-1.8,41.2,2.1)for x in (32,68)),[])+D('6F283C',50,70,6.6,8.2)
@change(91,91,'Cejas inclinadas hacia el centro y boca abierta con tensión en las comisuras')
def worry(i,a,f):
 return a[:15]+P('8B3D22','M14 31Q31 31 39 19Q46 16 43 23Q36 36 16 36Z M86 31Q69 31 61 19Q54 16 57 23Q64 36 84 36Z')+sum((D(ink,x,46,5.3,7.4)+D(white,x-1.2,43,1.7) for x in (32,68)),[])+layers((ink,'M32 79Q31 60 50 59Q69 60 68 79Q66 84 61 80Q50 73 39 80Q34 84 32 79Z'),('CA5661','M37 78Q50 67 63 78Q50 73 37 78Z'))
@change(96,96,'Dos regueros continuos y gotas pequeñas al pie de las mejillas')
def tears(i,a,f):
 z=layers(('147FC5','M15 42L38 44Q31 63 33 90Q22 98 13 90Q19 70 15 42Z'),('2AB9FF','M17 44L36 45Q29 68 31 88Q24 94 15 89Q20 65 17 44Z'),('96ECFF','M19 48H25L21 89H17Q21 60 19 48Z'),('E5FAFF','M21 49H24L22 64H20Z M19 70H21L20 77H18Z'))
 return a[:17]+z+T(z,mirror=True)+a[29:]+D('44C8FF',11,95,9,2.5)+D('44C8FF',89,95,9,2.5)+D('7FDEFF',26,95,12,2)+D('7FDEFF',74,95,12,2)
@change(389,394,'Manos elevadas y rayos cortos con un hueco visible entre los pulgares')
def up(i,a,f):
 return [(c,'M8 15Q6 10 12 10L19 19Q20 23 16 22Z M33 8Q34 3 38 6L41 16Q40 20 36 17Z' if c=='218CEC' else p,t if c=='218CEC' else Transform().translate(0,-4).transform(t)) for c,p,t in a]
@change(667,672,'Bigote cano de dos lóbulos, bajo el puente de las gafas')
def elder(i,a,f):
 return a+layers(('8493AC','M50 57Q59 52 68 65L70 68Q60 69 50 64Q41 69 30 68Q38 54 50 57Z'),('F0F6FF','M50 58Q59 54 67 65Q59 67 50 62Q42 67 33 65Q41 54 50 58Z'))
@change(877,894,'Borla abierta en tres cabos y ribete en los hombros')
def cap(i,a,f):
 return plus(a,'M44 13L77','M75 41L73 50L76 49L78 41Z M79 40L80 50L83 49L81 40Z M24 82L28 79L30 82L26 85Z M64 81L68 84L66 87L62 84Z')
@change(1039,1056,'Indicadores y piloto en el borde del portátil')
def laptop(i,a,f):
 return plus(a,'M25 90L79','M38 90L41 89L45 89L45 90Z M55 92H61V93H55Z M75 89H83L82 91H74Z M82 63L85 63L83 67L80 67Z')
@change(1057,1062,'Mechón turquesa y reflejo claro sobre el micrófono')
@change(1063,1068,'Mechón azul eléctrico con brillo en la curva del flequillo')
@change(1069,1074,'Mechón de escenario en magenta con una punta violeta')
def concert(i,a,f):
 base,light=[('008B87','59F3CA'),('2851B5','51CFFF'),('B62477','FF89CA')][(i-1057)//6]
 return [(base if c=='412838' else light if c=='6D5966' else c,p,t)for c,p,t in a]+layers((base,'M23 18Q38 0 74 13L67 16L74 17Q58 29 51 41L53 28L37 34L44 25Z'),(light,'M25 17Q40 4 67 13Q51 11 35 18L41 13Z M60 19L69 16L57 29Z'))
@change(1093,1110,'Insignia alada con plumas y galones de vuelo')
def pilot(i,a,f):
 return plus(a,'M57 87L67','M14 85L25 80L26 83L15 88Z M15 90L26 85L27 88L16 93Z M70 82L78 85L77 88L69 85Z M23 17H36L40 20H29Z M54 17H67L61 20H51Z')
@change(1111,1128,'Visera con reflejo diagonal y panel de control iluminado')
def astronaut(i,a,f):
 return plus(a,'M11 31Q15','M18 37Q21 22 40 17Q29 25 25 39Z M29 24Q35 18 50 16L38 19Z M39 88H46V91H39Z M68 88H71V90H68Z')
@change(1183,1200,'Textura en el gorro de guardia y dos botones de uniforme')
def guard(i,a,f):
 return a+P('88839B','M21 19Q25 6 36 7L31 11L43 7L33 13L34 16L29 14L25 21Z M56 6L70 9L63 9L74 13L70 16L78 24L65 14L61 16Z M21 29L28 23L24 33Z')+D('FFCB42',50,87,1.8)
@change(1201,1206,'Empuñadura en diagonal con dos vueltas de cordón')
def ninja(i,a,f):
 return layers(('20243D','M59 60L89 8Q94 5 97 12L70 64Z'),('869CB6','M79 29L88 35L86 39L77 33Z M85 19L94 24L92 28L83 23Z M71 31L93 44L91 48L69 35Z'))+a
@change(1207,1224,'Bandas reflectantes dobles sobre el chaleco de trabajo')
def work(i,a,f):
 return plus(a,'M29 78L32','M13 85L33 88L35 92L12 89Z M67 88L87 85L88 89L65 92Z')
@change(1417,1422,'Barba de mago con silueta partida, bigote y mechón de luz')
def wizard(i,a,f):
 return a+layers(('717E9C','M29 62Q49 75 73 62L69 79L59 91L57 87L51 98L39 84L39 88Z'),('DBE3F4','M30 64Q52 78 72 64Q70 79 60 87L58 82L51 95L42 80L40 84Z'),('A0B1C6','M35 69L48 73L42 75Z M61 73L66 70L60 79Z M50 82L54 77L51 91Z'),('F6FBFF','M51 64Q63 59 68 72Q60 73 51 68Q43 73 34 72Q39 60 51 64Z'))
@change(1635,1670,'Bastón con mango curvo y franja roja más larga en ambas direcciones')
def cane(i,a,f):
 return replace(replace(replace(a,'M27 47Q31','M24 50C26 40 38 45 32 52L29 55L27 52Q32 47 28 48L6 95Q1 97 0 92Z'),'M22 59L24','M21 58L24 59L6 92L2 91Z'),'M9 81L12','M10 77L14 79L6 94L1 92Z')
@change(1881,1898,'Vapor en dos ondas continuas de grosor variable')
def steam(i,a,f):
 return replace(a,'M7 79C12','M9 86C18 67 -4 61 6 41C6 56 26 65 9 86Z M8 44C17 29 -1 25 9 10C8 23 25 30 8 44Z')
@change(1985,2002,'Salpicaduras en torno a las gafas y al codo del nadador')
def swim(i,a,f):
 return plus(a,'M7.5 34C','M6 57Q-3 49 2 46Q6 45 6 57Z M11 55Q10 43 15 46Q18 49 11 55Z M89 31Q90 20 95 23Q98 25 89 31Z M92 39Q101 29 101 35Q101 38 92 39Z')
@change(2171,2188,'Espuma y dos arcos de agua junto al brazo que lanza el balón')
def water(i,a,f):
 return plus(a,'M1 65Q13','M79 63Q81 51 88 50Q83 56 84 62Z M88 61Q94 52 98 55L91 61Z M9 61Q10 53 5 48Q13 50 15 60Z')
@change(2249,2254,'Letras de sueño inclinadas en progresión y pliegues en la manta')
def bed(i,a,f):
 return plus(replace(a,'M46 23H','M41 24L57 22L51 34L61 33V37L44 39L50 27L42 28Z M62 7L85 3L77 21L90 19V24L67 27L76 10L63 12Z'),'M38 61C','M60 45Q75 46 83 63Q71 50 60 49Z')
@change(2359,2462,'Corazón del beso más alto, con lóbulos separados y reflejo lateral')
@change(2463,2566,'Corazón de pareja menos achatado con vértice curvo y destello en el borde')
def hearts(i,a,f):
 j=next(j for j,(c,p,t) in enumerate(a) if c=='AB374D' and p.startswith('M50 92 C'))
 z=a[:j]
 h='M50 94C43 84 3 63 3 31C3 6 31 -4 50 17C69 -4 97 6 97 31C97 63 57 84 50 94Z'
 t=Transform().translate(50,17 if i<2463 else 15).scale(.397 if i<2463 else .393,.38 if i<2463 else .36).translate(-50,-50)
 z+=[('BD394D' if f else '9C2349',h,t)]
 z+=[('F23560',h,t.translate(3.5,2.5).scale(.93,.92))]
 if not f:z+=[('FF5276',h,t.translate(7,3.8).scale(.84,.80))]
 z+=[('FFD3D6','M13 33Q17 5 38 15Q21 15 18 33Z M57 18Q75 0 87 23Q72 14 57 18Z M15 39L18 37L21 44Z',t)]
 return z
@change(2690,2690,'Plumaje del pecho en tres filas y brillo en las puntas de las orejas')
def owl(i,a,f):
 z=P('FFCB78','M26 64Q31 68 37 64Q33 74 26 64Z M38 72Q43 76 48 72Q43 82 38 72Z M43 81Q49 85 50 80Q49 90 43 81Z M10 15L21 23L13 22Z')
 return a+z+T(z,mirror=True)
@change(2694,2694,'Cresta azul con tres plumas y puntas redondeadas')
def peacock(i,a,f):
 return a+P('003A80','M48 34L40 19L44 18L50 32L49 13H52L51 32L57 18L60 20L53 35Z')+D('00C7DD',41,18,3.8)+D('19DEF2',50,13,4)+D('00C7DD',59,18,3.8)
@change(2713,2713,'Hocico de la foca con bigotes finos y manchas en el lomo')
def seal(i,a,f):
 return a+P('324869','M63 37Q54 35 46 38Q53 33 63 36Z M64 39Q54 40 49 45Q53 39 64 38Z M72 37Q80 34 88 38Q80 36 72 38Z M72 39Q80 38 87 44Q81 40 72 40Z')+D('8399B7',44,56,3,2)+D('829CB9',37,61,2.4,1.8)+D('8399B7',50,52,2,1.5)
@change(2718,2718,'Ventosas claras y reflejos en la curva de los tentáculos')
def octopus(i,a,f):
 z=D('FFD3A8',13,56,2)+D('FFD3A8',20,61,2.1)+D('FFD3A8',27,62,1.9)+D('FFD3A8',22,72,1.8)+D('FFD3A8',27,69,1.5)+D('FFD3A8',36,78,1.5)
 return a+z+T(z,mirror=True)
@change(2779,2779,'Plátano a medio pelar con pulpa, nervadura y borde tostado')
def banana(i,a,f):
 return layers(('BB6421','M64 54C71 45 68 22 77 9Q85 0 89 12Q96 51 77 71Q63 98 18 92L7 85L13 80Q36 82 64 54Z'),('FFF3B5','M58 62C71 48 71 20 78 11Q84 4 87 13Q94 45 75 70Z'),('FFFDE4','M74 43Q80 11 84 11Q86 26 80 46Z'),('D8891C','M79 60Q59 99 10 89L8 81Q48 81 62 46Q74 45 79 60Z'),('FFCE35','M76 58Q50 94 12 86L12 82Q47 82 63 48Z'),('C88A23','M79 58Q40 52 21 24Q11 39 33 59Q53 73 79 58Z'),('FFF28B','M73 56Q40 50 21 27Q18 40 33 54Q46 66 73 56Z'),('FFCC28','M71 54Q28 52 21 28Q38 47 71 54Z'),('CC8316','M75 54Q90 57 97 71Q92 91 45 95Q66 85 75 54Z'),('FFDD3B','M77 57Q89 60 95 71Q89 86 53 92Q71 79 77 57Z'),('FFF4B0','M78 58Q90 63 95 71Q91 76 85 78Q87 67 78 58Z'),('99502B','M7 79L14 81L13 89L6 87Z M18 29L19 23L25 25L24 31Z M46 94L53 90L57 94Z'))
@change(2856,2856,'Vetas de salmón curvas y textura en los dos nigiris')
def sushi(i,a,f):
 return replace(a,'M17 34L29','M15 34Q24 27 26 26Q30 38 45 45L33 46Q20 41 15 34Z M41 21L50 20Q52 31 70 45L60 43Q45 33 41 21Z M65 22L74 24Q77 36 90 50L82 47Q70 36 65 22Z')
@change(3032,3032,'Tomas de aire, flaps y luces diferenciadas en las puntas de ala')
def jet(i,a,f):
 z=[]
 for j,(c,p,t) in enumerate(a):
  if j in (3,10):c='D82D46' if j==3 else '00A57B'
  if j in (6,13):p+=' M21 44Q24 39 29 42L29 45L21 47Z M13 59L39 49L40 51L14 61Z M30 54L34 57L36 56L33 53Z'
  z.append((c,p,t))
 return z
@change(3043,3043,'Tobera acanalada, reflejo en la escotilla y llama en expansión')
def rocket(i,a,f):
 z=[]
 for c,p,t in a:
  if p.startswith('M35 74Q35'):p='M36 77Q35 87 29 95L42 91L50 104L56 93L69 97Q61 85 64 76Z'
  if p.startswith('M41 77Q38'):p='M41 76L36 90L44 87L50 100L56 87L63 92L59 76Z'
  if p.startswith('M38 75h24'):p+=' M40 71H43V77H40Z M46 71H49V77H46Z M52 71H55V77H52Z M58 71H61V77H58Z'
  if p.startswith('M42 37c0'):p+=' M49 50Q57 48 58 42Q59 50 49 50Z M36 61L38 64L40 63L38 61Z M61 61L64 62L63 64L60 63Z'
  z.append((c,p,t))
 return z
@change(3123,3123,'Fuego con lenguas asimétricas, núcleo más luminoso y dos chispas')
def fire(i,a,f):
 return layers(('CF3D27','M48 1C76 19 64 35 79 43L84 26C107 63 87 97 50 98C17 99 1 66 22 33Q24 45 32 50C26 30 55 27 48 1Z'),('FF6428','M53 9C79 33 60 41 80 53Q87 50 86 38C99 69 77 95 50 96C22 96 10 72 21 46Q25 54 37 56C32 31 57 32 53 9Z'),('FFAA19','M49 32Q53 47 65 54Q75 60 81 53C84 83 66 94 50 94Q22 91 24 61Q33 71 41 63Q38 46 49 32Z'),('FFE160','M55 50C64 70 77 73 68 84C55 101 27 91 34 70Q39 78 45 70Z'),('FFF7CA','M50 64Q65 78 55 91Q36 90 50 64Z'),('FF9423','M25 25Q20 16 31 10Q32 17 25 25Z M74 18Q71 10 76 8Q79 12 74 18Z'))
@change(3314,3314,'Diafragma, reflejos de objetivo y estrías en la empuñadura')
def camera(i,a,f):
 return a+P('75BDED','M35 56L41 43L49 41L42 47Z M53 41L65 50L66 59L61 49Z M61 64L51 72L43 70L53 68Z M9 46H13V69H9Z M15 46H17V68H15Z')+D('DFFAFF',56,61,3.1)
@change(3321,3321,'Filamento helicoidal y tres anillos separados en la rosca')
def bulb(i,a,f):
 return replace(a,'M42 68L32','M41 68L32 36L35 35L44 67Z M56 68L65 35L68 36L59 69Z M33 37C38 26 42 46 46 36C51 26 54 46 58 35Q63 29 67 36L65 39Q62 34 60 38C54 50 50 33 48 38C42 49 38 33 35 40Z')+P('697991','M36 79L64 75V78L36 82Z M36 86L64 82V85L36 89Z M43 94L57 92L55 96H45Z')
