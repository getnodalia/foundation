# SPDX-License-Identifier: OFL-1.1
"""Small heraldic masters. Primary charges drawn before the common cloth projection."""
from art import layer as P, put as T, dot as D, box as B, stroke as L
from heraldry import paths as p, both, line, pip, spray, castle, field, badge, updated
reworked=set()
def refine(t):
    from flags import rect as r,circ as o,sun as star,stripe as bands,cross,F
    old=t.copy()
    # Closed arches, cap and cross. Shared by the Iberian crowns.
    corona=p('f M25 19C14 -1 36 -3 50 -1C64 -3 86 -1 75 19L72 24H28Z|y M26 17C15 1 36 -3 50 2C64 -3 85 1 74 17L70 22H30Z|d M29 17Q18 2 38 5Q33 10 38 16Z M42 16Q36 5 48 4V16Z M52 16V4Q64 5 58 16Z M62 16Q67 10 62 5Q82 2 71 17Z|y M48 4V-10H52V4Z M44 -7H56V-4H44Z|r M30 18H70V20H30Z')+pip('b',(37,19,1.8),(63,19,1.8),(50,19,2))
    col=r('f',6,32,11,45)+r('w',7.4,32,8,43)+r('s',13,32,2,43)+p('f M3 30H20V34H3Z M3 72H20V79H3Z|y M4 31H19V33H4Z M4 73H19V77H4Z|r M0 46L23 40V46L0 52Z M2 60L21 54V59L2 65Z|b M0 79Q6 76 12 79T24 79V82Q17 85 11 82T0 82Z')
    es=both(col)+T(corona,11.5,39,.33)+T(corona,88.5,39,.33)
    es+=p('f M22 22H78V61Q78 86 50 87Q22 86 22 61Z|r M24 24H76V60Q76 84 50 85Q24 84 24 60Z|w M50 24H76V49H50Z|y M24 49H50V82Q24 82 24 60Z')
    es+=T(castle(),37,37,.34)
    es+=p('q M60 32H65L64 36Q70 40 66 44L69 48H65L62 43L59 48H55L60 41L54 40L55 37L61 38L58 35L54 34L56 31L59 32L58 29L64 28L65 32Z M65 38Q71 39 69 34Q66 29 73 28Q70 30 72 35Q73 42 65 41Z|y M58 28L57 25L60 26L62 24L63 26L66 25L65 28Z')
    for x,h in [(26,17),(32,24),(38,29),(44,31)]:es+=r('r',x,50,3,h)
    es+=p('y M49 24H51V81H49Z M24 48H76V50H24Z')+line('y',1.8,(54,53),(73,53),(72,65),(63,75),(54,75),(54,53),(69,70))+line('y',1.8,(73,53),(54,73))+line('y',1.8,(63,53),(63,74))+line('y',1.8,(55,63),(72,63))
    es+=pip('y',*((x,y,1.7) for x,y in [(54,53),(63,53),(73,53),(54,63),(72,63),(54,74),(63,74),(69,69)]))+o('g',63,63,2.4)
    es+=p('w M32 76Q50 65 68 76Q50 92 32 76Z|g M50 77L42 73Q49 72 50 75Q52 72 58 73Z')+o('r',50,78,3)
    es+=D(F['d'],50,49,10,12)+D(F['b'],50,49,8.5,10)
    for x,y in [(46.6,46),(53.4,46),(50,53)]:
        es+=T(p('y M49 54L46 49L49 50L50 45L51 50L54 49L51 54Z'),x,y,.78)
    es+=corona
    t['ES']=t['EA']=bands('ryyr')+T(es,34,53,.37)
    # Armillary sphere, seven castles and five quinas, each with a quincunx.
    pt=o('k',50,50,45)+o('y',50,50,43)+o('e',50,50,40)+p('r M50 10A40 40 0 0 1 50 90Z')
    pt+=p('y M9 42Q52 54 84 25L87 31Q56 59 9 47Z M14 67Q50 45 89 56V61Q52 49 18 72Z M48 6H52V94H48Z M19 22Q50 41 82 22L83 25Q50 46 17 25Z M20 78Q50 62 80 78L77 80Q50 68 23 80Z')
    pt+=p('k M23 20H77V57C77 94 23 94 23 57Z|w M24 21H76V57C76 92 24 92 24 57Z|r M25 22H75V57C75 90 25 90 25 57Z|w M34 32H66V56C66 77 34 77 34 56Z')
    for x,y in [(30,28),(50,28),(70,28),(30,47),(70,47),(36,68),(64,68)]:
        pt+=T(castle(),x,y,.137)
    for x,y in [(50,39),(40,50),(50,50),(60,50),(50,61)]:
        pt+=T(field('b'),x,y,.17)+pip('w',*((x+dx,y+dy,.81) for dx,dy in [(0,0),(-2,-2),(-2,2),(2,-2),(2,2)]))
    t['PT']=r('r')+r('e',4,17,37,66)+T(pt,41,50,.44)
    # Canaries. The islands read as relief rising above the sea.
    dog=p('f M25 37L19 36L12 27L13 34L3 37Q3 41 12 41L9 48Q5 56 10 62L4 76H12L16 62L19 77H26L20 58L24 48L29 46L27 42L18 47L19 41Z M10 58Q-2 59 2 46Q2 54 11 54Z')+o('k',12,37,1.35)
    ic=both(dog)+badge('b')+corona
    for x,y in [(38,36),(50,36),(62,36),(38,50),(50,50),(62,50),(50,64)]:
        ic+=T(p('w M44 54L47 46Q50 42 53 46L56 54Z|a M44 54H56L54 56H46Z'),x,y,.94)
    t['IC']=bands('wby',True)+T(ic,50,53,.47)
    # Andorra. Mitre and crozier, two distinct counts of bars, two cows.
    ad=p('f M18 14L50 11L82 14V53Q86 75 50 88Q14 75 18 53Z|y M21 16H79V54Q80 75 50 85Q20 75 21 54Z|r M23 18H49V47H23Z|w M26 35L33 21L40 35L38 42H28Z|y M32 24H34V42H32Z M27 36H39V39H27Z M42 44V24Q43 17 48 24L46 27L45 23L44 44Z')
    for x in (54,62,70):ad+=r('r',x,18,4,29)
    for x,h in [(23,13),(30,21),(37,26),(44,30)]:ad+=r('r',x,50,3.8,h)
    ad+=p('f M49 15H51V82H49Z M20 47H80V50H20Z')
    cow=p('r M37 44L41 46H57L61 43V53L58 50L56 56H53L54 50H46L44 56H41L42 49L36 51Z')
    ad+=T(cow,64,56,1)+T(cow,62,68,.83)+p('u M16 77Q50 94 84 77V84Q50 100 16 84Z')
    t['AD']=bands('byr',True)+T(ad,50,49,.46)
    # Croatian checks follow the rolled foot of the shield.
    hr=p('n M23 23H77V57C77 93 23 93 23 57Z|w M25 25H75V57C75 90 25 90 25 57Z')
    for j in range(4):
        for i in range(5):
            if (i+j)%2==0:hr+=r('r',25+10*i,25+10*j,10,10)
    hr+=p('r M26.4 65H35V77Q29 73 26.4 65Z M45 65H55V81Q50 82 45 81Z M65 65H73.6Q71 73 65 77Z')
    for i in range(5):
        x=24+13*i;y=[18.5,15,14,15,18.5][i]
        tile=p('w M19 24L50 3L81 24L76 78H24Z')+T(p(('b' if i%2 else 'a')+' M19 24L50 3L81 24L76 78H24Z'),s=.9)
        tile+=[star('y',50,32,14,6)+p('w M32 48Q50 66 68 48Q50 84 32 48Z'),r('r',25,27,50,14)+r('r',25,53,50,13),pip('y',(39,33,10),(61,33,10),(50,57,10)),p('y M28 33L44 41H68L62 65H57V51H45L42 65H37L36 44L28 46Z'),star('y',50,27,11,6)+r('w',26,41,48,25)+r('r',26,45,48,17)+r('k',35,50,28,6)][i]
        hr+=T(tile,x,y,.245,(i-2)*10)
    t['HR']=bands('rwb')+T(hr,50,53,.535)
    t['SI']=bands('wbr')+T(badge('b','r')+p('w M29 58L38 45L42 50L50 38L58 50L62 45L71 58Q51 72 29 58Z M33 63Q42 68 50 63Q58 68 67 63L64 67Q59 71 50 67Q41 71 36 67Z M39 70Q44 73 50 70Q56 73 61 70L50 78Z')+sum((star('y',x,y,4.2,6) for x,y in [(40,31),(60,31),(50,36)]),[]),28,39,.42)
    t['SK']=bands('wbr')+T(badge('r','w')+p('w M47 29H53V59H47Z M39 34Q50 36 61 34V40Q50 38 39 40Z M34 44Q50 47 66 44V51Q50 48 34 51Z|b M29 59Q36 50 42 60Q50 45 58 60Q65 50 71 59Q70 69 50 78Q32 69 29 59Z'),34,49,.49)
    # Gold and silver keys with pierced bows, a knotted cord and a three-tier tiara.
    key=p('j M22 22L37 29L34 33L73 72L69 76L30 37L26 40L20 34Z|y M23 24L35 29L32 32L72 72L69 74L29 35L26 38L22 34Z|w M25 29L30 31L28 34Z')+o('j',71,75,10)+o('y',71,75,9)+o('w',71,75,5.5)
    silver=T([({'D69963':'697E99','FFD045':'B2C0D4'}.get(c,c),d,m) for c,d,m in key],mirror=True)
    tiara=p('f M38 45Q39 18 50 17Q61 18 62 45Z|u M40 44Q41 20 50 20Q59 20 60 44Z|y M48 6H52V19H48Z M44 10H56V13H44Z|j M40 25H60V29H40Z M38 33H62V37H38Z M36 41H64V46H36Z|r M40 26H60V27H40Z M38 34H62V35H38Z M36 43H64V44H36Z')
    cord=both(p('r M49 53Q38 58 34 71L31 79L37 77L38 71Q40 61 49 58L45 81L39 87H50L52 55Z'))
    t['VA']=bands('yw',True)+T(key+silver+cord+o('r',50,55,4)+tiara,73,51,.60)
    # Wing and neck silhouettes separated from the inner shield.
    wing=p('y M49 41L41 21L36 18L25 20L30 14L41 14L50 22V72L42 82L35 81L42 68L29 60L17 74L24 54L9 67L20 46L5 56L17 35L7 39L22 12Q19 37 37 42L33 32L28 34L34 23L45 42Z')+o('k',36,17,1.3)+p('d M14 45L24 35L23 38Z M21 52L29 41L28 45Z M30 56L35 45L35 49Z')
    eagle=both(wing)+p('y M48 64H52L59 84L50 80L41 84Z')
    me=eagle+T(corona,50,28,.46)+T(badge('b')+p('g M29 57H71Q65 71 50 78Q32 69 29 57Z|y M31 41L40 34L44 40H62L67 34L63 47L66 59H61L56 49H44L41 58H36L38 46L32 47Z M43 32L47 27L57 29L61 33Z'),50,51,.55)+line('y',3,(15,78),(5,47))+o('y',5,46,3)+o('y',86,71,7)+r('y',85,59,2,9)+r('y',82,61,8,2)
    t['ME']=r('y')+r('r',8,21,84,58)+T(me,50,54,.585)
    rs=T([('FFFFFF' if c==F['y'] else c,d,m) for c,d,m in eagle],50,54,.56)
    crosslet=badge('r','w')+r('w',47,25,6,51)+r('w',28,46,44,6)
    crosslet+=both(p('w M32 29H41V32H36V40H41V43H32Z M32 55H41V58H36V64H41V67H32Z'))
    t['RS']=bands('rbw')+T(badge('r','w')+rs+T(crosslet,50,52,.305)+corona+pip('y',(35,65,2),(65,65,2)),32,54,.565)
    md=p('f M39 14L52 11L60 23L59 35L84 15L86 74L64 57L70 85L50 75L30 85L36 57L14 74L16 15L41 35L46 21L35 21Z|j M19 30L23 53L19 62Z M81 30L77 53L81 62Z')+o('k',46,16,2)
    aurochs=badge('b')+r('r',28,26,44,24)+p('y M31 33Q31 42 46 41H54Q69 42 69 33Q70 46 61 47L55 61H45L39 47Q30 46 31 33Z')+star('y',50,33,6,8)+star('y',36,56,4)+o('y',64,56,4)+o('b',66,55,3)+pip('f',(45,46,1.6),(55,46,1.6))
    md+=line('f',3,(36,9),(36,29))+line('f',3,(30,14),(42,14))+line('e',3,(11,52),(29,83))+p('e M15 63Q0 62 6 54Z M19 70Q9 74 9 65Z M19 66Q16 55 21 55Z')+line('f',3,(72,82),(90,44))+o('f',90,44,4)+T(aurochs,50,49,.78)
    t['MD']=bands('byr',True)+T(md,50,50,.39)
    # Mexico. Keep the snake separate from the eagle's beak and left talon.
    mx=spray()+p('t M30 73Q50 68 70 73L65 78H35Z|j M40 71L45 66H55L60 72Z|g M47 69Q35 65 34 57Q31 49 39 52L44 59L51 54L57 62Q72 55 69 63Q62 69 47 69Z')
    mx+=p('f M53 41C58 29 48 16 43 12Q76 15 79 50L72 43L77 57L65 48L68 57L54 49L51 57L42 54L38 46Q29 36 38 29L34 26L44 23L52 31Z|j M51 17Q72 23 75 39Q65 25 51 24Z M57 28L70 43L58 34Z M57 36L64 46L56 41Z|k M48 44L68 55L63 58L55 53L58 58L48 52Z|y M38 28L28 30L25 36L33 33L37 34Z M40 48L34 50L29 46L27 51L34 55L43 52Z M47 53L44 60L41 62H53L49 59L52 54Z')+o('k',39,28,2)
    mx+=p('e M31 31C20 24 14 42 25 44Q37 44 26 52L22 51Q31 46 24 47C7 44 19 18 32 28Z M24 48L20 52L22 55L27 53Z')+pip('r',(36,55,2),(64,59,2),(50,58,2))+p('w M42 78H58V84H42Z|r M53 78H58V84H53Z')
    t['MX']=bands('gwr',True)+T(mx,50,51,.437)
    # Condor, sun, snow-capped volcano, water, steamship and paired standards.
    ec=both(p('f M14 19L19 17L46 82L42 85Z|r M16 24L38 35L41 69L32 80L26 64L17 72Z|b M17 28L37 39L38 66L30 70L25 58L19 66Z|y M17 28L35 40L36 56L28 60L23 52L19 57Z'))
    ec+=D('73412C',50,49,22,32)+D(F['y'],50,49,20,30)+D(F['a'],50,49,17,27)+star('y',50,33,8,10)+o('y',50,33,5)
    ec+=p('g M33 52L43 40L52 49L66 47Q66 66 50 76Q35 71 33 52Z|w M33 52L43 39L53 49L46 47L42 50L40 47Z|a M65 50L50 55L60 63L42 71L38 64L53 61L46 55Z|f M44 60H60L56 63H47Z|w M47 57H56V60H47Z|k M50 20Q32 6 5 10L14 15H9L27 21L44 23L50 30L56 23L73 21L91 15H86L95 10Q68 6 50 20Z M47 20L45 13L38 11L46 8L52 12L55 20Z|w M45 16L54 16L51 20Z|f M26 78H74V83H26Z|y M29 79H71V81H29Z')
    t['EC']=bands('yybr')+T(ec,50,52,.5)
    gt=both(line('f',4,(27,79),(76,24))+line('s',2,(21,23),(74,75)))+spray()+p('j M28 35H70L64 68H30Z|u M31 37H68L62 65H32Z|f M37 46H60V48H37Z M40 51H57V53H40Z M41 56H55V58H41Z|e M26 36Q32 15 48 14L53 10L58 17L64 19L56 23Q53 28 59 32Q81 45 58 82Q69 47 54 41L42 36Z|g M28 34L50 19L45 32Z|r M43 30Q49 22 55 28L60 36L49 37Z')+o('k',53,18,1.6)
    t['GT']=bands('awa',True)+T(gt,50,51,.418)
    do=spray()+badge('n')+r('r',50,26,22,23)+r('r',28,50,22,14)+r('w',47,26,6,45)+r('w',28,46,44,7)
    do+=p('n M16 21Q50 1 84 21L81 28Q50 14 19 28Z|r M16 72Q50 92 84 72L81 81Q50 98 19 81Z|y M48 30H52V48H48Z M41 35H59V39H41Z|f M32 46L50 49L68 46V60L50 63L32 60Z|w M35 48L49 51V60L35 57Z M51 51L65 48V57L51 60Z')
    t['DO']=bands('nr',True)+r('r',4,50,46,33)+r('n',50,50,46,33)+cross('w',15,50)+T(do,50,50,.283)
    volcanoes=p('y M50 15L84 73H16Z|a M50 21L79 70H21Z|w M50 27L65 53H35Z|b M25 63H75L79 70H21Z|g M24 64L35 54L38 59L44 51L46 57L51 49L55 56L60 51L64 58L68 54L76 64Z|r M45 44Q48 34 53 38L56 45Z')
    t['NI']=bands('bwb')+T(o('b',50,50,47)+o('w',50,50,44)+volcanoes,50,50,.238)
    t['SV']=bands('bwb')+T(both(p('b M15 24L37 38L43 73L21 60Z|w M18 31L37 44L39 55L19 41Z'))+volcanoes+T(spray(),50,50,1.33)+o('r',50,89,4),50,50,.269)
    t['PY']=bands('rwb')+T(o('k',50,50,48)+o('w',50,50,45)+o('r',50,50,40)+o('w',50,50,37)+T(spray(),50,50,.99)+star('y',50,46,21),50,50,.217)
    # Improve silhouettes that used geometric stand-ins.
    gu=p('r M50 23C70 36 70 64 50 77C30 64 30 36 50 23Z|a M50 26C67 38 67 62 50 74C33 62 33 38 50 26Z|b M39 54H61L58 61H42Z|u M42 61Q48 63 58 61L50 74Z|f M48 66Q54 59 53 45Q57 54 51 66Z M41 56H51L48 58H43Z|w M43 54L48 45V54Z|e M53 46Q45 44 43 48Q45 41 51 43Q46 41 45 39Q50 37 53 41L55 35L56 42L61 40L57 44L61 47Z')
    t['GU']=r('r')+r('n',7,20,86,60)+gu
    t['AS']=t['AS'][:3]+p('f M65 45Q74 37 89 32L83 40L90 38L82 45L90 44L80 49L83 55L75 53L70 57L63 53L65 50L58 45Z|s M64 42L57 43L53 49L60 47L64 51L66 46Z|y M58 45L52 48L55 49L59 47Z M59 54L83 58L80 62L59 56Z|j M72 49L87 41L78 49Z M60 58L84 54L87 57L61 60Z')+o('k',60,45,1.1)
    t['LS']=r('b')+r('w',4,37,92,26)+r('g',4,63,92,20)+p('k M47 46Q44 40 50 39Q56 40 53 46L57 45L54 49L65 58Q50 64 35 58L46 49L43 45Z|w M49 45Q48 41 50 41Q52 41 51 45Z M40 57Q50 60 60 57Q50 62 40 57Z')
    t['NP']=t['NP'][:2]+star('w',42,72,12,12)+p('w M29 29Q38 38 47 29Q39 47 29 29Z')+star('w',38,32,5.6,8)
    t['IL']=r('w')+r('b',4,24,92,6)+r('b',4,70,92,6)+line('b',2.7,(50,34),(64,58),(36,58),(50,34))+line('b',2.7,(50,66),(64,42),(36,42),(50,66))
    from math import cos,sin,pi
    pt=lambda i,s:(50+s*sin(i*pi/5),50-s*cos(i*pi/5))
    t['ET']=bands('gyr')+o('b',r=17)+line('y',1.45,*(pt(i,14) for i in [0,4,8,2,6,0]))+sum((line('y',1.05,pt(i,8),pt(i,14)) for i in (1,3,5,7,9)),[])
    # Belize. A tree, two woodcutters and a divided shield.
    bz=p('f M47 34V18H51L55 34Z M48 29L33 18L40 19L50 23L60 16L66 17L51 31Z')+pip('e',(32,19,8),(42,14,9),(54,13,9),(65,19,9),(50,20,7))
    bz+=T(badge('w','f')+p('b M30 58H70L64 69L50 77L36 68Z|f M27 29L50 54L73 29L51 59L27 32Z M35 43L40 30L43 32L38 44Z M62 44L57 31L62 30L65 41Z|w M37 64H63L57 69H42Z M48 54L41 62H48Z'),50,51,.74)
    for i,c in enumerate(('j','f')):
        man=o(c,23,34,5)+o('k',23,30,3.8)+p(c+' M19 40H27L35 48L32 51L28 46L27 58L31 74H27L23 62L18 74H14L18 57L17 48L13 54L10 51Z')+p('w M17 54H28L30 63H24L23 59L21 63H15Z')+line('f',2.5,(10,56),(21,26))
        bz+=T(man,mirror=bool(i))
    bz+=p('g M14 76L36 73L50 77L64 73L86 76L58 83H42Z|j M22 82Q50 89 78 82L73 88Q50 94 27 88Z')
    t['BZ']=bands('rbbbbbr')+o('w',r=24)+o('e',r=21)+o('w',r=19)+T(bz,50,50,.42)
    # Virgin Islands. Left-facing eagle, olive branch and three arrows.
    vi=both(p('y M50 40Q30 34 7 19L15 34L8 30L20 45L11 42L29 58L42 52L35 81L50 75Z'))
    vi+=p('y M44 39L42 28L32 27L39 20H51L59 35L61 46Z M25 66L43 55L41 61L25 70Z M59 56L79 65V69L60 61Z')+o('f',43,24,2)
    vi+=T(badge('w','n')+r('n',26,25,48,17)+sum((r('r',x,42,5,h) for x,h in [(30,17),(39,25),(48,32),(57,25),(66,17)]),[]),50,50,.69)
    vi+=line('e',2.5,(13,58),(31,77))+p('g M15 62L5 61L18 67Z M20 66L17 55L24 67Z M24 70L14 71L29 75Z')
    for x in (74,81,88):vi+=line('b',2,(x,57),(x-7,77))+p(f'b M{x} 53l2 7h-5Z')
    t['VI']=r('w')+T(vi,50,50,.67)+line('b',3,(8,41),(14,59),(20,41))+r('b',84,41,4,18)
    # Olive wreath and centre sprig, distinct from the neighbouring emblems.
    leaves=p('y M51 88Q4 74 16 31Q14 71 50 80Z')
    for x,y,ang in [(17,31,15),(16,44,-2),(18,54,-17),(24,64,-32),(31,72,-44),(42,79,-64)]:
        leaves+=T(p('y M50 62Q33 49 34 39Q47 43 50 62Z M50 62Q48 45 60 39Q61 54 50 62Z'),x,y,.78,ang)
    olive=both(leaves)+r('y',48,22,4,62)
    for y in (35,49,63,76):olive+=T(both(p('y M50 50Q33 48 32 34Q45 36 50 50Z')),50,y,.85)
    olive+=p('y M50 30Q41 18 51 9Q56 19 50 30Z M34 86H66V91H34Z')
    t['ER']=t['ER'][:3]+T(olive,29,50,.39)
    # Mozambique. Keep book pages divided, with the two objects crossing above them.
    mz=star('y',20,50,14.2)+p('k M12 46L20 47L28 46L30 56H11Z|w M13 47L19.6 48V55H12Z M20.5 48L27 47L29 55H20.5Z|k M12 56L17 50L17 48L23 43L24 44L28 40L29 41L22 48L25 50L24 52L20 49L16 53L14 58Z M13 43L15 41L29 58L27 59Z M11 44L15 40L18 41L13 46Z')
    t['MZ']=r('g')+r('w',4,37,92,26)+r('k',4,40,92,20)+r('y',4,63,92,20)+p('r M4 17L45 50L4 83Z')+mz
    t['BI']=t['BI'][:6]+sum((star('e',x,y,6.65,6)+star('r',x,y,4.7,6) for x,y in [(50,41),(42,55),(58,55)]),[])
    t['AG']=r('k')+star('y',50,49,21,16)+o('y',50,49,13)+r('b',4,49,92,15)+r('w',4,64,92,19)+t['AG'][-2:]
    t['MV']=r('r')+r('g',19,31,62,38)+o('w',53,50,13)+o('g',58,50,13)
    # Roof ribs and forty rays. Keep the lattice open at large sizes.
    kg=star('y',50,50,22,40)+o('r',50,50,14)+o('y',50,50,12.5)
    for q in range(4):
        x=38+1.6*q
        kg+=both(P(F["r"],f"M{40-q*.65} {42+q*1.68}Q{54-1.6*q} {44+q*2} {58-q*1.85} {60+q*.7}L{56.9-q*1.85} {60.8+q*.7}Q{53-1.6*q} {45+q*2} {39.4-q*.65} {43+q*1.68}Z"))
    t['KG']=r('r')+kg
    t['DM']=t['DM'][:8]+sum((T(star('l',50,34,3.8),angle=36*j) for j in range(10)),[])
    t['DM']+=p('f M42 57H57V59H42Z|q M46 44Q46 38 51 40L55 52L50 57Q42 55 46 44Z|g M49 44Q57 43 56 56L59 62Q48 57 49 44Z|l M51 45Q55 48 55 53Z|k M47 41L43 42L44 46L47 44Z')+o('w',48,42,1)
    eg=both(p('j M50 37Q37 29 11 20L13 77L44 59L41 81H50Z|y M16 28L46 42L18 68Z|f M21 34L22 63L25 60V37Z M28 39L29 58L32 55V41Z'))
    eg+=p('j M53 42L58 17L53 8L36 10L32 17L43 16L45 42Z M18 78L50 84L82 78V87L50 92L18 87Z')+o('k',45,12,2)+T(badge('w','f')+p('r M28 26H43V75Q28 68 28 54Z|k M57 26H72V54Q72 68 57 75Z'),50,51,.68)
    t['EG']=bands('rwk')+T(eg,50,50,.267)
    # Preserve the left-facing blade and hilt below the calligraphic area.
    t['SA']=t['SA'][:1]+p('w M23 58Q31 61 43 60H73V63H35Q27 63 23 58Z M66 56H69V66H66Z M72 59Q78 59 76 64H73Z')+t['SA'][2:]
    # Letterforms on the Iraqi flag, using a square baseline grid.
    iq=p('g M72 42H75V54H72Z M67 42H70V54H52V47H57V45H60V51H62V42H65V51H67Z M55 49V51H57V49Z M44 44H47V54H44Z M41 42V45L36 48H42V54H22V56L19 59H15V57H18L20 55V50H22V52H27V49H29V52H39V50H31V48Z M27 55H29V57H27Z M45 40L47 41L45 42L47 43H44V41Z M59 41H60V43H62V41H63V44H59Z')
    t['IQ']=bands('rwk')+T(iq,52,50,.81)
    # Compact lettering, drawn on a common baseline, above the sword.
    # Group words with the same strokes so the repeats reproduce exactly.
    word=p('w M22 10L26 13L25 51L23 55Z M14 13Q20 14 19 21L20 46Q21 60 11 55L8 51Q-2 57 0 46Q1 40 7 37L7 28L10 30L11 43Q13 52 16 49Z M6 42Q-1 48 7 46Z M10 15L13 18L12 31L10 40L8 34Z M3 25L4 20L5 24L8 20L6 27L3 28Z')
    def at(a,x):return T(a,50+x,50)
    # The coordinate system of this miniature runs from 0 to 194.
    lettering=word+at(word,96)
    lettering+=p('w M30 18L34 21L35 48Q40 52 41 45L40 35L44 33Q49 56 35 56Q30 56 31 45Z M50 46Q58 35 61 46L60 51Q56 65 47 62Q55 58 57 53Q47 55 50 46Z M53 47L57 49L55 45Z M64 54Q72 50 69 44L71 40Q74 53 81 47L83 38L85 39Q84 50 89 47L91 36L94 40Q93 56 85 54Q79 58 73 53Q68 63 60 62Z')
    lettering+=p('w M29 27L31 24L34 30Q37 34 44 30Q47 19 51 24L55 30L63 28L58 23L61 19L72 25L73 29L58 35Q49 41 45 34L38 38Q25 39 29 27Z M48 30L51 31L49 27Z')
    lettering+=p('w M127 14L131 18L131 41Q146 54 133 57Q128 59 125 54L135 52L130 47L127 51L124 48L128 41Z M134 14L138 18L138 46L136 52Z M135 55L138 53L139 56L135 59Z')
    lettering+=at(p('w M14 13Q20 14 19 21L20 46Q21 60 11 55L8 51Q-2 57 0 46Q1 40 7 37L7 28L10 30L11 43Q13 52 16 49Z M6 42Q-1 48 7 46Z M23 14L27 17V51L24 54Z M24 58L27 56L28 59L23 62Z'),143)
    lettering+=p('w M174 18L179 22L185 40L187 19L191 23Q190 38 187 45Q194 54 185 57L174 59L173 54L182 45Z M178 53L187 51L184 48Z')
    t['SA']=t['SA'][:2]+T(lettering,33,48,.346)
    reworked.update(code for code in t if old[code]!=t[code])
    updated.update(reworked)
