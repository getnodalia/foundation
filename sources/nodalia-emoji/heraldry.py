# SPDX-License-Identifier: OFL-1.1
"""Small-format heraldry. Draw emblems at a common scale before placing on the field."""
from art import layer, dot, star, stroke, put, box, sin, cos, pi


def paths(spec):
    return sum((layer(F[row[0]],row[2:]) for row in map(str.strip,spec.split("|")) if row),[])

def both(a):
    return a+put(a,mirror=True)

def line(c,w,*pts):
    return stroke(F[c],w,*pts)

def pip(c,*xy):
    return sum((circ(c,*p) for p in xy),[])

def field(c):
    return paths(c+" M25 23H75V54Q75 72 50 81Q25 72 25 54Z")

def badge(c,edge="y"):
    return field(edge)+put(field(c),s=.91)

def crown(c="y"):
    return paths(c+" M28 20L23 4L36 13L41 3L50 12L59 3L64 13L77 4L72 20Z")+rect("d",31,14,38,4)+pip(c,(26,4,3),(50,4,4),(74,4,3))

def spray(c="e"):
    a=paths(c+" M52 83Q14 79 15 38Q21 77 52 79Z")
    for x,y,angle in [(16,43,-17),(20,57,-32),(27,68,-50),(39,76,-65)]:
        a+=put(paths(c+" M50 62Q41 52 50 38Q59 52 50 62Z"),x,y,.83,angle)
    return both(a)

def waves(c="w"):
    return paths(c+" M28 55Q35 49 43 55T58 55T72 55L71 60Q66 55 58 60T43 60T29 60Z M33 65Q39 61 46 65T67 65L63 70Q52 72 44 69L38 71Z")

def ship(c="y"):
    return paths(c+" M26 55H74L63 66H37Z M48 24V52H30Z M53 25L71 51H53Z")+rect("d",50,20,3,37)

def twin_eagle(c):
    a=paths(c+" M50 40L42 25L30 24L33 17H46L50 23V72L43 83L32 80L43 65L35 60L17 71L25 56L9 63L20 48L4 53L16 39L6 41L18 17L21 34L38 44L43 42L37 29L27 31L33 26Z")
    return both(a)+pip("y",(39,21,2.4),(61,21,2.4))

def castle():
    return paths("y M23 78L27 39H20V20H32V30H43V11H57V30H68V20H80V39H73L77 78Z")+rect("b",44,57,12,21)+pip("b",(35,43,4),(65,43,4))

def columns():
    return both(rect("k",7,24,10,49)+rect("w",9,25,6,47)+rect("y",5,21,14,6)+rect("y",5,70,14,6)+paths("r M3 41L22 36L24 42L5 47Z M6 56L23 50V55L6 61Z")+circ("y",12,16,5))

def iberia(t):
    es=columns()+badge("r")+rect("w",50,26,22,23)+paths("y M28 50H50V78Q28 68 28 50Z")
    es+=put(castle(),39,39,.32)+paths("q M54 44L59 35L55 30L65 29L66 36L70 30V42L64 40L61 46Z")
    for x in (31,36,41,46):es+=rect("r",x,50,2.6,11+(x-30)*.53)
    es+=paths("y M50 28H52V74H50Z M27 48H73V51H27Z M55 52L69 63L67 66L53 55Z M56 70L54 66L68 52H71Z")
    es+=circ("y",50,50,9)+circ("n",50,50,7)+pip("y",(48,48,1.8),(52,48,1.8),(50,53,1.8))
    es+=crown()+rect("y",36,19,28,5)+paths("r M43 8Q50 2 57 8L50 12Z")
    t['ES']=t['EA']=stripe("ryyr")+put(es,34,52,.355)
    globe=circ("y",50,50,43)+circ("e",50,50,39)+paths("r M50 11A39 39 0 0 1 50 89Z")
    globe+=paths("y M10 46Q54 52 83 26L86 32Q53 58 10 51Z M17 68Q51 46 86 55V61Q51 51 20 74Z M47 10H53V91H47Z")+badge("r")+put(field("w"),50,49,.68)
    for x,y in [(31,30),(50,30),(69,30),(31,48),(69,48),(37,65),(63,65)]:globe+=put(castle(),x,y,.13)
    for x,y in [(50,42),(40,51),(50,51),(60,51),(50,61)]:globe+=put(field("b"),x,y,.145)+circ("w",x,y,1.3)
    t["PT"]=rect("r")+rect("e",4,17,37,66)+put(globe,41,50,.41)

updated=set()

def refine(t):
    global rect, circ, poly, sun, stripe, tri, cross, salt, jack, F
    from flags import arc, rect, circ, poly, sun, stripe, tri, cross, salt, jack, F
    previous=t.copy()
    iberia(t)
    mex=spray()+paths("t M28 75Q50 72 73 75L69 79H31Z|g M41 72Q24 62 37 56L44 62L53 52L57 62L69 58L70 67L51 75Z|f M37 28L29 37L43 36L37 46L55 61L72 63L59 52Q73 48 77 56Q81 20 53 19L57 41L47 28Z|d M57 23Q81 32 73 52L68 39L67 49L61 38Z|y M28 37L33 31L38 35Z M40 53L55 59L46 65L38 62Z|e M33 37C7 17 20 61 35 48L39 49C21 73 5 17 34 31Z")
    t["MX"]=stripe("gwr",True)+put(mex,50,50,.388)
    t["HR"]=stripe("rwb")+put(field("n")+put(field("w"),s=.94)+sum((rect("r",28+9*x,26+9*y,9,9) for x in range(5) for y in range(5) if (x+y)%2==0 and (y!=4 or x==2)),[])+sum((put(field("a" if j%2==0 else "n")+sun("y",50,44,12),28+j*11,16+abs(j-2)*1.8,.22,(j-2)*8) for j in range(5)),[]),50,52,.49)
    t["SK"]=stripe("wbr")+put(badge("r","w")+paths("w M47 30H53V59H47Z M39 36H61V40H39Z M34 46H66V50H34Z|b M29 59Q37 51 42 60Q50 48 58 60Q65 52 71 59Q72 68 50 78Q32 69 29 59Z"),32,50,.54)
    t["SI"]=stripe("wbr")+put(badge("b","r")+paths("w M29 58L39 44L43 50L50 36L57 50L61 44L71 58Q50 74 29 58Z")+waves("w")+pip("y",(40,31,3),(60,31,3),(50,36,2.3)),28,39,.395)
    t["AL"]=rect("r")+put(twin_eagle("k"),50,50,.67)
    t["RS"]=stripe("rbw")+put(badge("r")+put(twin_eagle("w"),50,50,.49)+put(field("r")+cross("w",7,50),50,54,.22)+crown(),33,53,.54)
    t["ME"]=rect("y")+rect("r",8,21,84,58)+put(twin_eagle("y")+put(badge("b")+paths("g M31 60H69L53 77H46Z|y M35 54L39 40H62L67 56Z"),50,50,.46)+put(crown(),50,32,.45),50,52,.63)
    t["AD"]=stripe("byr",True)+put(badge("z")+rect("r",28,26,21,23)+put(castle(),38,39,.31)+sum((rect("r",x,y,3,20) for x,y in [(53,27),(59,27),(65,27),(32,51),(38,51),(44,51)]),[])+rect("y",26,48,48,3)+rect("y",48,24,3,52)+rect("r",54,54,15,4)+rect("r",54,62,12,4),50,50,.50)
    t["EG"]=stripe("rwk")+put(paths("y M49 20L37 15L46 8L55 10L59 31L81 23L78 80L58 65L63 82H36L43 65L22 80L19 23L41 31Z")+put(field("w")+rect("r",28,25,15,35)+rect("k",57,25,15,35),50,46,.55)+rect("y",27,84,46,6),50,50,.32)
    t["MD"]=stripe("byr",True)+put(paths("f M42 15H56L59 32L83 15L80 73L62 62L68 83L50 72L32 83L38 62L20 73L17 15L43 32Z")+put(badge("b")+rect("r",28,26,44,23)+paths("y M30 34L44 43H56L70 34L61 51L55 63H45L39 51Z")+sun("y",50,33,5),50,50,.70)+rect("y",32,7,3,18)+rect("y",27,11,13,3),50,50,.425)
    t["GQ"]=stripe("gwr")+tri("b",27)+put(badge("w","s")+rect("f",47,43,6,26)+pip("g",(41,40,9),(50,35,10),(59,40,9))+sum((sun("y",25+i*10,15+abs(2.5-i)*2,4,6) for i in range(6)),[]),50,50,.32)
    t["GT"]=stripe("awa",True)+put(spray()+line("f",5,(21,76),(75,21))+line("f",5,(27,21),(78,74))+rect("u",30,34,40,33)+paths("e M27 38Q47 11 60 17L71 25Q57 21 55 34Q70 51 62 80L58 45Z|r M45 29H56L50 36Z"),50,50,.37)
    t["DO"]=stripe("nr",True)+rect("r",4,50,46,33)+rect("n",50,50,46,33)+cross("w",13,50)+put(spray()+badge("n")+rect("r",50,26,22,23)+rect("r",28,50,22,14)+rect("w",47,26,6,45)+rect("w",28,46,44,7)+rect("y",40,50,20,10)+rect("n",24,15,52,7)+rect("r",25,80,50,6),50,50,.254)
    for code in ("NI","SV"):
        seal=paths("y M50 20L80 71H20Z|a M50 26L74 68H26Z|g M28 64L38 51L42 57L50 47L57 57L63 50L73 65Z|r M46 41L51 35L55 42Z")+line("w",3,(31,65),(69,65))
        seal+=spray() if code=="SV" else circ("b",50,12,4)+pip("b",(13,41,3),(87,41,3),(50,83,4))
        t[code]=stripe("bwb")+put(seal,50,50,.30)
    t["PY"]=stripe("rwb")+circ("k",50,50,10)+circ("w",50,50,9)+put(spray(),50,50,.21)+sun("y",50,49,5)
    t["EC"]=stripe("yybr")+put(paths("r M43 32L17 20L22 71L31 62L37 81L50 72L63 81L69 62L78 71L83 20L57 32Z|y M22 28L42 40L37 67L27 59Z M78 28L58 40L63 67L73 59Z|k M7 11Q29 8 50 19Q71 8 93 11L60 23L50 34L40 23Z")+dot(F["y"],50,49,21,30)+dot(F["a"],50,49,17,26)+sun("y",50,34,7,9)+paths("w M34 50L44 39L53 48H66L59 54H37Z|g M35 53L65 49L61 64L52 58L42 67Z")+rect("f",28,77,44,6),50,51,.47)
    t["SM"]=stripe("wa")+put(spray()+badge("a")+sum((rect("w",x,40,8,21)+rect("k",x+2,46,3,6)+rect("w",x+2,31,3,8) for x in (34,46,58)),[])+paths("g M31 67L38 58L42 62L50 55L58 62L63 58L69 65L50 77Z")+crown(),50,52,.50)
    t["IC"]=stripe("wby",True)+put(badge("b")+crown()+sum((circ("w",x,y,5) for x,y in [(38,36),(50,36),(62,36),(38,50),(50,50),(62,50),(50,64)]),[])+both(paths("f M23 33L9 35L4 28L8 49L2 75L15 69L18 58L23 67L27 51Z")),50,53,.42)
    t["PF"]=stripe("rwwr")+circ("y",50,50,15)+circ("w",50,50,13)+put(ship("r")+waves("b"),50,50,.34)
    t["IN"]=stripe("owg")+circ("n",r=10)+circ("w",r=8.7)+sum((put(rect("n",49.64,41.4,.72,8.6),angle=i*15) for i in range(24)),[])+circ("n",r=2)
    t["AR"]=stripe("awa")+sun("y",r=10,n=32)+circ("o",r=5)+circ("y",r=4)+pip("f",(48.3,49.5,.75),(51.7,49.5,.75))
    t["KR"]=rect("w")+circ("r",r=17)+paths("b M33 50C33 62 50 62 50 50C50 38 67 38 67 50A17 17 0 0 1 33 50Z")
    for x,y,angle,broken in [(22,31,-56,()),(78,69,-56,(0,1,2)),(22,69,56,(1,)),(78,31,56,(0,2))]:
        for j in range(3):
            strip=rect("k",41,44+j*5,18,3) if j not in broken else rect("k",41,44+j*5,7.8,3)+rect("k",51.2,44+j*5,7.8,3)
            t["KR"]+=put(strip,x,y,1,angle)

    # Separate charges give the similarly coloured ensigns their identity.
    sails=ship()+waves("w")
    palm=rect("f",48,35,5,27)+paths("g M50 36Q32 37 31 45Q31 29 44 31L36 24L50 29L62 21L58 29Q73 29 72 43L57 34L62 44Z")
    lion=paths("y M27 42L24 37L34 40L38 39L34 35L35 29L40 31L46 29L44 36L48 39L61 38L67 41C74 41 65 33 72 31Q79 28 75 36Q73 32 72 35Q77 44 68 44L71 53H60V50H65L60 45L54 51H48L53 45H44L39 52H29V49L36 48L37 43Z")
    ensigns={
      "AC":badge("w")+waves("a")+paths("g M30 52L46 32L58 44L66 40L71 53Z")+both(paths("g M6 34L20 40L23 59L12 72L7 55Z")),
      "AI":badge("w","s")+paths("a M29 58Q50 63 71 58Q65 73 50 78Q32 72 29 58Z")+sum((put(paths("o M33 44Q47 21 66 40L58 39Q41 35 33 44L39 49L28 50Z"),50,43,.54,i*120) for i in range(3)),[]),
      "BM":badge("w","s")+paths("r M32 55L40 39L34 27L55 26L65 52L75 35L69 60L50 75Z")+put(badge("b")+ship("w"),50,54,.54),
      "FJ":badge("w","s")+rect("r",27,25,46,16)+rect("r",47,40,6,36)+rect("r",28,52,44,5)+put(lion,50,38,.59)+paths("g M34 51L30 41L35 44L36 40L38 44L44 41L39 51Z M61 46L55 49Q54 44 59 44L56 41L62 43L68 41L66 44L72 48L64 46L65 51H61Z|f M33 61L38 62L42 57L43 62L46 61L41 68L38 66L33 68L36 64Z|s M34 60L39 63L42 60L41 64L39 65Z|g M57 58H64Q71 64 58 71L61 65L55 68L60 62Z|y M58 62L65 60L61 64Z M61 67L66 63L64 66Z"),
      "FK":badge("b")+waves()+put(ship("f"),50,59,.55)+dot(F["w"],47,37,13,7)+circ("w",60,34,5),
      "GS":badge("w")+paths("g M28 28L50 47L72 28L70 56L50 75L30 56Z")+lion+both(paths("k M11 31L17 23L24 71L6 66Z")),
      "KY":badge("b")+waves()+rect("r",27,25,46,16)+put(lion,50,38,.59)+sum((sun("y",x,y,8) for x,y in [(38,50),(62,50),(50,64)]),[])+sum((sun("g",x,y,6) for x,y in [(38,50),(62,50),(50,64)]),[])+paths("g M49 6L41 -4L48 -1L50 -8L52 -1L60 -4L54 6Z|w M30 19H70V23H30Z|r M35 19H41V23H35Z M47 19H53V23H47Z M59 19H65V23H59Z")+dot(F["y"],51,8,7,8)+paths("g M31 16L38 14Q50 2 64 13L69 12L64 17L58 17L61 20H56L51 17H44L41 21H36L39 17H31Z|y M23 71Q50 89 77 71L75 79Q50 94 25 79Z"),
      "MS":badge("a")+paths("g M30 60H70L50 77Z M47 26L55 60H35Z|k M54 25H59V66H54Z M46 32H68V37H46Z|y M32 37L43 57L33 58Z"),
      "PN":badge("b")+paths("g M28 25L50 52L72 25V55L50 77L28 55Z|y M29 29L50 50L71 29L50 60Z")+rect("y",47,40,6,29)+rect("y",39,62,22,4),
      "SH":badge("a")+rect("y",28,26,44,15)+put(ship("w"),50,54,.65)+waves("b")+paths("f M28 42L40 55L29 59Z|k M41 31L59 29L54 34L43 36Z"),
      "TA":badge("w")+paths("b M29 26L50 48L71 26V56L50 77L29 56Z")+pip("w",(42,49,5),(58,49,5),(50,63,5))+both(paths("n M8 22L20 44L16 65L21 80L9 73L6 44Z")),
      "TC":badge("y")+paths("p M30 33L42 28L49 46L37 51Z|r M55 28L66 32L60 55L55 48Z|g M39 57Q45 50 59 56L56 71H44Z")+circ("r",48,57,4),
      "VG":badge("e")+paths("w M48 35L41 67H59L52 35Z")+circ("u",50,32,5)+sum((circ("y",x,y,2.4) for x in (34,66) for y in range(30,61,6)),[])
    }
    for code,art in ensigns.items():
        t[code]=rect("r" if code=="BM" else "a" if code=="FJ" else "n")+jack()+put(art,73,51,.53 if code in ("GS","AC") else .62)
    t["JE"]=rect("w")+salt("r")+put(badge("r")+crown()+sum((put(lion,50,y,.65) for y in (40,52,64)),[]),50,32,.31)
    t["BZ"]=stripe("rbbbbbr")+circ("w",r=24)+circ("g",r=21)+circ("w",r=18)+put(badge("w","f")+put(sails,50,54,.67)+both(line("f",5,(12,41),(17,69)))+pip("f",(13,35,6),(87,35,6))+pip("g",(40,20,11),(60,20,11)),50,50,.39)
    t["BL"]=rect("w")+put(badge("b","s")+rect("r",28,44,44,12)+sum((sun("y",x,34,5) for x in (35,50,65)),[])+put(crown(),50,54,.86)+pip("w",(41,64,5),(59,64,5))+both(paths("m M21 38L11 24L17 53L3 77L24 69Z")),50,53,.54)
    t["SX"]=stripe("rb")+tri("w")+put(badge("a","r")+put(castle(),50,49,.55)+sun("y",50,13,10)+waves(),19,50,.33)
    t["VI"]=rect("w")+put(paths("y M10 23L43 35L42 20L60 20L53 40L89 24L81 59L64 53L60 78H38L37 54L16 60Z")+put(badge("w")+rect("n",28,25,44,16)+sum((rect("r",x,41,4,22) for x in [32,42,52,62]),[]),50,50,.54),50,50,.76)+paths("b M9 42H13L18 55L22 42H26L20 61H16Z M78 42H82V61H78Z")
    t["YT"]=rect("w")+put(badge("b","s")+paths("r M28 48L33 51L40 47L50 52L60 48L66 52L72 48Q71 66 50 77Q29 68 28 48Z")+circ("w",50,34,10)+circ("b",50,30,9)+pip("y",(40,59,5),(59,59,5))+both(paths("s M23 29Q8 21 7 39Q29 55 18 67L14 56L9 68Q30 84 25 52L17 35Z")),50,51,.62)
    # Small-format standards. Keep independent territories' glyph IDs.
    t['US']=t['UM']=stripe('rwrwrwrwrwrwr')+rect('n',4,17,42,66*7/13)+sum(
        (sun('w',7.5+7*j+3.5*(i%2),19.1+i*3.93,1.81)
         for i in range(9) for j in range(6-i%2)),[])
    t['BR']=rect('g')+poly('y',10,50,50,23,90,50,50,77)+circ('n',r=17)
    t['BR']+=paths('w M34 44Q51 40 66 53L64 57Q51 45 34 48Z')
    points=[(38,50),(41,52),(43,55),(45,57),(40,58),(43,60),(46,62),(46,53),(48,55),(50,58),(52,56),(54,53),(56,55),(50,52),(50,64),(56,43),(53,49),(55,59),(58,58),(60,57),(62,58),(59,60),(56,61),(53,61),(49,60),(37,54),(46,50)]
    t['BR']+=sum((sun('w',x,y,1.25 if i%5==0 else .77) for i,(x,y) in enumerate(points)),[])
    t['IR']=stripe('gwr')+both(paths('r M49 42Q37 47 49 59Q33 49 49 42Z M44 42Q36 46 41 55Q32 47 44 42Z M49 44L50 42V61L48 58Z M46 40L50 41L50 43Q47 43 46 40Z'))
    for i in range(11):
        for y in [36,62]:
            t['IR']+=put(paths('w M46 50H48V48H50V50H51V48H53V51H46Z'),8.3+8.32*i,y,.94)
    t['LB']=stripe('rwwr')+paths('g M50 33L44 39L46 39L38 44H43L33 49H39L27 57L47 54L46 60L37 64L49 62L61 65L54 59L53 54L72 57L62 51L66 50L57 45L61 44L54 40L57 40Z')+pip('w',(46,47,1.4),(55,51,1.3),(51,42,1),(39,53,1.2))
    t['HK']=rect('r')+sum((put(paths('w M50 50C38 44 38 25 55 25Q50 29 54 35Q59 45 50 50Z|r M50 50Q42 43 47 36Q44 43 50 49Z')+sun('r',48,34,2.4),angle=i*72) for i in range(5)),[])
    t['TW']=rect('r')+rect('n',4,17,46,33)+sun('w',27,33,13,12)+circ('n',27,33,7.6)+circ('w',27,33,6.6)
    t['MA']=rect('r')+sum((put(line('e',2.45,(50,30),(61.76,66.18)),angle=72*i) for i in range(5)),[])
    t['AL']=rect('r')+put(both(paths('k M50 36L45 23L37 20L30 22L33 16L45 14L50 20V75L46 83L40 74L44 66L39 61L26 68L23 73L22 68L16 69L22 65L18 62L28 63L37 56L33 51L22 59L12 58L27 50L15 54L5 51L26 44L11 46L4 40L25 37L9 36L4 27L27 32L12 26L9 15L28 25L33 39L43 44L41 31L29 27L38 24L45 27Z')+circ('r',39,17.6,1.3)),50,50,.78)
    # Wales. Separate the wing spars, forked tongue, claws and barbed tail.
    t['gbwls']=stripe('wg')+paths("""
    r M32 48L19 55L18 60L12 58L9 51L14 54L14 46L18 52L26 43Z M53 52L48 63L56 67L51 74H38L41 70L47 69L42 65L41 55Z
    |r M11 34L19 32L22 28L28 30L36 24L33 32L39 30L35 36L40 37L37 40L43 47Q60 41 68 51C80 56 85 43 79 41C74 39 71 47 80 46L74 50C64 49 67 34 79 36L75 31L71 32L74 22L83 29L79 30C102 51 77 63 65 57Q52 64 35 58L32 69L39 75H20L23 71L29 70L26 57Q22 51 29 44L26 38L17 43L14 40L23 36L12 38Z
    |r M61 55Q68 48 73 59L67 65L78 69L80 66L84 77H67L70 73L58 67Z M37 48L44 25L67 22L58 29L70 35Q55 33 63 43Q53 37 53 46L43 44Z M19 38L11 42L7 39L10 44L15 43Z
    |w M42 43L46 28L60 25L48 30L56 38L46 32Z
    """)+circ('w',24,33,1.35)
    globe=[]
    for rad in (20,14,8):
        globe+=circ('w',50,47,rad)+circ('a',50,47,rad-1.05)
    globe+=sum((put(rect('w',49.5,30,1,40),50,47,1,i*30) for i in range(6)),[])
    globe+=paths("w M49 40L45 38L39 42L35 39L36 35L44 32L46 35L53 33L60 37L61 43L56 44L55 50L50 49L52 44Z M53 52L58 49L64 52L62 58L56 62L55 57L50 56Z M32 47L41 44L45 48L41 54L36 53L40 59L46 61L44 65L37 61L34 54Z M57 30L62 33L60 35Z")
    t['UN']=rect('a')+globe+put(spray("w"),50,48,.85)
    # Three armoured legs with gold joints, greaves and spurs.
    leg=paths("w M46 51L42 32L48 27L66 31L69 25L73 26L71 37L50 36L55 51Z|s M48 35L68 35V37L51 38L53 47L51 49Z|y M62 30L65 31L63 37H60Z M43 37L51 36L52 39L44 41Z M71 34L76 35L73 38L77 41L69 38Z")+circ('y',47,32,5)+circ('w',47,31,2.4)
    t['IM']=rect('r')+sum((put(leg,angle=i*120) for i in range(3)),[])+circ('y',r=5)
    dragon=paths("""
    w M10 71L21 66L18 62L29 62C44 60 33 43 49 44C68 47 49 31 71 30L68 24L77 30L85 26L83 32L90 35L89 40L80 38L86 43L76 42L71 37C62 38 73 55 51 53C41 52 51 69 25 69L28 73L19 70Z
    |w M32 61L26 55L28 49L22 46L31 46L32 54L38 56Z M43 55L54 61L54 68L49 66L50 63L40 61Z M55 47L47 40L46 32L52 31L52 38L59 42Z M66 43L73 48L74 54L68 54L69 51L62 49Z
    |f M72 32L76 35L68 34L64 37Z M25 66L36 62L31 66Z M42 56Q42 47 51 48Q45 50 42 56Z M54 50L62 46L59 50Z M90 36L87 37L88 35Z""")+circ('f',80,34,1.5)
    for x,y in [(27,47),(53,68),(49,31),(73,54)]:
        dragon+=circ('f',x,y,4.2)+circ('w',x,y,3.3)
    t['BT']=rect("y")+poly("o",4,83,96,17,96,83)+dragon
    # Keep narrow negative space between crossed keys, repeated stars and leaves.
    mitre=paths('s M39 49Q41 23 50 22Q61 23 61 49Z|w M41 46Q43 24 50 24Q57 24 59 46Z|y M49 14H51V24H49Z M46 17H54V19H46Z M41 30H59V33H41Z M39 37H61V40H39Z M37 44H63V48H37Z')
    key=lambda c:line(c,4,(30,38),(67,75))+paths(c+" M27 34L34 29L39 35L33 41Z")+circ(c,70,78,8)+circ("w",70,78,4)
    t["VA"]=stripe("yw",True)+put(key('y')+put(key('s'),mirror=True)+both(paths('r M49 54L39 67L45 80L40 81L37 67Z M46 54H50V58H46Z'))+mitre,73,50,.62)
    t['UY']=stripe("wbwbwbwbw")+rect("w",4,17,37,37)+sun("y",22,35,16,16)+circ("j",22,35,8.5)+circ("y",22,35,7.3)+pip('f',(19.5,34,1),(24.5,34,1))+paths("f M19 38Q22 39 25 38Q22 41 19 38Z")
    t['CY']=rect('w')+paths('o M21 44L28 45L33 41L36 42L41 40L42 35L47 38L58 35L65 35L83 26L71 36L67 41L71 47L64 45L60 50L54 50L50 56L47 54L41 58L39 54L30 55L25 50Z')
    branch=paths('e M53 74Q28 69 25 60Q36 69 53 72Z')
    for x,y in [(28,63),(33,66),(39,68),(45,70)]:
        branch+=put(paths('e M50 50Q43 47 45 42Q51 44 50 50Z M50 50Q43 55 39 50Q44 48 50 50Z'),x,y,.77)
    t['CY']+=both(branch)
    imperial=both(paths('k M49 28Q23 13 19 38Q19 48 31 64L40 71L50 65Z|y M49 26Q22 12 16 35Q13 46 27 60L24 42Q19 30 31 28Q39 28 41 37L43 62H50Z|r M47 36L47 59L30 45Q29 36 36 33Z|y M25 53H50V66H29Z M28 69H50V75H31Z')+pip('w',(22,36,2),(27,27,2),(34,24,2),(42,28,2))+circ('r',38,59,3))
    t["LI"]=stripe("br")+put(imperial+rect('y',47,10,6,21)+rect('y',41,16,18,5),25,36,.46)
    t['LK']=rect('y')+rect('e',9,22,12,56)+rect('o',21,22,13,56)+rect('d',38,22,53,56)+paths("""
    y M46 30L50 43L49 53L53 49L54 51L50 56L50 62L47 62L47 56L44 55L45 52L47 53Q42 40 46 30Z
    M51 37L57 37L61 33L67 35L65 42L69 46L77 46Q70 43 73 36Q77 29 83 36Q87 44 78 43L80 39L78 36Q72 38 78 44Q87 49 80 55L84 64L82 69H74L75 66L79 65L74 57L71 63L72 69H65L67 66L67 59L62 58L61 69H53L54 66L58 64L57 56L52 58L48 54L51 51L55 52L59 45L55 46L52 42L58 42L55 40L51 40Z
    M40 24Q47 23 48 29Q40 30 40 24Z M89 24Q82 23 81 29Q89 30 89 24Z M40 76Q47 77 48 71Q40 70 40 76Z M89 76Q82 77 81 71Q89 70 89 76Z
    """)+circ('d',59,38,1.3)+paths("d M63 45L59 52L63 50L63 54L66 48Z")
    t["PG"]=rect("k")+poly("r",4,17,96,17,96,83)+sum((sun('w',x,y,r) for x,y,r in [(24,43,5),(14,56,5),(35,53,5),(24,72,5),(29,62,3)]),[])+paths("""
    y M45 29L57 31L59 28L66 35L66 21L72 28L73 24L77 38L88 43L79 42Q95 56 85 60Q91 51 75 45Q86 59 77 57Q83 53 70 44L67 49L63 41L50 42L55 39L46 37L57 34Z
    """)+circ("r",58,31,1)
    t["ZM"]=rect("g")+rect("r",54,51,14,32)+rect("k",68,51,14,32)+rect("o",82,51,14,32)+paths("o M54 25L67 30L61 23L73 30L78 33L94 21L90 30L94 29L86 37L79 37L84 45L74 43L71 40L67 46L65 43L69 38L61 34L57 36L59 32L64 32Z|k M71 34L68 32L76 35L84 31L79 36Z")
    t["DM"]=rect('e')+rect('y',4,41,92,18)+rect('k',4,47,92,12)+rect('w',4,53,92,6)+rect('y',41,17,18,66)+rect('k',47,17,12,66)+rect('w',53,17,6,66)+circ('r',r=20)+arc('e',50,50,16,10,size=3.3)+paths('v M44 39L53 43L56 52L61 61L51 57L44 51Z|g M47 45Q56 42 57 56L49 52Z|f M42 55H55V57H42Z')+circ('v',47,42,4)+circ('y',44,42,1.5)
    t['GD']+=paths("y M17 41Q25 41 29 50L25 49L26 56Q17 54 17 41Z|r M21 45Q28 54 21 55Z")
    t['KI']=rect('r')+sun("y",50,54,18,17)+circ('o',50,54,11)+circ('y',50,54,10)+paths("y M21 23Q36 23 46 28L40 24L48 26L54 31Q69 23 82 24L61 31L54 36L44 30L32 32L38 29Z")+rect('b',4,54,92,29)
    for y in (54,64,74):
        t['KI']+=paths(f"w M4 {y}q6 -4 11.5 0t11.5 0t11.5 0t11.5 0t11.5 0t11.5 0t11.5 0t11.5 0v5q-6 4 -11.5 0t-11.5 0t-11.5 0t-11.5 0t-11.5 0t-11.5 0t-11.5 0t-11.5 0Z")
    t['SZ']=rect('b')+rect('y',4,30,92,40)+rect('d',4,34,92,32)+rect('y',12,48,76,3)+rect('y',18,43,65,1.5)+rect('y',18,54,65,1.5)+paths("w M21 50Q50 22 79 50Q50 78 21 50Z|k M21 50Q36 36 49 36L54 41L48 49L51 55L46 64Q34 63 21 50Z|b M13 44L18 51L10 56L11 50Z M88 43L92 54L83 55Z")
    for x in (37,41,45,56,60,64):
        t['SZ']+=rect('w' if x<50 else 'k',x,45,2,10)
    t['SM']=stripe('wa')+put(spray()+badge('a')+paths('g M29 57Q39 46 43 58Q50 40 57 58Q65 49 71 57L50 77Z')+sum((rect('w',x,y,9,19)+rect('k',x+3,y+10,3,7)+rect('w',x+4,y-8,2,8)+circ('w',x+5,y-8,2.4) for x,y in [(32,40),(46,34),(60,40)]),[])+put(imperial,50,12,.54)+paths("w M19 76Q50 89 81 76V84Q50 94 19 84Z"),50,51,.61)
    # 0.800: Keep the field and the emblem legible as a separate mass.
    # Canadian eleven-point stylized leaf, connected stem and clean negative spaces.
    t['CA']=stripe('rwwr',True)+put(paths("r M50 24L54 35L58 32L57 43L63 37L66 43L75 41L71 49L75 52L61 62L63 66L52 64L51 75H49L49 64L37 66L39 62L25 52L29 49L25 41L34 43L37 37L43 43L42 32L46 35Z"),s=.82)
    # Brunei: the umbrella, vertical finial, winged support, crescent, hands and scroll.
    emblem=paths("r M48 12L50 5L52 12V19Q64 19 74 31H26Q36 19 48 19Z M47 31H53V63H47Z M45 56H55L61 67H39Z M29 37Q37 43 47 39V48Q35 50 24 43Z M71 37Q63 43 53 39V48Q65 50 76 43Z M21 53Q25 70 50 74Q75 70 79 53Q77 83 50 85Q23 83 21 53Z M13 42Q17 33 21 42L20 58L27 64L24 69L15 63Z M87 42Q83 33 79 42L80 58L73 64L76 69L85 63Z M25 82Q50 91 75 82L78 89Q50 98 22 89Z")
    emblem+=paths("y M31 31H69V33H31Z M31 72Q50 80 69 72L67 75Q50 82 33 75Z M32 87Q50 91 68 87V89Q50 93 32 89Z")
    t['BN']=rect('y')+poly('w',4,20,96,57,96,77,4,40)+poly('k',4,31,96,68,96,77,4,40)+put(emblem,50,50,.48)
    # Angkor Wat: five towers (three visible in the frontal silhouette), terraces and recessed windows.
    # A symmetric centre tower is composed separately to keep the roof clean.
    temple=paths("w M10 80H90V86H10Z M15 71H85V78H15Z M20 62H80V70H20Z M25 47L29 43L30 35L34 30L38 35L39 43L42 47V62H25Z M58 47L61 43L62 35L66 30L70 35L71 43L75 47V62H58Z M43 37L46 31L47 20L50 10L53 20L54 31L57 37V62H43Z M20 56H80V64H20Z")+paths("s M27 47H40V49H27Z M45 36H55V38H45Z M60 47H73V49H60Z M22 65H78V67H22Z M17 74H83V75H17Z")+paths("r M31 52H36V61H31Z M47 44H53V62H47Z M64 52H69V61H64Z")
    t['KH']=stripe('brrb')+put(temple,50,50,.64)
    # Haiti: the existing palm motif becomes a recognizable flag group and lawn.
    haiti=paths("g M14 74Q50 68 86 74L81 80H19Z M47 71H53L51 33H49Z M50 34Q31 15 14 34Q30 24 44 38Q25 33 18 47Q37 40 49 41Q44 24 50 13Q56 24 52 41Q63 40 82 47Q75 33 56 38Q70 24 86 34Q69 15 50 34Z")
    haiti+=both(paths("b M22 43L36 49V58L22 53Z M31 51L42 56V64L31 59Z|r M22 48L36 54V59L22 54Z M31 55L42 60V65L31 60Z|f M21 42L23 43L38 75H36Z M30 50L32 51L47 76H45Z|k M15 70L27 65L30 70L23 75H15Z"))+rect('f',48,43,4,28)+rect('w',22,80,56,4)+rect('n',33,80,34,1.4)
    t['HT']=stripe('br')+rect('w',34,37,32,26)+put(haiti,50,50,.34)
    # Malta: outline and cross arms, without invented micro-lettering.
    crossmark=paths("r M34 10H66V34H90V66H66V90H34V66H10V34H34Z|s M36 12H64V36H88V64H64V88H36V64H12V36H36Z|w M43 19H57V43H81V57H57V81H43V57H19V43H43Z")+circ('s',50,50,14)+circ('w',50,50,12)+paths("s M45 44Q51 38 56 45L53 51L58 55L49 57L42 53Z")
    t['MT']=stripe('wr',True)+put(crossmark,17,30,.22)
    # Oman emblem: crossed scabbards, central curved khanjar and belt.
    oman=both(paths("w M22 29L25 25L71 73L68 76Z M18 25L21 22L29 30L26 34Z"))+paths("s M31 56H69V61H31Z|w M43 17Q50 10 57 17V33L62 40L57 48H43L38 40L43 33Z M43 48H57V60Q57 69 68 70Q73 74 69 80Q47 82 43 65Z|s M46 21H54V34H46Z M47 53H54V60Q54 69 64 74Q51 74 47 64Z")
    t['OM']=stripe('wrg')+rect('r',4,17,24,66)+put(oman,16,30,.28)
    updated.update(key for key in t if t[key]!=previous[key])
