# SPDX-License-Identifier: OFL-1.1
"""Shared silhouette, lighting accents and high-detail masters. Coordinates in 100 em."""

from polish import *

masters = {}


def master(key, art):
    assert key in groups and key not in masters, key
    masters[key] = art


def inkpath(c, d):
    return layer(C.get(c, c), d)


def disc(c, x, y, r, b=None):
    return dot(C.get(c, c), x, y, r, b)


def line(c, w, *pts):
    return stroke(C.get(c, c), w, *pts)


def mirror(a):
    return a + put(a, mirror=True)


def sparkle(x, y, r):
    return star("FFFDF3", x, y, r, 4, 0.34)


def blush_soft(x, y, s=1):
    return sum(
        (
            dot(
                mix("FFB433", "FF7149", i / 6),
                x,
                y,
                (17 - i * 1.1) * s,
                (11 - i * 0.8) * s,
            )
            for i in range(7)
        ),
        [],
    )


def lens(x, y, r, gx, gy, p):
    # Warm lid, ivory globe, chestnut iris, two reflections from the same light.
    a = dot("D27720", x, y - 1, r + 1.6) + dot("FFB867", x, y + 1, r + 0.8)
    a += dot("FDFDF9", x, y, r)
    u, v = x + gx, y + gy
    a += (
        dot("793D2E", u, v, p + 1.1)
        + dot("45263A", u, v - 0.6, p)
        + dot("261C2E", u, v - 1, p * 0.82)
    )
    a += layer(
        "B76C42",
        f"M{u - p * 0.77} {v + p * 0.43} q{p * 0.66} {p * 0.61} {p * 1.49} 0 q{-p * 0.72} {p * 0.92} {-p * 1.49} 0Z",
    )
    a += dot(snow, u - p * 0.34, v - p * 0.39, p * 0.31) + dot(
        "FFF7E6", u + p * 0.41, v + p * 0.22, p * 0.14
    )
    return a


def distorted():
    a = orb(gold) + blush_soft(23, 64, 0.94) + blush_soft(77, 64, 0.94)
    a += layer(
        "9B501F",
        "M12 25Q17 12 29 11C34 11 34 15 30 16Q20 16 12 25Z M88 25Q83 12 71 11C66 11 66 15 70 16Q80 16 88 25Z",
    )
    a += lens(24.8, 43, 22.75, 0, 0, 15.1) + lens(75.2, 43, 22.75, 0, 0, 15.1)
    a += layer("F89633", "M40 73Q47 75 58 72Q55 82 44 79Z")
    a += layer("6E3037", "M40 72Q43 69 50 70Q57 69 60 72C58 80 42 80 40 72Z") + dot(
        "F78776", 50, 75.6, 5.2, 1.45
    )
    return a


master("🫪", distorted())


def render(k, sub, orig):
    from repairs import contrast
    return contrast(k, _render(k,sub,orig))

def _render(k, sub, orig):
    from additions import custom
    from hands import hand
    from objects import refinements
    from contour import anatomy, revised
    from relief import plates
    from aviary import birds
    from fauna import beasts
    from polish800 import new
    from kitchen import dishes
    from repairs import fixes
    from optics import designs
    selected=custom.get(k) or designs.get(k) or fixes.get(k) or dishes.get(k) or new.get(k) or beasts.get(k) or birds.get(k) or plates.get(k) or anatomy(k) or revised.get(k) or hand(k) or refinements.get(k) or masters.get(k)
    if selected:
        a = fit(selected)
        if groups[k] in (
            "Objects",
            "Food & Drink",
            "Animals & Nature",
            "Activities",
            "Travel & Places",
        ):
            return put([("75809B", d, m) for _, d, m in a], 50, 51.9, 1.005) + a
        return a
    a = finish(k, sub, orig(k, sub))
    if (
        groups[k]
        in (
            "Objects",
            "Animals & Nature",
            "Food & Drink",
            "Travel & Places",
            "Activities",
            "Symbols",
        )
        and sub != "time"
    ):
        return glaze(a)
    return a


def paths(data):
    a = []
    for row in data.strip().splitlines():
        c, d = row.strip().split(" ", 1)
        a += inkpath(c, d)
    return a


def dots(c, *points):
    return sum((disc(c, *p) for p in points), [])


def rect(c, x, y, w, h, r=2):
    return box(C.get(c, c), x, y, w, h, r)


def coast():
    a = paths("""
    FFD965 M36 18L1 4L1 37L38 27Z M60 19L92 6L97 36L60 27Z
    FFEFA9 M35 20L1 12V24L34 24Z M63 21L94 14L96 26L63 24Z
    t M3 85Q16 80 37 84L70 85Q81 78 97 82L95 92L68 95H17Z
    n M11 90L19 77L35 73L65 74L81 80L90 91Z
    s M11 90L19 77L35 73L25 88Z M74 81L81 80L90 91L81 88Z
    k M25 82L35 32H65L75 82Q50 91 25 82Z
    z M28 81L37 33H63L72 81Q50 88 28 81Z
    r M36 37H64L66 48Q50 53 34 48Z M32 59Q50 64 68 59L70 69Q51 76 30 69Z
    C43B43 M57 37H64L66 48L59 50Z M60 61L68 59L70 69L61 71Z
    D3DCEB M59 50L66 48L68 59L60 61Z M61 71L70 69L72 81L63 83Z
    """)
    a += rect("n", 35, 13, 30, 20) + rect("y", 39, 15, 22, 15) + disc("w", 50, 22, 6)
    a += paths("""
    k M29 15Q30 11 47 4V1H53V4Q70 11 71 15Z
    r M31 13L50 4L69 13Z
    h M36 12L50 4L43 12Z
    n M25 30H75L68 37H32Z M44 84V77C44 69 56 69 56 77V84Z
    """)
    for x in [27, 34, 66, 73]:
        a += line("n", 2, (x, 23), (x, 31))
    a += line("n", 2, (27, 23), (34, 23)) + line("n", 2, (66, 23), (73, 23))
    a += (
        rect("n", 47, 50, 6, 9, 3)
        + disc("y", 51, 79, 1.3)
        + line("w", 2, (10, 88), (19, 88))
        + line("a", 2, (29, 91), (46, 91))
        + sparkle(87, 86, 4)
    )
    return a


master("🛙", coast())


def chest():
    a = paths("""
    67373B M10 44L9 22Q9 9 23 9H77Q91 9 91 22L89 44Z
    f M13 30V21Q14 12 23 12H76Q86 12 87 23V30Z
    j M14 16Q17 11 23 11H77Q84 11 86 16Z
    y M20 9H28V35H20Z M72 9H80V35H72Z
    o M10 25H90V31H10Z
    d M12 30H88V47H12Z
    k M5 51L93 51L88 86Q88 91 81 91H17Q11 91 10 85Z
    f M8 54H91L86 87H14Z
    713330 M11 65H89V69H11Z M13 76H87V79H13Z
    j M27 70H40L31 72Z M58 80H74L63 82Z
    """)
    for x, y, r in [
        (28, 39, 9),
        (43, 38, 10),
        (58, 33, 8),
        (75, 39, 10),
        (15, 45, 8),
        (34, 45, 8),
        (67, 45, 10),
        (83, 48, 8),
    ]:
        a += (
            disc("o", x, y, r)
            + disc("y", x, y - 2, r - 1)
            + disc("u", x - 1.6, y - 4, r * 0.56, r * 0.34)
        )
    a += paths("""
    t M18 41L26 32H37L44 43L30 58Z
    a M18 41L26 32H37L31 40Z
    c M24 41L31 40L30 54Z
    i M51 45L60 35L71 40L72 49L62 57Z
    p M51 45L60 35L62 43Z
    o M13 51H24L27 88H16Z M76 51H87L84 88H73Z
    y M14 52H21L24 86H17Z M77 52H83L81 86H74Z
    """)
    a += (
        rect("o", 4, 48, 92, 11, 3) + rect("y", 4, 47, 92, 8) + rect("y", 12, 84, 76, 6)
    )
    a += (
        rect("f", 38, 48, 24, 24, 6)
        + rect("y", 38, 45, 24, 24, 6)
        + rect("u", 40, 46, 19, 4)
    )
    a += disc("d", 50, 55, 4) + inkpath("d", "M48 56L46 64H54L52 56Z")
    a += (
        dots("f", (19, 63, 2), (81, 63, 2), (21, 81, 2), (79, 81, 2))
        + sparkle(30, 37, 8)
        + sparkle(71, 45, 5)
        + sparkle(85, 10, 9)
    )
    return a


master("🪎", chest())


def rock(x, y, s, angle):
    return put(
        paths("""
    945637 M25 48L36 30L58 26L75 44L69 66L47 76L27 66Z
    j M25 48L36 30L58 26L61 43L43 53Z
    f M43 53L61 43L75 44L69 66L47 76Z
    d M62 59L75 44L69 66L47 76Z
    u M29 46L36 31L53 28L40 35Z
    """),
        x,
        y,
        s,
        angle,
    )


a = paths("""
e M7 12L12 7L42 9L46 16L26 34L8 38Z
l M8 9Q22 1 43 9L36 13L9 15Z
f M7 15L42 13L41 31L29 37L34 53L51 62L55 71L76 85L91 92H6Z
j M7 15L40 13L27 28L14 40L6 55Z M14 60L29 37L34 53L50 62L25 63Z M19 90L37 67L41 78L68 91Z
d M41 31L29 37L22 49L23 34L11 37L28 25L40 16Z M34 53L50 62L32 62L27 70Z M47 74L73 85L61 86Z
u M7 17L21 16L7 25Z
""")
a += dots(
    "u", (49, 37, 6), (55, 47, 5), (65, 58, 7), (75, 72, 8), (81, 80, 10), (88, 84, 7)
)
a += (
    line("o", 3, (52, 16), (65, 32))
    + line("j", 2.4, (64, 22), (73, 31))
    + line("j", 3, (47, 46), (53, 53))
)
for p in [
    (47, 24, 0.21, 34),
    (60, 35, 0.18, 0),
    (75, 48, 0.46, 15),
    (60, 60, 0.27, 20),
    (90, 68, 0.19, 43),
    (71, 78, 0.31, -7),
    (42, 41, 0.12, 0),
]:
    a += rock(*p)
master("🛘", a)
a = (
    paths("""
r M14 50L48 7L46 26L96 3L77 44L93 38L53 85Z
o M19 53L43 19L39 37L88 12L66 52L80 49L46 82Z
y M22 55L47 39L44 49L78 23L52 64L66 59L46 80Z
z M26 55L62 40L51 60L35 69Z
""")
    + disc("d", 33, 65, 30)
    + disc("f", 32, 64, 28)
    + disc("j", 28, 59, 23)
)
for x, y, r in [(19, 53, 7), (39, 48, 5), (42, 70, 10), (19, 76, 4), (30, 62, 2)]:
    a += disc("u", x, y + 1, r) + disc("f", x, y, r) + disc("d", x, y - 1, r * 0.76)
a += (
    star(gold, 14, 22, 10)
    + star(O, 77, 82, 6)
    + dots("o", (24, 10, 2), (86, 68, 3), (60, 91, 3))
)
master("🪋", a)

# Distinguish the three startled faces by the eye line and lip tension.
a = orb(gold) + blush_soft(25, 58, 1.08) + blush_soft(75, 58, 1.08)
a += mirror(inkpath("AE561F", "M15 27Q21 13 34 15Q37 17 34 19Q23 19 15 27Z"))
a += lens(30, 41, 15, 1, 1, 8.2) + lens(70, 41, 15, -1, 1, 8.2)
a += mirror(paths("FFAD74 M17 62L20 57Q22 56 22 58L19 63Z M24 64L27 59L29 60L26 65Z"))
master("😳", a + rect("d", 40, 70, 20, 5, 2.5))

a = orb(gold) + eyes("open") + put(lips("flat"), angle=5)
a += paths("""
FFE88B M49 5L39 26L49 25L42 45L61 18H51L61 6Z M61 95L70 79L62 78L68 62L52 81L62 82L55 96Z
8C4030 M46 5L37 27L48 24L41 46L58 17L49 19L57 5Z M59 96L69 77L61 77L68 61L51 82L60 81L53 97Z
92401E M54 23L67 19L72 25L66 22Z M59 74L51 73L45 64L52 71Z M5 52L19 55L16 50L28 55L12 44L14 51L4 48Z
FB9325 M30 4L39 2L36 12Z M72 90L82 81L81 93Z
""")
master("🫫", a)
a = put(
    orb(gold) + eyes("open") + disc("d", 49, 69, 7, 10) + disc("i", 49, 75, 4, 2.6),
    50,
    50,
    0.85,
    12,
)
for x, y, s in [(9, 15, 1), (3, 24, 0.7)]:
    a += mirror(
        inkpath(
            "AC582C" if x == 9 else "F3992D",
            f"M{x + 5} {y}Q{x - 9} 48 {x + 5} {100 - y}Q{x - 2} 48 {x + 5} {y}Z",
        )
    )
master("🫨", a)
a = orb(gold) + mirror(
    paths("""
AD5534 M18 29Q30 28 39 19Q43 18 42 22Q39 29 18 29Z
DA8043 M13 42Q28 37 44 43C45 70 17 74 13 42Z
A25542 M15 43H42Q38 74 15 51Z
z M16 43H42C41 57 20 57 16 43Z
d M25 43H39C40 56 24 55 25 43Z
k M27 43H37C38 53 26 54 27 43Z
FFA84B M14 41Q26 29 43 40Z
d M11 40Q30 42 44 39L44 44Q25 47 11 40Z
""")
    + disc("w", 30, 46, 1.6)
    + inkpath("8F463B", "M21 57Q33 62 41 55Q36 65 21 57Z")
)
master(
    "🫩", a + inkpath("d", "M39 75Q40 67 52 69Q61 70 61 74Q59 76 54 74Q46 73 39 75Z")
)
a = paths("""
o M8 9L35 25L51 1L58 25L89 13L78 37L98 59L77 62L89 88L58 79L41 98L38 75L9 87L21 59L1 44L25 36Z
y M15 17L35 31L50 9L57 35L83 19L73 41L94 56L69 59L84 82L54 74L43 92L41 71L15 82L27 58L6 45L29 37Z
""")
for x, y, r in [
    (28, 39, 19),
    (52, 33, 18),
    (70, 44, 19),
    (73, 61, 17),
    (48, 65, 21),
    (24, 59, 16),
]:
    a += disc("n", x, y, r + 1.6)
for x, y, r in [
    (28, 39, 19),
    (52, 33, 18),
    (70, 44, 19),
    (73, 61, 17),
    (48, 65, 21),
    (24, 59, 16),
]:
    a += disc("s", x, y, r) + disc("m", x - 1, y - 3, r - 1)
a += (
    paths("""
w M16 41Q16 22 34 26Q22 27 16 41Z M39 28Q45 13 60 22Q48 20 39 28Z
n M29 50C24 68 57 74 62 51Q48 71 33 55L42 56Z M71 48Q76 31 51 35Q82 27 71 48Z
w M23 74Q42 91 62 69Q50 94 23 74Z
r M5 30L23 34L17 41L40 40L14 51L17 43L3 43Z M59 72L76 49L75 61L95 56L73 73L74 65Z
""")
    + star(red, 66, 21, 14, 5)
    + star(O, 24, 76, 11, 5)
    + sparkle(48, 44, 9)
)
master("🫯", a)

a = mirror(
    paths("""
d M50 9Q22 5 17 29L6 39L13 40Q6 48 4 70L12 66L9 85L18 80L16 91L33 89L41 96L50 93Z
f M50 14Q23 10 18 35L12 38L17 39Q8 52 9 61L19 55L14 76L26 69L22 85L35 78L46 90L50 78Z
j M15 54L24 36L29 35Z M19 70L24 54L28 55Z M26 78L31 65L36 70Z
""")
)
a += paths("""
d M18 35Q24 6 46 8L38 3Q53 0 59 10L78 6L68 20L72 29Z
j M25 35Q30 12 59 18L51 11Q71 16 76 38Z
d M21 41Q23 20 50 32Q72 20 79 41Q77 73 50 79Q24 73 21 41Z
j M24 41Q28 23 50 37Q73 24 76 41Q75 54 64 54Q78 69 50 76Q21 69 36 54Q24 55 24 41Z
u M32 63Q41 52 50 55Q68 54 69 66Q53 80 32 63Z
""")
a += mirror(
    disc("d", 36, 44, 6, 7) + disc("k", 36, 45, 4.6, 5) + disc("w", 34, 42, 1.9)
)
a += (
    disc("d", 50, 52, 10, 6)
    + dots("k", (46, 54, 2), (54, 54, 2))
    + disc("j", 48, 49, 4, 1.2)
)
a += paths("""
d M34 60Q48 65 67 59Q60 78 34 60Z
z M39 62L44 69L46 63Z M55 63L59 69L62 61Z
""")
master("🫈", a)

a = (
    paths("""
k M4 55C6 42 24 28 42 29Q50 11 64 7L60 32Q73 36 80 47Q85 31 97 30L89 50Q99 59 96 73Q83 68 80 57Q60 83 23 76Q5 72 4 55Z
n M8 48Q21 31 43 31L54 33Q26 33 8 48Z
m M5 60Q21 66 40 56L39 48Q54 54 68 54L78 51Q59 78 28 75Q10 73 5 60Z
w M7 61L18 64Q33 64 40 58L39 48Q54 54 68 54Q34 83 7 61Z
k M46 54Q69 57 65 85Q50 80 46 54Z
n M49 56Q61 60 63 77Z
w M24 45Q28 34 42 39Q38 47 24 45Z
""")
    + disc("n", 16, 51, 3.8)
    + disc("w", 15, 50, 1.6)
    + dots("c", (16, 22, 4), (30, 14, 2.7), (7, 32, 2))
)
master("🫍", a)

# Brass, strings, textiles and tools.
a = paths("""
f M18 14L29 14L23 83L13 91Z
o M17 11L26 11L21 84L15 86Z
u M18 16H21L18 76H16Z
""")
for i in range(8):
    x = 28 + 6 * i
    a += line("f" if i in (0, 4) else "j", 2.4, (x, 18 + 3.45 * i), (x, 81 - 1.6 * i))
a += (
    paths("""
f M12 92Q28 74 53 69Q76 59 78 28L93 20Q89 71 50 84L42 92Z
o M14 88Q27 75 55 66Q73 59 79 29L91 20Q86 68 48 81L37 89Z
y M15 85Q35 72 56 65Q74 55 80 32Q74 65 50 72L35 79Z
f M10 22Q14 -4 43 15Q70 39 85 12L92 22Q77 52 45 30Q28 15 21 24Z
y M10 18Q16 -3 44 14Q67 34 85 10L92 19Q76 48 44 25Q24 10 20 21Z
u M13 16Q21 2 41 13Q19 6 13 16Z
""")
    + rect("y", 8, 85, 38, 7)
    + rect("o", 6, 91, 42, 4)
    + disc("y", 19, 14, 9)
    + disc("f", 19, 14, 4)
    + disc("y", 86, 14, 8)
    + sparkle(87, 13, 6)
)
for i in range(6):
    a += disc("f", 28 + i * 7, 14 + i * 3 if i < 4 else 26, 1.6)
master("🪉", a)

a = (
    paths("""
o M13 35H70V41H14Q4 41 4 51Q4 61 14 61H85V67H14C-5 67 -5 35 13 35Z
y M13 35H70V38H13Q-4 42 8 59Q-4 52 5 41Z M13 61H85V64H13Z
""")
    + rect("f", 23, 35, 4, 30)
    + rect("y", 23, 36, 2, 28)
    + rect("j", 50, 35, 4, 30)
)
a += (
    paths("""
o M28 42Q22 20 43 20H80V28H42Q34 28 35 36L40 58H32Z
y M26 39Q22 20 43 20H80V24H41Q29 24 31 37L35 58H32Z
f M36 32Q66 36 83 11L87 58Q65 40 36 42Z
y M36 31Q66 35 83 9L86 54Q64 37 36 40Z
u M43 32Q70 32 80 16L78 25Q68 33 43 35Z
""")
    + disc("y", 84, 33, 12, 25)
    + disc("f", 85, 33, 9, 21)
    + disc("o", 87, 35, 7, 17)
    + disc("d", 82, 32, 5, 10)
)
a += (
    rect("s", 70, 60, 21, 8)
    + rect("m", 87, 56, 6, 16)
    + rect("w", 88, 57, 3, 10)
    + sparkle(53, 34, 6)
)
master("🪊", put(a, 50, 53, 0.94, -27))
a = rect("f", 43, 6, 15, 88, 5) + rect("j", 44, 6, 11, 88, 4) + rect("u", 45, 9, 3, 80)
for y in [10, 23, 75, 84]:
    a += rect("d", 41, y, 19, 6) + rect("y", 42, y + 1, 17, 2, 1)
for y in [18, 31, 39, 47, 55, 63, 70]:
    a += disc("u", 51, y + 0.9, 3.8, 3.1) + disc("d", 51, y, 3.1, 2.7)
master("🪈", put(a, s=1.16, angle=44))


def shaker(c, q):
    a = (
        rect("f", 45, 42, 10, 52, 5)
        + rect("j", 46, 44, 7, 48, 3)
        + rect("u", 47, 57, 2, 30)
    )
    a += inkpath(c, "M50 4C16 4 31 56 50 56C69 56 84 4 50 4Z")
    a += paths("""
    y M30 21Q49 26 70 21L69 34Q50 40 31 34Z
    z M30 20Q50 25 70 20V23Q50 28 30 23Z
    u M33 37Q50 41 67 37L66 40Q50 44 34 40Z
    """)
    for x in [36, 45, 54, 63]:
        y = 31 - abs(x - 50) * 0.18
        a += inkpath(q, f"M{x - 4} {y}l4 -4l4 4l-4 4Z")
    return a + disc("w", 43, 14, 5, 3) + rect(q, 43, 51, 14, 6)


master(
    "🪇", put(shaker("t", "g"), 43, 49, 1, -29) + put(shaker("r", "r"), 57, 51, 1, 29)
)
a = (
    rect("d", 9, 27, 82, 49, 8)
    + rect("r", 9, 26, 82, 46, 7)
    + rect("i", 9, 26, 82, 34, 7)
    + rect("w", 15, 30, 17, 3)
    + rect("n", 36, 25, 32, 51, 1)
    + rect("t", 36, 25, 32, 47, 1)
    + rect("c", 36, 25, 32, 35, 1)
)
a += (
    rect("a", 39, 25, 3, 35)
    + rect("a", 62, 25, 3, 35)
    + paths("w M44 47L51 35L59 47L51 44Z")
    + dots("r", (17, 82, 3, 1.7), (27, 81, 1.8))
)
master(
    "🪌",
    put(a, angle=-38)
    + line("i", 4, (59, 85), (64, 87))
    + line("r", 3, (76, 89), (80, 88)),
)
a = paths("""
t M21 22Q30 54 46 69Q55 78 66 64L86 27Z
a M24 22Q31 51 49 67Q56 74 65 60L84 26Z
""")
for x in range(25, 77, 10):
    a += line("t", 1.8, (x, 26), (x * 0.59 + 27, 62 - max(0, x - 54) * 0.6))
for x in range(32, 87, 10):
    a += line("t", 1.8, (x, 31), (x * 0.66 + 7, 53 + min(11, (x - 32) * 0.6)))
a += (
    line("n", 9, (23, 32), (13, 93))
    + line("s", 3, (21, 35), (12, 90))
    + line("r", 11, (16, 72), (12, 92))
    + line("i", 3, (14, 73), (11, 88))
)
a += (
    disc("n", 52, 24, 36, 21)
    + disc("t", 52, 23, 35, 19)
    + disc("a", 52, 23, 30, 15)
    + disc("w", 52, 23, 29, 13)
)
for x in range(34, 75, 10):
    h = 11 - abs(x - 52) * 0.25
    a += line("a", 1.8, (x - 7, 23 + h), (x + 6, 23 - h))
a += line("a", 2, (27, 21), (76, 21)) + line("a", 2, (28, 28), (75, 28))
master("🪍", put(a, 51, 50, 0.98, 19))
a = (
    paths("""
n M25 64L33 58H67L75 64L69 86L50 99L31 86Z
s M26 63L49 68L74 63L68 84L50 96L32 84Z
m M31 65L46 68L50 94L36 82Z
w M31 66L35 67L38 78Z
k M43 60H57L51 83H49Z
""")
    + rect("f", 44, 20, 12, 47)
    + rect("j", 45, 20, 8, 47)
    + rect("u", 46, 26, 2, 29)
    + rect("n", 43, 57, 14, 11)
    + rect("s", 45, 57, 5, 11)
)
a += (
    line("d", 8, (45, 25), (34, 8), (66, 8), (55, 25), (45, 25))
    + line("r", 10, (34, 7), (66, 7))
    + line("i", 3, (36, 5), (54, 5))
)
master("🪏", put(a, s=1.1, angle=40))
a = (
    ring(B, 50, 15, 16, 6)
    + ring(T, 50, 14, 14, 3)
    + rect("f", 9, 22, 82, 16, 6)
    + rect("j", 9, 21, 82, 13, 6)
    + rect("u", 15, 24, 64, 3)
)
for i in range(9):
    x = 13 + 9 * i
    a += (
        rect("f", x - 3, 33, 7, 44, 3)
        + rect("j", x - 3, 33, 5, 43, 2)
        + rect("u", x - 2, 36, 1.7, 34, 1)
    )
master("🪮", put(a, 50, 59, 0.93, -35))
a = []
for i in range(-5, 6):
    a += put(
        paths("""
    f M48 49L45 -36H55L52 49Z
    r M49 36L44 -36H56L51 36Z
    h M50 36L50 -36H56Z
    y M44 -32H56V-29H44Z M46 -5H54V-2H46Z
    u M50 -26L53 -18L50 -10L47 -18Z
    """),
        50,
        90,
        0.98,
        i * 10,
    )
master("🪭", a + disc("d", 50, 88, 6) + disc("y", 50, 87, 4) + disc("w", 49, 86, 1.6))

# Spring bulbs, wood grain, wings, and produce.
a = paths("""
e M44 95L45 64L51 11L55 52L54 94Z
g M49 91Q36 49 9 44Q14 79 49 91Z M53 84Q53 61 85 43Q83 78 53 89Z
l M48 90Q37 63 14 50Z M53 87Q59 67 81 49Z
t M45 94Q58 76 90 74Q73 93 45 94Z
""")
floret = (
    paths("""
v M49 64C24 53 30 38 38 35Q42 22 49 35C58 18 63 38 64 44Q65 59 49 64Z
B796FF M49 54Q26 41 41 40Q46 29 49 43Q63 29 58 47L54 54Z
""")
    + disc("q", 49, 52, 7, 5)
    + disc("u", 49, 52, 3)
)
for i, (x, y) in enumerate(
    [
        (49, 13),
        (39, 22),
        (59, 23),
        (48, 28),
        (33, 33),
        (65, 36),
        (43, 41),
        (57, 45),
        (27, 47),
        (65, 51),
        (45, 55),
    ]
):
    a += put(floret, x, y, 0.54 + i * 0.018, 26 if x < 46 else -30 if x > 54 else -5)
master("🪻", a)
a = (
    paths("""
d M16 90Q42 87 42 74L44 59L26 42L10 39L4 29L15 34L22 33L15 12L27 29L36 24L28 35L42 46L40 18L32 9L46 16L49 32L58 21L59 3L65 14L76 9L64 25L51 40L54 54L71 38L76 15L79 33L92 26L84 37L97 40L77 43L56 64L59 78Q62 87 90 90L68 93L52 90L39 94L25 91Z
f M22 89L47 79L48 51L29 37L45 46L43 21L49 41L60 26L50 42L53 60L75 41L54 63L56 81L69 89L51 85L39 91Z
j M43 86L50 69L48 84Z M70 45L61 56L75 42Z M32 41L43 50L55 70L42 52Z
""")
    + line("f", 3, (35, 44), (31, 50), (20, 53))
    + line("f", 2.4, (12, 36), (8, 21))
    + line("f", 2.6, (66, 50), (79, 54), (87, 49))
)
master("🪾", a)
a = paths("""
k M47 44C32 9 0 -7 4 25Q6 48 19 54C-8 86 37 108 48 68Z
o M45 47C29 20 9 3 10 24Q14 49 45 51Z M43 55Q17 46 14 67C12 88 34 92 43 55Z
y M15 25L26 26L41 46L18 37Z M16 66L33 59L20 76Z
k M43 47L25 28L12 25L13 22L21 23L20 17L26 21L28 27L45 43Z M43 48L19 39L15 35L40 43Z M43 53L20 66L15 77L14 71L17 64L12 65L17 60L39 52Z M37 55L26 85L22 84Z
""") + dots(
    "w",
    (9, 17, 2),
    (15, 14, 1.3),
    (11, 34, 1.5),
    (15, 42, 1.7),
    (19, 47, 1.4),
    (10, 67, 1.3),
    (12, 76, 1.5),
    (19, 84, 1.6),
    (30, 84, 1.5),
)
master(
    "🫌",
    mirror(a)
    + disc("k", 50, 55, 5, 21)
    + disc("d", 50, 39, 5)
    + disc("s", 49, 50, 1, 7)
    + mirror(line("k", 2.5, (49, 40), (39, 23)) + disc("k", 39, 23, 2.4)),
)
a = paths("""
346420 M65 9C78 -5 99 13 92 32Q96 44 82 56Q82 68 67 74Q60 87 44 86Q35 98 18 92C-2 89 0 58 20 58Q31 51 39 52Q48 50 51 38L54 28Q53 17 65 9Z
6FA329 M69 11C82 5 92 14 88 31Q91 47 76 53Q77 68 61 70Q50 84 39 81C19 100 0 84 11 67Q16 61 28 61Q47 59 54 43Q56 28 69 11Z
l M13 75Q16 62 37 62Q57 54 61 24Q64 12 78 14Q67 20 67 36Q59 63 34 68Z
""")
for x, y, r in [
    (72, 25, 4),
    (79, 40, 2.6),
    (65, 45, 2),
    (59, 58, 4),
    (44, 73, 3),
    (50, 65, 2),
    (27, 78, 3.8),
    (15, 73, 2),
    (74, 55, 2),
]:
    a += disc("346420", x, y, r) + disc("l", x - 1, y - 2, r * 0.76)
master("🫝", a + line("u", 2.5, (63, 23), (67, 18)))
a = (
    paths("""
e M47 56L26 14L37 19L51 48L58 22L78 11L61 32L54 55Z
g M45 40C32 31 16 42 12 11Q16 5 23 10Q38 3 45 40Z M52 42C53 24 55 5 76 7Q94 4 89 16Q81 39 65 33Z
l M20 15L38 32L25 25Z M54 37L82 12L67 30Z
AE295F M14 60C9 31 77 25 78 58Q79 76 48 86L59 96Q35 91 33 83Q14 78 14 60Z
r M15 59C13 34 74 31 75 55Q77 72 46 82Q17 78 15 59Z
z M17 66Q50 80 75 61Q72 74 47 85Q50 92 59 96Q35 91 33 83Q19 77 17 66Z
i M21 57Q21 42 44 42Q30 46 26 57Z
""")
    + line("p", 3, (59, 58), (71, 54))
    + line("p", 2, (57, 63), (68, 60))
)
master("🫜", a)
a = paths("""
f M10 82C-5 65 7 53 24 59L33 62L29 33C22 14 46 7 51 28L55 47L67 19C71 2 94 7 89 24L76 50C101 44 102 73 83 74L61 70Q40 96 10 82Z
j M11 77C1 65 10 55 24 62L37 66L31 28C28 17 46 13 49 29L54 54L68 20C71 6 94 9 85 26L71 55C97 46 100 75 81 70L59 65Q40 89 11 77Z
u M12 64Q21 57 33 69Q18 63 12 70Z M35 26L39 50L45 32Z M57 57L73 29L76 32Z
f M32 39Q43 44 51 34Q48 46 32 39Z M64 33Q66 41 80 39Q67 46 64 33Z M30 63Q22 73 33 79Q18 73 30 63Z M62 66Q70 55 81 57Q70 59 66 68Z
""")
for x, y in [(40, 25), (79, 18)]:
    a += disc("f", x, y, 10, 7) + disc("u", x, y, 8, 5) + disc("y", x + 2, y, 4, 2)
master("🫚", a)
a = paths("""
e M6 88Q13 30 71 16L94 7L83 28Q75 81 6 88Z
g M9 84Q55 65 81 24Q67 76 9 84Z
l M11 74Q19 20 76 19Q28 40 11 74Z
""") + line("g", 4, (74, 23), (78, 11), (90, 6))
for x, y in [(63, 31), (44, 46), (26, 65)]:
    a += (
        disc("e", x, y + 1, 15)
        + disc("l", x, y - 1, 13.8)
        + disc("D5F574", x - 3, y - 5, 8, 6)
        + disc("z", x - 5, y - 7, 3, 2)
    )
master(
    "🫛",
    a + paths("g M7 87Q61 63 80 22Q65 75 7 87Z\nl M10 83Q58 62 69 44Q43 78 10 83Z"),
)

# Ridges form a loop around an off-centre core and terminate independently.
a = []
for d in [
    "M18 18C38 -3 73 4 85 25",
    "M8 62C-4 5 88 -8 91 45Q92 57 87 70",
    "M15 73C22 49 9 29 44 24Q91 19 75 78",
    "M22 82C38 53 16 40 45 34C71 29 78 55 63 87",
    "M33 87C51 66 29 45 49 44C68 43 63 78 50 93",
    "M50 54Q55 76 41 92",
]:
    a += curve(d, teal, 5.6)
master("🫆", a)
a = (
    paths("""
v M43 22C26 -3 54 -4 54 16C53 35 65 34 71 20C79 3 98 18 82 30C64 44 73 47 86 43C98 39 100 58 85 58C70 56 68 64 79 74C89 87 71 98 66 83C59 63 50 72 49 84C48 103 26 98 34 80C43 60 33 60 20 73C8 86 -2 65 16 60C34 55 28 45 13 43C-2 41 0 23 14 29C42 45 51 35 43 22Z
AE85FF M30 52Q24 47 11 39Q8 31 16 35Q42 47 46 32Q49 50 69 36Q59 50 69 68Q49 56 39 69Q48 48 30 52Z
""")
    + dots("v", (21, 16, 6), (90, 72, 4), (16, 89, 3), (66, 8, 2.4))
    + dots("w", (39, 46, 5, 3), (21, 14, 2), (48, 42, 1.8))
)
master("🫟", a)
a = rect("q", 4, 5, 92, 91, 21) + rect("v", 5, 4, 90, 88, 21)
a += (
    ring(snow, 50, 45, 19, 4)
    + mirror(
        paths("""
w M24 19Q3 49 31 67L25 79Q27 84 32 81L37 71L45 75L47 70Q10 51 24 19Z
w M22 55L65 77L62 82Z
""")
    )
    + paths("w M50 10L60 23Q53 41 59 59L53 64V87H47V64L41 59Q47 41 40 23Z")
)
master("🪯", a)
a = (
    mirror(
        paths("""
d M47 39C28 42 0 28 5 7L13 19L16 2L22 15L31 5L29 21L39 15L35 28Z
j M38 34Q14 31 10 18L18 23L17 11L23 22L27 14L26 26L32 23Z
f M35 43Q18 32 8 41Q10 58 29 57Z
i M27 47L13 43Q19 54 26 53Z
""")
    )
    + disc("d", 50, 60, 30, 35)
    + disc("f", 50, 59, 28, 34)
    + disc("j", 50, 64, 14, 27)
)
a += paths("d M32 39Q38 22 58 19L55 24L70 26L56 30L61 33Z")
a += (
    mirror(disc("d", 36, 52, 5, 7) + disc("w", 35, 50, 1.9))
    + disc("d", 50, 78, 27, 19)
    + disc("j", 50, 76, 26, 18)
    + disc("u", 49, 72, 23, 12)
    + mirror(disc("f", 38, 72, 4, 5))
)
master("🫎", a)
a = paths("""
d M22 46Q4 47 8 77L3 84Q14 87 13 71L17 57L27 54Z M48 49Q49 16 71 23L69 45Z
n M24 55L34 89L41 89L37 59L50 57L64 88H72L63 47Z
s M16 52Q17 40 36 42L51 44L65 25L75 31L65 59L58 65L56 87H47L46 67H29L25 89H17Z
m M24 53Q25 43 48 47Q28 48 24 53Z M30 60L47 63L49 68L29 66Z
k M16 84L25 83L27 92H15Z M46 84H56L59 91H46Z M33 83L40 82L43 90H34Z M62 83H70L75 90H65Z
""")
for ang, x in [(-29, 62), (15, 76)]:
    a += put(disc("n", 50, 50, 5.8, 15) + disc("i", 50, 50, 3, 11), x, 18, 1, ang)
master(
    "🫏",
    a
    + disc("s", 72, 34, 14, 14)
    + disc("m", 84, 41, 12, 9)
    + disc("k", 89, 39, 2.5)
    + disc("k", 74, 31, 4)
    + disc("w", 73, 30, 1.6)
    + inkpath("k", "M61 29Q63 20 78 20L73 24L81 25Q72 30 61 29Z"),
)
master(
    "🪽",
    revisions["🪽"]
    + paths("""
w M17 66Q20 36 45 36L83 19Q74 34 43 40Q29 42 17 66Z M28 59Q37 50 66 46Q48 58 28 59Z M20 72Q24 65 48 66Z
BCC6DD M16 75Q31 54 30 45Q32 61 46 54Q31 62 16 75Z
"""),
)
a = (
    revisions["🪼"]
    + paths("""
q M9 49Q18 43 28 48Q40 40 50 48Q62 40 74 48Q84 43 91 49Q83 63 74 54Q61 63 50 55Q38 64 28 54Q17 62 9 49Z
i M18 41Q22 12 50 15Q32 18 30 39Z M39 38Q39 21 51 18L53 36Z M61 20Q77 24 80 40L68 38Z
""")
    + dots("z", (32, 25, 5, 3), (43, 20, 2), (24, 34, 2), (75, 33, 3))
)
master("🪼", a)
for k in ["🪿", "🐦‍⬛", "🐦‍🔥"]:
    x = 18 if k == "🪿" else 33
    a = (
        revisions[k]
        + paths("""
    788398 M25 64Q41 71 59 61Q47 74 25 64Z
    """)
        + line("d", 2, (83, x + 7), (93, x + 7))
    )
    if k == "🐦‍🔥":
        a = (
            paths(
                "r M65 30L53 13L69 18L70 3L79 18L93 12L84 31Z M53 74Q44 98 7 92L20 83L3 77L37 70Z"
            )
            + a
            + paths("y M19 80L40 75L27 88Z M12 24Q27 37 40 29L33 38Z")
        )
    else:
        a += inkpath(
            "m" if k == "🪿" else "n", "M23 49Q37 48 49 54L39 56L50 59Q29 61 23 49Z"
        )
        a += inkpath(
            "o" if k == "🪿" else "d",
            "M39 79L38 89L54 89L44 86L44 79Z M55 78L57 88L72 88L62 85L60 76Z",
        )
    master(k, a)
for k in ["🍄‍🟫", "🍋‍🟩", "⛓‍💥", "🛜"]:
    a = revisions.get(k, direct.get(k)) or original(k, "")
    if k == "🍄‍🟫":
        a += paths(
            "d M23 42Q50 56 77 41Q59 60 23 42Z\nj M44 59L41 83L46 79Z M56 57L61 82L57 80Z"
        ) + dots("u", (49, 32, 3), (43, 35, 2))
    if k == "🍋‍🟩":
        a += dots("g", (62, 59, 1.6), (65, 66, 2), (71, 58, 1.5), (45, 73, 2)) + disc(
            "u", 32, 40, 5, 3
        )
    if k == "⛓‍💥":
        a += (
            star(O, 49, 49, 18, 7)
            + star("FFF9BC", 49, 49, 11)
            + dots("o", (71, 24, 4), (27, 75, 3))
        )
    if k == "🛜":
        a += inkpath("a", "M11 20Q13 7 33 9L55 10Q19 11 11 20Z")
    master(k, a)


def palm(c):
    b = mix(c, "692732", 0.38)
    l = mix(c, snow, 0.36)
    a = layer(
        b,
        "M32 94L30 83Q16 66 8 52C1 39 15 33 23 43L30 50L26 19C26 9 36 7 40 14C40 1 54 1 56 10Q66 3 70 17C78 10 86 18 85 26L84 56Q83 70 70 84L70 94Q52 99 32 94Z",
    )
    a += layer(
        c, "M34 92L33 81Q20 67 10 50Q7 39 17 42L33 55L29 37L80 35Q87 65 67 83V92Z"
    )
    for x, y, t in [(78, 24, 76), (64, 16, 63), (50, 11, 49), (34, 18, 36)]:
        a += (
            stroke(b, 14, (x, y), (t, 47))
            + stroke(c, 12, (x, y), (t, 45))
            + stroke(l, 3, (x - 3, y), (t - 3, 36))
        )
        a += layer(b, f"M{t - 4} 37q4 1 8 0q-4 3 -8 0Z")
    a += layer(
        b,
        "M28 52Q49 59 47 76Q44 63 28 52Z M52 73Q62 65 73 66Q62 67 52 73Z M38 84Q49 87 61 84Q52 89 38 84Z",
    )
    return a + layer(l, "M12 48Q9 42 17 44L25 52Q16 47 12 48Z M36 58Q48 62 46 69Z")


def ballet(c):
    a = layer(
        shade(c), "M43 57Q42 70 48 92H54L55 64L69 63L56 80L64 82Q92 61 81 55L61 49Z"
    )
    a += layer(c, "M45 58L49 91H53L53 64L51 58Z M64 60L75 61L63 77L81 59L77 57Z")
    a += paths(
        "p M46 85L52 88L55 84L55 97L49 98Z M64 72L68 78L57 85L55 81Z\nz M47 92H54L48 88Z"
    )
    a += mirror(layer(c, "M44 40C14 26 15 7 44 3Q51 2 47 8Q16 17 45 32Z"))
    a += paths("""
    q M35 31L49 36L64 30L61 50L88 64Q49 73 12 64L38 50Z
    p M37 33L50 40L62 32L59 49L84 61Q48 69 16 61L41 49Z
    i M41 49L57 49L74 64L63 64L55 54L56 65H45L46 55L37 64L28 63Z
    z M39 49L59 49L60 51H39Z
    """)
    a += disc("d", 50, 10, 8, 7) + rect("p", 42, 12, 16, 5)
    return a + put(portrait("🧑", c)[2:], 50, 24, 0.34, -8) + sparkle(36, 56, 4.5)


for mod, c in zip(["", *tones], skins):
    master("🧑" + mod + "‍🩰", ballet(c))
    for k in "🫷🫸":
        master(
            k + mod,
            put(palm(c), s=0.96, angle=-12 if k == "🫷" else 12, mirror=k == "🫷"),
        )
    from details import gesture

    a = gesture("👍" + mod)
    # Nail beds, creases, and the web between thumb and fingers.
    a += layer(
        mix(c, "6F263C", 0.35),
        "M54 31L66 34L55 37Q50 44 40 46Q50 40 54 31Z M17 59Q16 70 21 79Q14 74 17 59Z M35 24Q41 29 47 27Q39 32 35 24Z",
    )
    a += layer(mix(c, snow, 0.44), "M44 14Q46 1 52 8L51 16Q47 19 44 14Z")
    for x, y in [(56, 42), (54, 56), (56, 69), (59, 82)]:
        a += rect(mix(c, snow, 0.32), x - 5, y - 4, 10, 8, 3) + line(
            mix(c, "602436", 0.23), 1.6, (x + 11, y - 3), (x + 11, y + 3)
        )
    for key, angle, flip_x in [
        ("👍", 0, False),
        ("👎", 180, False),
        ("🫹", -90, False),
        ("🫺", 90, True),
    ]:
        master(key + mod, put(a, angle=angle, mirror=flip_x))

# Edge treatment follows the primitive, before any lettering or occlusion.
# A material cap for each stroked dot would make seams, so skip small discs.
import re
from functools import lru_cache


@lru_cache(maxsize=16384)
def surface(c, d):
    if c in [ink, coal, snow, "77859D", "8190A9"] or d.count("M") != 1:
        return []
    if d.count("c") == 4 and d.endswith("Z") and "L" not in d:
        parts = re.findall(r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[-+]?\d+)?", d)
        if len(parts) != 26:
            return []
        x, y, _, _, _, _, r, v = map(float, parts[:8])
        if r < 10 or -v < 9 or d != dot(c, x + r, y, r, -v)[0][1]:
            return []
        if min(r, -v) < 12:
            return []
        tr = Transform(r / 50, 0, 0, -v / 50, x, y + v)
        return [
            (
                mix(c, snow, 0.52),
                "M12 41Q17 12 49 9Q56 11 49 15Q28 17 18 42Q12 48 12 41Z",
                tr,
            ),
            (mix(c, "221F47", 0.19), "M30 90Q78 96 94 52Q91 74 75 84Q52 99 30 90Z", tr),
        ]
    if (
        d.count("q") == 4
        and d.count("h") == 2
        and d.count("v") == 2
        and d.endswith("Z")
    ):
        parts = re.findall(r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[-+]?\d+)?", d)
        if len(parts) != 22:
            return []
        x, y, w, r, _, _, _, h = map(float, parts[:8])
        if w < 13 or h < 9 or r < 1.6:
            return []
        u = x + w
        v = y + h + 2 * r
        return layer(
            mix(c, snow, 0.44),
            f"M{x} {y + 2}H{u}L{x + 4} {y + 4}Q{x} {y + 4} {x - r * 0.55} {y + r + 6}V{y + r}Q{x - r * 0.55} {y + 2} {x} {y + 2}Z",
        ) + layer(
            mix(c, "2A2147", 0.19),
            f"M{x} {v - 1}H{u}Q{u + r - 1} {v - 1} {u + r - 1} {v - r}V{y + r}L{u + r - 3} {v - r}Q{u + r - 3} {v - 3} {u - 1} {v - 3}Z",
        )
    return []


def glaze(a):
    out = []
    for c, d, m in a:
        out.append((c, d, m))
        out.extend((t, p, m.transform(tr)) for t, p, tr in surface(c, d))
    return out


# City: window reveals, weatherstrips, highlights on glazing and hubcaps.
for k in "🏠🏡🏚🏘🏣🏤🏥🏦🏨🏩🏪🏬🏢💒⛪🕍":
    a = direct[k]
    if k in "🏠🏡":
        a = rect("f", 64, 14, 12, 25) + rect("d", 62, 11, 16, 6) + a[:2] + a[2:3]
        a += (
            paths("""
        f M3 42L50 6L97 42L94 47L50 17L6 47Z
        j M9 39L50 7L52 10Z
        z M20 46L50 21L80 46Z
        """)
            + disc("f", 50, 35, 7)
            + disc("a", 50, 35, 4)
            + rect("f", 39, 63, 22, 29)
            + rect("n", 42, 66, 16, 26)
            + disc("y", 53, 80, 2)
        )
        if k == "🏡":
            a += (
                rect("f", 14, 63, 6, 29)
                + disc("g", 15, 60, 14, 21)
                + disc("l", 11, 56, 7, 12)
            )
        a += disc("g", 81, 84, 12, 9) + disc("l", 72, 87, 9, 6)
    else:
        a += rect("n", 13, 86, 74, 6) + rect("s", 38, 89, 24, 5)
    for x in [24, 64] if k == "🏠" else [64] if k == "🏡" else [21, 67]:
        for y in [25, 44, 63] if k in "🏢🏬🏨🏪🏥🏣🏤" else [54]:
            if x == 21 and k in "🏘🏚🏩💒":
                continue
            a += (
                rect("n", x, y, 13, 15)
                + rect("a", x + 2, y + 2, 9, 10)
                + line("w", 1.8, (x + 4, y + 7), (x + 8, y + 3))
                + line("s", 2, (x - 1, y + 15), (x + 14, y + 15))
            )
    master(k, a)
for k in "🚗🚙🚓🚕🛻🚐🚑🚒🚚🚛🚌🚎":
    a = revisions[k]
    if k in "🚗🚙🚓🚕🛻":
        a += paths("s M50 32H55L65 47H60Z") + rect("k", 49, 54, 9, 3)
        if k != "🛻":
            a += inkpath("s", "M25 47L33 32H39L31 47Z")
    elif k in "🚌🚎":
        for x in range(10, 83, 17):
            a += inkpath("s", f"M{x} 42l7 -15h4l-10 21Z")
    else:
        a += paths("s M68 50L76 37H82L74 50Z") + rect("k", 65, 55, 8, 2)
    a += (
        rect("s", 4, 68, 7, 5)
        + rect("s", 89, 68, 8, 5)
        + dots("w", (90, 58, 2), (22, 73, 2), (76, 73, 2))
    )
    master(k, a)
for k in "🌍🌎🌏":
    a = revisions[k] + paths("""
    a M17 28Q46 -3 77 22Q43 4 17 28Z
    EAFBFF M23 19Q35 8 61 11Q46 18 42 13L38 19Z M33 88Q46 80 58 86L69 85Q50 96 33 88Z
    """)
    if k == "🌍":
        a += paths(
            "g M20 40L42 39L56 52L50 61L42 54L24 51Z M58 71L65 64L61 74Z\nl M22 33L31 27L35 33Z M40 31L49 22L57 29Z"
        )
    if k == "🌎":
        a += paths(
            "g M40 50L63 55L56 65L46 66Z M18 30L30 20L40 23L31 31Z\nl M54 26L56 19L65 19L60 28Z M38 45L33 44L35 40Z"
        )
    if k == "🌏":
        a += paths(
            "g M29 24L44 25L50 41L32 44Z M44 59L58 52L63 55Z\nl M77 36L83 30L79 41Z M52 67L62 60L71 67Z"
        )
    master(k, a)
a = paths("""
n M4 90L19 15H54L79 90H72L49 21H25L11 90Z
""")
for y in [33, 46, 59, 72, 85]:
    a += line("s", 4, (24 - y * 0.18, y), (50 + y * 0.31, y))
a += paths(
    "r M43 15H59C70 66 74 72 96 74V89C63 90 55 58 43 15Z\nh M46 17H57Q71 77 94 77L94 82Q65 83 46 17Z\nu M50 19H54Q60 47 71 64Q59 52 50 19Z"
)
master("🛝", a + rect("y", 18, 12, 39, 9) + rect("y", 89, 74, 8, 15))
a = (
    rect("d", 18, 10, 9, 84)
    + rect("f", 73, 54, 8, 39)
    + rect("j", 16, 8, 66, 12, 5)
    + rect("f", 73, 12, 8, 47, 3)
)
for x in [32, 46, 60]:
    a += rect("j", x, 18, 8, 38, 3)
a += (
    rect("f", 13, 53, 75, 14, 4)
    + rect("j", 13, 51, 75, 10, 4)
    + rect("u", 20, 54, 45, 2)
    + rect("u", 21, 10, 41, 2)
)
master("🪑", a + mirror(disc("d", 22, 15, 2)))
a = (
    direct["🧸"]
    + dots("f", (25, 85, 7), (65, 85, 7))
    + dots("u", (25, 84, 5), (65, 84, 5))
)
a += (
    disc("u", 49, 36, 13, 9)
    + disc("d", 49, 34, 6, 4)
    + line("d", 2, (45, 40), (49, 38), (53, 40))
    + paths("r M47 51L34 44V58L47 53L64 58V44Z")
    + disc("h", 48, 52, 5)
)
master("🧸", a)


# Supporting motifs in the older inventory. Preserve readable negative space.
def hatchling(side=False):
    a = disc("o", 50, 74, 24, 17) + disc("y", 49, 70, 25, 18)
    a += mirror(
        paths("o M34 56Q16 49 9 72Q24 77 36 65Z\ny M35 55Q17 50 9 69Q24 72 33 65Z")
    )
    a += (
        paths("u M31 72Q49 78 66 70Q52 97 31 72Z")
        + disc("o", 50, 41, 34, 29)
        + disc("y", 50, 39, 34, 29)
    )
    a += paths("y M42 15L32 3L48 9L55 2L58 16Z\nu M19 38Q21 18 42 17Q26 23 19 38Z")
    if side:
        a += (
            disc("d", 64, 35, 6, 7)
            + disc("w", 62, 33, 2)
            + disc("h", 62, 48, 5, 3)
            + inkpath("o", "M79 34L98 44L79 48Z")
        )
    else:
        a += mirror(
            disc("d", 34, 37, 5, 6.6) + disc("w", 32, 35, 2.1) + disc("h", 28, 48, 6, 3)
        )
        a += paths(
            "f M38 46L50 42L62 46Q50 66 38 46Z\no M37 46Q50 36 63 46Q49 53 37 46Z\nu M42 45Q48 40 56 44Z"
        )
    return a


feet = mirror(
    line("o", 4, (40, 81), (39, 92), (30, 94)) + line("o", 3, (35, 93), (39, 96))
)
master("🐥", feet + hatchling())
master("🐤", feet + hatchling(True))
master(
    "🐣",
    put(hatchling(), 50, 45, 0.90)
    + paths("""
s M9 58L24 67L36 56L47 67L61 59L72 66L91 56Q90 96 50 96Q12 96 9 58Z
m M10 55L24 64L36 53L47 64L61 56L72 63L90 53Q85 92 50 92Q14 92 10 55Z
w M14 62L27 69Q27 80 46 88Q26 86 14 62Z
"""),
)
a = paths("""
e M24 94Q33 74 48 59L60 43L68 45L53 64Q32 86 32 94Z
g M49 64C20 69 5 41 6 13Q46 18 49 64Z M53 53C49 25 73 7 96 6Q94 41 53 53Z
l M46 58Q23 50 10 19Z M55 49Q57 21 91 10Z
u M16 27L37 49L28 36Z M63 36L83 17L70 34Z
""")
master("🌱", a)
a = paths("""
e M48 94L46 46L53 45L56 97Z
g M52 95Q51 66 85 51Q84 86 52 95Z M46 96Q46 70 10 58Q18 89 46 96Z
l M51 94Q64 68 80 56Z M45 94L16 64L28 85Z
BC2455 M50 64Q13 59 20 8L34 16L49 3L65 17L80 8Q86 59 50 64Z
p M51 56Q16 49 49 7Q76 40 51 56Z
r M49 61Q21 58 22 13Q53 25 56 54Q61 23 78 13Q79 55 49 61Z
i M27 21Q42 29 45 45Q31 36 27 21Z M69 26Q74 22 74 20L70 37L60 49Z
""")
master("🌷", a)
a = line("f", 6, (50, 34), (56, 12), (69, 7)) + paths(
    "g M52 28Q33 26 24 6Q57 0 52 28Z\nl M30 9L50 23Q44 12 30 9Z"
)
for i, (x, y) in enumerate(
    [(31, 35), (53, 30), (74, 34), (30, 58), (51, 79), (69, 54), (46, 53), (56, 36)]
):
    a += (
        disc("q", x, y, 15)
        + disc("v" if i % 2 else "A673E3", x - 1, y - 2, 13.4)
        + disc("D9C6FF", x - 5, y - 7, 4.5, 3)
    )
master("🍇", a)
a = paths("""
e M10 39L23 22L39 26L56 14L74 28L91 19Q96 51 74 62H15Z
g M7 32Q28 13 40 31Q68 7 78 29L95 37L82 57L11 55Z
""")
for x, y, c in [
    (17, 39, "r"),
    (35, 35, "l"),
    (64, 28, "r"),
    (80, 40, "l"),
    (52, 43, "g"),
]:
    a += disc(c, x, y, 12) + disc("D3F471" if c == "l" else "u", x - 3, y - 3, 4, 3)
master(
    "🥗",
    a
    + paths("""
n M4 45H96Q95 74 65 84H35Q6 76 4 45Z
c M6 45H94Q90 76 59 81Q13 82 6 45Z
a M12 52H24Q26 68 41 75Q21 74 12 52Z
""")
    + rect("m", 3, 45, 94, 6)
    + rect("t", 30, 81, 40, 6),
)
a = rect("f", 9, 9, 82, 82, 14) + rect("y", 9, 6, 82, 81, 13)
for i in range(3):
    for j in range(3):
        x, y = 16 + i * 24, 13 + j * 24
        a += (
            rect("u", x, y, 19, 21, 5)
            + rect("f", x, y, 19, 18, 4)
            + rect("o", x + 2, y + 3, 17, 15, 4)
        )
master(
    "🧇", a + put(rect("u", 39, 40, 22, 22, 3) + rect("z", 40, 38, 21, 19, 3), angle=24)
)
a = paths(
    "n M12 40H87Q83 76 63 81H36Q15 74 12 40Z\nm M13 40H85Q75 79 48 77Q20 76 13 40Z\nc M16 53Q39 66 82 54L78 62Q52 72 20 63Z"
)
a += (
    rect("n", 32, 78, 35, 6)
    + disc("s", 49, 39, 38, 14)
    + disc("w", 49, 38, 38, 12)
    + disc("g", 49, 39, 32, 8)
    + disc("l", 47, 40, 27, 6)
    + disc("u", 34, 40, 8, 2)
)
master(
    "🍵", a + mirror(inkpath("s", "M35 26C29 20 44 14 34 6Q37 13 31 17Q28 21 35 26Z"))
)
a = (
    paths("n M8 73H77L81 80H13Z\nt M7 70H73L80 34L83 70Q80 78 70 78H10Z")
    + line("t", 7, (73, 76), (63, 15))
    + line("a", 2, (72, 70), (62, 19))
    + line("k", 7, (51, 14), (78, 11))
)
for x in [15, 80]:
    a += disc("k", x, 78, 12) + disc("s", x, 78, 7) + disc("a", x, 78, 3)
master("🛴", a + rect("r", 6, 63, 18, 5) + line("a", 2, (29, 72), (58, 72)))
a = mirror(
    disc("d", 26, 73, 9)
    + disc("o", 26, 73, 7)
    + disc("u", 26, 73, 3)
    + rect("n", 21, 60, 10, 8)
)
master(
    "🛹",
    put(
        a
        + paths(
            "f M4 47Q47 67 96 47Q94 67 50 67Q8 67 4 47Z\ng M4 43Q47 63 96 43Q94 62 50 62Q8 62 4 43Z\nl M6 46Q50 58 94 46Q53 68 6 46Z"
        ),
        angle=-21,
    ),
)
# Keep the wrist, palm and creases connected even at text sizes.
for mod, c in zip(["", *tones], skins):
    b = mix(c, "792C33", 0.38)
    l = mix(c, snow, 0.36)
    for k in "🫱🫲🫳🫴":
        a = layer(
            b,
            "M6 38Q22 38 35 17Q39 12 48 13L62 19Q68 24 63 29L48 26L45 35L59 36L50 80L14 78Q7 78 7 72Z",
        )
        a += layer(
            c,
            "M7 39Q20 40 35 20Q41 13 48 15L62 20Q65 25 61 27L47 24L41 36L61 39L47 78L14 76Q8 76 8 70Z",
        )
        for x, y in [(78, 74), (88, 63), (92, 52), (85, 41)]:
            a += (
                line(b, 13, (47, y), (x, y))
                + line(c, 11, (44, y - 1), (x, y - 1))
                + line(l, 2.6, (62, y - 4), (x, y - 4))
            )
            if k == "🫳":
                a += rect(l, x - 4, y - 4, 8, 6)
        a += layer(c, "M15 39L44 36Q52 44 55 60L48 78L22 77Z")
        a += layer(l, "M12 41Q26 40 37 20Q44 15 50 19Q40 18 35 28Q24 43 12 44Z")
        a += layer(
            b,
            "M17 51Q23 66 17 73Q20 62 17 51Z M24 41Q43 48 38 68Q39 54 24 41Z M41 46Q52 56 51 73Q48 59 41 46Z",
        )
        if k == "🫳":
            a = a[:-1] + layer(
                b, "M44 46L60 43L49 48Z M44 58L60 56L48 60Z M43 68L58 67L45 70Z"
            )
        if k in "🫳🫴":
            a = put(a, angle=21 if k == "🫳" else -23, s=0.92, mirror=k == "🫴")
        else:
            a = put(a, mirror=k == "🫲")
        master(k + mod, a)

master(
    "🐦",
    paths("""
n M6 35L33 48L60 40L80 41Q85 81 45 83Q14 81 6 35Z
b M7 31L38 44L66 34L80 42Q74 76 47 77Q22 77 7 31Z
a M36 70Q63 70 76 48Q74 78 36 76Z
""")
    + disc("b", 63, 33, 22)
    + disc("k", 68, 30, 6)
    + disc("w", 66, 28, 2.4)
    + paths(
        "o M80 29L98 38L80 42Z\nt M17 44Q46 40 56 56Q33 70 17 44Z\nc M22 46Q42 44 51 54Q40 58 22 46Z\nf M37 78V87L46 90L33 91V78Z M56 78L59 86L68 88H55L52 78Z"
    ),
)
master(
    "🪱",
    revisions["🪱"]
    + disc("p", 85, 45, 11, 10)
    + disc("d", 88, 41, 3.8)
    + disc("w", 87, 40, 1.4)
    + paths(
        "d M86 49Q92 51 95 45Q92 54 86 49Z\nFFD6DD M11 70L24 69L18 73Z M43 27Q52 10 60 26Q50 19 43 27Z"
    )
    + line("r", 2, (23, 70), (29, 79))
    + line("r", 2, (29, 56), (42, 61))
    + line("r", 2, (35, 39), (48, 42))
    + line("r", 2, (57, 41), (69, 36))
    + line("r", 2, (66, 51), (76, 45)),
)
a = []
for i in range(10):
    a += put(
        line("t", 5, (50, 10), (50, 24)) + disc("g", 50, 10, 5) + disc("l", 49, 8, 2),
        angle=36 * i,
    )
a += disc("t", 50, 50, 33) + disc("g", 50, 49, 31) + disc("l", 49, 48, 28)
for x, y, r in [(36, 41, 9), (59, 34, 4), (60, 59, 11), (36, 63, 5)]:
    a += (
        disc("u", x, y + 1, r)
        + disc("g", x, y, r)
        + disc("t", x - 1, y - 1, r * 0.7)
        + disc("a", x - 1, y - 2, r * 0.33)
    )
master("🦠", a)
a = (
    paths("""
n M11 10L15 10L16 32L21 33V10H25L26 33L31 32L32 10H36V36Q36 42 27 46L29 85C29 95 17 95 17 85L19 46Q9 42 10 36Z
s M68 49C63 29 77 6 86 9L86 88Q82 96 76 88L78 49Z
m M72 46Q70 31 80 17L76 46Z
s M11 10H14L15 34H22V10H24L25 34H32V10H34V34Q34 42 24 44L26 87Q23 92 20 87L21 44Q11 39 11 35Z
""")
    + line("n", 2, (85, 12), (85, 87))
    + line("w", 2, (22, 57), (22, 83))
    + line("m", 2, (80, 56), (80, 83))
)
master("🍴", a)
master(
    "🍽",
    disc("s", 50, 51, 31)
    + disc("m", 50, 49, 30)
    + disc("w", 50, 48, 25)
    + disc("m", 50, 48, 19)
    + disc("w", 51, 50, 17)
    + put(a[:1] + a[3:4] + a[7:10], 39, 50)
    + put(a[1:3] + a[4:7] + a[10:], 60, 50),
)
master(
    "🍄",
    rect("f", 35, 48, 30, 43, 9)
    + rect("u", 37, 48, 26, 40, 9)
    + paths("""
j M43 60L41 82L47 76Z M53 61L59 81L58 65Z
d M8 45Q45 13 92 45Q83 68 45 63Q14 61 8 45Z
r M7 45C9 -5 89 -5 93 45Q90 57 50 58Q9 57 7 45Z
h M14 41Q20 11 52 13Q28 22 14 41Z
""")
    + dots(
        "z",
        (28, 32, 8, 7),
        (53, 18, 8, 5),
        (72, 34, 10, 8),
        (47, 45, 6, 5),
        (16, 44, 3),
    ),
)
