# SPDX-License-Identifier: OFL-1.1
"""Arco CJK 0.210 · Dense enclosures, split sides and structural strokes.
Each two hex digits are a point of the 16 x 16 writing grid. Each word
starts a new stroke. q introduces a quadratic bend. A box can also hold
a recursively fitted group of strokes or an earlier composite.
"""
from pathlib import Path
from atelier import fit,combine,special
from estructuras import frames, raw
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path

def grid(text):
 out=[]
 for stroke in text.split():
  op='M'
  while stroke:
   if stroke[0]=='q':
    op='Q';stroke=stroke[1:]
   x,y=stroke[:2]
   out.append(op+str(5+6*int(x,16))+' '+str(5+6*int(y,16)))
   stroke=stroke[2:]
   op='' if op=='Q' else 'L'
 return ' '.join(out)
# Keys that are ASCII or lower-case mnemonics exist only inside the recipe.
strokes={}
def registers(text):
 for row in text.splitlines():
  if row:
   label,seq=row.split(' ',1)
   strokes[label]=grid(seq)
registers("""
𠂉 40q280b 34f4
𧘇 71q4505 454fbc f2a6 82qacff
𠕁 0f02f2ffdf 505e a0ae 07f7
𠂢 f12328q2d0f e347 576eac d799 86qacfe
舛 40q2208 3383q8b0f 2549 94f4 c0cf 979a 9afa
𠂛 d144 737e 77f7 474e 1efe
丗 05f5 202d 606a a0aa d0dd 2ddd 6aaa
龴 21e165 259b
𢆍 d023 06f6 2e28d8de 2bdb 2ede 717f
丨 707f
夂 50q2427 33c3q9c0f 26q73fe
𧰨 91q6305 61qaaa9qdf7e5e 75q6719 89q7c0e e590 96qaffd
𤴔 01e1b5 757e 78d8 372e 3a6def
𬎾 02d2d7 05f5 17d7 707f 1f19d9dfbf 1cdc
𠃌 05e5cead
𠃊 101efe
𠂆 e1131a0f
㸚 0066 6006 90f6 f096 096f 690f 99ff f99f
兪 70q3605 70qc5f5 36c6 1f18888f6f 1a8a 1c8c b89bce e8cbff
卂 01d1dcqdefa 08b8 505f
巟 7073 03f3 3327d7 39q3d0f 797f c9cefe
㐬 7073 03f3 6365 6438c7 a6e9 39q3d0f 797f c9cefe
龶 14e4 27d7 0bfb 707f
𰀂 e2121ded 18e8
㡀 1034 e0c4 0f06f6feca 707f 560a 96ec
𠀎 03f3 09f9 26d6 404c a0ac 0efe
𦰩 03f3 4045 a0a5 26d6d92926 1bfb 75q7b0f 79qaefe
𦰌 02f2 4044 a0a4 24d4d82824 1afa 2cdc 737f 0fff
堇 02f2 4045 a0a5 45a5 26d6d92926 1bfb 2ddd 777f 0fff
旡 03d3 2428e8 70q7b0f 9a9eq9ffefb
丸 05a5aeqaffcfa 60q690f 279c
𦉪 1f12e2ef 61q781a a1a9db
畄 1034 6073 d0a4 1f15e5ef 7e75 1aea 1eee
冖十 03f3 7077 0b08f8fb
隶 13d3d8 05f5 18d8 707f5f 195c 0e5c e99c 89qaefd
雪下 02e2ee 17e7 0eee
隺 0703f3f6 602b 484f a57a 47f7 49e9 4cec 4fff 979e
鹿冠 7092 12f2180f 36e6eb3b 626b a2ab
𠃍 02e2ef
厷 04f4 70q680e b67eeC b9ff
𠮛 01f1 2f25d5df 2ede
戚内 6067 63d3 08f8 787e5f 4a0f b9fe
缶 4006 33e3 08f8 737e 2a2ede dade
⺀ 1025 86cf
覀 01f1 13e3ed1d13 515d a1ad
彔底 707e5f 1255 0d58 e298 87qacfd
亅底 1356 0c58 d297 99ed
水下 707e5f 1356 0c58 e397 99fd
""")
# Custom fitted strokes. Each token gives a box and component name,
# or a free stroke using the same grid. Boxes are in x/y/width/height.
def patch(d):
 def put(names,recipe):
  path=''
  for part in recipe.split():
   if ':' not in part:path+=grid(part)+' ';continue
   box,k=part.split(':')
   x,y,w,h=[int(ch,16) for ch in box]
   assert x+w<=15 and y+h<=15,(names,part)
   path+=fit(d[k],5+6*x,5+6*y,6*w,6*h)
  for n in names.split():d[n]=path
 put('侯内','31b1a5 06f6 07f8:矢')
 put('𠈌','0067:人 9067:人 0867:人 9867:人')
 put('傘','00f5:人 16d6:𠈌 0dfd 757f')
 put('㝴','008f:元 96f6 d0dfaf a9bc')
 put('戌','0f24e4 80q8eefd8 d6qad3f b0e2 3888')
 put('呉','50a6:口 364b 393b 39b9bB 0bfb 5c1f acff')
 put('喪','01f6:土 0264:口 9264:口 09f9 492fae eaaC 89qccff')
 put('喩内','00f6:人 36c6 1f18888f6f 1a8a 1c8c b89bcf e8cbff')
 put('𬐚','20c4:𠂉 34b5:口 1bd4:皿')
 put('𭃌','009f:龶 906f:刀')
 put('奥','7123 1c13e3ec 3587:米 0bfb 79q7d0f 7bq9eff')
 put('威','0f23e3 80q8eefd8 d6qad3f b0e2 3577:女 3686')
 put('彑','4029a9 32d2b9 0efe')
 put('幺双','007f:幺 807f:幺')
 d['𢆶']=d['幺双']
 put('弐','24e4 01a1 90q9efed9 b0e2 2678:二')
 put('彙','20b4:彑 1715e5e7 17d8:果')
 put('𣁋','0085:山 17a7 1a75:儿 906f:攵')
 put('𢖻','00f6:心 26b9:夂')
 put('慶','7192 22f22a0f 34e4e737 6267 b2b7 39f9eb 4aa5:𢖻')
 put('憂','01e1 7263 3493:目 1928d8e9 19d6:𢖻')
 put('𡩜','00f5:宀 24b6:龶 1bd4:罒')
 put('戒','02f2 80q8eefd9 e6qbe4f b0e2 1588:廾')
 put('戚','0f24e4 80q8eefd8 d6qad3f b0e2 3479:戚内')
 put('拝右','11e1 25d5 28d8 0cfc 717f')
 put('斎','7072 02f2 b2q8809 42q79f9 481f b8bf 5797 4aba 7a7f6f 6b4d 9bbd')
 put('旡','03d3 2428e8 70q7b0f 9a9eq9ffefb')
 put('朗左','3073 0f03b3b9 06b6 09b9 0eab 79df')
 put('栃右','e122270f 35ca:万')
 put('棄','7192 02e2 7246b5 a4c6 26b4:丗 0bf4:木')

 put('歳内','0f14e4 80q8eefd8 d6qad3f b0e2 3787 4788:小')
 put('烕','0f14e4 80q8eefd8 d6qad3f b0e2 3686 2887:火')
 put('禹','d114 2484:口 767c 0f09f9ffdf 3cdb baed')
 put('舄','10d7:臼 483a 47e7efdf 2b0f 5a6e 8a9e aace')
 put('爽','00ff:大 1468:㸚 9468:㸚')
 put('鼡','10d4:𭕄 0f26c6deff 3897:用')
 put('爾','01f1 7634 91d4 0f05f5ffdf 717f 1658:㸚 9658:㸚')
 put('畿','10d6:幺双 07f7 95q9ffeda e8qbe6f 2976:田')
 put('粛','22d2d7 04f4 17d7 707f 18d7:米 38q3d1f d8df')
 put('継右','101efe 22cA:米')
 put('縄右','11d7:日 09f5:田 727cq7ffefd')
 put('繭','00f4:艹 1f15e5ef 757f 2658:糸 8668:虫')
 put('羞','00f8:羊 47q4b0d 48b7:丑')
 put('脊','00f7:人 1334 0635 b4d2 b5f6 38a7:月')
 put('腐','7192 23f3 232a0f 34c5:付 49b6:肉')
 put('興','5168:同 512329 2427 2545 2848 b3d3d9 b6d6 b8d8 0afa 4c1f bcef')
 put('舞','4015 23e3 06f6 3933 6369 9399 c3c9 09f9 1ad5:舛')
 put('戊','0f24e4 80q8eefd8 d6qad3f b0e2')
 put('華内','06f6 12e2 313a b1ba 1aea 0cfc 717f')
 put('𮍏','0f23e3 80q8eefd8 d6qad3f b0e2 3579:臣')
 put('廌','00f8:鹿冠 4919 39f9 4beaebefdf 3d1f 6d7f 9daf bcce')
 put('乑','e113 727f5f 64q5809 87q591e e696 87qaefd')
 put('衰中','348a:口 08f8')
 put('衷上','7083 02f2 25b8:口 707f')
 put('覧上','008f:臣 9267:𠂉 9cec')
 put('戉','242b7a 04e4 80q8eefd8 d6qad3f b0e2')
 put('乕','f113180f 46e6 49f9fdcd 949f 494e')
 put('屰','3154 c095 05f5 252a 2ada d5da 75q7c3f')
 put('釜下','11d1 4586 c594 07f7 717f 0fff')
 put('鬲','01f1 3393:口 0f08f8ffdf 395b c99b 3bcb 7b7f')
 put('𢚩','10d4:爫 35a5:雪下 0bf4:心')
 put('鬯','20a6:㸚  1419e9 e4e9 4a4eq4ffefc cb4d')
 put('鬱','0045:木 5056:缶 b045:木 0907f7f9 19a6:鬯 c936:彡')
 put('𠤕','10b6:匕 08f7:矢')
 put('釆','d112 23bC:米')
 put('⺌','013c 717c f1cc')
 put('孛','00f6:冖十 16d9:子')
 put('敢左','11b175 04f4 14bb:耳')
 put('敢','009f:敢左 a15e:攵')
 put('厳','00f3:𭕄 24e4 242a0f 45ba:敢')
 put('舜','00f4:爫 0705f5f7 08f7:舛')
 put('壴','10d5:士 3694:口 4b6d bacd 0fff')
 put('豪','7082 02f2 3393:口 0907f7f9 19d6:豕')
 put('塡内','20b4:匕 35a6:目 1bdb 4c1f bcef')
 d['W']=d['塡内']
 put('𡭔','707e 370d b6fe')
 # Independent outlines where fitting on the coarse grid closes counters.
 d['𧘇']='M44 5Q33 34 5 50 M34 30V94L66 74 M90 15L62 47 M50 10Q62 69 96 87'
 d['勧左']='M29 4L9 29 M21 15H89 M5 35H96 M38 16Q32 45 4 64 M25 48V95 M63 27L55 48 M25 48H90 M26 63H86 M26 78H86 M26 93H96 M57 48V93'
 d['塁']=fit(d['田'],25,5,50,37)+'M9 49L28 59 M6 73L27 64 M91 49L72 59 M73 64L94 73 M25 73H75 M50 52V91 M7 92H93'
 d['亟']='M11 7H89 M54 7L42 25H59V77L43 72 M6 68V33H31V66H6 M66 30H92Q87 59 65 76 M68 39Q79 67 95 76 M4 93H96'
 d['即左']='M9 95V6H87V51H10 M9 28H87 M8 94L72 75 M56 62L90 91'
 d['旡']='M5 8H94 M24 19L13 47H93 M57 9Q56 74 5 94 M59 50V82Q59 93 71 93H83Q94 93 94 77'
 d['弔']='M9 7H83V33H13L9 67H90V89L78 91 M50 5V96'
 d['為']='M15 7L29 24 M54 4Q45 57 5 77 M5 25H70L64 42 M34 42H82L78 59 M25 59H94L89 91L75 94 M25 73L16 94 M41 72L43 92 M57 71L62 87 M72 68L81 81'
 d['亐']='M12 9H88 M4 37H96 M37 37L29 58H84L77 91L54 94'
 d['𠳋']='M17 13H83V31H17V13 M50 4V42 M5 42H95 M24 95V52H74V67H24 M24 77H83V94H24'
 d['㦮']='M10 28L91 19 M6 47L95 37 M4 65L96 55 M49 5Q54 66 84 91Q92 97 95 79 M85 47Q64 83 11 94 M69 5L80 14'
 d['耒']='M18 14L80 8 M12 30H83 M4 48H96 M48 12V96 M47 48Q31 75 4 85 M50 48L90 82'
 d['𫠤']='M10 19H90 M16 34H84 M50 5V49 M5 49H95 M40 49Q36 81 6 94 M33 63H82L77 91L59 95'
 d['承']='M15 8H79L50 26V93L34 95 M6 34H30Q24 70 4 78 M33 37H67 M29 52H71 M21 67H79 M94 24L70 43 M62 26Q71 62 96 78'
 d['幽']=fit(d['幺'],15,6,26,63)+fit(d['幺'],59,6,26,63)+'M6 38V92H94V38 M50 5V92'
 d['奐']=fit(d['⺈'],16,5,58,21)+fit(d['𦉪'],19,27,62,29)+'M6 65H94 M50 51Q48 83 7 95 M50 65Q65 88 93 95'
 d['彑']='M25 5L14 56H68 M21 14H83L72 92 M4 92H96'
 d['亅底']='M9 7L36 39 M6 91L37 60 M93 7L64 39 M65 60L94 91'
 d['𠙻']='M14 5H86 M5 42H95 M51 6V92 M11 62V92H89V62'
 d['攸']=fit(d['亻'],4,6,23,89)+'M37 18V77 '+fit(d['攵'],46,5,49,89)
 d['麗']='M4 5H45 M55 5H96 M9 34V15H42V35 M57 34V15H91V35 M20 22L30 30 M67 22L77 30 '+fit(d['鹿'],6,39,89,56)
 d['寡']=fit(d['宀'],6,4,88,16)+'M13 25H87 M50 25L45 33 M25 58V33H75V58 M25 41H75 M25 49H75 M25 57H75 M5 65H95 M36 65Q21 79 5 82 M65 65Q80 80 95 82 M27 75H72L67 93L54 94 M43 76Q39 91 22 95'
 put('揺右','10d7:爫 18d7:𠙻')
 # Local component names used by the expanded recipes.
 for key,name in zip('ABCDEFGHIJKLMNOPQRSTUV','侯内 即左 丸 彔底 喩内 水下 拝右 朗左 栃右 歳内 継右 縄右 華内 衰中 衷上 覧上 釜下 勧左 勧左 亅底 阜右 揺右'.split(),strict=True):
  d[key]=d[name]

def render(seq,d):
 it=iter(seq)
 def build():
  a=next(it)
  if a in '⿰⿱':
   k,p=build();l,q=build()
   if a=='⿱' and k in ('𭕄','𠆢','丷','䒑','龸','髟','𫇦','𫩠','巛','𡗗','龹','耂','爫','𠂉','覀','十','士','夂','⺌','龴','止','丆','彑'):
    h={'髟':42,'龹':42,'𡗗':42,'𫩠':45,'龸':29,'爫':27,'耂':40,'止':32,'夂':34,'彑':34,'覀':33,'士':32}.get(k,22)
    return '',fit(p,7,5,86,h)+fit(q,6,h+12,88,83-h)
   if a=='⿰' and l=='彡':return '',fit(p,5,7,54,86)+fit(q,62,7,34,86)
   if a=='⿰' and l=='𠃌':return '',fit(p,5,8,46,84)+fit(q,53,11,40,81)
   if a=='⿱' and l in ('T','𧘇','⺀','土','力','巾','廾'):
    h={'T':52,'𧘇':48,'⺀':59,'土':56,'力':54,'巾':53,'廾':59}[l]
    return '',fit(p,6,5,88,h)+fit(q,8,h+12,84,83-h)
   return '',combine(a,k,l,p,q)
  if a in '⿲⿳':
   k,p=build();l,q=build();m,s=build()
   if a=='⿲':
    x,w={'彳':(19,19),'犭':(20,25),'乡':(22,22)}.get(k,(25,25))
    return '',fit(p,5,7,x,86)+fit(q,12+x,6,76-x-w,88)+fit(s,95-w,7,w,86)
   h={'亠':14,'艹':16,'爫':19,'十':21,'⺈':18,'六':25,'罒':21,'宀':20,'匕':21,'𫜹':28,'木':35,'口':23,'丆':16,'士':26}.get(k,23)
   z={'心':29,'廾':20,'大':29,'𧘇':33,'冖':19,'八':19,'F':34,'䒑':28,'寸':30,'巾':37,'又':34,'舛':41,'少':36}.get(m,29)
   if l=='冖':h=30;z=34
   x={'口':22,'田':16,'目':20,'日':18}.get(l,7)
   return '',fit(p,10,5,80,h)+fit(q,x,11+h,100-2*x,78-h-z)+fit(s,6,95-z,88,z)
  if a in '⿴⿵⿶⿷⿸⿹⿺':
   border,x,y,w,h=frames[a+next(it)]
   return '',border+' '+fit(build()[1],x,y,w,h)
  return a,d[a]
 path=build()[1]
 if list(it):raise ValueError(seq)
 pen=BoundsPen(None);parse_path(path,pen)
 x,y,X,Y=pen.bounds
 if min(x,y)<4 or max(X,Y)>96:path=fit(path,5,5,90,90)
 return path
def add(han,local):
 result={}
 paths={**strokes,**raw,**han,**special,'訁':han['言'],'釒':han['金']}
 patch(paths)
 sets={k:{**paths,**alt} for k,alt in local.items()}
 for ln in Path(__file__).with_name('formas21.txt').read_text().splitlines():
  k,seq=ln[0],ln[1:]
  assert k not in han and k not in result,k
  result[k]=render(seq,paths)
  for tag,d in sets.items():
   if not set(seq).intersection(local[tag]):continue
   v=render(seq,d)
   if result[k]!=v:local[tag][k]=v
 return result
