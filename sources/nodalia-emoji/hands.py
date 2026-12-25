# SPDX-License-Identifier: OFL-1.1
"""Anatomical landmarks in local finger space. The nail follows the distal phalanx."""
from signature import *
from details import gesture

def skin(k):
    return [skins[tones.index(i)+1] for i in k if i in tones] or [gold]

def palette(c):
    return mix(c,"70213A" if c!=skins[-1] else "190E22",.37),mix(c,snow,.28 if c in skins[:3] else .18),mix(c,"FFEAE2",.42 if c in skins[:3] else .28)

def spread(p,c):
    shadow,light,nail=palette(c)
    raised={"✌":"01","🤞":"01","🤟":"03","🤘":"03","🤙":"3","☝":"0","👆":"0","👈":"0","👉":"0","👇":"0","🖕":"1"}.get(p,"0123")
    back=p in "🤚👆👈👉👇🖕"
    tip={"✌":(-14,12,0,0),"🖖":(-15,-12,8,11),"🤞":(18,-12,0,0),
         "👋":(-10,-5,2,9),"🖐":(-11,-5,4,10),"🤟":(-6,0,0,10),"🤘":(-8,0,0,10),"🤙":(0,0,0,14)}.get(p,(0,0,0,0))
    a=layer(shadow,"M24 46Q24 39 40 39H77Q89 39 87 58Q87 76 75 84L74 94Q58 99 39 95L38 87Q24 74 24 46Z")
    a+=layer(c,"M26 44Q31 40 42 40H84Q90 68 72 83L71 92Q54 96 41 92L40 86Q25 72 26 44Z")
    for j in ([1,0,2,3] if p=="🤞" else range(4)):
        x=(33,49,65,79)[j]
        if str(j) in raised:
            u=x+tip[j]
            y=(15,10,14,23)[j] if p!="🤞" else (12,15,0,0)[j]
            r=(7.7,7.9,7.45,6.7)[j]
            a+=stroke(shadow,2*r+1,(x,45),(u,y))+stroke(c,2*r-1.5,(x,49),(u,y))
            a+=stroke(light,2.7,(u-3,y),(x-3+tip[j]*.34,45+(y-45)*.34))
            if back:
                a+=put(box(nail,46,45,8,11,4)+box(light,47,46,4,2,1),u,y+1,1,tip[j]*1.6)
            else:
                q=x+tip[j]*.48
                v=45+(y-45)*.48
                a+=layer(shadow,f"M{q-4} {v}q4 1 8 0q-4 3 -8 0Z")
        else:
            y=[35,34,36,39][j]
            a+=stroke(shadow,16,(x,y),(x-2,57))+stroke(c,13.4,(x,y),(x-2,55))
            a+=dot(light,x-1,y+1,4,2.6)
            if not back:a+=box(nail,x-6,49,8.5,9,3.8)
    if p in "🤘☝✌🤞":
        a+=layer(shadow,"M27 67Q21 58 34 52L54 48Q69 51 59 63L45 69L48 79Q27 75 27 67Z")
        a+=layer(c,"M28 66Q24 58 35 54L55 50Q64 52 57 60L41 68L45 78Q33 74 28 66Z")
        a+=stroke(light,3,(31,60),(43,55))+dot(nail,54,55,5,4)
    elif back and len(raised)<4:
        a+=stroke(shadow,15,(31,45),(27,66),(43,78))+stroke(c,12.5,(31,45),(28,65),(44,77))
        a+=stroke(light,3,(28,48),(26,60))
    else:
        a+=layer(shadow,"M42 84Q32 82 23 68L6 49C0 37 15 34 25 43L36 54Q48 62 42 84Z")
        a+=layer(c,"M45 85Q35 82 25 67L8 49C3 38 14 36 23 44L35 55Q48 62 45 85Z")
        a+=layer(light,"M9 46Q8 38 19 43L29 55L18 47Z")
        if back:a+=dot(nail,13,44,4,3)
    if back:
        a+=layer(light,"M37 53L46 74L42 57Z M52 51L55 73L56 52Z M67 55L62 76L71 55Z")
    else:
        a+=layer(shadow,"M30 59Q46 62 48 78Q42 66 30 59Z M54 76Q69 72 77 63Q70 75 54 76Z")
    a+=layer(shadow,"M42 85Q54 87 70 84Q58 90 42 85Z")
    if p=="👋":
        a+=paths("b M1 25Q-1 8 17 4Q6 10 5 24Z M79 95Q93 89 95 73Q101 88 79 95Z")
    return put(a,s=.89 if p=="👋" else .97,mirror=p=="👈",angle={"👋":-18,"👈":-90,"👉":90,"👇":180}.get(p,0))

def fist(p,c):
    b,l,n=palette(c)
    a=layer(b,"M17 39Q14 21 33 18L74 22Q91 26 88 48L85 74L73 84V94Q55 98 32 94L30 85Q12 78 13 58Z")
    a+=layer(c,"M18 40Q18 20 34 21L72 23Q88 25 86 46L83 72L70 83L70 92H35L32 83Q15 78 15 58Z")
    for i,(x,y) in enumerate([(26,23),(44,17),(62,20),(79,27)]):
        w=17 if i==3 else 20
        a+=box(b,x-w/2,y-6,w,44 if i<3 else 36,9)+box(c,x-w/2+1,y-5,w-2,40 if i<3 else 32,8)
        a+=dot(l,x-2,y+2,5,3)+layer(b,f"M{x-5} {y+13}q5 1 10 -1q-3 4 -10 1Z")
        if p!="👊":a+=box(n,x-5,y+(19 if i<3 else 13),10,10,4)
    a+=layer(b,"M15 43C7 46 3 64 18 74Q40 77 56 65Q70 51 54 48L29 51Z")
    a+=layer(c,"M16 45C9 46 6 62 18 71Q38 74 55 62Q66 51 54 50L28 54Z")
    a+=layer(l,"M13 57Q15 49 24 54L42 55Q17 56 13 60Z")
    a+=box(n,46,52,10,9,4)+layer(b,"M36 84Q51 81 68 84Q55 87 36 84Z")
    if p=='🫵':
        a+=dot(b,41,33,23,24)+dot(c,42,31,21)+box(n,29,17,26,17,7)+box(l,33,19,15,3,1.5)
        a+=layer(b,"M31 40Q42 43 54 39Q48 46 31 40Z")
    if p=='👊':return put(a,angle=180)
    if p in "🤛🤜":return put(a,angle=-90 if p=="🤛" else 90,mirror=p=="🤜")
    return put(a,angle=-6) if p=='✊' else a

def clasp(k):
    c,d=skin(k)[0],skin(k)[-1]
    b,l,n=palette(c)
    z,h,m=palette(d)
    a=layer(b,"M2 32L19 13Q28 23 43 23Q63 30 88 60Q86 71 75 72Q76 80 66 81Q64 89 56 88L22 64L6 71Z")
    a+=layer(c,"M2 30L19 13Q29 23 43 25L84 59Q84 67 77 68L57 53L74 70Q74 79 66 78L48 60L64 80Q63 86 55 84L24 60L6 68Z")
    a+=layer(l,"M6 31L19 16L29 24L20 21Z M41 32L73 56L64 52Z")
    a+=layer(z,"M97 27L81 14L62 21H47Q42 21 25 43Q24 62 52 46L78 69L97 55Z")
    a+=layer(d,"M98 24L82 12L65 19L48 19Q43 19 27 41C24 56 42 48 52 41Q68 57 78 65L97 52Z")
    a+=layer(h,"M31 39Q45 18 51 21L71 21L49 25Z M81 16L94 26L81 20L65 25Z")
    a+=layer(z,"M58 44Q68 43 73 35Q74 44 61 47Z M80 26L93 44L91 35Z")
    for x,y in [(25,55),(34,63),(43,70),(52,77)]:
        a+=stroke(z,13,(x,y),(x-6,y+7))+stroke(d,10.5,(x,y-1),(x-6,y+6))+dot(m,x-3,y+1,3)
    return a
def bilateral(p,c):
    b,l,n=palette(c)
    if p=='👏':
        return (put(spread('✋',c),55,42,.75,33)+put(spread('🤚',c),46,56,.85,42)+
            paths("b M6 28L18 33L17 37L4 33Z M13 16L24 24L21 28L9 20Z M26 9L32 20L28 21L21 10Z"))
    if p=='🫶':
        a=layer(b,"M1 74V42Q4 32 17 20Q35 3 50 28V40Q46 46 37 37C24 24 15 43 27 55L50 75V85Q45 88 37 82L16 69L6 79Z")
        a+=layer(c,"M2 71V43Q7 32 18 21Q36 5 49 29V38Q46 42 39 34C25 21 12 41 25 56L49 76V82Q45 85 36 78L16 66L7 75Z")
        a+=layer(l,"M8 36Q30 5 42 22Q31 16 24 25Z M29 63L45 75L44 79Z")
        a+=layer(b,"M3 52Q18 49 29 61Q17 54 3 56Z M6 45Q12 39 21 39L18 42Z M10 36Q18 29 25 31L21 33Z")
        return mirror(a+box(n,43,29,5,8,2))
    if p=='🙏':
        return gesture(p+('' if c==gold else tones[skins.index(c)-1]))+mirror(layer(l,"M37 42L44 14Q46 11 47 15L44 31Z M35 58Q35 53 44 41L41 49Z")+layer(b,"M27 67L36 60L31 71Z")+line('a',2,(10,76),(22,86)))
    if p=='🤲':
        a=layer(b,"M25 92Q4 76 5 52L10 22C13 15 18 21 17 26L21 12Q26 7 29 14L33 8Q42 5 40 22C49 14 49 24 47 30L45 54L50 60V91Q35 100 25 92Z")
        a+=layer(c,"M26 90Q4 73 8 48L12 21L16 23L14 51L23 14L28 13L23 49L34 11Q40 8 38 21L33 49L42 22Q48 18 45 30L43 56L49 65V89Q38 96 26 90Z")
        a+=layer(b,"M10 53Q17 37 26 59Q36 73 44 69Q35 78 22 62Z M23 82Q38 87 46 81Q35 92 23 82Z")
        a+=stroke(c,10,(14,50),(20,63),(29,71))+stroke(l,3,(13,49),(18,60))
        return mirror(a)
    if p=='👐':return mirror(put(spread("🖐",c),28,52,.57,-39,True))
    return mirror(put(spread("✋",c),26,56,.58,5,True))+mirror(line('b',4,(32,8),(38,17)))+line('b',4,(50,4),(50,14))

def handheld(p,c):
    b,l,n=palette(c)
    if p=='🤳':
        a=layer(b,"M4 83Q33 60 41 54L49 43L72 61L55 74Q45 76 16 98Z")
        a+=layer(c,"M5 81L42 53L50 44L68 60Q60 69 47 73L15 96Z")+stroke(l,4,(10,81),(35,63))
        a+=rect('k',42,3,44,66,8)+rect('n',45,6,38,59,6)+rect('b',47,8,34,53,5)
        a+=rect('n',49,10,20,19,6)+dots('k',(55,16,5),(63,23,5))+dots('a',(54,15,2),(62,22,2),(63,15,2))
        a+=layer(b,"M37 66Q32 47 44 38Q55 37 49 49L48 60Z")+stroke(c,10,(39,61),(44,43))+dot(n,44,44,3.8,5)
        for y in (35,46,57):a+=stroke(b,10,(80,y),(86,y-2))+stroke(c,8,(80,y-1),(86,y-3))
        return put(a,angle=7)
    if p=='✍':
        a=layer(b,"M97 42L64 23Q42 13 29 32L19 50Q17 65 34 61L50 53L44 77Q55 87 73 78L96 82Z")
        a+=layer(c,"M97 41L64 25Q42 15 31 33L21 50Q19 60 32 58L51 48L47 76Q58 84 73 75L96 79Z")
        for x,y in [(70,74),(61,68),(52,63)]:
            a+=stroke(b,15,(x,y),(x-13,y+1))+stroke(c,12,(x,y-2),(x-13,y-1))
        a+=line('n',11,(15,83),(70,10))+line('b',8,(14,82),(69,9))+line('a',2,(16,77),(65,11))
        a+=paths("j M10 80L20 85L6 95Z\nk M7 89L12 91L5 96Z")
        a+=stroke(b,17,(57,54),(37,44))+stroke(c,14,(57,52),(37,43))+dot(n,37,43,5,4)
        return a+layer(l,"M31 36Q40 14 64 28Q45 22 31 36Z")
    a=spread("🤚",c)
    for x,y in [(33,15),(49,10),(65,14)]:
        a+=rect("r",x-5,y-6,10,17,5)+rect("i",x-3,y-4,2.4,8,1)
    return a+line('k',4,(67,22),(93,4))+line('q',10,(83,11),(94,4))+disc('r',67,22,4)

def hand(k):
    p=k[0]
    if p=='🤝' or k.startswith('🫱') and '🫲' in k:return clasp(k)
    if not all(t in tones for t in k[1:]):return None
    c=skin(k)[0]
    if p in '👋🤚🖐✋🖖✌🤞🤟🤘🤙👈👉👆🖕👇☝':return spread(p,c)
    if p in '✊👊🤛🤜🫵':return fist(p,c)
    if p in '🫶🙏👏🙌🤲👐':return bilateral(p,c)
    if p in '✍💅🤳':return handheld(p,c)
    b,l,n=palette(c)
    if p in '🫷🫸':
        accent=layer(b,'M29 30Q34 32 39 29Q36 34 29 30Z M45 25Q50 27 55 25Q50 29 45 25Z M59 29L69 28Q66 32 59 29Z M73 36L83 35Q79 39 73 36Z M36 86Q48 88 64 84Q53 91 36 86Z')
        return masters[k]+put(accent+dot(n,14,46,3,2),s=.96,angle=-12 if p=='🫷' else 12,mirror=p=='🫷')
    if p in '👍👎🫹🫺':
        accent=layer(l,'M23 51Q36 48 43 32Q39 50 23 54Z M9 50L12 48L11 69Z')+layer(b,"M30 78Q32 61 46 58Q35 65 30 78Z M41 21Q45 24 52 21Q46 26 41 21Z")
        return masters[k]+put(accent,angle={'👍':0,'👎':180,'🫹':-90,'🫺':90}[p],mirror=p=='🫺')
    if p in '🫱🫲🫳🫴':
        accent=layer(b,"M69 37L70 43L71 38Z M75 48L76 54L77 49Z M70 59L71 65L72 60Z M63 70L64 76L65 71Z M39 21Q42 22 45 24L43 25Z")
        accent+=layer(l,"M9 46Q13 52 11 67L9 63Z M28 47Q39 57 34 70Q35 59 28 47Z")
        accent+=dot(n,59,23,4,2.4)
        return masters[k]+put(accent,angle={'🫳':21,'🫴':-23}.get(p,0),s=.92 if p in "🫳🫴" else 1,mirror=p in '🫲🫴')
    if p in '🤏🤌👌🫰':
        b,l,n=palette(c)
        accents={
            '🤏':layer(b,'M34 14L37 24L39 23Z M32 68L36 65L37 70Z M64 81Q77 84 84 79Q79 87 64 81Z')+dot(n,16,26,4,3),
            '🤌':layer(b,'M45 70Q50 56 70 53Q49 61 45 79Z M41 85Q54 88 68 84Q53 91 41 85Z')+dot(l,33,45,2,6),
            '👌':layer(b,'M54 54Q61 62 75 58Q68 65 54 58Z M43 83Q51 87 66 82Q58 90 43 83Z')+dot(n,13,57,4,2),
            '🫰':layer(b,'M41 78Q56 83 69 75Q58 87 41 78Z M28 33L36 30L35 33Z')+dot(l,35,60,3,6)
        }
        return gesture(k)+accents[p]
    return None
