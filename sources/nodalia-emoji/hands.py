# SPDX-License-Identifier: OFL-1.1
"""Anatomical landmarks in local finger space. The nail follows the distal phalanx."""
from signature import *
from handforms import joint,fold,colors,open_hand

def skin(k):
    return [skins[tones.index(i)+1] for i in k if i in tones] or [gold]

def palette(c):
    return mix(c,"70213A" if c!=skins[-1] else "190E22",.37),mix(c,snow,.28 if c in skins[:3] else .18),mix(c,"FFEAE2",.42 if c in skins[:3] else .28)

def clasp(k):
    c,d=skin(k)[0],skin(k)[-1]
    from touchup import grip
    return grip(c,d)

def bilateral(p,c):
    b,l,n=palette(c)
    b=mix(c,'401831' if c in skins[:4] else '120D23',.41)
    edge=mix(c,'281229',.53)
    if p=='👏':
        rear=mix(c,'63253D' if c in skins[:4] else '261736',.25)
        return (put(open_hand('✋',rear),53,41,.79,22)+put(open_hand('🤚',c),47,57,.83,47)+
            paths("b M3 36L13 37L13 41L2 41Z M5 21L15 27L13 31L3 25Z M17 6L23 16L20 18L13 9Z"))
    if p=='🫶':
        from touchup import heart_hands
        return heart_hands(c)
    if p=='🙏':
        a=layer(edge,"M4 78L22 50L35 13Q38 7 42 10C46 1 51 6 51 16V65L25 90Z")
        a+=layer(c,"M7 78L25 51L37 14Q39 9 43 13C44 5 49 6 49 16L48 63L25 88Z")
        a+=layer(b,"M23 58L36 34L43 10Q44 35 31 51L29 62Z M31 72Q36 61 39 46Q42 36 50 35L48 42Q40 41 40 56Z")
        a+=layer(l,"M12 76L26 52L38 14Q41 7 41 14L29 53Z M39 57Q42 38 47 41L43 51Z")
        a+=layer(edge,"M14 70Q23 50 27 44L33 24Q35 19 39 21Q37 33 31 50L26 63Z")
        a+=layer(c,"M14 73Q24 50 28 44L34 25Q36 20 38 23L30 51L25 66Z")
        a+=layer(l,"M19 68Q30 48 35 27L33 44Z")
        a+=stroke('1E4694',16,(10,74),(30,90))+stroke(blue,14,(10,72),(30,88))+stroke('89CDFF',3,(10,69),(21,78))
        a+=layer(b,'M24 50L27 36Q29 28 33 29L31 34Q29 30 24 50Z M46 38Q48 31 49 48L49 58L43 65Q48 50 46 38Z M37 53L43 55L37 55Z')
        return mirror(a)
    if p=='🤲':
        a=layer(b,"M14 83Q2 74 3 50L7 24Q10 17 15 23L18 13Q22 6 27 12Q35 1 38 18Q45 10 47 22L48 64L50 87Q42 98 18 94Z")
        a+=layer(c,"M14 81Q5 73 5 49L9 24Q12 20 14 25L13 47L20 14Q24 10 26 16L23 44L29 13Q34 7 36 17L34 44L39 21Q43 15 45 23L46 65L49 86Q40 95 19 92Z")
        a+=layer(l,"M8 47L10 25L12 25L11 43Z M17 42L21 15L23 14L21 38Z M27 41L31 15L33 13L31 37Z M37 43L41 21L43 20L42 34Z")
        a+=layer(b,"M18 45Q32 37 43 47Q31 42 18 45Z M25 51Q36 47 43 56Q34 51 25 51Z M9 64C0 37 13 34 19 49Q30 68 45 67Q31 75 13 57Z M17 81Q28 88 43 80Q34 92 17 81Z M17 33Q20 36 23 34L21 36Z M27 31Q30 34 35 31Q32 35 27 31Z M38 34L44 34Q40 37 38 34Z")
        a+=layer(c,"M10 69C-1 35 12 40 18 53Q22 63 36 71L34 81Z")
        a+=layer(l,"M8 62Q2 40 13 46Q7 46 12 63Z M19 62Q27 71 37 73Q25 75 19 62Z")
        a+=layer(colors(c)[2],"M20 70Q29 77 44 71Q37 84 20 70Z M19 52Q31 54 36 62Z")
        a+=layer(colors(c)[4],"M14 65Q16 74 28 77Q15 76 14 65ZM17 33L23 14L21 23Z")
        return mirror(a)
    # Gestures shown palm out. Draw the four fingertips in one silhouette.
    a=layer(b,"M11 94Q8 91 9 82Q2 74 2 58L2 38Q4 32 10 36V28Q13 21 18 26V22Q22 15 27 23L28 26Q36 21 37 31L36 56C45 42 53 48 48 56L40 71L33 82Q36 96 30 95Z")
    a+=layer(c,"M12 91L11 81Q4 72 4 58V39Q7 34 9 40L10 57L12 29Q15 24 17 30L18 55L20 23Q23 18 25 24L26 54L29 30Q32 24 35 31L34 60Q43 46 47 51Q48 54 38 70L31 81V91Z")
    a+=layer(l,"M5 51V40L7 39V48Z M13 43V31L15 28V40Z M21 39L22 22L24 25V35Z M30 43V31L32 29V38Z M36 60Q43 50 45 52Z M13 80L16 85V90H13Z")
    a+=layer(b,"M8 60Q14 53 26 59Q16 57 8 60Z M14 64Q23 58 31 63Q22 61 14 64Z M34 58Q22 71 27 78Q26 69 37 58Z M12 80Q21 84 30 80Q24 86 12 80Z M11 46L17 45L15 47Z M20 42L26 41L23 43Z M28 44L34 44L31 46Z")
    a+=layer(colors(c)[2],"M9 65Q17 63 26 70L20 69Z M9 69Q18 76 24 75Q15 79 9 69Z M13 83L15 91H12Z")
    a+=layer(l,"M26 68Q33 60 37 59L30 66Z M9 65Q5 68 14 76L9 70Z")
    if p=='👐':
        return mirror(put(a,45,34,1,-29))
    return mirror(a)+paths("b M27 8L31 5L39 16L35 19Z M48 2H52V16H48Z M61 16L69 5L73 8L65 19Z")

def handheld(p,c):
    b,l,n=palette(c)
    if p=='🤳':
        a=layer(b,"M4 83Q34 61 41 54L49 43L72 61L55 74Q45 76 16 98Z")
        a+=layer(c,"M5 81L42 53L50 44L68 60Q60 69 47 73L15 96Z")+stroke(l,4,(10,81),(35,63))
        a+=rect('k',42,3,44,66,8)+rect('n',45,6,38,59,6)+rect('b',47,8,34,53,5)
        a+=rect('n',49,10,20,19,6)+dots('k',(55,16,5),(63,23,5))+dots('a',(54,15,2),(62,22,2),(63,15,2))
        a+=layer(b,"M37 66Q32 47 44 38Q55 37 49 49L48 60Z")+stroke(c,10,(39,61),(44,43))
        for j,y in enumerate((34,45,55,63)):a+=fold(c,84-j*.35,y,.55-.045*j,75+j*6)
        a+=joint(c,44,44,.67,9)
        return put(a+layer(b,'M26 70Q33 72 37 79Q31 74 26 70Z M38 57L44 57L40 59Z'),angle=7)
    if p=='✍':
        a=layer(b,"M97 42L67 23Q46 10 29 32L19 50Q17 65 34 61L50 53L44 77Q55 87 73 78L95 82Q98 67 97 42Z")
        a+=layer(c,"M95 43L64 25Q42 15 31 33L21 50Q19 60 32 58L51 48L47 76Q58 84 73 75L96 79Z")
        for x,y in [(70,74),(61,68),(52,63)]:
            a+=fold(c,x-6,y-2,.82,80,True)
        a+=line('n',11,(15,83),(70,10))+line('b',8,(14,82),(69,9))+line('a',2,(16,77),(65,11))
        a+=paths("j M10 80L20 85L6 95Z\nk M7 89L12 91L5 96Z")
        a+=stroke(b,17,(57,54),(37,44))+stroke(c,14,(57,52),(37,43))
        return a+joint(c,37,43,.74,-65)+layer(b,"M76 37Q83 40 77 69Q86 46 76 37Z M48 40L46 49Q49 48 48 40Z M24 46L31 48L26 49ZM60 58Q69 57 72 49Q70 58 60 58Z")+layer(l,"M31 36Q40 14 64 28Q45 22 31 36Z M38 40Q53 41 61 52L50 46Z")
    a=open_hand("🤚",c,paint=red)
    return a+line('n',4,(65,14),(89,5))+line('q',9,(82,8),(94,4))+disc('r',65,14,3.8)

def hand(k):
    from handforms import pack
    a=master(k)
    return pack(a) if a and k[0] in "👋🤚🖐✋🖖✌🤞🤟🤘🤙👈👉👆🖕👇☝✊👊🤛🤜🫵🫶🙏👏🙌🤲👐✍💅🤳🫱🫲🫳🫴🫷🫸👍👎🫹🫺👌🤌🤏🫰🤝" else a
def master(k):
    from handforms import gesture as modern
    if k and (all(t in tones for t in k[1:]) or (k.startswith('🫱') and '🫲' in k)):
        updated=modern(k)
        if updated:return updated
    p=k[0]
    if p=='🤝' or k.startswith('🫱') and '🫲' in k:return clasp(k)
    if not all(t in tones for t in k[1:]):return None
    c=skin(k)[0]
    if p in '🫶🙏👏🙌🤲👐':return bilateral(p,c)
    if p in '✍💅🤳':return handheld(p,c)
    return None
