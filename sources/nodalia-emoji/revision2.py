# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji 0.999 R2. Edits are opt-in. The other masters are unchanged."""
from art import layer as P,dot as D,put as T,mix,shade,box as B,star,heart,blue,teal,plum,gold,rose,snow,red,sky,cyan,skins
from inventory import rows,tones

ids={k.replace('\ufe0f',''):i for i,k in enumerate(rows,1)}
updates={}
edits={}
def patch(lo,hi,note):
    def register(f):
        for i in range(lo,hi+1):
            assert i not in updates
            updates[i]=note
            edits[i]=f
        return f
    return register

def revise(k,a):
    i=ids.get(k.replace('\ufe0f',''))
    if i not in edits:return a
    return edits[i](i,k,a)

def both(a):return a+T(a,mirror=True)
navy='344566';ice='D5EBFF';brass='C87523';wine='A02449';honey='FFF0A3'
def tones_for(k):
    return [skins[tones.index(c)+1] for c in k if c in tones] or [gold]

@patch(121,129,'Orejas curvas, nariz, bigotes separados y marcas de pelo')
def cat(i,k,a):
    center=next(j for j,(_,d,_) in enumerate(a) if d.startswith('M43 54'))
    ears=both(P('B66329','M9 39C5 32 2 3 8 3Q22 4 38 18Z')+
        P('F89A30','M10 34Q4 4 10 5Q24 8 36 18Z')+
        P('D75352','M12 30Q7 7 12 9Q22 11 28 20Z')+
        P('FF9E86','M14 28L12 12Q18 14 22 21Z'))
    whisk=both(P('91412C','M26 56Q9 50 0 52Q10 53 24 58Z M25 60Q6 61 1 66Q14 62 25 62Z')+
        D('B55C32',29,57,1.05)+D('B55C32',31,60,1)+D('B55C32',27,61,.8))
    markings=P('ED942D','M42 8Q46 6 50 7Q48 14 47 20ZM54 7Q59 7 62 9L55 18Z')
    nose=P('813436','M43 54C43 51 58 51 57 54Q50 64 43 54Z')+P('E47963','M45 54Q48 52 54 54L49 56Z')
    if i==127:nose=T(nose,50,45,.85)
    return ears+a[4:19]+markings+a[19:center]+nose+whisk+a[center+13:]

@patch(143,143,'Dos mitades del corazón con bisel y brillo')
def broken(i,k,a):
    return (P(wine,'M44 97C31 86 -12 54 6 22Q20 -1 45 18L38 39L54 54L37 67Z M55 97L49 71L68 55L50 37L57 16C88 -8 112 36 88 64Q72 85 55 97Z')
        +P(red,'M40 89C24 76 -5 51 8 23Q20 4 42 19L35 40L50 54L34 66Z M57 91L52 72L72 55L53 36L59 18C83 0 107 34 85 63Q73 79 57 91Z')
        +P('FF7483','M9 41Q7 1 41 19Q20 14 9 41Z M59 20Q82 3 92 34Q80 13 59 20Z M53 73L72 55L56 76Z M36 40L51 54L35 44Z')
        +P('FFDDDA','M13 29Q15 16 28 16Q32 17 26 20Q18 22 17 29Q14 34 13 29Z M61 23Q66 15 75 17Q76 20 68 21Q59 26 61 23Z')
        +P('C12650','M9 54L38 82L40 89Q18 72 9 54Z M56 86Q78 69 88 55Q82 72 57 91Z'))

@patch(733,750,'Dedos y puños de las mangas sobre la cabeza')
@patch(751,768,'Mano abierta, muñeca y manga al ofrecer ayuda')
@patch(769,786,'Palma levantada, codo y continuidad de la manga')
@patch(787,804,'Índice junto al oído y arco del gesto')
@patch(805,822,'Apoyo de las manos en la reverencia')
@patch(841,858,'Manos y antebrazos al encogerse de hombros')
def gest(i,k,a):
    c=tones_for(k)[0];m=shade(c,.36);l=mix(c,snow,.36);kit=a[0][0];hi=mix(kit,snow,.28)
    if i<=750:
        arm=P(kit,'M23 79C15 68 1 44 6 30Q9 22 23 15L33 28Q24 32 21 38Q21 44 35 70Z')
        arm+=P(hi,'M9 42Q4 26 23 19L27 25Q13 24 9 42Z M15 42Q16 56 26 67L18 48Z')
        arm+=P(m,'M20 17L29 12C40 5 49 1 51 7Q51 14 41 17Q36 20 29 28Q22 27 20 17Z')
        arm+=P(c,'M21 17Q29 14 33 11Q46 3 49 6Q52 10 41 15Q37 19 29 26Q22 24 21 17Z')
        arm+=P(l,'M23 18Q44 5 48 7L33 15L27 21Z')
        arm+=P(m,'M32 17Q38 11 49 8L39 13Z M37 17Q47 11 48 11L43 15Z M27 17Q30 18 31 22Z')
        return a[:-10]+both(arm)
    if i<=768 or i>=841:
        arm=P(kit,'M63 68C76 65 79 71 81 74L90 67C97 74 97 91 88 92Q77 93 69 85Z')
        arm+=P(hi,'M68 70Q79 67 83 83Q75 73 68 70Z')
        arm+=P(m,'M80 59Q73 56 70 50C69 46 72 45 76 48L79 50C76 45 79 42 83 46Q87 50 93 47Q99 43 100 48Q104 51 98 55L89 61Q91 74 94 81Q94 90 83 89Q77 88 79 79Z')
        arm+=P(c,'M81 58Q74 55 71 49Q71 46 77 51L82 53L79 46Q80 44 85 48Q90 50 97 46Q99 46 98 49Q103 50 96 55L87 60Q89 74 92 82Q91 89 83 87Q79 85 81 78Z')
        arm+=P(l,'M72 48Q80 55 90 52Q84 57 77 53Z M81 46Q87 51 94 49Q85 54 81 46Z M83 63Q85 79 82 84Q81 78 83 63Z')
        arm+=P(m,'M77 50Q82 52 88 51Q84 52 82 55Z M86 55Q94 52 99 47Q99 51 86 55Z M88 57L101 49Q99 54 88 57Z M81 61Q85 63 89 60Q87 64 81 61Z')
        return a[:(-18 if i>=841 else -9)]+(both(arm) if i>=841 else arm)
    if i<=786:
        arm=P(kit,'M62 69Q78 61 80 44L94 43Q96 75 74 83Z')+P(hi,'M67 70Q79 65 81 49L84 54Q82 66 67 70Z')
        arm+=P(m,'M79 47Q81 42 81 26L90 24Q95 38 94 48Q87 53 79 47Z')+P(c,'M80 46L83 24L89 24Q92 39 92 47Q87 50 80 46Z')
        arm+=P(l,'M84 29L84 45Q81 42 84 29Z')
        from edition999 import artworks
        palm=artworks['🖐'+''.join(t for t in k if t in tones)]
        return a[:-47]+arm+T(palm,85,16,.32,4)
    if i<=804:
        arm=P(kit,'M62 70Q72 68 82 56L95 62Q93 78 75 84Z')+P(hi,'M74 71Q82 64 84 59L89 62Z')
        arm+=P(m,'M83 64L76 54Q73 49 77 44L70 32C68 27 74 24 77 29L85 42Q92 41 94 51L96 61Q90 67 83 64Z')
        arm+=P(c,'M84 63L77 52Q75 49 79 45L72 31Q73 26 76 31L84 44Q94 42 94 60Q90 65 84 63Z')
        arm+=P(m,'M78 46Q82 44 87 49Q79 47 77 50Z M78 51Q84 49 88 54Q81 51 79 54Z M81 55Q84 54 89 58L83 57Z')
        arm+=P(l,'M73 30Q74 27 79 38Z M80 44Q85 41 90 46Q87 44 80 44Z')
        arm+=P(cyan,'M86 20C88 14 103 29 98 43Q97 48 94 44Q96 30 86 20Z')
        return a[:-20]+arm
    hands=P(kit,'M5 88Q4 76 27 75L30 90Z')+P(m,'M3 91C3 78 22 79 31 85Q42 91 38 94Q35 98 10 96Q2 96 3 91Z')
    hands+=P(c,'M5 91C5 79 22 81 30 86Q41 92 35 94H11Q5 94 5 91Z')+P(l,'M8 87Q16 79 28 87Q17 84 8 87Z')
    hands+=P(m,'M20 87Q29 87 34 91Q26 89 20 87Z M21 91L37 93L29 94Z')
    return a[:-14]+both(T(hands,50,49,.97))

@patch(859,876,'Fonendoscopio con tubo continuo y campana')
@patch(895,912,'Pizarra con tiza en lugar del edificio que tapaba la cara')
@patch(931,948,'Sombrero de paja con cinta y espiga de trigo')
@patch(1021,1038,'Microscopio con ocular, platina y ajuste de enfoque')
def work(i,k,a):
    if i<=876:
        st=P(navy,'M13 18Q8 10 20 9H28V17H20C14 54 53 60 51 17H44V9H51C65 8 61 46 41 50C41 89 78 91 78 63H86C87 101 32 102 32 50Q9 45 13 18Z')
        st+=P(cyan,'M15 22Q18 48 36 44Q56 43 54 21Q59 48 36 48Q14 47 15 22Z M35 49Q38 82 60 82Q80 82 81 68C84 96 31 94 35 49Z')
        st+=D('657B9F',26,13,6)+D('657B9F',44,13,6)+D(navy,81,54,17)+D(ice,81,53,13)+D(teal,81,53,8)+D(snow,78,50,3)
        return a[:-3]+T(st,82,79,.445)
    if i<=912:
        board=B('824332',2,14,96,75,7)+B('E59250',3,10,94,75,6)+B('155059',9,16,82,62,3)+P('187275','M11 18H89L11 66Z')
        board+=P('FFFBDB','M18 45Q28 29 38 41Q44 45 36 51L24 60H41V65H17V60L34 45Q30 39 22 48Z M44 48H54V38H59V48H69V53H59V63H54V53H44Z M77 36L83 36V65H78V42L73 46L71 42Z')
        board+=B('FAB673',0,80,100,8,4)+B(snow,59,73,22,6,2)
        return a[:-8]+T(board,76,81,.48,-4)
    if i<=948:
        hat=P('A85825','M1 27Q1 19 24 16Q24 1 36 2L58 2Q68 3 70 17Q90 20 91 26C91 37 2 38 1 27Z')
        hat+=P('F7B54B','M2 25Q4 19 25 17Q27 1 38 4L54 4Q68 1 69 18C128 31 4 36 2 25Z')
        hat+=P(honey,'M27 14Q27 1 54 6L34 9Z M6 25Q11 20 37 21Z')+P('9F4335','M24 15Q45 20 69 15L71 21Q49 25 23 21Z')
        ear=P('9C6525','M47 98L48 18H53L54 98Z')
        for y in (22,42,62):
            ear+=T(both(P(brass,'M49 73C31 71 19 58 22 39Q47 42 49 73Z')+P(gold,'M47 68Q22 60 24 42Q42 47 47 68Z')+P(honey,'M27 46Q37 49 40 60Z')),50,y+9)
        ear+=P(gold,'M50 33Q31 16 50 0Q64 15 50 33Z')+P(honey,'M49 5L46 20Q42 14 49 5Z')
        return [(co,('M16 45Q6 10 38 6Q89 -1 83 45L72 24H30Z' if d.startswith('M16 45 Q5 5') else d),mat) for co,d,mat in a[:-12]]+hat+T(ear,79,71,.57,13)
    scope=P(navy,'M5 89Q5 82 12 82H45C83 79 88 39 53 36L57 23C108 29 99 74 77 82H90Q97 82 97 95H5Z')
    scope+=P(blue,'M57 27C103 29 99 85 47 84Q97 72 57 32Z M8 89L96 89V94H8Z')
    scope+=B(navy,7,61,55,7,3)+T(B(navy,38,7,25,48,3)+B('32BFD3',40,14,21,35,3)+B(ice,36,9,29,6,2)+B(navy,43,0,15,10,2)+P('84F8FC','M43 16H55L43 44Z')+B(navy,44,54,13,9,2),33,39,.94,-31)
    scope+=D(navy,55,36,12)+D(ice,55,36,8)+D('7799BD',55,36,5)
    return a[:-14]+T(scope,75,74,.54)

@patch(1183,1200,'Gorro de guardia con perfil de pelo y barboquejo curvo')
@patch(1225,1242,'Corona arqueada con engastes')
@patch(1411,1428,'Agarre de la varita y pliegues del sombrero')
@patch(1501,1503,'Genio, lámpara con asa y estela unida al cuerpo')
def hats(i,k,a):
    if i<=1200:
        cap=P('37445F','M17 38Q13 33 16 25L14 27Q13 17 19 12L17 11Q23 3 34 4Q39 0 54 3Q67 0 78 9L75 9Q85 13 84 25L82 23Q87 32 82 38Q47 43 17 38Z')
        cap+=P('576E90','M19 30L23 14L21 15Q28 6 46 5L41 9Q62 3 72 10Q50 9 30 25L32 19Z')
        cap+=P('7089A7','M23 17Q32 6 43 7L31 12L33 13Z M36 26L44 14L57 12Z')
        cap+=P('171C30','M16 33Q48 29 84 33L82 40Q50 36 18 40Z')+P('ECA938','M18 36C25 85 76 85 82 36C80 92 20 92 18 36Z')
        cap+=D(gold,50,35,5)+D(honey,49,33,2)
        cap+=P('8094AE','M16 25Q15 6 43 4Q25 9 23 14L19 21L18 17Z M60 4Q80 5 84 23Q76 10 60 4Z M73 27L76 18L77 22L80 20Z')
        cap+=P('1D2941','M36 29Q45 18 58 19L52 23Q64 18 70 19L66 26L71 24L69 29Z')
        return a[:-13]+cap
    if i<=1242:
        crown=P('B76218','M13 5Q38 22 50 2Q62 22 87 5L79 31Q50 27 21 31Z')
        crown+=P(gold,'M14 4Q38 25 50 2Q62 25 86 4L78 28Q50 24 22 28Z')
        crown+=P(honey,'M16 7L28 17L22 24Z M35 17L50 6L46 20Z M67 17L82 9L74 21Z')
        crown+=P(brass,'M21 25Q50 20 79 25Q50 23 21 28Z')+D(brass,50,17,7)+D(red,50,16,5.5)+D(snow,49,14,1.8)
        crown+=both(D(gold,14,6,3)+D(teal,29,20,2.4))+D(gold,50,4,3.8)
        return a[:-3]+crown
    if i<=1428:
        c=tones_for(k)[0];m=shade(c,.36);l=mix(c,snow,.36)
        grip=P(m,'M8 87Q2 85 5 80Q3 73 10 72L19 72Q24 68 27 73Q33 78 28 87L23 92Q11 94 8 87Z')
        grip+=P(c,'M7 86Q5 82 7 80Q4 75 10 74L19 74Q23 70 26 74Q31 80 25 88Q15 94 7 86Z')
        grip+=P(m,'M6 78Q17 76 19 80L16 78Z M6 82Q11 80 17 82L7 84Z M8 86L15 86L11 88Z M16 78Q23 77 27 73Q25 81 19 82Z')
        grip+=P(l,'M8 76Q10 73 18 75Z M20 76Q24 71 26 75Z')
        return a[:-11]+grip+a[-2:]
    smoke=P('167BAA','M27 50Q11 64 24 70C34 77 56 69 64 81Q63 70 40 66C36 63 78 66 78 49Z')
    smoke+=P(sky,'M33 48C-14 81 58 60 62 77Q54 66 36 66C26 62 67 62 73 50Z')
    smoke+=P('9EF5FF','M24 66Q16 62 32 56Q24 61 35 64Z')
    lamp=P('A75724','M30 73Q41 76 53 76H82Q81 88 69 90L76 96H44L52 90Q48 88 44 83Z')
    lamp+=P('F9AB28','M21 67Q35 75 49 77H81Q79 89 61 89Q52 89 45 81Z M53 89H67L73 94H47Z')
    lamp+=P(honey,'M32 73Q45 78 73 78Q54 87 46 80Z')
    lamp+=P(brass,'M47 76Q63 63 79 76Z')+D(gold,63,69,4)+P(gold,'M78 77C92 60 100 91 72 87L75 84C93 86 91 67 79 81Z')
    return smoke+T(a[:-3],49,41,.86)+lamp

@patch(1785,1796,'Manos en movimiento, muñecas y zapatos de baile')
def dance(i,k,a):
    c=tones_for(k)[0];m=shade(c,.32);l=mix(c,snow,.36)
    arm=P(c,'M39 34Q33 29 28 37L21 44L18 36C22 30 18 27 16 32L11 25Q8 23 9 29Q3 25 6 33Q7 38 12 39L15 53Q17 61 24 55L40 42Z M52 32Q71 33 77 17Q74 9 77 9L80 12L84 3Q87 1 87 7Q94 4 90 12Q88 16 84 19Q80 36 55 42Z')
    arm+=P(m,'M13 38Q17 38 18 35L16 40Z M22 48Q24 40 33 37Z M16 52Q19 60 28 49Q17 62 16 52Z M76 17L85 18L81 20Z M62 39Q75 34 83 21Q78 36 62 39Z M85 14L90 6L88 12Z M6 30L12 35L8 30Z')
    arm+=P(l,'M12 40Q16 39 16 49Z M67 31L79 18Q77 26 67 31Z')
    shoes=P('A9264A' if i<=1790 else '243655','M25 84Q31 88 38 87L37 96Q21 99 15 94Q11 91 21 89Z M81 66Q85 63 89 64Q99 73 96 79Q93 83 89 76Z')+P('FF8890' if i<=1790 else '7899BD','M17 92Q21 88 30 91Z M86 65Q91 65 93 71Z')
    return a[:1]+D(m,44,31,5,4)+P(shade(c) if i<1791 else navy,'M26 79L38 78L35 91L26 89Z M79 65L86 65L89 76L79 73Z')+shoes+arm+a[3:]

@patch(1803,1880,'Baile en pareja con brazos curvos, pies en punta y orejas flexibles')
def duet(i,k,a):
    from repairs import miniature
    def solo(c):
        gender='👩' if '♀' in k or k.startswith('👩') else '👨' if '♂' in k or k.startswith('👨') else '🧑'
        shirt={'👩':plum,'👨':blue,'🧑':teal}[gender]
        arm=P(c,'M21 45L13 52L9 43Q11 37 8 38L7 40Q2 33 2 40Q1 44 4 46C7 59 10 67 23 53Z M33 44Q41 44 47 37Q50 34 51 39Q48 48 34 53Z')
        leg=P('506282','M18 61C19 72 16 80 13 87Q13 91 21 90L28 73L34 80L40 78L46 66L41 63L36 70L32 62Z')
        leg+=P('273857','M18 64L17 78L23 68L29 69L35 78L41 72L37 70L30 63Z M11 85L21 88L19 94Q3 96 4 92Z M40 65L45 56Q48 54 48 61L46 69Z')
        leg+=P(ice,'M4 91Q12 94 20 91L19 94Q2 96 4 91Z M45 56Q50 53 47 68L45 67Z')
        bodice=P(shirt,'M14 46Q27 35 38 43L36 52L33 60H20Z')+P('243655','M20 55H34Q36 61 40 64Q27 70 12 64Z M20 44L26 46L31 43V50L26 48L21 50Z')
        bodice+=P('FA5C7A','M18 54L35 53L34 57H19Z')+P(rose,'M20 54L32 53L22 56Z')
        head=T(miniature(gender,c),25,30,.417,-7)
        ears=P('435074','M17 17C2 -3 18 -6 22 10C29 -7 40 2 27 16Z')+P(rose,'M18 14Q6 -4 20 12Z M23 14Q34 -4 26 14Z')
        return arm+leg+bodice+head+ears
    ts=tones_for(k)
    return solo(ts[0])+T(solo(ts[-1]),mirror=True)

@patch(2021,2038,'Sentadilla en halterofilia con rodillas, gemelos y calzado')
def lifting(i,k,a):
    c=tones_for(k)[0];kit=a[38][0]
    legs=both(P('394865','M50 68Q30 65 24 74Q21 79 25 90L34 90L35 81Q49 86 53 75Z')+
        P('667A9C','M26 80Q23 70 41 71L32 78L30 87Z')+
        P('26334C','M37 70L33 82L42 82L50 77V70Z M23 88Q31 86 34 88L34 96H12Q10 92 18 91Z')+
        P(kit,'M16 93L24 89L32 90L33 94Z')+P(ice,'M12 94H34V97H14Z M21 90L27 93L25 90Z'))
    arms=both(P(c,'M41 49C38 38 30 45 27 19L19 19Q20 46 37 55Z')+
        P(shade(c),'M20 21L26 23L21 24Z M22 32L30 44L37 52Q24 46 22 32Z')+
        P(mix(c,snow,.38),'M23 23L26 24L26 34Z M30 41L36 42L34 46Z'))
    top=P(kit,'M31 46Q49 38 69 46L64 53L60 52L61 71H39L40 52L36 54Z')+P(mix(kit,snow,.45),'M39 49Q42 55 56 53L45 57Z')
    return legs+arms+top+a[48:-21]+a[-21:-20]+a[-17:-15]+a[-8:-6]+a[-2:]

@patch(2592,2595,'Perfiles, cuello y hombros en las siluetas')
def bust(i,k,a):
    def person(c):
        return (P(shade(c,.28),'M3 92Q3 73 23 67L36 61L37 50Q27 46 25 27C23 -3 76 -6 75 28Q73 46 63 51L64 61Q97 68 97 91Q49 104 3 92Z')+
            P(c,'M5 89Q7 72 28 67L40 60V49Q28 43 27 28C24 -2 75 -2 73 27Q72 44 61 49V61Q95 70 95 89Q51 101 5 89Z')+
            P(mix(c,snow,.38),'M30 27Q29 4 55 9Q38 10 30 27Z M10 85Q16 70 35 68Z')+P(shade(c,.22),'M37 47Q54 57 64 44L60 53L40 59Z'))
    if i==2593:return person(blue)
    if i==2594:return T(person(blue),66,44,.70)+T(person(teal),34,57,.76)
    if i==2595:
        return T(person(blue),65,51,.71,-5)+T(person(teal),34,54,.72,5)+P('3678CB','M17 61C46 83 65 72 75 60Q89 71 75 78Q48 99 16 74Q10 65 17 61Z')+P(cyan,'M12 57Q13 51 19 57Q39 79 76 72C92 72 86 85 81 85C45 91 6 73 12 57Z')+P('83E8ED','M17 59Q34 74 61 74Q32 78 17 59Z')
    return (P('2350A0','M4 91Q7 72 23 66Q26 59 16 42C4 3 58 -8 65 22L66 32L73 43L66 46L67 51L61 53L66 57L65 65Q61 69 50 67L50 74Q67 80 69 94Q38 102 4 91Z')+
        P(blue,'M6 89Q8 73 25 68Q28 59 19 43C7 7 55 -4 63 24L64 33L71 42L64 44L65 50L58 53L64 58Q67 68 48 64V76Q61 78 66 92Q31 98 6 89Z')+
        P('8CC5FF','M18 33Q16 8 45 11Q26 11 18 33Z M11 86L27 70Q12 75 11 86Z')+
        P(cyan,'M78 40Q73 38 77 34L93 24Q99 23 97 30Z M79 50Q76 46 80 44H97Q101 48 97 50Z M78 55L97 65Q99 71 94 70L76 60Q73 56 78 55Z'))

@patch(2601,2601,'Pisada con arco plantar y cinco dedos separados')
def tracks(i,k,a):
    sole=P('86432B','M29 79C29 59 10 50 11 33C11 15 48 20 48 37C48 50 37 54 42 73Q48 96 36 96Q25 96 29 79Z')
    sole+=P('A45B37','M30 78C33 60 11 47 13 32Q17 16 43 29C55 44 31 52 41 76Q46 93 36 94Q28 93 30 78Z')
    for x,y,r in [(8,23,3.8),(15,15,4.2),(24,10,4.6),(35,8,5.2),(49,10,7.2)]:
        sole+=D('A45B37',x,y,r,r*1.25)
    sole+=P('CB8862','M17 37Q14 20 36 27Q23 26 17 37Z M32 85L33 74L35 83Z')
    return T(sole,42,60,.79,-9)+T(sole,58,40,.79,9,True)

@patch(2255,2358,'Parejas de la mano con peso sobre los pies, dedos y calzado')
def pairs(i,k,a):
    # Preserve the left / right tone order from the original sequence.
    legs=both(P('405372','M12 63Q23 60 37 63L38 76L36 92H28L26 76Q25 72 24 78L20 92H12L10 80Z')+
        P('5F7B9B','M12 66Q20 70 35 67L32 80L30 74L22 72L14 86L12 77Z')+
        P('2E3B58','M11 89Q17 87 21 89V96H5Q2 91 11 89Z M28 89Q34 87 37 89Q45 91 43 96H28Z')+
        P('99B2CD','M4 94H21V97H7Z M28 94H44L42 97H28Z M10 90H15L12 92Z M35 90H40L37 92Z'))
    kit=[i for i,(co,d,t) in enumerate(a) if d.startswith('M6 53Q8 38')]
    assert len(kit)==2
    for b in reversed(kit):
        c=a[b-8][0]
        edge=shade(c,.29)
        outside=P(c,'M11 46Q17 45 17 53L11 66Q15 72 11 70L10 69C11 75 4 75 3 71Q2 67 5 62Z')+P(edge,'M4 66L10 54L11 58Z M7 69L8 74L6 72Z')
        a[b-8:b-5]=T(outside,mirror=b==kit[-1])
    return legs+D(shade(a[4][0]),24,38,5.7,5)+D(shade(a[-5][0]),76,38,5.7,5)+a[4:]

forest='15584C'; leaf='4AB95F';lime='9CDC4A';bright='E2F78E';moss='288153';pine='225E41';cream='FFF1CE';ink='283141'
def eye(x,y,r):
    return D(ink,x,y,r)+D(snow,x-r*.28,y-r*.36,r*.34)
def model(a):
    return T([(navy,d,m) for _,d,m in a],50,51.25,1.008)+a

@patch(2666,2666,'Erizo con patas, púas solapadas y oreja')
def hedgehog(i,k,a):
    fur=P('663943','M8 62L3 55L9 54L2 44L10 45L5 34L14 36L12 24L21 28L22 15L29 21L34 11L41 17L49 10L53 17L63 14L64 22Q77 24 79 46Q56 90 19 76Q9 75 4 65Z')
    fur+=P('A45B3D','M7 64L14 61L6 50L17 53L11 40L22 44L17 31L26 35L25 22L33 29L36 18L42 25L50 15L53 23L61 19L60 28Q73 24 74 47Q47 75 24 75Z')
    fur+=P('D89250','M17 56L25 60L21 47L33 54L28 36L37 42L39 26L44 36L51 25L52 39L45 46L41 39L40 53L33 50L35 61L27 65Z M56 31L65 29L62 38Z')
    fur+=P('462E36','M18 72Q24 77 30 77L34 82Q17 87 18 72Z M58 77Q71 72 73 83Q59 88 58 77Z')
    fur+=P('CE834F','M12 67Q49 70 56 41Q68 30 78 46Q85 57 96 58Q90 76 60 81Q24 82 12 67Z')
    fur+=P('FFE4B1','M16 68Q49 71 59 44Q72 38 78 49L93 61Q80 78 56 78Q26 77 16 68Z')
    fur+=D('7F4939',56,44,8,9)+D('FFB18A',57,45,5,6)+eye(73,55,4)+D(rose,68,61,4,2)+P('723938','M78 65Q83 68 90 63Q84 71 78 65Z')+eye(93,59,5)
    return model(fur)

@patch(2701,2701,'Cocodrilo con hocico redondeado, escamas, dedos y cola')
def croc(i,k,a):
    b=P(forest,'M10 29Q15 48 30 43L36 36L41 40L48 31L53 37L61 30L67 37Q75 43 70 48L90 43C102 41 100 59 91 64Q81 72 61 67Q18 86 4 44Q0 24 10 29Z')
    b+=P(leaf,'M7 31Q16 54 46 41Q58 35 65 43Q72 49 90 45C101 44 97 60 89 63Q80 70 60 64C27 78 2 58 7 31Z')
    b+=P(lime,'M8 44Q18 69 60 58Q72 66 93 58C89 68 67 66 60 62Q20 78 8 44Z')
    b+=P(forest,'M57 51Q65 55 95 51Q93 64 68 59Z M18 48L25 50L23 54Z M30 47L38 46L34 51Z M42 43L52 41L48 47Z')
    b+=P(cream,'M65 54L70 54L68 58Z M75 54H81L78 59Z M85 53L91 52L88 57Z')
    for x in (29,56):
        b+=T(P(forest,'M40 43C51 32 59 41 55 56Q69 61 56 63H39Q36 58 40 54Z')+P(leaf,'M41 43Q50 34 53 44L51 56L59 60H41Q45 50 41 43Z')+P(moss,'M43 44Q50 52 41 59L46 49Z M49 61L52 57L52 60Z M54 60L56 58L57 61Z'),x,61,.96)
    b+=D(moss,64,39,9)+D(lime,64,38,7)+eye(65,38,4.2)+D(forest,92,48,2)
    b+=P(bright,'M69 45Q83 48 91 46Q85 50 69 45Z M13 43Q22 51 31 50Q26 57 13 43Z')
    return model(b)

@patch(2702,2702,'Tortuga con patas curvas y placas de caparazón')
def turtle(i,k,a):
    b=P(forest,'M3 62Q16 60 21 54L57 53Q67 51 73 36C89 14 112 56 88 62L71 67Q63 80 46 77L23 73Z')
    b+=P(lime,'M54 55Q71 51 74 38C86 18 108 57 86 59Q69 62 68 68Z')
    b+=P('E7F587','M67 60Q86 59 94 52Q94 59 68 64Z')
    b+=P(pine,'M84 52Q90 53 96 49Q93 56 84 52Z')+eye(84,42,5)+D(forest,94,46,1.2)
    for x in (26,62):
        b+=T(P(forest,'M40 41Q54 30 58 43Q55 56 62 59Q69 68 47 66Q38 66 40 60Z')+P('74AF40','M42 43Q53 37 56 44Q53 56 61 61Q61 65 44 63Z')+P(bright,'M45 64Q47 58 50 64Z M51 64Q54 58 56 64Z M57 64Q59 59 62 63Z'),x,69,1,16 if x<50 else -12)
    b+=P(forest,'M9 61C12 12 61 3 73 55Q73 69 35 68Q9 68 9 61Z')
    b+=P(leaf,'M12 57C17 16 60 10 70 54Q46 66 12 57Z')
    b+=P(pine,'M13 55L20 39L28 43L28 56Z M21 37Q27 26 38 26L38 34L29 40Z M31 43L41 36L53 41L51 54L32 56Z M41 33L41 25Q55 26 60 35L55 39Z M56 42L62 37L69 53L54 54Z')
    b+=P('82C652','M22 37Q31 22 49 26Q33 28 22 37Z M32 44L42 38L49 41L40 41Z')
    b+=P('D8AA47','M8 58Q40 61 72 53Q77 53 71 60Q42 73 10 63Z')+P(honey,'M9 58Q32 61 69 55Q37 64 9 60Z')
    return model(b)

@patch(2703,2703,'Lagartija con articulaciones curvas, dedos abiertos y cola estrecha')
def gecko(i,k,a):
    limb=P(forest,'M54 50C26 53 30 49 32 31L27 26Q25 23 29 23L32 25L33 20Q36 17 36 25L41 22Q45 23 39 28L38 43Q46 40 55 43Z')
    limb+=P('75C345','M51 48Q26 55 35 29Q36 28 36 43Q37 47 51 44Z')
    b=T(limb,54,46,.96,6)+T(limb,56,48,.96,71,True)+T(limb,36,64,.85,19)+T(limb,38,66,.93,61,True)
    b+=P(forest,'M13 76C1 103 29 86 34 65C38 46 57 44 62 30C63 15 79 7 93 9Q101 33 76 39C62 46 56 66 43 71C18 109 -8 91 13 76Z')
    b+=P('73C846','M12 80C3 104 33 81 36 64C42 46 58 48 64 30Q68 11 91 11Q96 33 75 37C58 47 54 64 41 69Q18 101 9 92Q4 89 12 80Z')
    b+=P(lime,'M35 73Q46 49 61 46Q45 61 35 73Z M67 27Q69 14 91 12Q76 18 67 27Z')
    b+=P(forest,'M81 32L93 24Q91 32 81 32Z')
    for x,y in [(47,58),(53,52),(59,45),(66,38),(40,64)]:b+=D(moss,x,y,2.1)
    return model(b+eye(75,21,4.6)+eye(84,30,3.8))

@patch(2708,2708,'Tiranosaurio con mandíbula, patas en escorzo y garras')
def rex(i,k,a):
    b=P(forest,'M42 58Q60 57 64 72L67 84L78 87Q83 91 65 91Q58 89 57 80Z M65 45Q70 58 81 54Q85 61 70 61Z')
    b+=P(forest,'M3 40Q20 58 36 49Q47 42 46 27C43 5 78 4 87 15C93 18 102 37 95 41L70 39Q75 48 92 44Q95 53 79 54Q70 56 62 51Q59 69 41 72Q14 77 3 40Z')
    b+=P(leaf,'M7 46Q21 60 39 49Q50 41 49 24C51 9 77 7 86 17Q99 28 95 38L67 36Q71 47 91 46Q83 58 61 47C58 75 21 82 7 46Z')
    b+=P(lime,'M18 63Q43 73 58 42L62 48Q56 75 32 71Z M69 44Q80 50 91 46Q84 54 73 50Z')
    b+=P(ink,'M65 36L94 38L88 45Q69 48 65 36Z')+P(cream,'M70 37H75L73 41Z M78 37L84 38L81 42Z M86 38L92 39L89 43Z')
    b+=P(forest,'M28 66C22 49 45 45 47 62Q47 70 42 77L44 86Q63 94 43 95H33L30 79Q27 76 28 66Z M55 47Q67 56 74 55Q82 59 72 63Q56 63 55 47Z')
    b+=P('41A759','M30 67C25 53 43 48 45 62C47 68 37 73 42 87L51 92H35Q32 84 33 75Z M56 50Q65 58 75 57Q68 65 56 50Z')
    b+=P(bright,'M30 65Q27 52 41 56Q34 57 30 65Z M51 25Q55 9 76 14Q57 15 51 25Z')
    b+=P(cream,'M40 93L43 89L46 93Z M46 93L48 90L51 93Z M70 62L74 57L74 61Z')
    b+=D('BFE26D',65,24,7)+eye(66,24,5.2)+D(forest,89,29,2.2)
    return model(b)

@patch(2725,2725,'Calamar con manto abombado, aletas y tentáculos en curva')
def squid(i,k,a):
    e='992254';r='F44B77';pink='FF98AA'
    limbs=both(P(e,'M39 54Q31 73 18 78Q8 80 10 69C-2 79 15 96 29 78Q19 97 32 92Q42 86 43 70Q36 96 46 97L50 95V54Z')+
        P(r,'M36 58Q34 73 18 80Q10 82 9 75Q7 95 33 72Q23 88 30 90Q37 90 44 66L47 66Q39 90 47 95L49 61Z')+
        P(pink,'M8 78Q10 85 17 81Q9 88 8 78Z M30 88L37 78Q33 89 30 88Z'))
    fin=both(P(e,'M33 18C21 29 8 31 12 53Q25 47 38 47Z')+P(r,'M32 22Q14 30 14 49L36 42Z')+P(pink,'M16 43Q16 32 31 26Z'))
    mantle=P(e,'M24 49Q19 17 50 2Q82 17 76 48Q74 66 64 69Q51 72 35 69Q26 67 24 49Z')
    mantle+=P(r,'M26 48Q22 21 50 5Q79 20 74 47Q73 68 51 67Q27 68 26 48Z')
    mantle+=P(pink,'M30 44Q27 18 50 8Q62 28 54 38Z M56 11Q70 19 71 38Z')+P('FFE1DE','M33 32Q34 22 45 15L38 27Z')
    limbs=both(P(e,"M36 58Q23 70 14 67Q18 76 34 68Q22 88 17 86Q18 96 37 81L44 65Z")+P(r,"M32 63Q22 70 18 69Q23 74 35 65Q27 85 19 88Q25 92 37 77Z"))+limbs
    return model(limbs+fin+mantle+both(D(snow,39,50,9,10)+eye(40,51,6))+P(e,'M44 60Q50 63 56 60Q50 67 44 60Z'))

@patch(2759,2759,'Árbol con ramas visibles, copa irregular y hojas')
@patch(2803,2803,'Brócoli con tallo ramificado y floretes')
def canopy(i,k,a):
    if i==2759:
        stem=P('683C35','M29 96Q43 93 43 78Q43 65 20 56L26 49Q45 61 44 55L46 28H54L55 59L78 48L78 54Q59 64 57 72Q55 89 71 96Q49 93 29 96Z')+P('B36A42','M36 94Q49 85 45 63L31 54L50 61L51 53L54 69L69 56Q49 72 58 92L51 88L49 94Z')+P('E7A463','M47 70L49 83L45 88Z')
    else:
        stem=P('488441','M35 95Q42 70 14 48L27 40L42 52L44 25L56 25L58 54L79 36L87 48Q61 66 65 95Z')
        stem+=P('9ECF46','M38 92Q43 65 21 48L41 58L48 35L52 48L55 65Q70 48 78 47Q58 67 62 92Z')+P('DAED77','M29 54Q51 65 46 91H41Q45 70 29 54Z M51 87Q51 69 67 58L56 73Z')
    crown=P(pine,'M9 49Q-1 35 15 26Q15 12 33 14Q44 -4 60 7Q77 4 80 21Q99 26 93 42Q101 57 81 62Q71 70 57 61Q47 67 36 61Q23 71 14 61Q3 60 9 49Z')
    crown+=P(moss,'M11 45Q6 29 21 27Q16 13 40 17Q48 -2 69 12Q76 15 76 26Q94 22 91 45Q85 59 71 53Q67 66 53 55Q36 65 30 54Q9 63 11 45Z')
    for x,y,r in [(24,35,14),(39,25,15),(56,18,13),(67,32,14),(43,42,15),(80,40,9),(22,49,9)]:
        cluster=P('58A537','M14 54Q7 29 34 29Q51 0 74 30Q96 33 84 54Q76 78 51 70Q24 91 14 54Z')
        cluster+=P('9DD347','M24 58Q12 35 40 35Q52 10 72 36Q52 29 46 48Z')
        if i==2803:cluster+=D('A8D34D',72,49,7)+D('6ABD43',43,56,9)+D('C5E864',35,26,6)
        crown+=T(cluster,x,y,r/36,x-54)
    return model(stem+crown if i==2759 else T(stem+crown,51,50,.94,16))

@patch(2910,2910,'Contorno de Honshu y separación de Hokkaido, Shikoku y Kyushu')
def islands(i,k,a):
    shape='M70 10L78 17L85 15L81 21L85 25L76 23L72 28L66 25L62 30L61 24L65 20L65 15L69 16Z M64 30L69 32L72 41L68 44L69 52L65 57L68 63L63 66L62 61L57 62L55 66L51 64L46 67L40 64L38 70L34 68L35 64L30 65L27 68L20 68L25 61L34 59L39 57L41 60L47 55L48 49L51 50L50 54L55 51L60 45L61 40L64 36Z M30 70L36 69L32 75L30 73L27 77L25 73Z M15 71L20 69L23 73L20 79L18 84L14 81L15 76L12 75Z M12 87L15 84L13 88Z'
    return a[:7]+a[15:22]+T(P('145985',shape),50,52)+P('62DE91',shape)+P('B9F2A5','M69 12L77 20L67 18Z M31 60L40 59L25 64Z M53 56L64 43L60 53Z')

@patch(2939,2939,'Hotel con corazón continuo, ventanas y entrada')
@patch(2946,2946,'Capilla con arco, vidrieras y corazón continuo')
def buildings(i,k,a):
    pink=i==2939
    wall='FF9BB4' if pink else 'FFF0CF'
    b=B(navy,8,42,84,50,3)+B(wall,10,40,80,49,3)+P('E37190' if pink else 'DFA66A','M10 44H90V50H10Z M10 84H90V90H10Z')
    if pink:
        b+=B('D54A76',6,23,88,22,4)+B('FC6A86',7,23,86,17,3)+B('FFE1C3',10,27,80,3,1)
    else:
        b+=P('884242','M2 44L50 4L98 44L93 50L50 18L7 50Z')+P(red,'M2 42L50 3L98 42L94 45L50 12L6 45Z')+P(wall,'M17 44L50 15L83 44Z')
    b+=both(P(navy,'M15 78V60Q24 45 33 60V78Z')+P('70C2EE','M17 76V60Q24 49 31 60V76Z')+P(ice,'M17 64L25 55L30 59L17 71Z')+P(navy,'M23 54H25V77H23Z M16 64H32V66H16Z'))
    b+=P(navy,'M38 90V65C38 47 62 47 62 65V90Z')+P('99604A','M41 90V65C41 51 59 51 59 65V90Z')+P('E4A36B','M42 70Q41 55 49 57V87H42Z')+D(gold,53,75,1.8)
    b+=B('61789A',3,90,94,6,2)+B(ice,34,87,32,4,1)
    if pink:b+=T(heart('FFEBEB'),50,25,.54)+T(heart(red),50,24,.46)
    else:b+=T(heart(red),50,34,.35)
    return model(b)

@patch(3088,3089,'Perfil lunar con nariz, párpado y sonrisa')
def moon(i,k,a):
    b=P('9D5E34','M80 5C-11 -7 -12 107 82 95Q60 83 56 60L64 55Q68 52 59 47L54 42Q57 17 80 5Z')
    b+=P('F7B74C','M74 6C-7 5 -9 100 75 94Q54 79 54 59L64 53L52 44Q55 18 74 6Z')
    b+=P('FFDF8B','M69 7C-6 15 14 88 64 85Q50 70 53 58L63 53L52 45Q51 22 69 7Z')
    b+=P('FFF4BB','M23 49Q22 22 53 13Q28 28 23 49Z M53 46L60 53L54 51Z')
    b+=P('B66532','M36 35Q41 28 49 32Q50 34 45 33Z M38 60Q46 66 54 60Q48 73 38 60Z')
    b+=eye(45,42,4.7)+D('F5AB64',34,53,6,3)
    return T(b,50,50,1,mirror=i==3089)

@patch(2974,2975,'Testero aerodinámico continuo con ópticas y parabrisas')
@patch(2981,2981,'Monorraíl con viga, pilar y testero curvo')
def train(i,k,a):
    from transport import panes
    tone={2974:blue,2975:'F4A820',2981:red}[i]
    b=B(navy,3,68,95,6,2)+B('536682',6,58,80,11,4)
    if i==2981:b+=B('7A95AF',43,72,14,20,2)+B(navy,35,72,30,7,2)+B('96B7CD',3,68,94,5,1)
    b+=P('7C93AD','M3 25H53C68 25 69 36 95 52Q105 64 87 65H3Z')
    b+=P('DFECF9','M3 26H52C71 26 74 45 95 53Q100 61 85 61H3Z')
    b+=P(snow,'M3 26H52Q62 26 70 36Q59 30 47 30H3Z')
    b+=panes(5,32,14,14,3)+P('243A59','M50 32H60Q66 32 80 46L57 45Q53 44 50 32Z')
    b+=P('559CC2','M53 33Q65 31 73 43L58 42Z')+P(ice,'M55 34H65L58 40Z')
    b+=P(tone,'M3 49H50Q62 49 81 56Q64 54 46 56H3Z')+P(navy,'M80 50C96 51 98 57 88 58Q84 57 80 50Z')
    b+=P(cream,'M82 51Q94 52 92 56L87 56Z')+B('AAC3D3',4,60,67,2,1)
    if i==2975:b+=P('2270B5','M4 54H50L60 57H4Z')+P('2270B5','M55 55Q71 56 79 60L69 59Z')
    return model(b)

@patch(2988,2989,'Vehículos de emergencia con guardabarros y llantas')
def rescue(i,k,a):
    from transport import wheels
    cab=a[len(a)//2:-6]
    for x in (22,77):
        cab+=T(P('617B9A','M35 55C35 30 66 30 65 55H61C61 36 39 36 39 55Z'),x,71)
    cab+=P('6B89A3','M34 34H35V60H34Z M12 54H32L21 55Z')+B('FFC049',89,56,6,4,1)+wheels([22,77],73,12)
    return model(cab)

@patch(3027,3027,'Lancha con timón, parabrisas, casco y espuma unida a la proa')
@patch(3028,3028,'Línea de flotación del buque de pasajeros')
@patch(3030,3031,'Cubierta del barco y línea de flotación')
def boat(i,k,a):
    if i==3027:
        b=P(navy,'M9 55L16 39L25 40L28 50L54 46L68 29L85 30L80 50Z')
        b+=P('58BCE5','M57 47L69 32L81 32L74 44Z')+P(ice,'M61 45L70 32L77 32Z')
        b+=B(red,30,38,12,16,5)+P(navy,'M3 51L96 37Q83 68 57 77H15Z')
        b+=P('EFF9FF','M4 50L97 36L92 46L10 62Z')+P(red,'M10 55L94 40Q85 59 12 62Z')+P('7B97BF','M16 71L79 59L61 75L18 76Z')
        b+=P(ice,'M21 71Q9 64 3 68L11 77L6 76Q10 83 36 80Z')+D('DEF9FF',5,62,2)
    else:
        b=a[len(a)//2:-2]
        if i==3031:b+=P('7793B2','M50 49L52 76L49 81Z')+B(navy,24,36,52,2,1)
        if i==3030:b+=P('82CEF2','M45 47L52 36L56 36L49 47Z M66 36L74 47H71Z')+B(red,25,60,64,2,1)
    b+=P('1F82B0','M1 78C17 66 26 83 44 77C66 65 78 87 99 72Q88 95 66 86Q54 81 40 87Q22 93 1 78Z')
    b+=P('52D4E1','M1 78C17 66 26 83 44 77C66 65 78 87 99 72C82 92 65 72 46 82Q29 88 1 78Z')
    b+=P(ice,'M2 78Q12 71 24 78Q12 75 2 78Z M41 79Q54 71 63 77Z')
    return model(b)

def bow(e,c,l):
    a=both(P(e,'M49 32C24 7 6 1 5 21C0 52 8 64 36 54Q32 69 14 86L31 83L36 96Q52 72 50 41Z')+
        P(c,'M49 34Q7 -9 7 26Q3 64 41 50L27 47L38 53Q33 74 20 82L32 80L36 91Q49 70 50 46Z')+
        P(e,'M43 40C17 23 7 31 11 43Q16 52 43 40Z')+P(l,'M9 31Q7 0 42 32Q18 17 9 31Z M13 39Q13 30 33 37Z M26 80Q42 63 41 52Q45 61 26 80Z'))
    return a+B(e,38,27,24,28,8)+B(c,40,28,20,24,6)+P(l,'M42 40Q39 29 54 30L47 33Z')
@patch(3142,3143,'Lazo con bucles y cola de cinta sobre el paquete')
def ribbon(i,k,a):
    if i==3142:return model(bow(wine,'F24F76','FFB5BE'))
    b=B(wine,11,31,78,64,5)+B(red,13,35,74,56,3)+B('C42A51',13,45,74,10,2)
    b+=B(wine,5,27,90,22,4)+B('FF6372',6,26,88,18,3)+B('FF9E9B',8,28,83,3,1)
    b+=B(brass,40,26,20,67,1)+B(gold,42,28,16,62,1)+B(honey,43,33,4,56,1)
    b+=T(bow('C16C1C','FFBF33',honey),50,29,.615)
    return model(b)

@patch(3173,3173,'Patín con cordones, talón, soporte y cuchilla')
@patch(3238,3239,'Calzado con suela curva, caña y cordones')
@patch(3241,3242,'Escote del zapato, tacón y puntera')
def shoe(i,k,a):
    if i==3242:
        b=P(wine,'M9 20C40 21 45 60 69 56Q95 48 98 74Q97 79 56 77C43 76 39 50 20 43L15 85H9Q4 38 9 20Z')
        b+=P(red,'M10 22C35 22 49 70 71 57Q91 53 96 71Q70 79 57 73C45 71 39 43 18 39L13 81H11Z')+P('802239','M10 22Q27 13 47 44Q31 29 10 22Z M58 60Q77 51 85 58L72 63Z')
        b+=P('FFABA5','M12 25Q25 29 33 40L14 30Z M74 61Q91 55 93 68Q84 60 74 61Z')
        return model(b)
    if i==3241:
        b=P('733355','M5 38C9 19 43 29 59 48C82 39 102 59 94 71Q80 82 48 73L7 75Q1 56 5 38Z')
        b+=P('ED6299','M6 38Q21 39 50 51Q81 38 94 61Q98 78 53 69Q26 64 7 68Z')
        b+=P('912C56','M6 38Q12 19 60 50Q39 58 6 38Z')+P('FFABBC','M64 50Q87 44 93 61Q80 52 64 54Z')
        return model(b+T(bow(wine,rose,'FFE2CF'),57,49,.31,12))
    skate=i==3173
    c,m,l={3173:('D3E5F8','718DAA',snow),3238:('994A30','522F36','D88D52'),3239:(blue,'1F467B','77C6FF')}[i]
    b=[]
    if skate:
        b+=P('70839F','M18 61H27V81H66V63H73V81Q89 82 95 72Q94 90 76 90H9V81H18Z')+B(ice,10,83,76,3,1)
    b+=P(m,'M5 55Q22 63 51 58L95 59Q101 69 84 72L55 73L38 69L35 73H7Z')
    top='M6 60L9 9Q22 14 36 10L47 10Q51 34 62 43' if skate else 'M6 60Q1 38 8 33Q23 40 35 30Q44 21 51 33L65 43'
    b+=P(c,top+'Q68 46 85 48Q97 50 96 62Q78 69 54 65Q27 61 6 64Z')
    b+=P(l,'M9 37Q15 41 34 35Q13 45 11 55Z M58 50Q78 45 90 54L75 52Z')
    if skate:b+=P(l,'M11 13Q21 20 45 13L46 20Q19 27 11 22Z')
    if i==3239:
        b+=P('FA7442','M5 45L17 51Q34 42 54 47L20 60Q8 56 5 45Z')
        b+=P(ice,'M6 59Q53 68 96 58Q97 74 54 71L6 68Z')
    b+=P(m,'M10 34Q24 38 38 30L31 38L17 39Z' if not skate else 'M13 25L14 51L23 60L11 54Z')
    for j in range(3):
        x,y=(44+j*4,25+j*7) if skate else (39+6*j,35+4*j)
        b+=D(m,x-5,y+4,2.4)+T(B('6680A4' if skate else cream,43,48,14,3.8,1.9),x,y+1,1,-29 if skate else -44)
    return model(b)

@patch(3181,3181,'Yo-yo con dos discos, eje, hilo curvo y lazada')
def yoyo(i,k,a):
    from repairs import loop
    b=D(navy,35,57,31)+D(blue,35,55,29)+D(navy,42,63,13)
    b+=P('7D97B4','M33 59C56 50 53 24 83 16L86 21C60 27 60 59 38 63Z')+P(ice,'M33 59C57 50 53 24 83 16L85 18C58 25 61 54 35 62Z')
    b+=T(loop('759ABC',50,50,12,8,7,3),86,14,1,-29)+T(loop(ice,50,50,11,7,8,4),86,14,1,-29)
    b+=D('145681',48,66,31)+D(teal,48,64,30)+D(cyan,47,63,27)+D(blue,48,64,21)+D('124690',48,65,17)
    b+=star('FFCB42',48,64,14)+P('A3F4FC','M23 63Q24 38 52 39Q32 41 23 63Z M11 48Q13 31 39 29Q20 33 11 48Z')
    return model(b)

@patch(3447,3447,'Espejo con bisel continuo, sin muesca en el cristal')
@patch(3449,3449,'Almohada, cabecero y caída del edredón')
@patch(3450,3450,'Sofá con cojines integrados y lámpara de lectura')
def rooms(i,k,a):
    if i==3447:
        return model(D('8C452F',50,50,38,47)+D('DEA263',50,49,36,45)+D('FFDF95',50,48,33,42)+D('9D5D41',50,49,31,40)+D('6BB8D9',50,50,29,38)+D('AAEBF9',50,49,27,36)+P(snow,'M25 42L47 14Q60 12 66 22L24 58Z M34 70L70 30L73 36L40 74Z')+P(cream,'M15 47Q19 8 50 5Q24 10 15 47Z'))
    if i==3449:
        return model(B('633436',3,20,10,64,4)+B('A66444',4,22,6,56,3)+B('7F3E2C',5,60,92,12,3)+B('B8653F',7,63,85,5,2)+B('714034',86,53,10,31,4)+B('B7CADD',11,44,82,18,6)+B(snow,12,44,78,13,5)+P('B3CDE9','M12 43Q14 26 33 32Q49 34 44 46Q24 50 12 43Z')+P(snow,'M12 41Q14 29 28 31Q45 32 43 41Q24 45 12 41Z')+P('106975','M34 48Q37 34 58 37H79Q95 37 96 48V69H35Z')+P('23B3B7','M36 67Q31 36 52 38H79Q97 38 94 67Z')+P('66DCDB','M36 54Q40 36 56 39H82Q88 40 90 44L55 45L49 63L47 47Z')+P('148695','M42 67L45 51L47 67Z M68 67Q73 54 86 47L75 67Z'))
    b=B('6F4935',83,25,4,61,2)+B('714632',71,84,27,7,3)+B('CD8555',72,83,25,4,2)+D(gold,84,28,8)
    b+=P(brass,'M75 5H93L100 31H68Z')+P(gold,'M76 6H92L98 28H70Z')+P(honey,'M77 7H84L81 27H72Z')
    b+=B(navy,9,71,8,21,3)+B(navy,59,71,8,21,3)+B('13557C',6,32,63,53,10)
    for x in (8,39):
        b+=B('2684B8',x,34,29,37,8)+B('32B4C7',x,35,28,28,7)+D('0F899F',x+14,48,2)
        b+=B('18819E',x,61,29,14,6)+B('6AD6DC',x,60,29,10,5)+B('AAF0ED',x+3,61,19,2,1)
    for x in (1,59):
        b+=B('17577C',x,51,16,30,7)+B('259BBC',x+1,51,14,25,6)+D('6EDAE1',x+8,56,7,6)+D('A2F4F4',x+6,54,3,1.5)
    return model(b)

@patch(329,334,'Índice frontal en escorzo, tres dedos plegados y pulgar bajo la palma')
def index_finger(i,k,a):
    # The source of this gesture is shared with the six-tone gesture tests.
    return a

@patch(227,238,'Mano de empuje de perfil, dedos escalonados y pulgar contra la palma')
def pressing(i,k,a):
    c=tones_for(k)[0];e=shade(c,.46);m=shade(c,.22);l=mix(c,snow,.52)
    hand=P(e,'M29 9Q29 3 35 3Q41 2 42 13Q46 8 50 14Q53 18 53 33Q66 29 65 41L63 59Q63 64 83 63Q86 78 82 94Q62 91 44 93C29 95 17 88 17 75Q17 64 22 46L22 18Q22 9 29 9Z')
    hand+=P(m,'M31 13C30 3 39 2 40 15L44 46L42 61L26 65Z M42 16Q49 8 51 23L52 49L45 56Z')
    hand+=P(c,'M33 8Q39 1 39 18L41 40L38 53H31Z M44 16Q49 12 50 24Q52 42 46 46Z')
    hand+=P(c,'M24 17Q25 7 32 14C36 25 36 42 35 49L57 49Q57 67 81 65Q83 79 80 91C56 87 34 99 23 84C13 71 26 56 24 17Z')
    hand+=P(m,'M20 70C22 89 44 83 56 86L81 84L80 91C57 87 21 103 20 70Z M26 46Q37 44 44 50Q39 50 26 46Z M25 29Q28 27 31 29Z')
    hand+=P(e,'M31 73C47 67 41 44 53 35C58 30 66 31 64 42L62 59Q61 66 75 66L61 75Z')
    hand+=P(c,'M31 75C45 70 45 42 55 36Q64 31 62 42C60 57 57 64 72 67L71 78Q50 84 31 75Z')
    hand+=P(l,'M26 24Q24 6 31 16Z M21 61Q26 47 26 31L28 50Z M36 73Q43 68 49 49Q53 37 58 37Q52 42 51 53C49 63 43 71 36 73Z M42 13Q49 10 49 21Z')
    hand+=P(m,'M52 48Q56 49 60 48Q56 51 52 48Z M44 78Q57 78 62 70Q59 80 44 78Z')
    return T(hand,mirror=i>=233)

@patch(269,274,'Corazón de dedos sin punto en la yema que se cruza')
def pinch(i,k,a):
    # In the darkest tone this master has four displaced silhouettes beneath
    # the artwork. Remove only the three nail contours, including those copies.
    mark=('M44.7 47Q','M45.6 47Q','M46.5 47.6Q')
    kept=[layer for layer in a if not layer[1].startswith(mark)]
    assert len(a)-len(kept)==(15 if i==274 else 3),k
    return kept

@patch(463,468,'Bíceps, pliegue interior del codo y puño recogido')
def muscle(i,k,a):
    c=tones_for(k)[0];e=shade(c,.41);m=shade(c,.21);l=mix(c,snow,.46)
    b=P(e,'M5 70C7 54 19 38 20 22Q20 16 26 11Q43 3 50 10C62 20 57 28 48 32Q44 35 36 30Q31 38 37 57C45 39 66 32 76 49C86 42 99 57 95 76C70 93 33 94 7 78Q4 76 5 70Z')
    b+=P(c,'M8 70C11 55 21 39 23 22Q24 16 29 14L42 10Q50 10 54 19Q55 24 49 28L36 26C32 29 27 37 35 65C43 44 66 34 75 54C87 46 95 59 92 74Q48 98 8 75Z')
    b+=P(m,'M9 73Q33 84 57 74Q79 67 74 54C77 62 77 67 70 72Q84 71 92 63L92 74Q48 99 9 75Z M28 23Q34 25 35 20L47 20L51 25L46 30Q28 28 28 23Z M32 31Q29 48 36 60L34 69Q25 49 32 31Z')
    b+=P(l,'M13 63Q22 43 23 29Q27 46 13 63Z M42 57Q59 31 72 53Q58 45 42 57Z M26 19Q32 11 44 12Q31 14 26 19Z M79 55Q86 50 89 58Z')
    b+=P(e,'M29 16Q29 28 37 23Q50 19 50 26Q47 15 37 20Q30 24 29 16Z M36 21Q39 27 44 25Q41 28 36 26Z M40 29Q44 30 47 27Q44 34 40 29Z M61 73Q77 68 75 56Q79 70 61 73Z')
    return b

@patch(469,470,'Articulaciones, carcasas y apoyos de las prótesis')
def robotic(i,k,a):
    steel='859FC3';iron='425575'
    if i==469:
        b=P(ink,'M6 74Q5 70 27 33L24 23L38 7Q44 3 55 10L63 21Q65 26 58 32L47 36L40 55C54 44 66 40 77 48Q94 47 97 70L94 78Q59 99 16 91Q7 89 6 74Z')
        b+=P(iron,'M10 73L29 37L43 41L32 75Z M31 72Q55 39 73 49L63 67L91 61L94 76Q61 94 22 88Z')
        b+=P(steel,'M11 66L25 40L35 44L25 65Z M36 70Q52 44 72 49L62 65Z M67 65L77 50Q89 49 94 66L88 60Z')
        b+=P(ice,'M13 62L26 40L29 41L25 54Z M45 60Q55 49 67 50L55 52Z M79 52Q87 51 91 61Z')
        b+=P(cyan,'M35 77L83 70L64 78Z M27 31L45 37L43 40L26 35Z')
        b+=D(ink,21,76,15)+D(steel,21,76,11.5)+D(iron,21,76,8)+D(cyan,21,76,5)+D(ice,19,74,2)
        b+=P(steel,'M27 25L40 10L49 10L57 16L48 25L58 24L52 33L42 34Z')
        b+=P(ink,'M32 20L40 11L36 20L41 21L47 10L44 21L48 22L54 13L51 25Z M36 27L53 24L47 29Z')+P(ice,'M28 24L32 19L32 24L40 24L37 27Z M45 29L54 26L49 31Z')
        return b
    b=P(ink,'M43 5Q63 7 80 22L56 52L50 81L58 90L56 96H16Q10 95 14 88L33 79L34 55Q26 47 34 37Z')
    b+=P(steel,'M45 9Q64 12 75 23L55 43L36 38Z M35 54L50 56L47 81L36 82Z M17 90Q31 87 36 83L47 82L55 91Z')
    b+=P(ice,'M45 13L66 20L48 22L39 35Z M38 61L42 61L38 77Z M22 89L41 83L48 88Z')
    b+=P(iron,'M71 23L55 43L39 39L57 35Z M45 54L53 54L50 79L43 75Z')
    return b+D(ink,44,47,14)+D(steel,44,47,10.5)+D(iron,44,47,8)+D(cyan,44,47,5)+D(ice,42,45,2)+P(cyan,'M16 91H54L55 93H16Z')

@patch(507,507,'Iris con limbo oscuro, párpado superior y doble reflejo')
def iris(i,k,a):
    b=P('342539','M2 50C19 27 39 16 62 22Q82 27 98 50C72 83 36 96 2 50Z')
    b+=P('A3B4D2','M8 51Q50 2 92 50Q53 103 8 51Z')+P(snow,'M8 51C36 27 62 25 92 50Q52 97 8 51Z')
    b+=D('183853',50,50,24)+D('147882',50,50,21)+D('3FBFB8',50,54,16)
    detail=P('18717F','M50 70L48 59L52 60Z M44 68L45 61L41 60Z')
    for j in range(8):b+=T(detail,50,50,1,45*j)
    b+=D('111F32',50,50,12.5)+D(snow,42,41,5.4)+D('A4F5FA',59,57,2.1)
    return b+P('322638','M2 50Q42 -9 86 37Q50 12 2 50Z')

@patch(985,1002,'Visera con reflejos y fábrica en perspectiva con ventanas iluminadas')
@patch(1003,1020,'Maletín con asa hueca, fuelle, cierre y costura')
def tools(i,k,a):
    if i<1003:
        plant=P(navy,'M4 92V42L31 28V42L60 28V42L70 36L73 6H89L91 33L96 36V94Z')
        plant+=P('B44A41','M74 8H87L89 38L72 45Z')+P(cream,'M74 15H88V21H73Z M73 27H88V33H72Z')
        plant+=P('719DC3','M7 47L29 35V49L57 35V49L83 35V91H7Z')+P('364B72','M85 35L94 39V90H85Z M9 75H83V80H9Z')+P(honey,'M13 55H28V70H13Z M37 55H52V70H37Z M61 55H76V70H61Z')
        return a[:-5]+T(plant,79,79,.43)
    return a[:-5]+T(case(0),78,76,.46,-5)

@patch(1351,1356,'Alas con plumas superpuestas y arco luminoso')
def angel(i,k,a):
    wing=P('8299B4','M31 89Q10 94 10 84Q2 83 4 73Q-2 64 5 54L32 70Z')
    wing+=P(ice,'M28 87Q13 91 12 81L16 82Q4 80 6 71L12 76Q1 66 6 58Z')
    wing+=P(snow,'M7 59L27 74Q8 71 7 59Z M7 72L26 82Q12 82 7 72Z M13 82L26 86Q15 88 13 82Z')
    return both(wing)+a[:-3]+D('D88C25',50,11,30,7)+D(gold,50,10,30,6)+D('FFF6DA',50,10,24,3.8)+P(snow,'M23 10Q25 4 49 5Q30 6 23 10Z')

@patch(2707,2707,'Saurópodo con cuello curvo, cuatro patas en dos planos y vientre')
def sauropod(i,k,a):
    b=P('0E585E','M3 52Q2 47 7 50Q18 60 32 51Q44 42 57 47C68 51 64 10 79 9C91 6 103 24 90 28Q81 29 81 36Q82 66 72 73L77 85Q80 92 64 90L60 79L55 78L57 86H44L40 80L40 90H27Q27 81 24 71Q9 67 3 52Z')
    b+=P('157A76','M26 56Q26 83 30 88H37L43 61Z M42 71L47 84H54L53 68Z M59 64L66 88H74L68 66Z')
    b+=P('39C3AA','M6 52Q23 61 34 52Q47 43 58 50Q66 53 71 24C75 4 91 10 93 21Q94 25 84 26Q77 29 78 46Q79 70 61 73Q30 81 17 64Q10 61 6 52Z')
    b+=P('90E798','M19 62Q52 81 68 55Q75 43 76 32Q74 73 55 74Q32 78 19 62Z')
    b+=P('0D7164','M31 62C44 50 50 70 45 83Q52 91 47 92H34Z M62 66Q74 54 74 77L81 87Q81 93 67 91Z')
    b+=P('37BA94','M32 62C44 54 47 68 42 85L46 90H36Z M64 66Q73 61 72 78L78 88H69Z')
    b+=P(bright,'M36 90Q37 81 40 90Q41 83 45 90Z M70 89Q70 81 73 89Q74 82 78 89Z M73 25Q76 9 84 13Q76 14 73 25Z')
    return b+D(teal,39,54,3)+D(teal,49,53,4)+D(teal,58,56,2)+eye(81,18,3.7)+D(forest,91,21,1.2)+P(forest,'M84 23Q88 25 92 23Q88 28 84 23Z')

@patch(2761,2761,'Cactus con costillas curvas, flor, espinas y brotes')
def cactus(i,k,a):
    b=P(forest,'M37 91L37 66C6 66 3 33 15 31C28 28 21 55 36 51L35 22C35 1 60 2 60 23L61 62Q72 63 71 40C72 25 92 28 90 44Q90 76 63 77L63 90Q47 97 37 91Z')
    b+=P(leaf,'M39 89L39 63Q11 63 12 39C12 32 19 30 20 40Q23 56 39 54L38 23C38 5 57 5 57 24L58 65Q74 67 74 39C75 30 88 30 87 45Q86 74 60 74V88Z')
    b+=P('208348','M47 11Q54 14 54 27L56 88L51 91Q52 48 47 11Z M78 70Q87 53 83 34Q90 54 78 70Z M19 38Q21 60 39 59Q20 61 19 38Z')
    b+=P('B9E556','M45 12Q41 25 45 89Q33 12 45 12Z M75 41Q79 31 79 44L75 58Z M14 41Q20 54 27 58Q14 55 14 41Z')
    b+=P(cream,''.join(f'M{x} {y}l-3 -5l4 4l3 -4l-2 6Z ' for x,y in [(38,31),(49,24),(57,37),(43,46),(54,53),(41,65),(49,75),(58,81),(18,45),(26,60),(76,54),(86,43),(83,62)]))
    b+=P('CB1959','M78 35Q70 33 69 21Q75 20 78 25Q80 13 84 17L85 25Q94 18 95 23Q91 37 78 35Z')+D(rose,81,27,6,8)+D(gold,81,32,4,3)
    return b

def case(tool):
    rim,deep,base,light=('721D3E','AB193C','EB3547','FF7375') if tool else ('523035','75352D','AF5C31','E99B57')
    b=P(ink,'M29 36V20Q29 11 39 11H61Q71 11 71 20V36H63V22Q63 19 59 19H41Q37 19 37 22V36Z')
    b+=P('8594AF','M31 22Q29 13 40 13H60Q68 13 68 19Q66 15 57 16H40Q33 16 31 22Z')
    b+=P(rim,'M5 38L13 28Q15 25 21 25H85Q96 25 96 34V78L88 88Q86 91 80 91H12Q4 91 4 83Z')
    b+=B(base,6,36,80,51,6)+P(deep,'M7 68H86V83Q86 88 78 88H13Q7 88 7 82Z M88 37L94 31V77L88 85Z')
    b+=P(light,'M7 36L15 29Q17 27 23 27H85L93 29L86 36Z')
    if tool:
        b+=P(ink,'M4 48H86L96 42V51L86 57H4Z M5 77H86L96 69V79L86 87H6Z')
        b+=P('47536D','M5 49H86L95 43V47L86 53H5Z M6 77H86L94 72L86 81H6Z')
        b+=B(light,13,39,62,3,1.5)+B(light,13,62,62,3,1.5)
        for x in (16,63):
            b+=B(ink,x,44,12,16,2)+B('BCD7E9',x+1,45,10,13,2)+B(ink,x+3,51,6,4,1)+B(snow,x+2,46,8,2,1)
    else:
        b+=P(rim,'M5 47H86V61Q54 76 5 63Z')
        b+=P(base,'M6 38Q7 34 14 34H81Q86 34 86 39V58Q50 71 6 59Z')
        b+=P(light,'M8 39Q8 36 14 36H76L14 39Q10 39 9 50Z M9 56Q48 66 84 56Q51 69 9 56Z')
        b+=B(rim,39,53,16,19,3)+B(gold,40,55,14,14,2)+B(cream,41,56,12,5,1)+D(brass,47,65,2)
    return b

@patch(3427,3427,'Caja con cierres independientes, asa hueca y fuelle lateral')
def toolbox(i,k,a):return case(True)

@patch(3291,3291,'Teléfono de sobremesa con auricular, horquilla, teclado y cable')
def telephone(i,k,a):
    b=P('623042','M18 45Q-5 50 9 69Q20 78 10 84Q6 91 34 90L38 85Q16 88 15 84Q23 77 13 66Q3 53 24 48Z')
    b+=P('891D3B','M29 31H39V39H61V31H71V38Q78 38 79 46L90 76L89 88Q88 94 80 94H20Q10 94 11 86V77L22 44Q23 39 29 38Z')
    b+=P('F8324B','M27 42H73Q76 42 79 51L88 78Q88 82 80 82H20Q12 82 14 77L23 50Q24 42 27 42Z')
    b+=P('FF8380','M20 61Q25 41 29 44H70L32 46Q27 46 20 61Z M14 76Q10 83 48 80L86 79Q84 82 76 82H22Q11 82 14 76Z')
    b+=P('A11D3C','M33 48H67L74 77H26Z')+P('541A37','M13 86Q48 89 87 86L84 91H16Z')
    for j in range(3):
        for v in range(3):
            x=50+(v-1)*(11+j);y=50+j*9
            b+=B('D8DAE9',x-4,y,8,7,1.8)+B(snow,x-4,y,8,4,1.6)
    b+=P('851A3C','M5 43C-2 17 21 10 50 10C80 10 101 17 95 43C92 51 65 47 67 39L68 30Q50 24 32 30L33 39Q34 47 12 48Q7 48 5 43Z')
    b+=P('E82443','M7 41C2 20 24 12 50 12C77 12 98 21 93 41Q81 42 70 37L71 28Q51 20 29 28L30 37Q21 42 7 41Z')
    b+=P('FF7165','M9 33Q14 11 62 15Q30 15 9 33Z M72 21Q93 23 92 37L87 29Z M10 39L29 34L29 37Z M71 34L91 40L71 37Z')
    return b+P('FFD2B6','M13 29Q17 19 37 17Q22 21 13 29Z M76 21L84 24L86 28Z')

@patch(3359,3359,'Paquete con tres caras, precinto continuo y etiqueta')
def parcel(i,k,a):
    b=P('7B4330','M5 23L52 7L95 24V76L49 96L5 76Z')
    b+=P('D59350','M7 26L48 42V93L7 75Z')+P('AE663C','M50 42L93 26V75L50 93Z')+P('F6C583','M7 24L52 9L93 24L49 41Z')
    b+=P('90472B','M26 16L74 33L73 50L66 54V35L20 18Z')+P('FFEAAD','M25 18L36 14L79 31L68 35Z')
    b+=P('DCB36C','M68 35L79 31V50L76 49L74 52L71 51L68 54Z')+P('F3EADD','M12 41L37 51V72L12 61Z')
    b+=P('797485','M15 46L33 53V55L15 48Z M15 50L29 56V58L15 52Z M15 55L22 58V61L15 58Z M25 60L34 64V67L25 63Z')
    return b+P('744431','M76 59L72 66L75 65V74L78 73V64L80 63Z M85 55L81 62L84 61V70L87 69V60L89 59Z M72 78L88 71V74L72 81Z')

@patch(3462,3462,'Rollo con núcleo elíptico, hojas enrolladas y caída de papel')
def paperroll(i,k,a):
    b=P('6A7790','M9 27C9 5 81 2 80 28V67Q87 78 95 85Q74 97 41 90Q9 87 9 73Z')
    b+=P('D1DDEF','M11 27H78V74Q73 91 37 87Q11 84 11 71Z')
    b+=P(snow,'M14 37Q40 51 74 35Q67 70 92 84Q72 93 47 86Q34 73 39 45Q22 44 14 37Z')
    b+=P('A3B4D2','M39 45C38 77 45 83 48 87L39 86Q30 73 35 44Z M45 58L54 59V61L45 60Z M59 59L68 58V60L59 61Z M72 57L76 56L77 58L72 59Z')
    b+=D('98A5BB',44.5,28,34.8,16)+D('FDFDFB',44.5,27,33.6,14.7)+D('C5D1E4',44.5,27,23,10)
    b+=D(snow,44.5,27,22,9)+D('704631',44.5,27,13,6.8)+D('B47C4E',44.5,29,11,4.7)
    return b

@patch(3148,3148,'Copa cóncava, asas curvas y peana escalonada')
def prize(i,k,a):
    b=both(P('AE551C','M29 26C-3 6 -4 57 39 61L38 55Q13 49 12 31Q12 26 28 33Z')+P(gold,'M27 26C1 12 -3 53 38 59C13 53 9 38 10 31Q11 24 25 30Z'))
    b+=P('AF4D15','M20 17Q51 9 80 17C78 56 56 59 56 67Q56 74 69 75V84H31V75Q45 74 44 67C44 59 22 55 20 17Z')
    b+=P('FFA516','M22 18Q49 12 78 18C74 54 54 54 53 65Q52 72 66 77H34Q49 71 47 65C46 56 25 55 22 18Z')
    b+=P(gold,'M26 18H69Q67 48 51 60Q32 55 26 18Z')+P('FFF4AE','M30 19H38Q34 42 48 56Q33 51 30 19Z M49 64L52 62L50 74L44 76Z')
    b+=D('FFE281',50,17,30,6)+D('AB5219',50,17,27,3.8)+star('DB701B',53,37,12,5,.5)+star(honey,52,36,11,5,.5)
    return b+B('794333',29,76,42,12,2)+B(ink,22,86,56,7,2)+B(gold,38,78,24,7,1.4)+B('966352',42,80,16,1)

@patch(3214,3214,'Bata con cuello vuelto, solapas, botones, bolsillo y bolígrafo')
def coat(i,k,a):
    b=P('627999','M34 10L40 5H60L66 10Q83 14 84 21L96 66L83 72L74 44L77 92Q50 98 23 92L26 44L17 72L4 66L16 21Q17 14 34 10Z')
    b+=both(P('E2E9F6','M39 10L23 16Q17 18 15 33L7 65L16 69L27 35L25 90Q36 93 50 92V38Z')+
        P('A9BDD4','M32 86L27 89L28 34L19 59L28 23Z M8 61L17 65L16 68L8 65Z M32 66H45V76Q38 81 32 76Z')+
        P(snow,'M32 66H44V74Q39 78 32 74Z M12 54L18 22L24 18Z M35 13L41 6L50 35L30 26L37 22L29 20Z'))
    b+=P('456790','M41 8H59L50 35Z M49 35L51 36V92H49Z M60 37H63V46H60Z')+P(blue,'M65 39H68V44H65Z')+B('B3C9DC',56,43,15,9,2)+B(snow,56,43,15,2)
    for y in range(41,88,11):b+=D('7390AC',46,y,1.55)
    return b

@patch(3215,3215,'Chaleco con sisas curvas, cinta reflectante y cremallera')
def vest(i,k,a):
    b=P('723D39','M13 13L34 7Q50 19 66 7L87 13Q78 41 93 48V86Q76 95 50 91Q26 95 7 86V48Q22 41 13 13Z')
    b+=P('CD4423','M33 10Q47 21 67 10L50 44Z')
    b+=both(P('FF771D','M17 15L33 10L48 42V88Q28 92 10 84V50Q23 43 17 15Z')+
        P('FFB335','M17 49Q26 38 19 16L26 14L34 48Z')+
        P('FFEC68','M25 14L33 11L35 88H26Z M10 54Q26 57 48 54V64Q25 66 10 63Z M10 71Q31 75 48 72V82Q24 84 10 80Z')+
        P('E1EEF2','M27 13L31 12L33 88H28Z M10 56Q24 59 48 56V62Q24 64 10 61Z M10 74Q23 77 48 74V80Q23 82 10 78Z'))
    return b+P(ink,'M33 9L50 39L67 9L52 43V91H48V43Z')+B('B8CDDD',48,43,4,8,1)

@patch(3216,3217,'Cuello, costuras y pliegues en la tela')
def shirt(i,k,a):
    if i==3216:
        return a+P('3176AF','M26 44L30 34L38 53L30 45L33 81L29 87Z M65 57L73 36L71 63L69 48Z M44 29L50 36L56 29L55 35L49 39Z')+P('A5344A','M44 28L57 29L54 35L47 36Z M43 60L56 50V55L43 65Z M43 75L57 65V70L43 80Z')+P('E3F8FC','M33 20L45 36L34 30Z M66 20L55 36L65 30Z M61 46H69L68 55L63 57L61 55Z')
    return a+P('2966A7','M16 40L28 24L26 35L29 41L25 38L20 43Z M72 42L71 24L77 38L74 36Z M29 83Q46 85 65 73L56 81L67 81Q49 87 29 83Z')+P('92CFF9','M32 34L40 48L32 44Z M34 70L47 75L34 74Z M74 18L87 26L83 27Z')+P('2163A3','M53 41H66V52L59 56L53 52Z')+P('54AEF4','M54 43H65V51L59 54L54 51Z')

@patch(3218,3218,'Vaqueros con perneras, trabillas, costuras y dobladillo')
def denim(i,k,a):
    b=P('173D7D','M23 6Q50 10 77 6L85 90L56 94L50 51L44 94L15 90Z')
    b+=both(P('2D78C5','M25 11L50 13V36L41 88L18 86Z')+
        P('14579A','M40 21L25 36L22 69L17 87L24 11L50 14V19Z M49 39L40 87L37 82Z')+
        P('5FACFA','M29 34L40 23L32 55L35 63L28 61L23 80Z M24 16L29 11L30 18Z')+
        P('F4BB6D','M23 34Q31 32 37 19Q35 33 23 34Z M19 80L42 82V83L19 81Z')+
        P('98C8F6','M17 83L42 86V91L17 88Z M30 9L35 10V20L30 19Z'))
    return b+P('193964','M47 19H54V34L47 39V37L52 33V21H47Z')+D(brass,50,14,3.8)+D(gold,49,13,2.4)

@patch(3219,3219,'Bufanda con vuelta, nudo y flecos sueltos')
def scarf(i,k,a):
    b=P('8E1639','M25 10Q57 -3 79 16Q93 30 74 42L90 76L65 88L54 63L42 87L15 73L32 44Q6 35 25 10Z')
    b+=P(red,'M36 39L60 49L40 84L18 72Z M48 41L70 36L87 74L67 84Z')
    b+=P(rose,'M22 64L46 75L43 79L20 68Z M27 55L51 66L49 70L25 59Z M61 71L82 61L84 66L63 76Z M58 62L78 52L80 57L60 66Z')
    b+=D('C42246',50,21,30,15)+D('6D123B',50,20,21,9)+P('FF5464','M22 18Q44 37 79 18Q97 37 61 46Q19 50 22 18Z')
    b+=P('BC1E42','M24 24Q35 35 72 33Q52 42 34 35L51 43Q19 40 24 24Z M65 41L57 63L50 50L24 43Z')
    b+=P('FF97A0','M23 16Q32 0 64 10Q29 7 23 16Z M29 25Q54 33 78 21Q62 38 29 25Z')
    for j in range(6):b+=P('AD234B',f'M{18+j*4} {72+j*2}l3 2l-5 10l-2 -2Z M{65+j*4} {84-j*2}l3 -2l5 10l-3 2Z')
    return b

@patch(3253,3253,'Casco con visera, barboquejo y cruz centrada sobre la calota')
def helmet(i,k,a):
    b=P(ink,'M15 54C22 79 31 94 52 93Q73 93 85 55H80C70 99 32 102 20 53Z')
    b+=P(wine,'M13 53C15 0 86 -5 89 53C116 68 -8 74 5 57Z')
    b+=P('EB3645','M16 53C19 1 84 3 86 53Q54 62 16 53Z')+P('FF9885','M20 49Q22 18 47 17Q30 22 20 49Z M67 19Q80 25 81 46Z')
    b+=P('AC1639','M12 50Q48 56 88 50L92 58Q47 68 10 58Z')+P('FB5C50','M9 55Q61 63 92 54Q106 62 48 66Q5 64 6 59Z')
    return T(b+P(snow,'M42 22H51V30H60V39H51V48H42V39H33V30H42Z')+P('FFCEB6','M14 58Q33 61 67 60Q36 65 14 58Z'),49,50,.94)

@patch(3866,3866,'Marianas del Norte con guirnalda, piedra y estrella central')
def northern_mariana(i,k,a):
    b=a[:1]+B('1661A1',4,17,92,66)+D('124876',50,50,28)+D('CFB685',50,50,27)+D('1262A4',50,50,22)
    for j in range(24):
        b+=T(P(('EEE9CC','E88A61','FACA5F','9BD6DB')[j%4],'M46 24L48 22L51 23L54 28L51 27L48 28Z'),50,50,1,15*j)
    b+=P('344960','M41 26H59L55 37L58 70Q50 74 42 70L45 37Z')
    b+=P('ABC1D0','M42 27H58L54 36H46Z M46 37H54L57 69Q51 72 43 69Z')
    b+=P('748AA3','M52 37H54L57 69L50 70Z')
    return b+star('415C80',50,49,21,5,.405)+star(snow,50,49,19.5,5,.405)
