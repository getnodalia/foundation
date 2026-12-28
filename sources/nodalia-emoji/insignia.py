# SPDX-License-Identifier: OFL-1.1
"""Small heraldic studies. Coordinates precede the common cloth transformation.
Motif reference: Flag Institute, Flying Flags in the United Kingdom (2024), pp. 9–11.
The figures are redrawn, with plain ribbons at this scale.
"""
from heraldry import paths as p, badge, waves, both, crown, pip, put as T, line
updated=set()
def refine(t):
    from flags import rect as b, circ as o, jack, sun
    def ensign(code,a,s=.68,y=50):
        t[code]=b('r' if code=='BM' else 'n')+jack()+T(a,73,y,s)
        updated.add(code)
    def ribbon(c='y'):
        return p(c+" M19 71L31 74Q50 88 69 74L81 71L75 79L79 84L70 82Q50 95 30 82L21 84L25 79Z")
    # Leave a channel of white between the three dolphins.
    d=p('o M41 54Q31 51 35 41Q38 33 46 32L49 29L50 32Q55 31 60 35L65 32L64 36L67 40L59 37Q45 33 43 41L47 42L42 45Q39 49 43 53Z')+o('f',38,47,1.3)
    ensign('AI',badge('w','m')+p('a M29 60H71Q68 71 50 79Q32 72 29 60Z')+sum((T(T(d,51,47),50,44,.72,j) for j in (0,120,240)),[]))
    ship=p('k M23 58L39 60L77 57L67 68H39Z M48 24H51V60H48Z M33 36H36V61H33Z M64 33H67V60H64Z|j M34 62H70L66 66H40Z|r M50 24L62 28L50 31Z')
    for x,y,w in [(28,39,12),(42,32,16),(60,36,13)]:
        for dy in (0,10):
            ship+=p(f'w M{x} {y+dy}h{w}q-3 5 0 9h-{w}q-3 -5 0 -9Z')
    ship+=pip('y',(42,63,1.4),(50,63,1.4),(58,63,1.4))
    sheep=p('k M40 38H43V46H40Z M57 39H60V46H57Z|g M32 45H68L62 49H39Z')+pip('w',(41,36,6),(48,35,7),(54,36,6),(60,36,6),(38,32,5),(34,34,3))+o('k',36,31,1.2)
    ensign('FK',badge('a','w')+waves()+sheep+T(ship,50,62,.61)+ribbon('j'),.62,48)
    bird=p('k M33 32L41 29Q44 26 49 31L65 39L52 37L51 42H48V37L43 35L42 31Z|s M45 31L55 34L58 37L47 35Z')
    ensign('SH',badge('t','w')+b('y',27.5,26,45,17)+bird+waves()+p('j M28 45L33 52L35 48L42 66L34 68L29 60Z')+T(ship,55,59,.59))
    lion=badge('w','k')+p('g M30 61Q48 56 70 61Q67 70 50 78Q36 73 30 61Z|r M37 33L42 31L43 25L50 27L58 25L60 32L65 33L60 38L65 42H37L39 37Z M32 39L43 44L38 64L31 60L36 51Z M68 39L57 44L62 64L69 60L64 51Z')+pip('k',(46,32,1.5),(54,32,1.5),(50,36,1.8))
    ensign('BM',lion+T(badge('a','f')+waves()+T(ship,49,49,.77,-17),50,51,.46)+pip('r',(38,45,4),(62,45,4)))
    harp=p('k M34 58L47 45L52 60L45 69Z|y M34 57L46 45L44 51L38 57L46 65V51L49 50V67H45Z M41 54L43 53V63L41 61Z')
    ensign('MS',badge('t','w')+p('j M28 59H72Q70 70 50 79Q34 74 28 59Z|f M48 27H52V65H48Z M39 32H61V36H39Z|e M55 36L61 39L59 47L63 70L50 72L55 49Z|g M56 41L58 52L54 69H51Z|u M59 41L57 46L46 52L45 49L54 44Z M55 38L48 43L46 40L48 34L50 36L50 39Z')+o('f',58,36,5)+o('u',56,36,3.4)+harp)
    lamp=p('y M46 50H55L53 54H48Z M46 49L47 45L49 49Z')
    ensign('VG',badge('e','w')+p('w M49 34H54L57 42L55 47L59 69L48 71L49 48L42 52L41 49L48 42Z|m M54 51L55 68L51 69Z')+o('j',52,32,4.7)+o('u',50,32,3.1)+sum((T(lamp,x,y,.81) for x in (34,66) for y in range(31,64,7)),[])+T(lamp,42,50,.84)+ribbon(),.62,48)
    shell=p('d M31 29L39 34L43 30Q51 40 42 48L36 43L31 44L34 39Z|i M33 32L38 36L43 32Q48 39 42 46L40 40L34 42L36 38Z|p M41 35L44 39L42 43Z')
    bug=p('f M54 30L59 35H62L67 29L64 36L70 33L66 37L70 40L65 39L69 44L64 42L63 49H58L57 42L52 45L56 40L51 42L56 37L52 35L57 36Z|o M59 37H63V42H59Z M59 43H63V45H59Z')
    cactus=p('e M39 67L45 54H55L61 67Q49 73 39 67Z|l M44 68L47 56L47 69Z M52 56L56 68L53 69Z')+o('d',50,52,5)+o('r',49,51,3)
    ensign('TC',badge('y','w')+shell+bug+cactus)
    leaves=both(p('g M34 29L20 21L21 32L9 28L16 43L26 40L13 52L18 64L25 54L22 70L30 61Z|y M32 30Q14 19 20 39L16 34Q13 18 32 25Z M32 45L15 53L20 56Z M27 57L21 64L25 74Z'))
    helm=p('s M37 21L42 12L60 8L63 21L54 28L51 35L38 31Z|w M41 19L62 14L61 17L45 22Z|k M43 15L56 11L60 14L44 17Z')
    ensign('PN',leaves+badge('b','y')+p('y M28 54L50 26L72 54L68 62L50 76L32 62Z|g M30 57L50 32L70 57L66 65L50 78L34 65Z|y M48 52H52V69L61 62L57 62L64 58L63 66L62 64L50 73L38 64L37 66L36 58L43 62H39L48 69Z M42 54H58V57H42Z|w M46 43H54V51H46Z')+helm,.54,53)
    # Lobsters flank the counterchanged birds. Mantling and crest at the top.
    lobster=p('j M16 27Q4 19 7 56Q2 22 17 24L22 34L28 30L24 40L28 45L22 44L25 50L19 49Q17 64 28 67L30 62L36 72Q7 77 9 44Z|o M14 35L20 34L17 53H12Z|f M12 56L19 54L19 57L12 59Z M15 62L21 60L22 63L16 65Z')
    gull=p('w M29 43L35 35L44 32L38 38Z')
    ensign('TA',both(lobster)+badge('t','w')+p('w M28 50H72Q72 71 50 78Q28 71 28 50Z M44 49L50 39L56 49Z|b M44 50H56L50 60Z')+both(gull+p('b M30 52L42 57L48 65L38 62Z'))+T(crown(),50,37,.71)+T(ship,50,13,.44)+ribbon('w'),.48,51)
    penguin=p('k M69 35L76 23Q87 20 90 44L94 71L76 68L71 55Z|w M75 29Q72 61 85 67L77 67Q66 57 75 29Z|y M67 28L76 24L85 28L74 28Z')
    seal=p('s M32 27L31 36Q21 39 30 63L20 55L18 65L34 69L10 73Q1 55 15 44Q15 19 32 27Z|m M22 30L29 33L20 35L17 48Z')
    gs=badge('b','w')+both(p('w M28 28L35 38L29 49Z M30 50L40 59L35 66Z'))+p('e M29 27H71L50 77Z|y M41 34L58 36L54 43L59 54L50 61L46 50L39 47L42 43L49 44Z')
    stag=p('j M36 9L39 4L46 12L49 6L46 16L64 14L62 25H59V19H46V25H42L41 16L34 14L39 12Z')
    ensign('GS',seal+penguin+T(gs,50,53,.86)+ribbon()+stag,.47)

