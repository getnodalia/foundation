# SPDX-License-Identifier: OFL-1.1
"""Nodalia 0.999 R5. Vector masters in the original 100-unit design space."""
from art import layer as P, put as T, dot as D, box as B, star, heart, mix, shade, stroke, ink, cyan, teal, sky, blue, snow, mist, gold, coral, red, rose, mint, plum, coal, skins
from inventory import rows,tones
from edition999 import tones as ramps
from math import sin,cos,pi
ids={k.replace('\ufe0f',''):i for i,k in enumerate(rows,1)}
edits={}
notes={}
def change(first,last,why):
    def register(f):
        for i in range(first,last+1):
            assert i not in notes
            notes[i]=why
            edits[i]=f
        return f

    return register

from revision3 import both,skin,rim,navy,ice,dark,honey,extra as previous_extra
def revise(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    return edits[i](i,k,a) if i in edits else a

def extra(k,a):
    return previous_extra(k,a)

from revision4 import flat_master as old_flat,walking,shoe
def flat_master(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    if i not in notes:return old_flat(k,a)
    # Flat preview has a 16-bit index. Small glints and bevels are paint
    # effects in the shaded edition, not additional structural outlines.
    if 1635<=i<=1670:
        return [(u,d,t) for u,d,t in a if not d.startswith(('M27 81L','M41 37Q','M11 78L','M18 57Q','M26 56C','M43 31Q','M40 36Q'))]
    if 1671<=i<=1742:
        # Keep the entire chair silhouette, open wheel counters and hands.
        flat=[]
        for u,d,t in a:
            if d.startswith(('M71 30H','M67 52L','M36 77H','M21 70L','M26 56C','M45 52Q','M48 49Q','M50 39Q','M54 38Q','M6 48Q','M47 50c','M22.7 39','M17 32Q','M19 76L')):continue
            if u in {cyan,'FFD4AA'}:continue
            if u in {tire,'202B44'}:u=deep
            if u in {'94ADC7','637F9D',silver}:u=metal
            if u in {'344868'}:u='526B8A'
            if u in {'D2EEFF'}:u=metal
            if u==slate and d.startswith('M66 31'):continue
            if u==silver and 'c0' in d:continue
            if d.startswith('M11 50a'):continue
            if d.startswith('M44 50c'):continue
            flat.append((u,d,t))
        return flat
    if 2255<=i<=2358:
        return [(u,d,t) for u,d,t in a if not d.startswith(('M15 65L','M26 56C','M7 48Q','M5 50Q','M18 34L','M48 65L','M17 32Q','M15 61L','M12 43Q'))]
    return a

metal='8199B6'
deep='283957'
tire='252F45'
silver='C1D8EB'
slate='516D8C'
def mirror(a,k):
    return T(a,mirror=True) if '➡' in k else a

@change(1635,1670,'Bastón blanco con mango dentro del puño, tramo rojo y apoyo adelantado')
def cane(i,k,a):
    # Reuse the stride of the walking family. The cane is behind the fingers.
    h=mirror(a,k)
    step=walking(1545,k.replace('➡',''),h[:12]+h[22:])
    grip=P(deep,'M27 47Q31 46 30 50L4 94Q1 97 0 93Z')
    grip+=P('F4F9FF','M22 59L24 59L5 91L3 90Z')
    grip+=P('E43755','M9 81L12 82L5 94L2 92Z')+D(deep,3.8,93.4,2.95)
    grip+=P(metal,'M11 78L13 79L14 77L12 76Z M16 69L18 70L19 68L17 67Z')
    hand=P(shade(skins[skin(k)],.28),'M17 56Q22 50 26 52L24 56Q27 56 26 60Q23 64 18 61Z')
    hand+=P(skins[skin(k)],'M17 56Q22 52 24 53L21 56L25 57L20 58L24 59L21 61Q17 61 17 56Z')
    return mirror(step+grip+hand,k)

def hoop(c,x,y,r,width):
    # A true counter, so both faces of the wheel can be seen over any backdrop.
    m=r-width
    return P(c,f'M{x-r} {y}a{r} {r} 0 1 1 {2*r} 0a{r} {r} 0 1 1 {-2*r} 0Z M{x-m} {y}a{m} {m} 0 1 0 {2*m} 0a{m} {m} 0 1 0 {-2*m} 0Z')

def chair_wheel(x,y,r):
    a=hoop(tire,50,50,46,8)
    a+=hoop(metal,50,50,39,3)
    for n in range(6):
        a+=T(P('94ADC7','M48 13H52L51 87H49Z'),angle=30*n+7)
    a+=D(deep,50,50,10)+D(silver,50,50,6)+D(metal,50,50,3)
    a+=P('60708B','M6 48Q9 9 49 6Q15 13 6 48Z')
    return T(a,x,y,r/46)

def chair_frame(power):
    a=P(deep,'M70 32Q69 29 73 29L84 29Q88 30 86 34L75 35L71 67H29L23 82Q21 87 17 87H3Q0 85 3 82L18 81L24 65Q25 62 32 62H67Z')
    a+=P(slate,'M66 31L74 32L72 56L68 62L64 62Z M23 78L27 66Q28 64 34 64L69 63L69 65L30 66L25 78Z')
    a+=P('A3BED5','M71 30H83L75 32L70 45Z')
    if power:
        a+=B(tire,31,66,46,22,6)+B(slate,33,67,41,17,5)
        a+=P(deep,'M36 77H55L51 84H37Z M38 72H51V74H38Z')
        a+=B(cyan,39,78,7,3,1)
    else:
        a+=P('637F9D','M30 66H37L53 79L64 66H69L55 84H51Z M28 65L32 64L36 89H32Z')
    return a
def chair_lower(power):
    a=chair_wheel(34,87,10)
    if power:
        a+=B(deep,32,70,4,19,2)+chair_wheel(72,79,18)+D(slate,72,79,12)+D(silver,72,79,7)+D(deep,72,79,4)
        a+=B(deep,79,88,14,3,1)+D(tire,91,92,5)+D(metal,91,92,2)
    else:
        a+=chair_wheel(68,71,26)+hoop(silver,68,71,20.2,1.9)
    return a
def controls():
    return P(deep,'M21 47H46V52H36V62H31V52H23Z M24 40H27V48H24Z')+D(coral,25.5,40,4)+D('FFD4AA',24,39,1.3)

@change(1671,1706,'Silla eléctrica con joystick al alcance, reposapiés, batería y ruedas motrices')
@change(1707,1742,'Silla manual con aro hueco, mano sobre la rueda y piernas dobladas en el asiento')
def mobility(i,k,a):
    power=i<1707
    h=mirror(a,k)
    first=44 if power else 46
    head=h[first:first+11+int('👩' in k)]
    assert head[-1][0]=='FFF6EB'
    col=h[first-2][0]
    j=skin(k);c=skins[j];e,b,m,_,l,w=ramps[j]
    body=chair_frame(power)
    body+=P('344868','M19 75Q21 59 30 53L53 51L65 54Q68 65 54 65H32L26 80Z')
    body+=P('587294','M19 76L26 56Q29 53 51 52L62 55Q64 62 52 62H31L25 77Z')
    body+=P('89A6C8','M21 70L27 55L47 54L39 57H29Z')
    body+=shoe(16,78,.435,8)
    if not power:body+=P(shade(c,.21),'M52 34L39 44L28 50Q22 51 24 56L31 57L47 50L57 43Z')
    body+=P(shade(col,.28),'M45 52Q47 27 60 28C71 28 70 42 66 58Q57 54 45 56Z')
    body+=P(col,'M46 54Q48 28 59 29C69 28 69 43 65 55Q55 51 46 54Z')
    body+=P(mix(col,snow,.36),'M48 49Q49 32 58 32L53 39Z')
    body+=chair_lower(power)
    if power:
        body+=controls()+P(b,'M56 35L44 43L32 39Q25 36 23 43Q24 47 30 46L46 51Q49 52 61 42Z')
        body+=P(c,'M56 36L45 44Q25 36 24 43L29 42L25 44L32 44L45 49Q50 49 59 41Z')
        body+=P(shade(col,.22),'M50 39Q58 29 63 36Q66 41 57 47Z')+P(col,'M51 39Q58 31 62 36L57 45Z')
    else:
        body+=P(b,'M59 34C66 31 75 37 78 46Q79 49 70 55L66 59Q60 60 61 55Q61 52 66 51L70 46L57 43Z')
        body+=P(c,'M60 35Q73 35 77 46L67 56L63 58L65 55L62 56Q62 54 67 52L72 46L58 42Z')
        body+=P(shade(col,.22),'M54 38Q55 30 66 33L70 37L65 46L57 43Z')+P(col,'M55 38Q58 30 68 36L64 44L58 43Z')
    return mirror(body+T(head,46,50,.995),k)

@change(3004,3005,'Chasis tubular, radios, aro de propulsión o control eléctrico y apoyo delantero')
def chairs(i,k,a):
    power=i==3005
    seat=chair_frame(power)
    seat+=P('253650','M31 59Q30 56 35 55H61L64 24Q65 20 73 22L71 57Q70 63 63 63H33Z')
    seat+=P(blue,'M34 57H65L67 23H71L69 54Q69 60 62 60H33Z')
    seat+=P(slate,'M67 52L56 52L58 25Q59 21 66 23Z')
    seat+=P(ice,'M60 28Q63 22 65 25L59 47Z')
    if power:seat+=controls()
    else:seat+=P(deep,'M32 46Q29 42 34 42H63V46H41V57H38V46Z')
    return T(seat+chair_lower(power),53,42,1.08)


@change(2255,2358,'Parejas con manos entrelazadas, pulgares superpuestos, pantalones entallados y calzado separado')
def together(i,k,a):
    # The first character controls the left partner even for mixed pairs.
    ja=30+int(2281<=i<2333)
    left,right=a[10][0],a[ja][0]
    assert (left,right)==(a[-5][0],a[-4][0])
    def body(ix,col,sleeve,head,flip):
        sh=shade(col,.19)
        legs=P('344563','M14 57Q10 66 13 90L21 92L24 72L28 91L36 91Q38 72 34 57Z')
        legs+=P('526D90','M15 61L33 60Q36 70 35 89H29L25 70Q23 68 22 73L20 89H14Q12 67 15 61Z')
        legs+=P('89A5C3','M15 65L21 64Q15 70 15 85Z M28 65L32 71L33 84Z')
        legs+=shoe(14,93,.304,-6)+shoe(34,93,.298,4,mirror=True)
        arms=P(sh,'M12 43Q4 47 4 64C0 72 8 77 10 69L15 51Z M32 52L46 68L51 62Q43 57 39 44Z')
        arms+=P(col,'M11 45Q6 47 5 64L4 69L6 71L7 67L9 69Q9 57 14 49Z M33 52L46 66L51 63L42 55L39 45Z')
        shirt=P(shade(sleeve,.12),'M4 51Q6 35 24 33C36 33 39 39 43 50L37 54L35 53L36 63Q23 67 12 64L12 53Z')
        shirt+=P(sleeve,'M5 50Q8 36 24 34C35 34 39 41 42 49L37 52L34 50L35 62Q23 65 13 62L13 51Z')
        shirt+=P(mix(sleeve,snow,.36),'M7 48Q9 39 20 38L13 43L12 48Z M15 55Q19 60 31 56L23 60Z')
        shirt+=P(sh,'M18 34L31 34Q25 45 18 34Z')
        forms=legs+arms+shirt
        if flip:forms=T(forms,mirror=True)
        return forms+T(head,52.7 if not flip else 47.3,46,.89)
    first=body(10,left,a[17][0],a[19:ja],False)
    second=body(ja,right,a[ja+7][0],a[ja+9:-6],True)
    clasp=P(shade(left,.36),'M42 63Q49 60 55 61L58 65Q52 72 48 70Q43 68 42 63Z')
    clasp+=P(right,'M46 64L54 60L58 64L52 69Q47 71 46 64Z')
    clasp+=P(left,'M42 63Q45 60 48 61L52 64Q52 66 48 65L50 68L47 68Q43 67 42 63Z')
    clasp+=P(shade(right,.32),'M48 65L54 63L52 66Z M51 68L54 66L53 68Z')
    return first+second+clasp

@change(1779,1784,'Ballet en equilibrio sobre la punta, pierna en extensión y tutú con pliegues')
def ballet(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=skins[skin(k)]
    arm=P(b,'M44 39C24 39 13 23 14 16C15 9 23 12 23 18Q27 29 44 31Z M46 35Q62 28 76 32L95 40Q98 46 91 45Q74 37 63 39L52 43Z')
    arm+=P(c,'M44 37Q21 35 15 17L15 13L18 17L20 13L22 18Q28 29 43 32Z M49 35Q69 28 85 37Q97 40 95 43L90 41L91 43Q76 35 63 38L49 42Z')
    legs=P(b,'M38 52L50 54Q46 68 41 72L37 92L31 92Q31 75 38 52Z M47 52Q56 51 71 59L91 67L89 73Q76 71 69 68L47 63Z')
    legs+=P(c,'M40 56L48 55L39 72Q39 83 36 90L33 90Q32 78 40 56Z M47 54L70 60L92 68L87 71L70 66L48 61Z')
    legs+=P('BD3975','M31 87L37 88L37 98Q33 102 31 98Z M87 66Q92 65 100 72Q99 75 87 73Z')
    legs+=P('FF94BB','M32 89L36 89L36 97H33Z M89 67L98 72L89 71Z M32 83L39 81L32 78L39 83L32 85Z')
    tutu=P('AE2F77','M31 32L40 30Q44 39 51 31L58 33Q59 41 51 48Q65 55 71 69Q57 69 39 61Q25 61 10 56L14 51Q30 46 36 46Z')
    tutu+=P('EB62A3','M32 32Q44 36 55 32Q57 41 49 48L37 46Z M13 54Q29 46 40 48Q56 49 68 67L56 64L48 59L39 60L29 57L21 58Z')
    tutu+=P('FFACCC','M14 53L34 48L23 56Z M29 57L39 49L36 59Z M45 50L54 61L45 57Z M52 52L64 63L60 63Z M34 35Q43 38 48 35L38 39Z')
    tutu+=P(snow,'M36 45L51 47L50 49L36 47Z')
    return legs+arm+tutu+T(a[10:-1],46,50,.95,-10)


# Low three-quarter view. The shadow tyre belongs on the far side of the
# bodywork and the silver lip follows the wheel arch rather than the tyre.
def radial(x,y,r):
    a=D(tire,50,50,45)+P('556781','M7 48C6 3 68 -11 89 32C59 -3 20 13 7 48')
    a+=D(slate,50,50,31)+D(silver,50,50,26)+D(deep,50,50,20)
    for j in range(5):a+=T(P(silver,'M46 51L43 28H55L53 51Z'),angle=72*j+10)
    a+=D(slate,50,50,10)+D('E9F8FF',50,50,6)
    return T(a,x,y,r/45)
glass='5083A9'
shine='B5ECFF'
frost='E4EDF7'
def signal(x,y,s=1):
    return T(B(deep,34,48,32,5,2)+P('FF4256','M36 49L37 44Q37 41 41 41H50V49Z')+P('388CF0','M50 41H59Q63 41 63 44L64 49H50Z')+B('FFDDDA',39,42,7,2,1)+B(shine,52,42,6,2,1),x,y,s)
@change(2987,2987,'Furgoneta con techo alto, puerta corredera y paso de rueda integrado')
@change(2988,2988,'Ambulancia con capó corto, cabina separada, luces y banda reflectante')
@change(2989,2989,'Coche de bomberos con escala, depósito, devanadera y asidero')
@change(2998,2998,'Camión de reparto con caja acanalada, estribos y cabina adelantada')
@change(2999,2999,'Cabeza tractora y semirremolque articulado con separación real y doble eje')
def commercial(i,k,a):
    fire=i==2989
    rescue=i==2988
    van=i==2987
    semi=i==2999
    freight=i>=2998
    c='E44738' if fire else '32A58A' if semi else 'FB8843' if freight else frost
    low=shade(c,.29)
    y=75
    a=D(deep,12,74,10)+D(deep,67,74,10)+B(tire,9,62,85,14,4)+B(slate,28,69,67,4,2)
    if semi:a+=B(metal,36,55,18,8,2)+B(deep,34,58,50,7,2)
    if van:
        a+=P(low,'M25 54L30 31Q31 20 44 19L85 21Q96 21 96 33V70L91 74H25Z')
        a+=P(c,'M28 52Q29 23 43 23L86 24Q93 24 93 35V61L41 63Z')
        a+=P(snow,'M34 30Q37 23 46 23L87 25L47 26Q40 26 34 30')
        a+=P(metal,'M45 31V61H46V32H87V61H88V31Z M50 38H82V40H50Z')+B(slate,48,45,5,2,1)
        a+=P(teal,'M42 54L94 51V58L42 61Z')+P(slate,'M42 62L95 59V65L42 68Z')
    elif fire:
        a+=B(low,37,29,59,39,4)+B(c,39,30,57,33,3)
        a+=B(deep,44,34,23,26,2)+B(metal,46,36,19,23,1)
        for t in (38,43,48,53):a+=B(frost,46,t,19,2,1)
        a+=D('A82E39',81,47,12)+D(tire,81,47,10)+hoop(gold,81,47,8,2)+D(metal,81,47,3)
        a+=B(snow,40,61,55,3,1)+B(deep,49,26,37,4,1)
        for t in range(36,94,8):a+=B(slate,t,18,2.6,9,1)
        a+=B(metal,33,16,64,3,1)+B(silver,33,24,64,3,1)
    else:
        x=44 if semi else 41
        a+=B(low,x,16,97-x,42 if semi else 51,3)+B(c,x+3,18,50 if semi else 53,36 if semi else 44,2)
        a+=B(mix(c,snow,.52),x+2,18,93-x,2,1)
        if rescue:
            a+=P('E53750','M61 27H71V35H80V45H71V53H61V45H52V35H61Z')
            a+=B(red,42,56,54,6,1)+B(metal,88,24,1,32)+B(red,90,20,6,6,1)
        else:
            for t in range(x+6,95,7):
                a+=B(shade(c,.20),t,24,2,27 if semi else 34,1)+B(mix(c,snow,.30),t+2,24,1,26 if semi else 33,.5)
            a+=B(silver,x,54 if semi else 61,97-x,3,1)+B(slate,x,57 if semi else 64,97-x,2,1)
        if semi:a+=B(metal,49,66,15,7,2)+B('C2E8EB',51,67,11,2,1)+B(slate,54,66,2,7)
    a+=P(low,'M3 73L4 57Q5 52 11 49L18 33Q20 27 26 27H37Q41 27 41 32V73Z')
    a+=P(c,'M4 62V57Q5 53 13 50L20 34Q22 29 27 29H37Q39 29 39 33V66H16L11 62Z')
    a+=P(deep,'M10 51L18 34Q19 32 22 32H35Q37 32 37 35V50Z')
    a+=P(glass,'M13 49L20 35H23L18 49Z M21 49L26 35H34V48Z')+P(shine,'M13 49L20 35H22L18 44Z M22 48L26 35H33Z')
    a+=P(mix(c,snow,.65),'M6 56Q9 51 18 52L35 52L17 54Z')+B(deep,31,54,5,2,1)+B(slate,17,45,5,7,2)
    if fire or rescue:
        a+=signal(27,25,.75)+B(snow if fire else red,6,58,34,5,1)
    a+=P(tire,'M3 61L11 62L10 70H3Z')+B(silver,3,64,7,1)+B(slate,2,69,12,5,2)
    a+=B('FFFFCF',5,56,7,4,1.6)+B('FF5455',93,58 if not semi else 49,4,7,1)+B(metal,89,67,9,5,1)
    a+=B(metal,33,68,9,4,1)+B(silver,34,68,7,1)
    for cx,r in ([(23,12),(73,12)] if not semi else [(22,11),(42,9),(70,10),(88,10)]):
        a+=P(tire,f'M{cx-r-1} 75a{r+1} {r+1} 0 0 1 {2*r+2} 0Z')
        a+=radial(cx,y,r-1)
    return a


@change(2990,2990,'Patrulla con carrocería bicolor, barra luminosa y placa en la puerta')
@change(2992,2992,'Taxi con rótulo, damero bajo la ventanilla y aletas redondeadas')
@change(2994,2994,'Turismo con parabrisas curvo, retrovisor y maletero corto')
@change(2996,2996,'Todoterreno con barras de techo, cristales escalonados y faldones')
@change(2997,2997,'Camioneta con caja abierta, cabina alta y suspensión elevada')
def carriage(i,k,a):
    pickup=i==2997
    suv=i==2996
    police=i==2990
    taxi=i==2992
    c={2990:'465978',2992:'FFB327',2994:'DB3448',2996:'337FD4',2997:'168489'}[i]
    low=shade(c,.36)
    a=D(tire,15,68,11)+D(tire,68,68,11)+B(tire,8,59,84,12,5)
    if suv:
        a+=P(slate,'M35 32V23Q35 19 40 19H79Q84 19 84 24V31H80V23H39V32Z')+B(silver,38,19,43,1.8,.8)
    if taxi:
        a+=P(deep,'M39 32L42 22Q43 20 46 20H58Q61 20 62 22L65 32Z')+B(gold,44,22,16,6,2)+B('FFF6B4',46,23,11,2,1)
    if police:a+=signal(52,29,.93)
    if pickup:
        a+=P(low,'M3 66L4 53Q5 47 17 45L27 29Q30 24 39 24H51Q56 24 56 31L57 43H96V66Z')
        a+=P(c,'M4 61L5 53Q6 48 19 46L29 31Q32 26 39 26H51Q54 26 54 31L55 47H94V61Z')
        a+=P(deep,'M17 46L28 30Q29 28 34 28H50Q52 28 52 31V45Z M57 42H95Q98 43 96 46H57Z')
        a+=P(glass,'M22 44L31 31H35L29 44Z M32 44L38 31H49V43Z')+P(shine,'M22 44L31 31H34L29 38Z M33 43L38 31H45Z')
        a+=B(low,55,47,2,16,1)+B(mix(c,snow,.52),60,48,31,2,1)+B(silver,44,49,6,2,1)
    else:
        if suv:
            a+=P(low,'M4 68Q1 56 8 50L19 47L29 31Q32 25 41 25H81Q89 25 91 33L96 54V68Z')
            a+=P(c,'M4 62Q3 51 20 49L31 32Q34 27 41 27H82Q88 27 89 35L94 51V64H29Z')
            a+=P(deep,'M20 48L31 32Q33 29 38 29H81Q86 29 86 34L88 46Z')
            a+=P(glass,'M25 46L35 32H40L33 46Z M36 46L43 32H56V45Z M59 32H72V44H59Z M75 32H83L85 44H75Z')
            a+=P(shine,'M25 46L35 32H39L33 39Z M37 45L43 32H52Z M59 42V32H68Z M75 38V32H81Z')
        else:
            a+=P(low,'M4 69Q0 56 10 51L19 48L31 34Q37 27 53 27Q69 27 76 35L86 46Q98 48 97 59L96 68Z')
            a+=P(c,'M4 63Q3 52 20 50L33 35Q39 29 53 29Q68 29 74 36L83 47Q96 48 96 59L95 64H26Z')
            a+=P(deep,'M20 49L33 35Q38 31 51 31Q66 31 72 37L80 47Z')
            a+=P(glass,'M25 47L36 35L43 34L34 47Z M37 47L46 34H55V46Z M58 34Q69 34 75 45L58 46Z')
            a+=P(shine,'M25 47L36 35L42 34L35 40Z M38 46L46 34H53Z M58 42V34L65 35Z')
        a+=P(frost if police else mix(c,snow,.18),'M32 50L68 49L62 65H38Z')
        a+=P(low,'M56 49V65L58 49Z')+B(deep,49,51,5,2,1)+B(deep,62,51,5,2,1)
        if taxi:
            for n in range(10):a+=B(tire,33+3*n,55+3*(n%2),3.12,3.12)
        if police:a+=star('EEA736',44,57,9,6,.58)+D(gold,44,57,3)
    a+=P(mix(c,snow,.64),'M6 54Q14 48 30 49L18 52Z')+P(low,'M35 62L64 61L63 65H36Z')
    a+=B(slate,27,66,48,4,1)+B(silver,36,66,28,1.6,.8)
    a+=P(deep,'M3 59L13 60L11 66H3Z')+B(metal,2,65,11,5,2)+B(metal,88,64,10,5,2)
    a+=P('FFF9BC','M5 57Q8 52 18 53L13 58Z')+B('FF5648',89,51 if not pickup else 49,7,6,2)
    a+=B(deep,31,44,8,6,2.7)+B(mix(c,snow,.38),32,44,6,3,1.4)
    for x in (24,76):
        r=14 if suv or pickup else 12
        a+=P(low,f'M{x-r-2} 69a{r+2} {r+2} 0 0 1 {2*r+4} 0Z')+P(tire,f'M{x-r-1} 69a{r+1} {r+1} 0 0 1 {2*r+2} 0Z')
        a+=radial(x,69,r-1)
    return a


@change(3001,3001,'Monoplaza con morro bajo, suspensión vista, alerones y piloto dentro del habitáculo')
def speed(i,k,a):
    c='E93342'
    a=D(tire,29,60,10)+D(tire,83,60,13)
    a+=P('9E2139','M6 62L69 52L80 41L91 41L79 65L56 73H7Z')+P(deep,'M4 71L69 67L91 58V65L63 75H5Z')
    a+=P(c,'M7 62L28 55L39 49Q41 44 47 44H56L63 33Q66 27 72 33L87 58L72 66L30 65L21 69H7Z')
    a+=P('FF9074','M8 62L45 48L57 47L44 51Z M62 40Q67 27 72 35L76 46L69 36Z')
    a+=B(tire,80,31,5,21,2)+P('A11D34','M73 25L97 23V39H87L82 31H73Z')+B(c,83,24,14,12,2)+B('FF736B',74,23,22,3,1)
    a+=P(tire,'M38 47L44 40H62L58 47Z')+D(gold,50,37,8)+P(deep,'M41 36L55 35L53 40L42 41Z')+B(shine,43,36,6,1.5,.75)
    a+=P('B21E36','M46 53Q49 49 55 49H69L64 63H45Z')+P(tire,'M47 54L55 52L53 61H46Z')
    a+=P(snow,'M33 53L44 52L42 55L36 62H32L39 55L33 56Z')+P(slate,'M15 66L31 57L31 60L21 66Z M57 68L76 60L76 63L63 68Z')
    a+=P(c,'M2 62H15L11 72H2Z')+B(snow,2,68,9,2,1)
    for x,y,r in [(24,68,12),(78,65,16)]:
        a+=D(tire,x,y,r)+hoop(slate,x,y,r-2,1.5)+D(deep,x,y,r*.54)+hoop(metal,x,y,r*.55,1.5)+D('DBE2E9',x,y,r*.25)+D(red,x,y,1.6)
    return a
@change(3003,3003,'Vespa con escudo moldeado, guardabarros, faro y sillín cosido')
def vespa(i,k,a):
    a=radial(19,72,14)+radial(78,72,14)
    a+=P(slate,'M16 70L30 57L35 60L22 75Z M20 42L24 40L38 64L34 68Z')+B(deep,63,70,30,7,3)
    a+=P('127183','M15 33L24 29L44 61Q48 65 54 62L58 48L85 47Q96 51 98 68Q97 72 92 72L37 70Q30 69 29 60Z')
    a+=P('21B6B7','M16 34L22 32L37 58Q41 66 48 67H57Q52 53 65 49H84Q94 53 96 65Q74 61 61 70L40 68Q34 68 33 60Z')
    a+=P(mint,'M18 34L20 34L33 57Z M59 59Q61 49 80 51Q65 52 59 59Z')
    a+=P(teal,'M4 66Q8 50 26 54Q31 54 36 61L34 64Q20 57 4 66Z')+P(mint,'M8 62Q17 52 32 59Q18 56 8 62Z')
    a+=B(deep,54,41,33,9,4)+B('70889E',57,42,26,2,1)+B(silver,40,67,23,3,1)
    a+=P(deep,'M22 29L32 16H35L26 32Z')+D(metal,34,16,5)+D(ice,34,15,3)
    a+=B(teal,12,26,17,11,5)+D(metal,14,31,7)+D('FFEEB3',13,31,5)+B(tire,23,30,14,4,2)
    a+=B(red,91,54,5,6,2)+B('326678',72,55,14,2,1)+B('326678',69,59,15,2,1)+B(silver,72,68,19,4,2)
    return a
@change(3006,3006,'Mototaxi con capota tensada, estribo, parabrisas inclinado y banco de pasajeros')
def rickshaw(i,k,a):
    a=radial(68,69,10)+B(deep,34,67,57,9,3)+P(teal,'M20 53L22 60H55L70 48H94V73H30Z')
    a+=P('24764D','M24 49L28 35H37L35 54L45 65H62L68 49L95 45V67H26Z')
    a+=P(deep,'M63 47L76 47V31H86V52L75 57L62 56Z')+B('975448',64,47,19,8,4)
    a+=P(gold,'M16 48L30 20L40 22L37 53L43 64L32 66Z M77 21L94 26L96 56H63L66 48H81Z')
    a+=P(deep,'M15 48L30 20L75 17L85 47H78L72 27H41L37 50Z')
    a+=P(glass,'M20 46L32 25L38 26L34 46Z')+P(shine,'M20 46L32 25H36L28 42Z')
    a+=P(tire,'M24 24Q26 13 53 12Q87 10 92 18Q95 22 96 45L83 44L76 27Q53 24 24 24Z')
    a+=P(slate,'M29 21Q34 11 76 15Q48 15 29 21Z')+P(metal,'M40 23L80 25L87 43L84 42L78 27L40 25Z')
    a+=P(slate,'M31 49L37 48L24 74H18Z')+P('32A86C','M16 47Q24 50 37 48L39 57L30 63H16Z M64 53H94V69H60Z')
    a+=B(silver,39,65,28,4,2)+B(tire,41,61,23,4,2)+B(metal,44,69,16,2,1)+B(red,91,49,5,8,2)
    a+=radial(19,75,12)+radial(77,74,13)
    a+=P('359F63','M4 71C6 52 32 51 35 71Q18 60 4 71Z')+P('8ADE86','M8 65Q18 53 31 64Q18 59 8 65')
    a+=D(deep,18,53,6)+D('FFE6AD',17,53,4)+B('FFDA66',70,55,15,2,1)
    return a

# All emblems are drawn on the unbent field. ClothPen applies a shared
# deformation to the field, relief, cutouts and the emblem in the font.
au='FFD045'
az='1850AC'
ver='009457'
rouge='E52740'
noir='171924'
ochre='A66729'
brass='E2A12F'
pine='00663E'
@change(3719,3719,'Angola · medio engranaje abierto, dientes regulares, estrella y machete')
def angola(i,k,a):
    z=a[:3]+P(au,'M50 33A17 17 0 1 1 39 63L42 60A13 13 0 1 0 50 37Z')
    for j in range(10):z+=T(B(au,48,30,4,4),angle=9+22*j)
    z+=star(au,46,43,6,5,.42)
    z+=P(noir,'M46 51L69 63L66 68Z')+P(au,'M32 43Q33 49 40 52L57 61L60 57Z M60 58L68 62Q71 64 68 66L58 61Z')
    return z+D(noir,66,63.4,.74)
@change(3834,3834,'Camboya · Angkor Wat con galería escalonada, vanos y tres torres en campo rojo')
def temple(i,k,a):
    z=a[:5]
    z+=P(snow,'M25 62H75V64H25Z M28 59H72V61H28Z M30 53H70V58H30Z M31 52L34 50H66L69 52Z')
    for x,s in [(38,.67),(62,.67),(50,1)]:
        z+=T(P(snow,'M44 58V50L46 48L45 47L47 45L46 44L48 42L47 41L50 35L53 41L52 42L54 44L53 45L55 47L54 48L56 50V58Z')+P(rouge,'M48 58V51L50 49L52 51V58Z M48 46L50 42L52 46Z'),x,58-8*s,s)
    for x in (31,34,41,43,56,58,65,68):z+=B(rouge,x,54,1,4)
    return z+B(snow,47,56,6,6)+B(rouge,48,57,4,.9)+B(rouge,48,59,4,.9)
@change(3930,3930,'Esuatini · escudo de piel, ataduras, dos lanzas y borlas de plumas')
def nguni(i,k,a):
    z=a[:4]+B(au,10,49,80,2,1)
    for y in (44,55):z+=B(au,18,y,57,1.3)+T(P(frost,'M46 48L57 50L46 52Z'),78,y+.6)
    z+=P(snow,'M22 50Q48 23 78 50Q49 77 22 50Z')+P(noir,'M22 50Q37 35 50 37L52 40L49 43L53 48L49 53L51 56L47 58L49 63Q37 64 22 50Z')
    for x in range(36,65,4):
        for y in [46,51]:z+=B(snow if x<50 else noir,x,y,1.65,3.8,.7)
    for x,y,s in [(15,50,1),(83,50,1),(40,43,.67),(59,58,.68)]:
        z+=T(P('152E68','M44 57Q45 43 50 42Q56 42 57 56L54 54L53 57L50 55L47 58L47 54Z')+P('5397D6','M46 53Q48 41 52 45L50 46Z M51 49L54 52L53 47Z')+B(rouge,48,42,5,2,1),x,y,s)
    return z

@change(3874,3874,'México · serpiente, pico y ala del águila sobre nopal, laurel y encina')
def mexico(i,k,a):
    z=a[:4]
    # The olive and oak sprays frame the cactus without crossing the beak.
    z+=both(P(pine,'M35 51Q39 63 51 63V64Q38 64 35 51Z M39 59Q35 59 35 55Q38 55 39 59 M42 62Q38 63 37 60Q40 59 42 62 M45 63Q44 59 41 58Q41 61 45 63 M48 64Q44 66 41 64Z'))
    z+=P(az,'M43 60Q47 58 50 59Q54 58 57 60L50 62Z')+B(rouge,48,58,5,3,1)
    z+=P(ver,'M49 59L44 56Q38 57 40 53Q41 51 45 55L49 56Q47 51 51 52L52 56L55 54Q59 51 60 54Q59 57 56 56L51 59Z')
    z+=P('61352B','M46 41Q48 40 52 43Q51 38 47 35Q60 36 62 45L64 53L60 50L62 54L57 52L56 54L52 52L49 54L46 50L47 45L43 44Z')
    z+=P('A45B2C','M49 36Q59 38 61 45L62 50L57 44L59 50L55 47L56 51L51 47L52 51Q47 49 49 44L45 43L48 41L53 44Z')
    z+=P('DF9850','M52 38Q58 40 60 45L55 41L57 45Z M47 42L49 42L52 45Z M47 46L51 52L47 50Z')
    z+=P(brass,'M47 43L44 46L43 45L42 48L42 44Z M45 49L48 50L44 51L43 53L43 50Z M49 53L52 52L53 54L55 55L50 55Z')
    z+=P(pine,'M45 51Q40 54 39 50C38 47 43 46 41 44Q37 41 36 48Q34 43 38 42C42 40 46 44 42 48Q38 52 45 49Z')
    return z+D(noir,46.6,42.6,.7)+B(rouge,50,63,2,2)
@change(3780,3780,'Egipto · águila de Saladino con alas escalonadas, cabeza de perfil y cartela')
def salah(i,k,a):
    z=a[:4]+both(P(ochre,'M49 46L41 43V58L47 54L50 58V46Z')+P(brass,'M42 45L48 47L47 53L42 56Z')+P(ochre,'M43 46L44 46V54L43 55Z M45 47H46V53L45 54Z'))
    z+=P(ochre,'M50 48L48 44L45 43L48 40L51 41L53 48Z M45 56Q50 58 55 56V59H45Z')+D(noir,48.6,42,.7)
    z+=P(snow,'M47 46H53V51L50 54L47 51Z')+P(rouge,'M47 46H49V53L47 51Z')+P(noir,'M51 46H53V51L51 53Z')
    return z


@change(3856,3856,'Moldavia · alas emplumadas y cola abierta detrás del blasón del uro')
def moldova(i,k,a):
    wing=P('783E29','M49 44Q43 44 36 37Q35 45 37 52L38 50L39 55L40 53L41 58L43 56L41 61L46 58L44 62L50 65Z')
    wing+=P('BD743E','M37 40L38 48L39 43L41 53L41 45L44 53L45 44Z M45 60L47 58L48 62Z')
    return a[:4]+both(wing)+P('783E29','M45 37Q49 32 52 37L53 42H47L49 39Z')+a[6:16]+P(pine,'M36 55Q32 56 31 52Q34 51 36 55 M38 58Q34 59 33 56L38 58 M38 57L37 51Q41 52 38 57Z')+a[17:]
@change(3857,3857,'Montenegro · águila bicéfala con doble perfil y plumas en abanico')
def montenegro(i,k,a):
    w=P(au,'M51 53L49 44Q47 39 44 37Q41 34 36 37L37 34L42 33Q48 32 50 38V54Z M48 45Q39 44 33 34Q31 38 23 43L30 41Q28 45 21 47Q26 48 30 46Q27 50 22 51Q26 52 31 50L26 55L32 54L29 59L36 56L33 61L41 57L38 63L45 60L40 67L36 65L31 68L38 69L42 70L47 64L50 66V47Z')
    w+=P(ochre,'M31 49Q36 47 37 42Q37 49 31 49 M32 53Q38 50 39 44Q41 51 32 53 M36 56L42 47L42 52Z')
    w+=D(noir,41,34.8,.85)+P(au,'M45 61L41 71L46 70L44 74L50 72V60Z')
    return a[:3]+both(w)+a[10:]+P(au,'M30 66L41 61L45 62L39 65L32 67L29 65L26 67L26 64Z M57 61L70 65L69 69L64 66L61 67Z')
@change(3959,3959,'Islas Vírgenes de EE. UU. · águila con plumas curvas, pico y sujeción de las flechas')
def usvi(i,k,a):
    w=P('D29527','M49 42Q36 39 23 26Q22 31 27 36L21 33Q23 39 29 41L23 40Q26 45 32 46L26 47L35 51L30 52L39 55L33 60L31 58L30 61L34 64L43 59L36 69L46 66L50 71Z')
    w+=P(au,'M46 42Q31 37 25 31Q29 38 36 40L26 37L36 44L28 42L38 48L32 47L41 53L38 54L44 57L40 66L47 63L50 68V41Z')
    return a[:2]+both(w)+P(brass,'M47 41L45 34L39 34L41 31L46 29Q54 28 57 42Z')+D(noir,46,32,1)+a[6:]
@change(3778,3778,'Ecuador · alas desplegadas del cóndor, cuello blanco y perfil sobre los Andes')
def condor(i,k,a):
    w=P(noir,'M50 37Q41 27 27 29L34 32L29 32L38 36L33 36L43 39L40 40L48 42H50Z')
    w+=P('586380','M32 30Q41 30 46 36Z M37 34L44 36L46 39Z')
    return a[:23]+both(w)+P(noir,'M48 38L47 33L43 31Q50 27 53 37Z')+P(snow,'M46 35L53 34L52 37L48 38Z')+D(rouge,48,31,1)+a[25:]
@change(3955,3955,'Vaticano · paletones vaciados, triple corona, cordón y anillas de llaves')
def pontifical(i,k,a):
    z=a[:3]+T(a[3:15],50,51,.93)+a[15:]
    z+=P(rouge,'M59 60Q73 67 86 60L86 62Q73 69 59 62Z M71 57L69 71H67L70 56Z M75 57L77 71H79L76 56Z')
    z+=P(ochre,'M65 39L73 41L81 39L80 41L73 43L66 41Z M65 44L73 46L81 44L80 46L73 48L66 46Z')
    z+=P('FFFADE','M68 35Q73 30 78 35L73 37Z')
    return z+D(au,73,41,1.3)+D(au,73,46,1.3)+D(rouge,73,54,2.4)
@change(3921,3921,'San Marino · corona dentro de la tela, almenas, plumas y cinta inferior')
def towers(i,k,a):
    z=a[:16]
    for x,y in [(42,55),(50,52),(58,55)]:
        z+=T(P('62829A','M46 56V46H54V56Z')+P(snow,'M47 56V48L46 47V44H48V46H49V44H51V46H52V44H54V47L53 48V56Z M50 45Q46 40 52 38Q55 40 51 42L53 42Z')+B(deep,49,50,2,6,1),x,y-6)
    return z+T(a[28:46],50,44,.69)+P(snow,'M31 65Q50 73 69 65L67 70Q50 77 33 70Z')
@change(3882,3882,'Nicaragua · arcoíris y cinco volcanes entre dos mares en el triángulo')
@change(3927,3927,'El Salvador · pabellones en aspa, laurel y relieve de los cinco volcanes')
def isthmus(i,k,a):
    z=a[:4]
    if i==3882:z+=hoop(ochre,50,50,10,.88)
    else:z+=T(a[4:8]+a[14:],50,49,.92)
    b=P('C78F30','M41 56L50 41L59 56Z')+P(shine,'M43 55L50 43L57 55Z')
    b+=P(rouge,'M47 48Q50 43 53 48Q50 46 47 48Z M49 50Q49 47 52 49L51 50Z')
    b+=P(az,'M43 55L44 53H56L57 55Z')+P(pine,'M44 54L45 51L47 53L48 50L49 52L50 50L51 52L52 50L53 52L55 51L56 54Z')
    return z+T(b,50,50,1 if i==3927 else .86)


@change(1985,2002,'Natación · recobro de crol con codo alto, muñeca relajada y salpicaduras')
def swim(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=a[-11][0]
    z=P(b,'M34 42C45 33 46 26 54 24C66 12 70 14 74 21Q78 25 80 28L88 39Q95 43 94 52Q94 55 91 52Q91 56 88 53L85 48Q82 51 81 47L80 41L72 35Q66 27 61 36Q52 47 48 48Q37 55 34 42Z')
    z+=P(c,'M35 41C42 35 48 26 55 25Q67 12 73 22Q77 26 79 29L87 40Q93 43 93 51L89 46L90 52L85 45Q83 43 83 48Q81 47 82 41L71 31Q66 24 60 33Q52 42 46 45Q37 52 35 41Z')
    z+=P(l,'M39 39Q49 28 56 27Q66 16 70 21Q67 19 58 29L48 34Z')
    z+=P('7AE0FC','M72 16Q84 18 88 29Q81 20 72 16Z')+D(shine,85,21,2.1)+D('4EC5EF',91,31,1.8)
    return a[:-12]+z+a[-9:]
@change(2003,2020,'Baloncesto · dedos siguiendo el balón, rodilla en flexión y apoyo lateral')
def hoops(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=a[9][0];col=a[3][0]
    z=P('344465','M32 54L56 49L79 73L89 86L80 89L56 70L47 67L36 74L28 89L17 87Q19 79 27 68L38 60Z')
    z+=P('617D9C','M19 84Q28 67 38 63L47 65L32 72L24 85Z M54 60L60 57L79 78L68 71Z')
    z+=P(deep,'M35 53L56 48L68 62L55 70L48 66L39 73L29 64Z')+P(col,'M30 63L37 70L39 69L32 61Z M55 68L66 60L68 62L56 70Z')
    z+=shoe(20,90,.42,-5,col)+shoe(86,90,.4,7,col,True)
    z+=P(b,'M39 35Q36 29 32 32Q28 34 25 42Q20 45 15 53L20 58Q27 54 32 49L40 41Z M53 32Q59 26 67 34L78 45L91 50Q99 51 97 55L94 56Q94 60 89 58L75 54Q72 53 65 46L57 43Z')
    z+=P(c,'M37 36Q32 29 27 44Q21 47 17 53L20 56L30 48L37 40Z M57 32Q63 29 68 37L78 47L90 51L96 54L90 53L92 56L89 56L75 52Q62 39 58 41Z')
    z+=a[10:-1]
    z+=P(e,'M10 61Q10 55 16 52L20 51L28 55Q30 58 27 59L22 57L23 62Q22 65 20 63L17 59L14 63Q12 65 12 62Q9 64 10 61Z')
    z+=P(c,'M11 61Q12 54 17 52L19 51L27 56Q29 58 26 57L20 55L22 62L18 57H16L13 62L14 57Z')
    return z+P(l,'M12 58Q15 52 19 53L21 54L16 55Z')
@change(2189,2206,'Balonmano · balón agarrado desde fuera, rodilla de impulso y pie en suspensión')
def throw(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=a[9][0];col=a[3][0]
    z=P('354665','M34 57L53 50L69 73Q76 67 83 65L88 72Q78 83 70 86Q65 87 59 81L46 70L32 76L19 92L10 88Q15 76 25 66Z')
    z+=P('587294','M16 84L25 69L38 62L43 66L29 72Z M53 65L68 77L81 69L70 82Q66 83 53 65Z')
    z+=P(deep,'M29 56L52 48L64 63L51 72L45 68L36 73L26 62Z')+P(col,'M28 61L37 70L35 72L26 62Z M51 70L62 62L63 64L52 72Z')
    z+=shoe(12,89,.414,15,col)+shoe(86,67,.4,66,col)
    z+=P(b,'M31 40L23 46Q19 36 13 34L8 30Q4 28 5 35Q0 34 1 38Q3 45 11 46L18 56Q21 60 29 56L38 50Z M57 34L69 36Q69 26 74 21L83 16L89 18Q87 26 82 29L79 46Q77 52 70 50L56 47Z')
    z+=P(c,'M31 41L23 48L14 37Q8 35 7 31L8 39L3 36Q4 41 12 44L20 55Q22 59 35 49Z M60 35L71 38Q70 29 76 22L83 22L77 46Q76 50 62 45Z')
    z+=a[11:16]+P(e,'M80 24L85 17Q88 14 92 14Q95 21 82 28L77 27Q73 25 74 20L76 18Z')
    z+=P(c,'M74 24L76 19L78 24Q85 24 88 17L92 15Q92 20 86 22Q89 22 87 24L81 27H75Z')
    return z+a[16:]
@change(2207,2224,'Malabares · palmas cóncavas bajo las bolas, codos y apoyo de los pies')
def juggling(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=a[1][0];col=a[5][0]
    z=P(b,'M37 62L26 72Q20 75 17 65L10 52Q4 49 3 42Q3 36 7 39Q7 36 10 40L12 44Q18 38 17 46L16 50L24 59L32 53Z')
    z+=P(c,'M35 61L26 69Q22 72 19 65L12 51Q5 47 5 40Q7 43 9 44L8 40L12 46Q18 41 14 50L24 62L32 55Z')
    z+=P(l,'M14 52L23 63L23 66Z M6 43L12 47L9 47Z')
    z+=P('34425E','M50 70L37 67Q32 73 31 88L41 89L45 81L50 80Z')+P('55749A','M34 86L37 74L44 77L38 81Z')+shoe(32,90,.42,0,col)
    return both(z)+a[14:]


@change(1931,1948,'Golf · palo alineado con la bola, manos cruzadas en el grip, pantalón y suelas')
def golf(i,k,a):
    e,b,m,c,l,w=ramps[skin(k)];c=a[27][0];col=a[17][0]
    z=P('344665','M47 54L62 52Q64 61 72 69Q77 75 81 88L70 90L61 75L47 67Z')
    z+=P('527093','M59 60Q67 70 70 71L76 85Q71 77 66 75Z')
    z+=P('496387','M43 57L62 53Q63 62 47 73Q45 83 42 91L29 90Q31 75 34 69Z')
    z+=P('7293B5','M32 84Q35 65 47 61L54 61L39 72Z')+shoe(35,90,.43,0,col)+shoe(79,89,.45,8,col,True)
    z+=a[17:22]+P(b,'M35 32Q24 38 26 48L29 56L38 53L35 46L42 38Z')+P(c,'M34 34Q25 41 28 48L31 54L35 53L33 45L40 38Z')
    z+=P(b,'M50 35L44 45L33 51L36 59Q57 55 58 38Z')+P(c,'M52 35L46 46L34 52L37 57L49 51Q54 48 56 39Z')
    z+=a[32:-15]+P(slate,'M35 51L37 52L12 87L9 87Z')+P(tire,'M35 47L39 50L29 64L25 61Z')
    z+=P(b,'M31 49Q41 44 43 52Q42 57 37 58L30 53Z')+P(c,'M32 50Q39 46 41 52L38 56L31 52Z')
    z+=P(metal,'M26 53Q30 49 34 53L38 57L34 63Q24 63 26 53Z')+P(ice,'M27 54Q31 50 36 57L34 59L29 56L33 61Q26 61 27 54Z')
    z+=P(deep,'M10 84Q6 84 4 89L5 92H15L16 88Z')+B(silver,6,87,9,2,1)+D(slate,21,89,5)+D(snow,21,88,4)
    return z+P('207658','M3 94Q44 91 96 94L91 97H8Z')
@change(1785,1790,'Bailaora con falda de volantes, manos en giro, zapato y tacón a la vista')
@change(1791,1796,'Baile disco con índice en alto, manga doblada y piernas en contrapeso')
def rhythm(i,k,a):
    flam=i<1791
    e,b,m,c,l,w=ramps[skin(k)];c=a[5][0]
    if flam:
        z=P(b,'M34 60L47 67L36 85L37 94L29 95L28 84Z M52 66L61 56L83 75L79 81L63 70Z')
        z+=P(c,'M35 69L42 70L34 85L35 92H31L30 84Z M63 61L81 75L78 78L60 66Z')
        z+=P('912341','M28 86Q30 92 36 89L37 97H35L34 94Q28 99 19 96Q17 94 22 93Z M75 75L81 72L88 80L86 81L83 79Q83 87 78 87Z')
        z+=P('841D46','M12 72Q24 69 37 53L60 51Q77 62 94 72Q89 79 82 75Q74 73 70 78Q64 86 55 80Q49 87 41 83Q31 91 24 83Q18 82 12 72Z')
    else:
        z=P('334165','M36 55L61 53Q64 64 68 67L83 63L87 74Q68 83 63 80Q58 79 50 70L40 80L34 93L21 89Q24 77 30 71Z')
        z+=P('596A96','M26 86L31 74L39 66L47 66L36 76Z M57 61L67 71L81 67L67 76Z')
        z+=shoe(24,92,.42,0,'475A89')+shoe(87,71,.39,55,'475A89',True)
    z+=a[1:2]
    z+=P(b,'M40 37Q37 28 29 36L22 43L17 37L15 31Q13 28 12 34L8 30Q4 28 5 34Q5 40 11 42L16 53Q19 60 26 56L38 47Z M59 30Q70 23 75 16L74 10Q75 7 78 11L82 3Q86 1 85 6L83 12Q88 8 89 13Q89 18 82 21Q78 34 65 38Z')
    z+=P(c,'M34 35L22 46L15 38L13 34L12 37L6 32Q6 38 13 41L18 53Q21 59 32 46Z M61 31L76 17L76 11L79 14L84 4L82 13L87 12Q87 18 81 19Q75 32 62 36Z')
    z+=P(l,'M23 48L31 40L23 51Z M68 29L78 18Q76 26 68 29Z')
    if not flam:
        return z+P('7451CC','M30 35L18 47L25 56L36 45Z M61 28L73 20L79 29L64 40Z')+a[8:11]+B('6241B9',36,57,25,4,2)+B(au,46,57,6,4,1)+a[12:]
    z+=P('EC3455','M26 38Q33 29 46 31L63 26Q71 23 70 36L57 43L59 49C64 57 86 54 94 72Q82 68 78 72Q72 78 62 74Q55 82 47 78Q35 89 28 79Q21 82 10 73Q40 64 37 45L32 47Z')
    z+=P('FF8B8C','M34 36Q43 30 60 34L38 42Z M40 54Q40 69 16 73Q33 73 44 59Z M54 51Q60 62 79 62Q64 57 54 51Z M49 55Q48 69 42 77Q54 74 49 55Z')
    z+=P('B91B4D','M37 45Q48 48 59 43L60 49Q50 54 38 51Z M58 56Q61 67 72 72Q63 69 58 56Z M43 60Q39 73 26 76Q43 74 43 60Z')
    return z+a[12:]+D('DE2442',32,12,4)+D('FF736B',31,11,2)


@change(2972,2972,'Locomotora de vapor con bielas, apartavacas, caldera y humo unido a la chimenea')
def locomotive(i,k,a):
    z=P(metal,'M24 31C31 15 33 12 47 15C53 7 59 12 63 8C77 4 82 20 70 20C59 25 57 19 50 22Q29 19 24 33Z')
    z+=P(silver,'M25 30Q30 12 45 15Q49 6 59 10Q66 1 77 9Q64 6 62 15Q54 11 47 17Q32 17 25 29Z')
    z+=P('A11D3B','M6 67L14 64L24 75L18 89H1L8 78Z')+P('E63946','M3 87L10 73L12 78L8 87H10L14 79L17 82L14 87Z')
    z+=B(tire,11,61,83,13,3)+B('AC253B',58,29,34,40,4)+B('F04441',61,30,30,30,2)
    z+=P(deep,'M55 32Q53 25 62 25H90Q97 25 96 32Z')+B('FFAF39',59,32,34,3,1)
    z+=B('FFE1A8',65,38,21,17,3)+B(tire,67,40,17,13,2)+P(glass,'M69 42H82V51H69Z')+P(shine,'M69 42H79L69 50Z')
    z+=B(tire,38,40,14,16,6)+B(brass,37,44,16,4,2)
    z+=P(tire,'M20 53L19 39L15 34V30H34V34L30 39L29 53Z')+B(gold,15,29,19,4,1)+B(slate,22,38,3,11,1)
    z+=B(tire,11,47,51,21,9)+B('475573',15,49,44,7,3)
    for x in (29,53):z+=B(brass,x,47,4,21,1)+B(gold,x,47,3,15,1)
    z+=D(deep,14,57,10,11)+D(slate,13,57,7,9)+D(tire,12,57,5,7)+D(gold,11,47,5)+D('FFF6B5',10,46,3)
    z+=B('CB293F',6,65,91,6,2)+B('FF856A',7,65,88,2,1)
    for x,y,r in [(21,81,9),(45,78,13),(76,78,13)]:
        z+=radial(x,y,r)+hoop(red,x,y,r-2,1.8)
    return z+B(tire,20,78,62,5,2)+B(silver,20,78,62,3,1.5)+D(metal,45,79,3)+D(metal,76,79,3)
@change(2974,2974,'Alta velocidad con morro aerodinámico y ventanillas en perspectiva')
@change(2975,2975,'Tren bala con carenado prolongado y faros embutidos')
@change(2978,2978,'Tren ligero con pantógrafo, puerta de doble hoja y parabrisas curvo')
@change(2981,2981,'Monorraíl con cabina panorámica y viga elevada')
def rail(i,k,a):
    mono=i==2981
    bullet=i==2975
    tram=i==2978
    c='E5445D' if mono else 'F5AA27' if bullet else '189EA3' if tram else '3570C6'
    z=B(deep,3,69,95,6,2)+B(metal,3,68,95,3,1)
    if mono:
        z+=B(slate,66,72,17,17,1)+B(metal,67,75,11,14,1)+B(silver,3,65,95,5,1)
    else:z+=D(tire,54,64,7)+D(tire,75,64,7)+D(slate,54,64,4)+D(slate,75,64,4)
    if tram:
        z+=P(slate,'M55 33L77 20L58 14H69L84 19L65 32Z')+B(deep,53,13,33,3,1)+B(tire,48,30,23,4,1)
    z+=P('8099B7','M4 57C5 51 24 37 38 29Q49 23 71 23H96V65L25 66Q6 65 4 57Z')
    if tram:
        # Keep the collector clear of the roof and the raised pantograph.
        z=z[:-1]+B(metal,43,23,53,4,2)
    if bullet:z=z[:-1]
    z+=P(frost,'M4 56C7 46 28 31 44 27Q53 24 96 25V55L9 62Q3 61 4 56Z' if not bullet else 'M3 59C8 50 22 51 33 39Q48 23 64 25H96V57L9 63Q1 63 3 59Z')
    z+=P('AFBBCF','M8 62Q51 56 96 53V64H31Z')+P(deep,'M12 63Q59 63 96 60V67H26Z')
    z+=P(c,'M7 58Q36 52 96 47V54Q22 57 7 61Z')
    if bullet:
        z+=P('235487','M3 59Q6 54 16 53L11 62H4Z M36 39Q46 27 59 27L55 38Z')+P(shine,'M42 36L50 30L55 29L48 35Z')
        z+=B(snow,21,52,10,2,1)
    elif tram:
        z+=P(tire,'M8 50Q24 31 43 29L33 48Z')+P(glass,'M14 47Q26 34 39 31L31 45Z')+P(shine,'M20 43L36 33L28 42Z')
        z+=P(deep,'M42 60V33Q42 29 46 29H59Q62 29 62 33V59Z')+B(glass,44,32,6,17,1)+B(glass,53,32,6,17,1)+B(silver,43,56,17,2,1)
    else:
        z+=P(deep,'M14 46Q30 30 55 27L52 41Z')+P(glass,'M21 43Q33 32 52 29L50 38Z')+P(shine,'M23 42Q37 33 43 33L36 40Z')
    if mono:z+=P(tire,'M37 31Q51 26 96 27V43L31 44Z')+P(glass,'M37 33Q55 29 96 30V39L36 41Z')+B(deep,51,29,2.4,13)+B(deep,72,29,2.4,13)
    else:
        for x in ([66,81] if tram else [59,72,85]):
            z+=B(deep,x,30,11,13,2)+B(glass,x+1.5,31.5,8,7,1)+T(P(shine,'M47 48H53L47 53Z'),x+5,34)
    if not bullet:z+=P(deep,'M8 52Q14 49 24 49L20 53L10 55Z')+P('FFF8CD','M10 52L21 50L18 52L11 54Z')
    return z

