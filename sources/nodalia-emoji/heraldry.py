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
    from flags import rect, circ, poly, sun, stripe, tri, cross, salt, jack, F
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
    lion=paths("y M29 42L24 36L35 35L41 40H62L73 33L69 43L61 46L66 52H61L54 46H43L37 52H31L36 45L27 46Z")
    ensigns={
      "AC":badge("w")+waves("a")+paths("g M30 52L46 32L58 44L66 40L71 53Z")+both(paths("g M6 34L20 40L23 59L12 72L7 55Z")),
      "AI":badge("w","s")+paths("a M29 58Q50 63 71 58Q65 73 50 78Q32 72 29 58Z")+sum((put(paths("o M33 44Q47 21 66 40L58 39Q41 35 33 44L39 49L28 50Z"),50,43,.54,i*120) for i in range(3)),[]),
      "BM":badge("w","s")+paths("r M32 55L40 39L34 27L55 26L65 52L75 35L69 60L50 75Z")+put(badge("b")+ship("w"),50,54,.54),
      "FJ":badge("w","s")+rect("r",27,25,46,16)+rect("r",47,40,6,36)+rect("r",28,52,44,5)+put(lion,50,35,.70)+pip("g",(37,46,4),(61,46,5),(39,63,4),(60,63,4)),
      "FK":badge("b")+waves()+put(ship("f"),50,59,.55)+dot(F["w"],47,37,13,7)+circ("w",60,34,5),
      "GS":badge("w")+paths("g M28 28L50 47L72 28L70 56L50 75L30 56Z")+lion+both(paths("k M11 31L17 23L24 71L6 66Z")),
      "KY":badge("b")+waves()+rect("r",27,25,46,16)+put(lion,50,35,.75)+sum((sun("g",x,y,6) for x,y in [(38,50),(62,50),(50,64)]),[])+circ("g",50,16,8),
      "MS":badge("a")+paths("g M30 60H70L50 77Z M47 26L55 60H35Z|k M54 25H59V66H54Z M46 32H68V37H46Z|y M32 37L43 57L33 58Z"),
      "PN":badge("b")+paths("g M28 25L50 52L72 25V55L50 77L28 55Z|y M29 29L50 50L71 29L50 60Z")+rect("y",47,40,6,29)+rect("y",39,62,22,4),
      "SH":badge("a")+rect("y",28,26,44,15)+put(ship("w"),50,54,.65)+waves("b")+paths("f M28 42L40 55L29 59Z|k M41 31L59 29L54 34L43 36Z"),
      "TA":badge("w")+paths("b M29 26L50 48L71 26V56L50 77L29 56Z")+pip("w",(42,49,5),(58,49,5),(50,63,5))+both(paths("n M8 22L20 44L16 65L21 80L9 73L6 44Z")),
      "TC":badge("y")+paths("p M30 33L42 28L49 46L37 51Z|r M55 28L66 32L60 55L55 48Z|g M39 57Q45 50 59 56L56 71H44Z")+circ("r",48,57,4),
      "VG":badge("e")+paths("w M48 35L41 67H59L52 35Z")+circ("u",50,32,5)+sum((circ("y",x,y,2.4) for x in (34,66) for y in range(30,61,6)),[])
    }
    for code,art in ensigns.items():
        t[code]=rect("r" if code=="BM" else "a" if code=="FJ" else "n")+jack()+put(art,74,51,.49)
    t["JE"]=rect("w")+salt("r")+put(badge("r")+crown()+sum((put(lion,50,y,.65) for y in (40,52,64)),[]),50,32,.31)
    t["BZ"]=stripe("rbbbbbr")+circ("w",r=24)+circ("g",r=21)+circ("w",r=18)+put(badge("w","f")+put(sails,50,54,.67)+both(line("f",5,(12,41),(17,69)))+pip("f",(13,35,6),(87,35,6))+pip("g",(40,20,11),(60,20,11)),50,50,.39)
    t["BL"]=rect("w")+put(badge("b","s")+rect("r",28,44,44,12)+sum((sun("y",x,34,5) for x in (35,50,65)),[])+put(crown(),50,54,.86)+pip("w",(41,64,5),(59,64,5))+both(paths("m M21 38L11 24L17 53L3 77L24 69Z")),50,53,.54)
    t["SX"]=stripe("rb")+tri("w")+put(badge("a","r")+put(castle(),50,49,.55)+sun("y",50,13,10)+waves(),19,50,.33)
    t["VI"]=rect("w")+put(paths("y M10 23L43 35L42 20L60 20L53 40L89 24L81 59L64 53L60 78H38L37 54L16 60Z")+put(badge("w")+rect("n",28,25,44,16)+sum((rect("r",x,41,4,22) for x in [32,42,52,62]),[]),50,50,.54),50,50,.76)+paths("b M9 42H13L18 55L22 42H26L20 61H16Z M78 42H82V61H78Z")
    t["YT"]=rect("w")+put(badge("b","s")+paths("r M28 48L33 51L40 47L50 52L60 48L66 52L72 48Q71 66 50 77Q29 68 28 48Z")+circ("w",50,34,10)+circ("b",50,30,9)+pip("y",(40,59,5),(59,59,5))+both(paths("s M23 29Q8 21 7 39Q29 55 18 67L14 56L9 68Q30 84 25 52L17 35Z")),50,51,.62)
    updated.update(key for key in t if t[key]!=previous[key])
