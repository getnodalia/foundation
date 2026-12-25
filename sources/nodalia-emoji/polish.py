# SPDX-License-Identifier: OFL-1.1
"""Optical corrections for the large and small colour pictograms."""

from studio import *
from scene import direct
from scene_symbols import label, ring, curve
from inventory import rows

groups = {k.replace("\ufe0f", ""): v[0] for k, v in rows.items()}
revisions = {}


def model(k, a):
    assert k in groups and k not in revisions, k
    revisions[k] = a


def flip(a):
    return a + put(a, mirror=True)


def gleam(c, x, y, rx=6, ry=3):
    return dot(mix(c, snow, 0.6), x, y, rx, ry)


def finish(k, sub, a):
    if k in revisions:
        a = revisions[k]
    if not a:
        return a
    # Keep neutral glyphs readable over both paper and near-black chrome.
    group = groups[k]
    if group == "Flags":
        if k in ("🏳", "🏴"):
            return box("7687A1", 1, 14, 98, 72, 3) + box(
                snow if k == "🏳" else ink, 5, 18, 90, 64, 2
            )
        return a
    if (
        group
        in (
            "Objects",
            "Food & Drink",
            "Animals & Nature",
            "Activities",
            "Travel & Places",
        )
        and sub != "time"
    ):
        a = fit(a)
        # One shared, slightly dropped edge. Silhouettes remain open.
        edge = [("77859D", d, m) for _, d, m in a]
        return put(edge, 50, 52.4, 1.008) + a
    if (
        k in ("🦱", "🖤", "🤍", "🕳", "🦳", "🦷", "💭", "🗨", "🗯", "🦴", "🫯")
        or (
            group == "Symbols"
            and len(set(c for c, d, m in a)) <= 2
            and all(c in (mist, snow, ink, coal, "E4E6EB", "262A35") for c, d, m in a)
        )
        or k in "▪▫◾◽◼◻⬛⬜♠♣♟©®™♾✔✖➕➖➗🟰➰➿〰💲"
    ):
        edge = [("8190A9", d, m) for _, d, m in a]
        return fit(
            sum(
                (
                    put(edge, 50 + x, 50 + y)
                    for x, y in [(-2, 0), (2, 0), (0, 2), (0, -2)]
                ),
                [],
            )
            + a
        )
    return a


# Weather: make the sun, lightning and precipitation visible beyond the cloud.
for k, x, y, scale in [
    ("☁", 50, 50, 1),
    ("⛅", 54, 57, 0.9),
    ("🌤", 52, 66, 0.69),
    ("🌥", 48, 53, 0.98),
    ("🌦", 48, 49, 0.78),
    ("🌧", 50, 38, 0.96),
    ("🌨", 50, 38, 0.95),
    ("🌩", 50, 38, 0.98),
    ("⛈", 50, 38, 0.94),
]:
    a = []
    if k in "⛅🌤🌥🌦":
        u, v = (38, 38) if k == "🌤" else (69, 33)
        a += (
            star(O, u, v, 32, 12, 0.73)
            + dot(gold, u, v, 22)
            + gleam(gold, u - 8, v - 10)
        )
    c = S if k in "🌩⛈" else "BEC9D9"
    cloud = (
        layer(
            "8395AC",
            "M22 76C1 76 -4 47 17 42Q22 28 37 31C52 8 81 23 80 46C102 46 103 76 81 76Z",
        )
        + layer(
            c,
            "M22 72C-1 72 0 42 21 41Q26 26 39 33C54 8 81 24 79 46C102 47 99 72 81 72Z",
        )
        + layer(
            mix(c, snow, 0.52),
            "M12 52Q14 43 23 45Q28 33 41 36Q55 13 71 33Q55 23 46 44Q31 39 27 52Z",
        )
    )
    a += put(cloud, x, y, scale)
    if k in "⛈🌩":
        a += layer(O, "M51 53H72L55 70H68L35 98L45 77H35Z") + layer(
            gold, "M53 53H69L52 72H63L42 90L49 74H40Z"
        )
    if k in "⛈🌧🌦":
        for u in [24, 80] if k == "⛈" else [26, 48, 70]:
            a += stroke(blue, 6, (u, 70), (u - 7, 86))
    if k == "🌨":
        for u in [24, 48, 72]:
            a += star(sky, u, 79 if u != 48 else 88, 9, 6, 0.45)
    model(k, a)
model(
    "⚡",
    layer(O, "M54 3H83L58 41H78L20 98L38 55H19Z")
    + layer(gold, "M54 3H78L51 44H70L28 86L44 51H25Z"),
)
model(
    "🌪",
    sum(
        (
            box(mix(S, N, i / 7), 7 + 8 * i, 11 + 14 * i, 86 - i * 13, 10, 5)
            for i in range(6)
        ),
        [],
    ),
)
model(
    "🌊",
    layer(blue, "M3 83C37 76 16 19 64 16Q90 14 95 43Q68 21 64 50Q64 73 97 83Z")
    + layer(cyan, "M16 79Q42 70 45 39Q49 21 68 20Q27 46 68 80Z")
    + layer(A, "M25 42C35 2 86 5 95 39Q84 22 74 35Q62 28 57 42Q52 25 39 37Z")
    + dot(sky, 25, 26, 6)
    + dot(A, 72, 56, 5),
)
model(
    "🪐",
    put(
        dot(O, 50, 50, 33)
        + dot(gold, 50, 47, 30)
        + layer(T, "M18 45Q50 56 82 45L82 57Q50 68 18 57Z")
        + layer(Y, "M19 38Q-22 60 49 61Q120 61 81 38Q124 61 69 70Q-24 79 5 44Z"),
        angle=-26,
    ),
)
for k, land in [
    (
        "🌍",
        "M15 33L26 27L36 31L45 16L69 16L64 25L83 38L59 42L71 53L53 79L43 78L41 58L22 54L18 42L32 35Z",
    ),
    (
        "🌎",
        "M10 41L18 25L38 15L56 23L72 15L67 29L46 37L41 46L57 49L72 57L48 86L46 69L38 55L39 49L28 45L20 34Z",
    ),
    (
        "🌏",
        "M10 37L23 22L40 15L68 22L58 34L75 31L67 44L51 46L46 60L37 48L29 60L22 43Z M48 68L64 56L79 69L66 82L50 78Z",
    ),
]:
    model(
        k, badge(blue) + layer(mint, land) + layer(A, "M16 38Q21 14 53 11Q28 17 16 38Z")
    )
model(
    "🗾",
    tile(blue)
    + stroke(mint, 9, (15, 78), (42, 71), (54, 55), (69, 51), (72, 32))
    + layer(mint, "M66 14L86 21L75 30L63 25Z")
    + dot(mint, 25, 85, 5)
    + dot(mint, 42, 81, 4),
)
for k, c in [("🏔", S), ("⛰", T), ("🌋", B), ("🗻", N)]:
    a = layer(shade(c), "M2 85L37 25H61L98 85Z") + layer(c, "M2 85L37 25H53L40 85Z")
    if k in "🏔🗻":
        a += layer(mist, "M22 51L42 16H57L76 49L59 43L49 56L40 44Z")
    if k == "🌋":
        a += layer(coral, "M24 47L36 23H63L78 50L60 43L53 69L43 35Z") + seq(
            "oO411 hO611 sO512"
        )
    if k in "⛰🏔":
        a += layer(teal, "M0 85L20 54L49 85Z M54 85L77 50L99 85Z")
    model(k, a)
model(
    "🛙",
    seq("tR1888")
    + layer(mist, "M21 86L33 24H67L79 86Z")
    + layer(red, "M28 52L69 37L72 53L25 68ZM24 77L75 62L79 86H21Z")
    + box(N, 26, 20, 48, 13, 3)
    + box(gold, 34, 10, 32, 15)
    + layer(red, "M24 13L50 0L76 13Z")
    + box(N, 43, 69, 14, 17, 5),
)
model(
    "🗽",
    layer(teal, "M25 85L45 42L72 40L80 85Z")
    + stroke(mint, 11, (45, 51), (20, 19))
    + box(teal, 13, 16, 14, 15, 4)
    + put(drop(O), 20, 10, 0.22)
    + star(teal, 57, 31, 26, 9, 0.5)
    + dot(mint, 57, 37, 14)
    + seq("eL14565")
    + layer(mint, "M34 85L64 50L49 85Z")
    + box(S, 18, 85, 70, 10, 2),
)


# Vehicle profiles and front elevations.
def wheel(x, y, r=10):
    return (
        dot(ink, x, y, r) + dot(S, x, y, r * 0.54) + dot(mist, x - 1, y - 1, r * 0.26)
    )


for k, c in [("🚄", mist), ("🚅", W), ("🚝", S), ("🚈", cyan)]:
    a = (
        layer(c, "M4 23H55Q72 23 94 59Q102 75 84 77H4Z")
        + layer(N, "M57 28Q76 29 85 51H66Z")
        + box(N, 9, 32, 42, 16, 3)
        + box(c, 27, 30, 4, 22)
    )
    a += box({"🚄": blue, "🚅": gold, "🚝": coral, "🚈": teal}[k], 4, 56, 85, 7, 3)
    a += box(ink, 4, 72, 79, 6, 3)
    if k == "🚝":
        a += box(S, 3, 80, 94, 6, 2)
    if k == "🚅":
        a += dot(O, 86, 67, 6)
    model(k, a)
for k, c in [
    ("🚃", G),
    ("🚆", blue),
    ("🚇", red),
    ("🚊", mint),
    ("🚞", O),
    ("🚋", gold),
    ("🚍", gold),
    ("🚉", cyan),
]:
    a = []
    if k == "🚇":
        a += dot(ink, 50, 48, 48) + dot(S, 50, 48, 41)
    if k == "🚞":
        a += layer(G, "M1 73L23 12L55 68L72 10L98 74Z")
    if k in "🚋🚊":
        a += stroke(ink, 4, (50, 26), (35, 15), (50, 4), (65, 15), (50, 26))
    a += box(ink, 22, 55, 14, 36, 6) + box(ink, 64, 55, 14, 36, 6)
    a += (
        box(shade(c), 15, 21, 70, 62, 12)
        + box(c, 15, 18, 70, 60, 12)
        + box(N, 20, 31, 60, 27, 5)
        + layer("6A91BD", "M25 32H54L34 56H21V36Z")
    )
    if k in "🚃🚋🚍🚆":
        a += box(c, 48, 29, 4, 31)
    a += (
        box(mist, 38, 22, 24, 5, 2)
        + dot(Y, 28, 68, 5)
        + dot(Y, 72, 68, 5)
        + box(ink, 40, 67, 20, 6, 3)
    )
    if k != "🚍":
        a += (
            stroke(S, 4, (32, 82), (22, 96))
            + stroke(S, 4, (68, 82), (78, 96))
            + box(S, 25, 89, 50, 4)
        )
    if k == "🚉":
        a += box(S, 8, 7, 6, 82) + box(N, 2, 6, 96, 8, 4)
    model(k, a)
for k, c in [
    ("🚗", coral),
    ("🚙", blue),
    ("🚓", N),
    ("🚕", gold),
    ("🛻", cyan),
    ("🚐", mist),
    ("🚑", W),
    ("🚒", red),
    ("🚚", O),
    ("🚛", G),
    ("🚌", gold),
    ("🚎", blue),
]:
    a = box(shade(c), 3, 54, 94, 23, 7) + box(c, 3, 50, 94, 22, 7)
    if k in "🚗🚙🚓🚕🛻":
        a += (
            layer(c, "M13 54L25 29Q27 24 37 24H61L80 54Z")
            + layer(N if k != "🚓" else S, "M21 49L31 31H57L70 49Z")
            + box(c, 42, 28, 5, 25)
        )
        if k == "🛻":
            a = (
                box(c, 3, 48, 94, 24, 4)
                + layer(c, "M42 54V24H68L83 54Z")
                + layer(N, "M49 32H65L74 47H49Z")
            )
        if k == "🚓":
            a += seq("rR3141 bR5151") + box(mist, 7, 56, 85, 8)
        if k == "🚕":
            a += box(ink, 36, 15, 17, 9, 3) + sum(
                (box(ink, 32 + i * 8, 55 + 4 * (i % 2), 8, 5) for i in range(5)), []
            )
        if k == "🚙":
            a += (
                box(blue, 9, 23, 31, 31, 5)
                + box(N, 14, 30, 23, 19, 3)
                + box(ink, 12, 17, 44, 5, 2)
            )
    elif k in "🚌🚎":
        a += (
            box(c, 3, 19, 94, 48, 7)
            + sum((box(N, 9 + 17 * i, 26, 13, 24, 3) for i in range(5)), [])
            + box(ink, 4, 57, 78, 4)
        )
        if k == "🚎":
            a += stroke(S, 4, (39, 19), (60, 5), (78, 16))
    else:
        a += (
            box(c, 52, 30, 38, 34, 6)
            + box(N, 64, 36, 21, 16, 3)
            + box(S if k == "🚚" else c, 3, 17, 56, 48, 4)
        )
        if k == "🚑":
            a += (
                box(red, 3, 58, 87, 7)
                + box(red, 18, 35, 26, 8)
                + box(red, 27, 26, 8, 26)
                + box(blue, 59, 23, 15, 8, 2)
            )
        elif k == "🚒":
            a += box(mist, 7, 25, 48, 26, 2) + stroke(S, 6, (11, 16), (83, 8))
        else:
            a += box(mix(c, snow, 0.45), 10, 23, 42, 7, 3)
    a += (
        box(Y, 86, 56, 10, 7, 3)
        + box(red, 3, 54, 6, 9, 2)
        + wheel(23, 74, 11)
        + wheel(77, 74, 11)
    )
    if k == "🚛":
        a += wheel(45, 74, 10)
    model(k, a)


# Wildlife studies
def eye(x, y, r=4):
    return dot(ink, x, y, r) + dot(snow, x - r * 0.28, y - r * 0.38, r * 0.36)


def limb(c, x, y, u, v, r=10):
    return stroke(shade(c), r, (x, y + 3), (u, v + 3)) + stroke(c, r, (x, y), (u, v))


for k, c in [
    ("🐪", T),
    ("🐫", T),
    ("🦙", mist),
    ("🦒", gold),
    ("🐎", B),
    ("🦌", T),
    ("🐐", W),
]:
    high = k in "🦒🦙"
    x, y = 72, 17 if high else 29
    a = (
        stroke(shade(c), 6, (20, 49), (9, 63), (11, 69))
        + limb(shade(c), 31, 56, 36, 85, 8)
        + limb(shade(c), 61, 56, 66, 85, 8)
    )
    a += limb(c, 22, 57, 20, 87) + limb(c, 53, 57, 51, 87)
    a += (
        box(shade(c), 13, 42, 55, 26, 12)
        + box(c, 13, 39, 55, 26, 12)
        + stroke(c, 14, (61, 51), (x, y))
    )
    if k == "🐪":
        a += dot(c, 36, 41, 17, 17)
    if k == "🐫":
        a += dot(c, 26, 39, 12, 16) + dot(c, 49, 39, 12, 16)
    if k == "🦒":
        a += stroke(T, 4, (70, 17), (68, 6)) + stroke(T, 4, (78, 16), (80, 6))
        for u, v in [(23, 48), (41, 55), (55, 46), (66, 34), (68, 24)]:
            a += dot(B, u, v, 5, 4)
    if k == "🐎":
        a += layer(D, "M51 47Q55 21 75 20Q61 31 64 42Z M19 43Q1 39 5 78Q17 70 19 43Z")
    if k == "🦌":
        a += (
            stroke(B, 5, (73, 29), (60, 14), (59, 4))
            + stroke(B, 5, (61, 15), (49, 10))
            + stroke(B, 5, (72, 28), (80, 10))
        )
    if k == "🐐":
        a += stroke(S, 6, (71, 27), (57, 13), (49, 19)) + dot(S, 83, 42, 5, 8)
    a += (
        layer(shade(c), f"M{x} {y}l-12 -13q15 0 16 15Z")
        + dot(c, x + 3, y, 13, 11)
        + dot(mix(c, Y, 0.55), x + 13, y + 5, 10, 7)
        + eye(x + 4, y - 2, 3.8)
        + dot(D, x + 18, y + 4, 2)
    )
    model(k, a)
for k, c in [
    ("🦢", mist),
    ("🪿", S),
    ("🕊", W),
    ("🦅", B),
    ("🐦‍⬛", ink),
    ("🦜", G),
    ("🐦‍🔥", coral),
]:
    a = layer(c, "M4 40Q22 57 58 43Q82 32 78 59C70 90 21 86 4 40Z")
    x, y = 71, 33
    if k in "🦢🪿":
        a += curve("M61 60C95 61 46 19 72 18", c, 13)
        y = 18
    if k == "🦅":
        a += layer(B, "M12 56Q2 36 16 11L31 31L40 12L55 52Z")
    a += dot(mist if k == "🦅" else c, x, y, 15) + layer(
        O if k != "🐦‍⬛" else S, f"M82 {y}l16 7l-16 4Z"
    )
    a += layer(
        mix(c, S if c in (mist, W) else snow, 0.4), "M18 45Q45 41 61 59Q37 74 18 45Z"
    )
    if k == "🕊":
        a += (
            layer(mist, "M16 21Q48 20 57 52Q26 52 16 21Z")
            + stroke(G, 4, (87, 40), (89, 71))
            + dot(G, 81, 58, 8, 4)
        )
    if k == "🦜":
        a += dot(red, 66, 23, 11, 6) + dot(blue, 39, 56, 15, 7)
    if k == "🐦‍🔥":
        a += layer(O, "M5 6Q11 38 44 22L37 39L65 67Q12 82 5 6Z") + layer(
            gold, "M16 37L47 53L38 44L54 68Z"
        )
    model(k, a + dot(snow, x + 3, y - 2, 5) + eye(x + 4, y - 2, 3.5))
model(
    "🐊",
    layer(G, "M3 25Q14 42 39 42H63L70 50H95Q98 67 77 69H40Q8 69 3 25Z")
    + seq("eP143424 eP344344 lO642")
    + eye(65, 42)
    + stroke("145740", 4, (67, 60), (92, 60))
    + layer(snow, "M70 57H81L75 65Z M83 57H91L87 64Z")
    + limb(G, 36, 61, 29, 76)
    + limb(G, 56, 61, 65, 75),
)
model(
    "🐍",
    dot(G, 48, 77, 39, 13)
    + dot(L, 43, 69, 32, 12)
    + curve("M44 69C-3 34 39 9 63 26", G, 17)
    + stroke(coral, 4, (80, 36), (96, 41))
    + dot(L, 66, 29, 24, 16)
    + eye(65, 25, 5)
    + dot(G, 82, 29, 2.4),
)
model(
    "🦎",
    curve("M8 83Q33 84 39 59L73 29", G, 10)
    + stroke(L, 19, (38, 60), (61, 37))
    + stroke(G, 6, (23, 48), (40, 53), (51, 73))
    + stroke(G, 6, (42, 22), (55, 39), (75, 45))
    + dot(G, 74, 25, 17, 15)
    + eye(70, 18)
    + eye(81, 31),
)
model(
    "🦕",
    limb(teal, 32, 56, 30, 85, 12)
    + limb(teal, 55, 54, 59, 85, 12)
    + layer(
        teal,
        "M3 52Q16 62 26 48C50 25 54 62 60 28C65 2 96 10 96 25Q96 33 77 29L70 57Q59 88 20 69Z",
    )
    + dot(mint, 38, 53, 11, 6)
    + eye(79, 20),
)
model(
    "🦖",
    layer(
        G,
        "M4 39Q13 63 31 39L51 14Q67 5 89 18L96 30H66L92 41Q80 49 62 46L60 65Q23 88 4 39Z",
    )
    + eye(63, 21)
    + layer(snow, "M68 29H91L85 35L79 30L75 34Z")
    + limb(G, 37, 62, 47, 85, 16)
    + limb(L, 56, 52, 73, 58, 7)
    + stroke(G, 9, (41, 86), (57, 86)),
)
model(
    "🐉",
    curve("M7 78C36 86 6 22 37 40C52 48 59 96 72 66L70 34", G, 15)
    + seq("yP245314 yP566576 yL26250 yL27281 gO7334")
    + dot(L, 79, 36, 16, 9)
    + eye(73, 24)
    + stroke(coral, 3, (82, 40), (97, 53)),
)
model(
    "🫍",
    layer(
        ink,
        "M4 52Q23 32 41 33Q50 10 67 12L59 36Q72 44 83 46L96 28L91 53L96 71L80 57Q38 77 4 61Z",
    )
    + layer(mist, "M6 57Q32 61 54 48L78 56Q39 78 6 61Z")
    + dot(snow, 31, 43, 8, 4)
    + eye(17, 51, 3),
)
model(
    "🪶",
    layer(S, "M18 79C5 32 66 8 92 6L84 35L62 43L77 43Q64 68 18 79Z")
    + layer(A, "M16 76Q21 27 89 8Z")
    + stroke(N, 5, (10, 92), (73, 24)),
)
model(
    "🪽",
    layer("B4BFD5", "M9 85Q5 51 24 33Q58 27 93 7Q94 29 70 39Q85 51 61 63Q60 82 9 85Z")
    + layer(
        mist,
        "M11 78Q12 42 32 33Q78 21 90 13Q85 36 44 46Q66 44 73 42Q68 57 33 63L56 61Q48 77 11 78Z",
    ),
)
model(
    "🐚",
    dot(T, 50, 53, 39, 36)
    + dot(Y, 50, 50, 38, 35)
    + curve("M76 78C94 24 24 14 25 53C26 84 70 70 54 50Q47 42 42 55", O, 7)
    + gleam(Y, 40, 22, 11),
)
model(
    "🦑",
    layer(rose, "M50 4Q76 23 72 55Q50 74 28 55Q24 23 50 4Z")
    + seq("pP143221 pP745281")
    + eye(39, 44)
    + eye(61, 44)
    + sum(
        (
            limb(rose, x, 57, x + d, 82 + abs(d) // 2, 9)
            for x, d in [(34, -16), (45, -4), (56, 4), (67, 16)]
        ),
        [],
    ),
)
model(
    "🦐",
    curve("M72 73C9 93 1 11 66 29", O, 21)
    + dot(coral, 66, 34, 22, 16)
    + eye(73, 30)
    + layer(coral, "M65 72L88 57L85 87Z")
    + stroke(Y, 4, (15, 46), (34, 46))
    + stroke(Y, 4, (29, 72), (40, 60))
    + curve("M76 22Q91 0 96 27", red, 3),
)
for k in "🦀🦞":
    c = red if k == "🦞" else coral
    a = flip(
        limb(c, 34, 52, 14, 32, 7)
        + layer(c, "M25 42Q-3 38 9 10L18 24L28 11Q43 30 25 42Z")
        + sum(
            (stroke(c, 5, (28, y), (13, y + 6), (9, y + 13)) for y in [49, 59, 69]), []
        )
    )
    a += (
        dot(c, 50, 59, 30 if k == "🦀" else 17, 21 if k == "🦀" else 31)
        + eye(41, 42)
        + eye(59, 42)
        + gleam(c, 39, 55)
    )
    if k == "🦞":
        a += layer(O, "M50 77L31 92H69Z") + box(O, 35, 62, 30, 4)
    model(k, a)
model(
    "🪼",
    sum((curve(f"M{x} 47q-9 9 0 19t-2 22", plum, 6) for x in [24, 39, 54, 69]), [])
    + layer(P, "M9 49C10 -3 90 -3 91 49Q77 57 9 49Z")
    + gleam(P, 31, 26, 8),
)
model(
    "🐜",
    stroke(D, 5, (22, 75), (46, 50), (56, 76))
    + stroke(D, 5, (16, 32), (46, 50), (51, 24))
    + stroke(D, 4, (72, 42), (79, 19), (92, 19))
    + dot(D, 23, 53, 17, 14)
    + dot(D, 48, 50, 11)
    + dot(D, 72, 48, 16)
    + dot(snow, 77, 44, 4),
)
model(
    "🕸",
    sum((put(stroke(S, 3.2, (50, 50), (50, 4)), angle=i * 45) for i in range(8)), [])
    + sum(
        (
            put(
                curve(
                    f"M50 {y}Q57 {y + 10} {50 + (50 - y) * 0.707} {50 - (50 - y) * 0.707}",
                    S,
                    3,
                ),
                angle=i * 45,
            )
            for i in range(8)
            for y in [5, 19, 33]
        ),
        [],
    ),
)
model("🪱", curve("M8 74C43 94 28 18 51 21S60 82 89 42", rose, 16) + eye(87, 38, 3))
model(
    "🌴",
    layer(B, "M35 96Q57 69 48 29L60 28Q67 73 53 96Z")
    + layer(
        G, "M51 30Q15 7 3 51L41 34Q8 51 24 76L51 38L84 69Q91 42 62 34L98 43Q84 7 51 30Z"
    )
    + layer(L, "M49 32Q12 30 17 10Q41 5 52 24Q62 3 87 9L55 32Z")
    + dot(B, 43, 34, 7)
    + dot(T, 58, 34, 7),
)
model(
    "🌲",
    box(B, 43, 72, 14, 23, 3)
    + layer("0B674F", "M50 5L75 40H65L84 60H73L94 82H6L27 60H16L35 40H25Z")
    + layer(G, "M50 5L50 82H6L27 60H16L35 40H25Z"),
)


# Food silhouettes and texture
def fruit(c, x, y, r):
    return (
        dot(shade(c, 0.18), x, y + 2, r)
        + dot(c, x, y, r)
        + gleam(c, x - r * 0.37, y - r * 0.49, r * 0.22, r * 0.12)
    )


leaf = layer(G, "M48 30Q54 3 82 9Q79 28 48 30Z")
for k, c in [("🍎", red), ("🍏", L)]:
    model(
        k,
        stroke(B, 6, (50, 34), (44, 11))
        + leaf
        + layer(
            shade(c), "M50 29C6 3 -2 70 30 89Q40 95 50 91Q78 101 89 56Q94 11 50 29Z"
        )
        + layer(c, "M50 29C6 3 1 66 29 85Q42 91 50 86Q78 98 88 53Q91 11 50 29Z")
        + gleam(c, 29, 39, 7, 5),
    )
model(
    "🍐",
    layer(L, "M50 18C29 18 42 39 22 52C-19 107 120 108 78 52C61 36 70 18 50 18Z")
    + stroke(B, 6, (49, 24), (44, 6))
    + leaf
    + gleam(L, 29, 62),
)
model(
    "🍒",
    curve("M21 71Q44 53 53 14Q77 39 74 68", G, 5)
    + layer(G, "M54 15Q24 1 12 22Q34 34 54 15Z")
    + fruit(red, 25, 66, 21)
    + fruit("CF214A", 71, 73, 21),
)
model(
    "🍓",
    layer(red, "M50 94C35 91 -26 20 50 20C126 20 65 91 50 94Z")
    + star(G, 50, 21, 24, 6, 0.47)
    + sum(
        (
            dot(Y, x, y, 2.4, 4)
            for x, y in [
                (27, 42),
                (42, 49),
                (59, 48),
                (73, 40),
                (34, 61),
                (51, 67),
                (64, 59),
                (50, 81),
            ]
        ),
        [],
    ),
)
model(
    "🍍",
    layer(G, "M49 49L16 10L43 24L52 1L58 23L84 6L68 42Z")
    + dot(O, 50, 62, 29, 34)
    + dot(gold, 50, 59, 28, 32)
    + flip(stroke(O, 4, (26, 49), (62, 86)) + stroke(O, 4, (40, 35), (76, 71))),
)
model(
    "🍆",
    layer(plum, "M9 74C5 45 45 65 51 24Q59 7 80 21C99 35 73 79 41 90Q16 98 9 74Z")
    + layer(G, "M43 32Q53 7 76 16L90 2L96 9L83 22L89 46L71 32L57 45L57 29Z")
    + gleam(plum, 31, 66, 11),
)
model(
    "🥕",
    layer(O, "M10 90Q17 62 43 23Q63 6 79 35Q95 56 10 90Z")
    + stroke(G, 8, (67, 28), (91, 7))
    + stroke(L, 7, (60, 23), (59, 6))
    + stroke(G, 7, (73, 36), (96, 35))
    + stroke(T, 4, (37, 39), (49, 49))
    + stroke(B, 3, (49, 70), (41, 64)),
)
model(
    "🌶",
    layer(red, "M6 80Q40 72 51 31C65 2 95 33 80 55Q59 94 6 80Z")
    + layer(G, "M48 29Q56 11 77 19L93 4L98 10L84 23L86 42L67 28L60 37Z")
    + gleam(red, 60, 44),
)
model(
    "🥜",
    put(
        layer(T, "M28 52Q1 8 37 6Q66 3 65 39C65 50 95 84 67 93Q34 105 28 52Z")
        + dot(Y, 40, 28, 15, 16)
        + dot(Y, 56, 71, 16, 15)
        + seq("jL13354 jL13556"),
        angle=66,
    ),
)
model(
    "🥨",
    curve(
        "M23 70C-4 35 17 2 44 31L74 68C93 89 8 95 25 68L57 30C88 -3 102 53 75 71", B, 16
    )
    + curve(
        "M23 67C-4 32 17 -1 44 28L74 65C93 86 8 92 25 65L57 27C88 -6 102 50 75 68",
        T,
        12,
    )
    + seq("wO231 wO571 wO731"),
)
model(
    "🥯",
    ring(B, 50, 53, 43, 29)
    + ring(T, 50, 47, 43, 28)
    + seq("uO221 uO641 uO361 uO531 uO161"),
)
model(
    "🥓",
    sum(
        (
            put(
                layer(B, "M12 18Q28 4 41 17T75 16L87 29Q68 48 47 36T18 38Z")
                + curve("M16 27Q26 15 43 26T81 23", rose, 5),
                50,
                t,
                1,
                -22,
            )
            for t in (49, 80)
        ),
        [],
    ),
)
model(
    "🧀",
    layer(O, "M6 58L45 20L91 34V76L6 87Z")
    + layer(gold, "M6 58L45 20Q82 20 91 34Z")
    + dot(T, 62, 38, 5)
    + dot(Y, 36, 49, 4)
    + dot(B, 71, 59, 8)
    + dot(T, 30, 70, 6),
)
model(
    "🌭",
    put(
        box(T, 5, 30, 90, 42, 20)
        + box(Y, 7, 28, 86, 37, 18)
        + box(B, 2, 37, 96, 23, 11)
        + box(coral, 3, 36, 94, 18, 9)
        + curve("M13 46Q21 34 31 45T49 45T67 45T85 45", gold, 5),
        angle=-35,
    ),
)
model(
    "🥪",
    layer(T, "M5 46L73 13L96 52L29 90Z")
    + layer(G, "M8 53L76 23L94 45L29 84Z")
    + layer(red, "M6 42L76 21L92 43L25 79Z")
    + layer(Y, "M4 35L69 8L91 41L26 72Z")
    + layer(W, "M11 37L67 15L84 40L28 63Z"),
)
model(
    "🍙",
    layer("CAD2E0", "M8 66L35 17Q50 2 65 17L92 66Q103 89 76 89H24Q-3 89 8 66Z")
    + layer(W, "M10 63L36 18Q50 3 64 18L90 63Q99 81 76 81H24Q2 81 10 63Z")
    + box(ink, 34, 48, 32, 41, 4)
    + seq("mO231 mO421 mO641"),
)
model(
    "🍤",
    layer(coral, "M23 62L4 66L14 76L7 92L35 83Z")
    + curve("M27 72C-13 13 96 -9 83 63Q76 86 53 69", O, 25)
    + curve("M28 67C-8 9 93 -10 78 57Q72 81 53 65", gold, 19)
    + seq("oO231 oO521 oO741"),
)
model(
    "🍥",
    star("F6EDE1", 50, 50, 46, 16, 0.91)
    + curve("M15 48C20 11 79 9 77 53S12 79 35 48Q49 32 56 50", rose, 8),
)
model(
    "🍣",
    box(mist, 14, 44, 72, 35, 16)
    + box(W, 14, 41, 72, 33, 16)
    + box(coral, 6, 26, 88, 30, 14)
    + sum((stroke("FFAE93", 5, (x, 29), (x + 14, 52)) for x in (22, 44, 65)), []),
)
model(
    "🥠",
    layer(T, "M8 62Q3 23 48 14Q84 7 92 49Q95 86 72 86L50 57Q8 90 8 62Z")
    + layer(Y, "M10 58Q18 20 51 18Q76 13 88 44Q68 30 47 49Q28 65 10 58Z")
    + layer(mist, "M43 55L20 87L37 92L55 65Z"),
)
model(
    "🍿",
    sum(
        (
            fruit(Y, x, y, 11)
            for x, y in [(26, 35), (38, 21), (56, 20), (76, 33), (48, 35), (63, 30)]
        ),
        [],
    )
    + layer(red, "M15 37H85L73 91H27Z")
    + layer(W, "M25 37H35L40 91H32Z M45 37H55V91H45Z M65 37H75L68 91H60Z"),
)
model(
    "🍦",
    layer(T, "M26 44H74L50 97Z")
    + box(O, 24, 51, 52, 10, 5)
    + layer(Y, "M50 3Q84 24 68 35Q94 54 61 54H31Q10 51 29 34Q22 21 41 16Z")
    + curve("M30 33Q59 37 67 25", W, 6),
)
model(
    "🍭",
    stroke(T, 9, (15, 91), (63, 44))
    + fruit(P, 61, 37, 32)
    + curve("M80 53C101 23 44 0 42 36Q43 60 65 49Q83 39 59 33", Y, 6),
)
model(
    "🍬",
    put(
        layer(P, "M6 24L50 52L94 24V76L50 48L6 76Z")
        + fruit(plum, 50, 50, 26)
        + layer(rose, "M27 41L42 25L73 60L59 74Z"),
        angle=-30,
    ),
)
model(
    "🍮",
    dot(S, 50, 77, 46, 13)
    + dot(mist, 50, 74, 45, 11)
    + layer(gold, "M26 27H74L83 70Q50 86 17 70Z")
    + dot(B, 50, 29, 25, 10)
    + gleam(B, 42, 26),
)
model(
    "🍾",
    put(
        box("0B674F", 30, 34, 40, 61, 10)
        + box("0B674F", 42, 3, 16, 43, 6)
        + box(gold, 39, 3, 22, 17, 3)
        + box(Y, 30, 55, 40, 23, 3)
        + star(red, 50, 66, 9)
        + seq("yS713 cO831"),
        angle=29,
    ),
)
model(
    "🫗",
    put(
        layer(S, "M18 18H74L67 76H25Z")
        + layer(A, "M23 23H69L64 71H28Z")
        + layer("299BD4", "M24 28L63 70H29Z"),
        40,
        47,
        0.88,
        46,
    )
    + curve("M73 40Q87 46 85 81", sky, 7)
    + dot(A, 78, 88, 17, 4),
)
# Clothing. Keep collars, cuffs and open legs distinct.
model(
    "👖",
    layer(blue, "M18 7H82L90 91H56L50 40L44 91H10Z")
    + box(N, 17, 7, 66, 11, 2)
    + flip(stroke(sky, 5, (20, 34), (33, 24)) + box(N, 11, 82, 32, 8, 2))
    + dot(gold, 50, 12, 3),
)
model(
    "🩳",
    layer(cyan, "M14 15H86L96 81H57L50 57L43 81H5Z")
    + box(teal, 14, 15, 72, 10, 3)
    + stroke(snow, 4, (40, 40), (50, 25), (60, 42)),
)
model(
    "🩱",
    layer(
        plum,
        "M25 7H35Q50 56 65 7H75L84 34Q70 52 79 70Q63 69 57 93H43Q37 69 21 70Q30 49 16 34Z",
    )
    + layer(rose, "M24 50L76 35L74 47L24 63Z"),
)
model(
    "👗",
    layer(plum, "M28 6H38Q50 25 62 6H72L67 37L91 86Q51 99 9 86L33 37Z")
    + box(P, 31, 34, 38, 10, 3)
    + layer("B497FF", "M36 44L21 82L36 85L47 44Z"),
)
model(
    "👔",
    layer(sky, "M9 22L33 8H67L91 22L85 49L78 45V93H22V45L15 49Z")
    + layer(mist, "M32 7L50 17L68 7L75 24L61 34L50 20L39 34L25 24Z")
    + layer(red, "M42 20H58L54 33L60 72L50 83L40 72L46 33Z"),
)
for k, c in [("🥼", mist), ("🦺", O), ("🧥", T), ("👘", red), ("🥻", plum)]:
    a = layer(
        c, "M28 9L39 7L50 28L61 7L72 9L95 39L78 51L73 41L80 93H20L27 41L22 51L5 39Z"
    ) + layer(shade(c), "M43 7L50 28L57 7L63 9L53 37V93H47V37L36 9Z")
    if k == "🦺":
        a = (
            layer(O, "M17 7H34L50 33L66 7H83Q70 32 92 45V90H8V45Q30 32 17 7Z")
            + flip(box(Y, 28, 8, 9, 81) + box(Y, 9, 53, 39, 9) + box(Y, 9, 71, 39, 9))
            + box(N, 47, 31, 6, 59)
        )
    if k in "👘🥻":
        a += (
            stroke(gold, 11, (67, 14), (30, 70))
            + box(P, 24, 52, 52, 15, 2)
            + star(W, 69, 71, 9)
        )
    else:
        a += flip(
            box(shade(c), 28, 65, 13, 12, 2) + box(mix(c, snow, 0.6), 28, 64, 13, 4, 1)
        )
    model(k, a)
model(
    "🪭",
    layer(red, "M4 23Q50 -8 96 23L50 87Z")
    + sum(
        (
            stroke(gold, 3, (50, 89), (x, 24 if x in (9, 91) else 13))
            for x in [9, 30, 50, 70, 91]
        ),
        [],
    )
    + dot(B, 50, 88, 7),
)
model(
    "🪮",
    put(
        box(T, 8, 25, 84, 12, 6)
        + sum((box(T, x, 32, 5, 39, 2) for x in range(10, 91, 9)), []),
        angle=-35,
    ),
)
model(
    "👠",
    layer(red, "M8 32Q28 26 49 54L81 55Q94 55 96 73H43Q27 52 19 53L16 83H10Z")
    + layer(mouth, "M8 32Q23 19 49 54Q19 37 8 32Z")
    + gleam(red, 76, 61),
)
model(
    "💎",
    layer(blue, "M4 36L25 13H75L96 36L50 94Z")
    + layer(cyan, "M4 36L25 13H75L96 36Z")
    + layer(A, "M4 36L25 13L34 36L50 94Z M34 36L50 13L66 36Z")
    + layer(sky, "M34 36H66L50 94Z")
    + star(snow, 29, 25, 11),
)
model(
    "💍",
    ring(gold, 50, 60, 31, 9)
    + layer(cyan, "M24 21L33 8H67L76 21L50 47Z")
    + layer(A, "M24 21L33 8H67L76 21Z")
    + star(snow, 37, 18, 11),
)
model(
    "📿",
    ring(B, 50, 45, 36, 6)
    + sum(
        (
            dot(O, 50 + 36 * sin(i * pi / 8), 45 - 36 * cos(i * pi / 8), 6)
            for i in range(16)
        ),
        [],
    )
    + box(red, 43, 78, 14, 19, 4),
)
for k, level in zip("🔇🔈🔉🔊", [-1, 0, 1, 2]):
    a = (
        box(S, 9, 35, 34, 30, 6)
        + layer(N, "M25 34L55 13V87L25 66Z")
        + box("697F9C", 51, 13, 6, 74, 3)
    )
    for i in range(level):
        a += curve(
            f"M{65 + i * 12} {35 - 10 * i}Q{80 + 18 * i} 50 {65 + 12 * i} {65 + i * 10}",
            blue,
            6,
        )
    if level == -1:
        a += stroke(red, 8, (14, 14), (87, 87))
    model(k, a)
model(
    "🎧",
    curve("M12 63C-1 0 101 0 88 63", ink, 10)
    + flip(
        box(S, 5, 48, 21, 35, 9)
        + box(N, 16, 43, 17, 45, 8)
        + box(blue, 19, 49, 6, 25, 3)
    ),
)
model(
    "🎼",
    sum((box(S, 5, y, 90, 3, 1) for y in range(28, 78, 11)), [])
    + curve(
        "M33 87Q68 111 53 53C38 11 63 -5 68 19C71 40 14 43 31 69C50 94 87 55 57 49Q32 47 43 64",
        ink,
        7,
    ),
)
model(
    "🎵",
    dot(N, 30, 76, 17, 13)
    + box(N, 40, 9, 8, 68, 4)
    + layer(blue, "M43 9Q64 8 81 27V49Q69 33 43 32Z"),
)
model(
    "🎶",
    flip(dot(plum, 18, 78, 13, 11))
    + box(plum, 24, 22, 7, 58)
    + box(plum, 86, 10, 7, 68)
    + layer(plum, "M24 22L93 10V27L24 39Z"),
)
model(
    "🎷",
    curve("M21 19Q76 3 66 40L57 71Q43 95 25 67", gold, 14)
    + layer(O, "M23 77L5 55L40 43L36 73Z")
    + stroke(ink, 7, (14, 20), (26, 16))
    + sum((dot(B, 66 - i * 4, 32 + i * 13, 4) for i in range(3)), []),
)
model(
    "🎺",
    box(gold, 6, 38, 65, 12, 4)
    + layer(O, "M51 40L91 19V70L51 48Z")
    + stroke(gold, 7, (24, 42), (24, 63), (57, 63), (57, 42))
    + sum((stroke(T, 6, (x, 29), (x, 53)) for x in (28, 40, 52)), []),
)
model(
    "🪊",
    put(
        curve("M23 33H81Q99 49 81 62H20Q5 52 21 42H63", gold, 7)
        + layer(O, "M60 44L85 25V64L60 50Z")
        + box(B, 33, 32, 4, 31),
        angle=-23,
    ),
)
model(
    "🪗",
    put(
        box(ink, 6, 15, 88, 70, 11)
        + box(red, 8, 19, 84, 62, 7)
        + box(mist, 14, 24, 17, 52)
        + sum((box(ink, 14, y, 10, 4) for y in range(30, 75, 10)), [])
        + sum((box(N, x, 18, 6, 64) for x in range(36, 74, 9)), [])
        + dot(snow, 84, 39, 4)
        + dot(snow, 84, 57, 4),
        angle=-10,
    ),
)
for k, c in [("🎻", B), ("🎸", red), ("🪕", T)]:
    a = (
        dot(shade(c), 50, 73, 23)
        + dot(c, 50, 69, 23)
        + dot(c, 50, 48, 17)
        + dot(Y if k == "🪕" else ink, 50, 59, 12 if k == "🪕" else 7)
    )
    a += (
        box(D, 45, 8, 10, 45, 3)
        + box(c, 42, 1, 16, 15, 4)
        + box(D, 39, 75, 22, 5, 2)
        + stroke(Y, 2, (50, 9), (50, 77))
    )
    if k == "🎻":
        a += stroke(T, 4, (16, 19), (84, 91))
    model(k, put(a, angle=38))
model(
    "🪉",
    layer(gold, "M16 9L80 44L74 90H18Z")
    + layer(W, "M25 26L70 48L64 82H26Z")
    + sum((stroke(T, 3, (x, 21 + x * 0.39), (x, 82)) for x in range(32, 64, 8)), []),
)
model(
    "📞",
    layer(
        "45536A",
        "M10 15L30 6Q36 5 38 12L45 31L31 42Q37 58 57 69L69 56L91 64Q96 66 93 73L82 91C49 94 5 49 10 15Z",
    )
    + stroke(S, 4, (15, 19), (28, 13))
    + stroke(S, 4, (69, 62), (85, 68)),
)
model(
    "🔌",
    put(
        box(N, 25, 33, 50, 34, 9)
        + box(S, 26, 34, 48, 8, 4)
        + flip(box(S, 32, 7, 9, 27, 3))
        + stroke(ink, 9, (50, 65), (50, 84), (30, 94)),
        angle=35,
    ),
)
model(
    "💡",
    box(S, 37, 66, 26, 26, 6)
    + box(ink, 33, 73, 34, 7, 3)
    + dot(gold, 50, 37, 32)
    + box(gold, 35, 48, 30, 21, 4)
    + gleam(gold, 36, 24, 9, 6)
    + stroke(O, 5, (46, 65), (37, 38), (50, 48), (63, 38), (54, 65)),
)
model(
    "📖",
    layer(N, "M4 20Q27 11 50 23Q73 11 96 20V84Q70 74 50 87Q30 74 4 84Z")
    + flip(
        layer(W, "M8 15Q30 10 48 20V79Q32 68 8 75Z")
        + sum((stroke(S, 3, (15, y), (37, y + 1)) for y in (30, 43, 56)), [])
    ),
)
model(
    "📜",
    box(T, 10, 12, 73, 20, 8)
    + layer(Y, "M19 11H78V76Q76 91 61 91H11Q20 78 19 11Z")
    + box(T, 7, 72, 58, 18, 7)
    + sum((stroke(B, 3, (31, y), (63, y)) for y in (29, 42, 55)), []),
)
model(
    "🗞",
    put(
        box(S, 6, 32, 88, 39, 16)
        + box(mist, 7, 29, 85, 36, 16)
        + dot(S, 83, 47, 11, 17)
        + dot(W, 83, 46, 6, 11)
        + box(red, 41, 29, 11, 40),
        angle=-34,
    ),
)
model("🔖", layer(red, "M22 6H78V95L50 71L22 95Z") + star(Y, 50, 36, 18, 5))
model(
    "🪎",
    box(B, 7, 20, 86, 64, 12)
    + box(T, 9, 20, 82, 23, 9)
    + box(gold, 8, 42, 84, 7)
    + flip(box(O, 19, 21, 8, 62, 3))
    + box(Y, 40, 36, 20, 24, 4)
    + dot(ink, 50, 46, 4),
)
for k in "📤📥📩📨":
    a = (
        box(B, 9, 46, 82, 42, 7) + box(T, 9, 54, 82, 33, 6) + box(B, 40, 53, 20, 10, 3)
        if k in "📤📥"
        else put(direct["✉"], 50, 65, 0.91)
    )
    arrow = layer(blue if k in "📤📨" else red, "M42 7H58V36H76L50 61L24 36H42Z")
    model(k, a + put(arrow, 50, 50 if k != "📤" else 17, 1, 180 if k == "📤" else 0))
clip = put(
    curve(
        "M34 38V62C34 89 79 89 79 62V20C79 3 48 3 48 20V64C48 73 64 73 64 64V26", S, 7
    ),
    angle=34,
)
model("📎", clip)
model("🖇", put(clip, 28, 51, 0.74) + put(clip, 65, 51, 0.74, 90))
model(
    "🧷",
    put(
        curve("M34 24V72Q50 95 66 72V22", S, 7)
        + ring(N, 50, 76, 12, 5)
        + box(N, 29, 8, 44, 21, 8)
        + box(A, 36, 11, 27, 6, 3),
        angle=35,
    ),
)
# Sports and celebrations
for k, t, c in [
    ("🥇", "1", gold),
    ("🥈", "2", "C5D0E0"),
    ("🥉", "3", T),
    ("🏅", "", gold),
]:
    a = layer(blue, "M9 5H34L62 47H36Z") + layer(red, "M66 5H91L64 47H38Z")
    a += (
        dot(shade(c), 50, 63, 34)
        + dot(c, 50, 60, 34)
        + ring(mix(c, snow, 0.52), 50, 60, 28, 3)
    )
    model(
        k,
        a
        + (
            label(t, N if t == "2" else B, 50, 59, 25, 34)
            if t
            else star(O, 50, 60, 22, 5)
        ),
    )
model(
    "🏆",
    flip(ring(O, 22, 33, 18, 7))
    + box(T, 42, 55, 16, 30)
    + layer(gold, "M19 11H81C81 83 19 83 19 11Z")
    + layer(Y, "M26 18H33Q33 40 44 54Q26 47 26 18Z")
    + star(O, 52, 34, 13, 5)
    + box(O, 30, 78, 40, 9, 3)
    + box(D, 20, 85, 60, 10, 3),
)
model(
    "🎀",
    flip(
        layer(red, "M49 40L23 9Q5 3 6 36Q5 65 39 52L19 86L33 82L42 95L52 50Z")
        + layer(P, "M46 40Q9 20 12 41Q26 52 46 40Z")
    )
    + box(rose, 39, 29, 22, 24, 7),
)
model(
    "🎗",
    curve("M21 88L64 34Q74 9 50 9Q26 9 36 34L79 88", O, 16)
    + curve("M21 85L64 31Q74 7 50 7Q26 7 36 31L79 85", gold, 12),
)
model(
    "🎃",
    dot(B, 50, 56, 45, 38)
    + stroke(G, 10, (50, 30), (54, 8))
    + flip(dot(O, 32, 55, 27, 34))
    + dot("FFA733", 50, 55, 23, 37)
    + flip(layer(D, "M17 51L25 32L42 51Z"))
    + layer(D, "M14 61L34 68L38 75L45 68L58 68L66 74L70 67L86 61Q48 107 14 61Z"),
)
model(
    "🎏",
    stroke(S, 6, (15, 6), (15, 94))
    + dot(gold, 15, 7, 6)
    + sum(
        (
            put(
                layer(c, "M13 44Q31 18 73 36L92 27L86 43L94 57L71 50Q26 67 13 44Z")
                + dot(snow, 31, 42, 8)
                + eye(32, 42),
                50,
                y,
            )
            for y, c in [(30, blue), (65, red)]
        ),
        [],
    ),
)
model(
    "🎑",
    box(N, 6, 6, 88, 88, 10)
    + dot(Y, 65, 32, 18)
    + stroke(L, 4, (18, 88), (25, 31))
    + stroke(G, 4, (21, 87), (12, 44))
    + sum(
        (
            dot(W, x, y, 8)
            for x, y in [(51, 74), (68, 74), (84, 74), (59, 60), (76, 60), (67, 47)]
        ),
        [],
    ),
)
ball = dot("D2D9E7", 50, 50, 45) + dot("FAFBFF", 50, 47, 43)
model(
    "⚽",
    ball
    + sum(
        (
            put(
                layer(ink, "M34 10Q50 0 66 10L63 21L50 26L37 21Z")
                + stroke(S, 3, (50, 26), (50, 40)),
                angle=i * 72,
            )
            for i in range(5)
        ),
        [],
    )
    + layer(ink, "M50 32L69 45L61 65H39L31 45Z"),
)
for k, c in [("⚾", snow), ("🥎", L)]:
    a = (ball if k == "⚾" else badge(c)) + flip(
        curve("M21 17Q49 50 21 83", red, 4)
        + sum(
            (
                stroke(red, 3, (x - 4, y), (x + 5, y + 2))
                for x, y in [(26, 28), (33, 42), (33, 57), (26, 71)]
            ),
            [],
        )
    )
    model(k, put(a, angle=28))
model(
    "🏀",
    badge(O)
    + flip(curve("M20 18Q58 50 20 82", B, 5))
    + stroke(D, 4, (50, 6), (50, 94))
    + stroke(D, 4, (6, 50), (94, 50)),
)
model("🎾", badge(L) + put(flip(curve("M21 17Q49 50 21 83", snow, 6)), angle=-38))
model(
    "🏐",
    ball
    + sum(
        (
            put(curve("M50 50Q45 13 70 13M34 76Q26 31 41 13", S, 4), angle=i * 120)
            for i in range(3)
        ),
        [],
    ),
)
model(
    "🎳",
    sum(
        (
            put(
                layer(
                    mist,
                    "M47 13Q39 18 43 33C49 46 21 71 38 86H62C79 71 51 46 57 33Q61 10 47 13Z",
                )
                + box(red, 41, 33, 18, 7),
                x,
                43,
            )
            for x in (34, 57, 79)
        ),
        [],
    )
    + dot(N, 30, 68, 25)
    + dot(ink, 25, 57, 4)
    + dot(ink, 37, 59, 4)
    + dot(ink, 29, 68, 4),
)
model(
    "🥊",
    box(D, 22, 67, 53, 24, 4)
    + box(mist, 21, 76, 55, 8)
    + box(red, 15, 8, 59, 64, 22)
    + box(coral, 55, 32, 32, 35, 13)
    + stroke(mouth, 5, (56, 48), (54, 60), (36, 62))
    + gleam(red, 36, 19),
)
model(
    "🥋",
    layer(mist, "M29 9H71L96 45L81 59L72 43L78 91H22L28 43L19 59L4 45Z")
    + stroke(S, 6, (33, 11), (54, 48))
    + stroke(snow, 7, (68, 12), (37, 65))
    + box(ink, 23, 52, 54, 10, 2)
    + stroke(ink, 7, (35, 73), (51, 56), (70, 75)),
)
model(
    "🥅",
    box(mist, 12, 24, 78, 52)
    + sum((stroke(S, 2, (x, 25), (x, 75)) for x in range(20, 86, 13)), [])
    + sum((stroke(S, 2, (12, y), (88, y)) for y in range(35, 76, 12)), [])
    + stroke(red, 7, (8, 80), (8, 19), (92, 19), (92, 80)),
)
model(
    "⛳",
    dot(G, 50, 79, 45, 14)
    + dot(ink, 43, 78, 12, 5)
    + stroke(N, 5, (43, 78), (43, 7))
    + layer(red, "M45 6L90 20L45 36Z")
    + dot(snow, 70, 78, 5),
)
model(
    "🎰",
    box(red, 8, 15, 72, 73, 9)
    + box(Y, 17, 28, 54, 39, 4)
    + label("777", red, 44, 48, 50, 24)
    + stroke(D, 6, (80, 59), (90, 54), (90, 27))
    + dot(O, 90, 25, 8)
    + box(mouth, 23, 74, 40, 6),
)
model(
    "🧩",
    put(
        box(G, 19, 19, 62, 62, 7)
        + dot(G, 50, 14, 13)
        + dot(G, 86, 50, 13)
        + dot("DFF4D2", 18, 50, 11)
        + dot("DFF4D2", 50, 82, 11)
        + gleam(G, 37, 29),
        angle=17,
    ),
)
model(
    "🎭",
    put(
        layer(N, "M12 9Q50 26 88 9Q98 88 50 94Q2 88 12 9Z")
        + eyes("shut")
        + put(lips("sad"), s=0.9),
        34,
        43,
        0.71,
        -17,
    )
    + put(
        layer(gold, "M12 9Q50 26 88 9Q98 88 50 94Q2 88 12 9Z")
        + eyes("happy")
        + lips("smile"),
        65,
        57,
        0.7,
        17,
    ),
)
model(
    "🀄",
    box(B, 16, 8, 68, 87, 9)
    + box(W, 16, 4, 68, 85, 9)
    + box(red, 47, 18, 7, 58)
    + box(red, 26, 30, 48, 31, 2)
    + box(W, 33, 36, 34, 18)
    + box(red, 47, 18, 7, 58),
)
model(
    "🪩",
    stroke(ink, 4, (50, 4), (50, 21))
    + dot(S, 50, 56, 37)
    + ring(mist, 50, 56, 28, 3)
    + flip(curve("M50 19Q18 55 50 93", A, 4))
    + stroke(W, 3, (15, 56), (85, 56))
    + star(gold, 76, 30, 16),
)
model(
    "🪢",
    curve("M7 72L41 40Q62 14 74 42C87 72 52 72 42 57L20 21", teal, 11)
    + curve("M10 28L56 77C81 94 87 70 70 57L49 39Q27 29 24 54T90 20", coral, 11),
)
# Workshop
for k, c in [("🔨", S), ("🪓", red), ("⛏", N), ("⚒", S), ("🛠", S)]:
    a = stroke(B, 13, (18, 87), (72, 28)) + stroke(T, 6, (17, 84), (66, 28))
    if k == "🪓":
        a += layer(c, "M44 21L63 5L97 42Q85 61 62 60Z") + layer(
            mist, "M61 60L59 52Q82 51 91 35L97 42Q85 61 61 60Z"
        )
    elif k == "⛏":
        a += layer(c, "M29 8Q79 5 93 66L61 31Z")
    else:
        a += (
            stroke(c, 19, (49, 14), (83, 47))
            + stroke(N, 7, (76, 57), (94, 39))
            + stroke(mist, 5, (47, 10), (76, 39))
        )
    if k == "⚒":
        a = put(a, mirror=True) + revisions["⛏"]
    if k == "🛠":
        a += put(
            stroke(N, 10, (18, 82), (72, 28)) + ring(S, 74, 26, 15, 7), mirror=True
        )
    model(k, a)
model(
    "🗡",
    layer(S, "M18 72L80 8L96 5L91 23L28 81Z")
    + layer(mist, "M18 72L80 8L96 5Z")
    + stroke(B, 11, (10, 91), (37, 63))
    + stroke(gold, 8, (18, 49), (53, 83)),
)
model("⚔", flip(revisions["🗡"]))
model(
    "🛡",
    layer(N, "M50 4Q68 17 89 17C89 73 76 79 50 96Q11 75 11 17Q34 17 50 4Z")
    + layer(sky, "M50 14Q68 24 80 25Q80 66 50 85Q21 65 20 25Z")
    + layer(A, "M50 14V85Q21 65 20 25Z"),
)
model(
    "🪚",
    put(
        layer(
            S, "M7 37H70V63L64 57L58 63L52 57L46 63L40 57L34 63L28 57L22 63L16 57L7 63Z"
        )
        + box(B, 68, 30, 27, 40, 6)
        + box(Y, 75, 38, 12, 23, 4),
        angle=-35,
    ),
)
model(
    "🪛",
    stroke(S, 8, (13, 85), (56, 42))
    + stroke(blue, 19, (54, 47), (86, 15))
    + stroke(A, 4, (54, 43), (83, 14))
    + layer(N, "M9 80L16 89L4 95Z"),
)
model(
    "🔩",
    put(
        box(S, 39, 18, 22, 72, 3)
        + box(N, 29, 11, 42, 17, 4)
        + sum((stroke(mist, 4, (38, y), (62, y - 5)) for y in range(38, 87, 9)), [])
        + box(N, 27, 52, 46, 16, 5),
        angle=40,
    ),
)
model(
    "⚙",
    sum((put(box(S, 42, 4, 16, 24, 2), angle=i * 45) for i in range(8)), [])
    + ring(S, 50, 50, 36, 20)
    + ring(N, 50, 50, 20, 5),
)
model(
    "🪝",
    ring(S, 37, 16, 11, 6)
    + curve("M37 24V63Q37 90 61 84Q80 83 77 50", N, 10)
    + layer(S, "M64 59L78 37L84 61Z"),
)
model("🩸", drop(red))
model(
    "🧬",
    put(
        sum(
            (
                stroke(S, 4, (x, 50 - d), (x, 50 + d))
                for x, d in [(10, 21), (23, 19), (36, 12), (64, 12), (77, 19), (90, 21)]
            ),
            [],
        )
        + curve("M8 29C49 29 51 71 92 71", blue, 9)
        + curve("M8 71C49 71 51 29 92 29", P, 9),
        angle=-48,
    ),
)
model(
    "🩺",
    curve("M15 14V40C15 72 58 72 58 40V14M36 64C36 99 84 99 84 48", teal, 8)
    + dot(ink, 15, 13, 7)
    + dot(ink, 58, 13, 7)
    + dot(N, 84, 40, 13)
    + dot(mist, 84, 40, 8),
)
model(
    "🚽",
    box(S, 12, 15, 27, 41, 5)
    + box(mist, 9, 12, 30, 40, 6)
    + box(N, 15, 21, 11, 4)
    + layer("B7C7DA", "M21 50H90Q87 72 61 75L66 91H25L32 71Z")
    + layer(mist, "M28 52H87Q78 74 45 70Z")
    + box(S, 25, 44, 67, 9, 4),
)
model(
    "🪒",
    put(
        box(N, 41, 24, 18, 69, 8)
        + box(cyan, 45, 38, 10, 44, 5)
        + box(S, 17, 10, 66, 23, 6)
        + box(mist, 21, 15, 58, 5)
        + box(ink, 22, 24, 56, 4),
        angle=29,
    ),
)
model(
    "🧯",
    box(red, 31, 26, 44, 68, 10)
    + box(mist, 30, 46, 46, 24)
    + put(drop(coral), 53, 58, 0.21)
    + box(ink, 43, 12, 15, 17, 3)
    + stroke(N, 7, (49, 15), (72, 8))
    + curve("M46 19Q16 18 17 46", ink, 6)
    + box(N, 10, 39, 14, 27, 3),
)
model(
    "🗿",
    layer(S, "M16 91L22 16L73 7L86 39L72 45L75 91Z")
    + layer(N, "M40 43H77L68 58L43 59Z M61 14L74 9L86 39L74 79L80 91H58Z")
    + layer("BECAD8", "M36 36L57 34L52 68H26Z")
    + stroke(ink, 4, (28, 76), (55, 76)),
)
model(
    "⚓",
    ring(N, 50, 17, 11, 6)
    + stroke(N, 7, (50, 26), (50, 83))
    + stroke(N, 7, (28, 36), (72, 36))
    + curve("M12 58Q50 112 88 58", N, 7)
    + flip(layer(N, "M7 47L26 57L9 67Z")),
)
for k in "☃⛄":
    a = (
        dot("C4D3E3", 50, 69, 28)
        + dot(mist, 48, 66, 25)
        + dot(mist, 50, 31, 21)
        + eye(42, 29, 3)
        + eye(56, 29, 3)
        + layer(O, "M49 32L72 39L48 39Z")
        + box(red, 29, 46, 42, 9, 4)
        + box(red, 60, 49, 9, 22, 4)
        + box(N, 28, 11, 44, 6, 3)
        + box(N, 36, 1, 28, 11, 3)
        + dot(ink, 50, 66, 3)
        + dot(ink, 50, 79, 3)
        + flip(stroke(B, 5, (26, 59), (9, 40)))
    )
    if k == "☃":
        a += star(sky, 12, 21, 9, 6) + star(sky, 86, 26, 9, 6) + star(sky, 16, 82, 9, 6)
    model(k, a)
for k in "⌛⏳":
    a = (
        box("AFD3E9", 21, 9, 58, 82, 12)
        + layer(
            "E5F7FE",
            "M24 13H76Q76 40 50 50Q24 39 24 13Z M24 87H76Q76 60 50 50Q24 61 24 87Z",
        )
        + box(B, 14, 4, 72, 10, 4)
        + box(B, 14, 86, 72, 10, 4)
    )
    model(
        k,
        a
        + layer(
            O,
            "M29 83Q50 53 71 83Z"
            if k == "⌛"
            else "M29 28H71L51 49V74L66 83H34L49 74V49Z",
        ),
    )


# Expression and line-of-sight adjustments
def gaze(x, y, r, dx=0, dy=0):
    return (
        dot("DA8C37", x, y - 1, r + 1, r + 1)
        + dot(snow, x, y + 1, r, r)
        + eye(x + dx, y + dy, r * 0.5)
    )


up = layer(brown, "M14 30Q20 17 34 19Q41 22 35 24Q22 23 14 30Z")
down = layer(brown, "M16 28Q24 31 37 25Q42 24 40 29Q27 38 16 28Z")
model(
    "🤔",
    orb(gold)
    + up
    + put(down, mirror=True)
    + gaze(31, 40, 9, -3, -1)
    + gaze(67, 43, 9, -3, -1)
    + layer(mouth, "M31 67Q40 56 60 60Q66 62 61 65Q43 61 31 67Z")
    + layer(
        "D98635", "M15 87Q12 69 36 73Q76 74 77 57Q90 50 86 66Q85 79 74 87L53 97H21Z"
    )
    + layer("FFDE6C", "M16 85Q16 72 35 75Q75 77 79 58Q90 54 84 68L71 85L52 95H21Z")
    + stroke("DB9542", 3, (19, 82), (40, 82))
    + stroke("DB9542", 3, (21, 89), (38, 89)),
)
model(
    "🧐",
    orb(gold)
    + up
    + gaze(33, 43, 10, 2, -1)
    + lips("flat")
    + dot(A, 68, 43, 17)
    + ring(N, 68, 43, 21, 5)
    + eye(68, 43, 8)
    + stroke(Y, 4, (76, 31), (80, 38))
    + curve("M85 54Q94 69 79 83", N, 3),
)
model(
    "😏",
    orb(gold)
    + up
    + put(down, mirror=True)
    + flip(layer(mouth, "M16 42Q31 36 42 43Q30 42 22 46Z"))
    + dot(ink, 24, 44, 4)
    + dot(ink, 59, 44, 4)
    + layer(mouth, "M28 66Q57 78 76 56Q69 85 28 66Z"),
)
model(
    "😒",
    orb(gold)
    + flip(layer(brown, "M18 28Q26 26 40 32Q41 37 36 36Z"))
    + flip(layer(snow, "M16 42H42Q30 68 16 42Z"))
    + dot(coal, 26, 46, 5)
    + dot(coal, 65, 46, 5)
    + flip(stroke(mouth, 4, (17, 42), (42, 42)))
    + layer(mouth, "M30 74Q44 57 66 74Q45 70 30 74Z"),
)
model(
    "🤨",
    orb(gold)
    + put(up, 50, 45)
    + put(down, mirror=True)
    + gaze(31, 42, 12, 1)
    + eye(69, 44, 6)
    + stroke(mouth, 5, (39, 71), (61, 71)),
)
model(
    "😕",
    orb(gold)
    + down
    + put(up, mirror=True)
    + eyes("open")
    + layer(mouth, "M29 70Q39 65 50 68T68 62Q65 78 49 73T29 70Z"),
)
model(
    "😲",
    orb(gold)
    + flip(put(up, 50, 46))
    + gaze(32, 42, 14)
    + gaze(68, 42, 14)
    + dot(mouth, 50, 74, 13, 16)
    + dot(rose, 50, 83, 8, 4)
    + box(snow, 43, 60, 14, 5, 2),
)
model(
    "😨",
    orb(gold)
    + layer("739BDC", "M9 35Q13 4 50 4Q86 4 91 35Q50 22 9 35Z")
    + flip(down)
    + gaze(31, 46, 12, 2)
    + gaze(69, 46, 12, -2)
    + dot(mouth, 50, 74, 12, 10),
)
model(
    "🫩",
    orb(gold)
    + flip(
        layer("CC7951", "M16 43H43Q41 73 16 55Z")
        + layer(W, "M16 42H43Q35 65 16 42Z")
        + dot(coal, 31, 46, 5)
        + stroke(mouth, 4, (17, 42), (42, 42))
        + layer(brown, "M18 33Q31 34 42 22Q39 37 18 33Z")
    )
    + stroke(mouth, 5, (42, 73), (58, 73)),
)
model(
    "🤯",
    put(orb(gold) + gaze(32, 47, 14) + gaze(68, 47, 14) + lips("gasp"), 50, 58, 0.81)
    + layer(coral, "M8 38L29 37L24 25L45 31L49 11L60 32L83 24L72 39L95 45L5 45Z")
    + dot("F78860", 30, 20, 20, 13)
    + dot("FA9A7F", 51, 15, 20, 14)
    + dot("F78860", 74, 20, 14, 10)
    + star(gold, 14, 17, 10)
    + star(gold, 86, 9, 8),
)
model(
    "🫡",
    orb(gold)
    + eyes("open")
    + lips("flat")
    + layer("CA7428", "M41 25L74 10L98 21V43L80 34L75 24L43 34Z")
    + layer("FFDF77", "M42 25L74 9L97 20V40L82 31L75 21L44 31Z")
    + stroke("E29434", 2, (56, 23), (74, 15)),
)
model(
    "🫣",
    orb(gold)
    + gaze(32, 45, 13)
    + gaze(67, 37, 11, 0)
    + put(lips("o"), 50, 59, 0.66)
    + put(hands("✋"), 27, 56, 0.65, -10)
    + put(hands("🖖"), 70, 60, 0.62, 4, True),
)
model(
    "🫢",
    orb(gold)
    + flip(up)
    + gaze(32, 43, 14)
    + gaze(68, 43, 14)
    + put(lips("gasp"), 50, 52, 0.84)
    + put(hands("🤚"), 50, 75, 0.48, -48),
)
model(
    "🤭",
    orb(gold)
    + eyes("happy")
    + dot("FD8964", 23, 56, 11, 6)
    + dot("FD8964", 77, 56, 11, 6)
    + lips("laugh")
    + put(hands("🤚"), 52, 74, 0.48, -47),
)
model(
    "🫦",
    layer("DA3150", "M4 48Q26 17 50 34Q70 19 96 48Q56 99 4 48Z")
    + layer(mouth, "M12 48Q54 41 87 49Q56 71 12 48Z")
    + box(W, 52, 44, 23, 15, 4)
    + layer(rose, "M27 60Q59 48 78 64Q54 85 27 60Z")
    + gleam(P, 46, 63),
)


# Skin tone pairs use the same palm silhouette, with distinct knuckle contours.
def clasp(k):
    t = [skins[tones.index(s) + 1] for s in k if s in tones] or [gold]
    a, b = t[0], t[-1]
    result = layer(
        shade(a), "M3 32L24 16L45 25L68 22L89 58L72 77Q61 92 48 84L17 66L4 69Z"
    ) + layer(a, "M3 29L24 14L46 25L67 23L86 59L67 77Q57 86 46 79L18 60L4 66Z")
    result += layer(
        shade(b), "M96 30L79 16L63 21L45 22L25 41Q22 61 42 54L55 44L79 69L97 56Z"
    ) + layer(b, "M96 28L79 14L61 21L45 20L26 40Q22 56 42 50L55 40L80 64L97 54Z")
    for i in range(4):
        x, y = 18 + i * 9, 61 + i * 6
        result += stroke(shade(b), 12, (x, y), (x + 6, y - 8)) + stroke(
            b, 9, (x, y - 1), (x + 6, y - 9)
        )
    for j in range(3):
        result += stroke(
            shade(a), 3, (57 - 6 * j, 54 + j * 9), (74 - 6 * j, 68 + j * 9)
        )
    return result + stroke(mix(b, snow, 0.36), 3, (33, 39), (46, 24), (59, 24))


for k in groups:
    if k.startswith("🤝") or k.startswith("🫱") and "🫲" in k:
        model(k, clasp(k))
# Thin details: minimum usable stroke weights at small ppem.
model(
    "🧊",
    layer(sky, "M9 29L47 7L90 27V73L52 94L9 75Z")
    + layer(A, "M9 29L47 7L90 27L52 50Z")
    + layer("C6F2FF", "M10 31L51 51V91L10 73Z")
    + stroke(snow, 4, (18, 62), (18, 44), (40, 55)),
)
model(
    "🥚",
    layer("E7C39A", "M50 6C82 6 112 93 50 93C-12 93 18 6 50 6Z")
    + layer(Y, "M50 6C82 6 103 85 48 85C-8 85 20 6 50 6Z")
    + dot(W, 34, 32, 6, 9),
)
model(
    "🥬",
    layer(G, "M20 86C-8 44 14 15 38 24Q65 -10 84 19C115 50 66 84 20 86Z")
    + layer(L, "M20 86Q21 39 61 39Q75 29 85 47Q80 82 20 86Z")
    + stroke(Y, 7, (14, 90), (63, 52)),
)
model(
    "🫘",
    sum(
        (
            put(
                layer(c, "M28 34C31 -3 87 9 77 52Q63 98 29 80C3 64 43 54 28 34Z")
                + layer(Y, "M34 36Q52 42 36 61Q41 44 34 36Z"),
                x,
                y,
                0.6,
                a,
            )
            for c, x, y, a in [(B, 27, 42, -30), (T, 49, 73, 54), (mouth, 75, 36, 24)]
        ),
        [],
    ),
)
model(
    "🌽",
    put(
        box(gold, 31, 5, 39, 86, 20)
        + sum((dot(O, x, y, 4) for x in (41, 51, 61) for y in range(19, 74, 11)), [])
        + flip(layer(G, "M45 95Q18 89 19 43Q47 55 54 94Z")),
        angle=24,
    ),
)
model(
    "🫚",
    put(
        curve("M13 57Q41 75 58 47L76 23", T, 22)
        + stroke(T, 17, (32, 60), (30, 28))
        + stroke(T, 16, (56, 48), (84, 63))
        + dot(Y, 75, 23, 10, 7)
        + dot(Y, 32, 27, 8, 6),
        angle=-12,
    ),
)
model(
    "🌯",
    put(
        layer(Y, "M27 29Q27 12 50 12Q73 12 73 29L67 91H33Z")
        + dot(G, 40, 19, 12)
        + dot(red, 61, 23, 11)
        + layer(T, "M25 25L75 45L67 93H32Z")
        + layer(mist, "M25 52L72 67L67 94H32Z"),
        angle=32,
    ),
)
model(
    "🫔",
    put(
        box(T, 22, 10, 56, 80, 17)
        + layer(L, "M13 5Q57 15 77 83L26 86Z")
        + layer(G, "M89 4Q36 15 26 86L75 88Z")
        + box(Y, 20, 47, 60, 8),
        angle=34,
    ),
)
model(
    "🍢",
    stroke(T, 6, (11, 91), (87, 8))
    + layer(B, "M59 18L91 5L84 41Z")
    + dot(Y, 52, 48, 17)
    + put(box(O, 34, 35, 32, 30, 4), 29, 72, 1, 39),
)
model(
    "🍠",
    put(
        box("832B60", 27, 7, 46, 87, 23)
        + dot(O, 50, 21, 21, 15)
        + dot(Y, 50, 19, 18, 12)
        + stroke(P, 5, (38, 55), (36, 67)),
        angle=44,
    ),
)
model(
    "🍜",
    layer(red, "M6 48H94Q89 88 50 88Q11 88 6 48Z")
    + dot(T, 50, 48, 44, 12)
    + curve("M21 45C62 77 36 14 71 18M31 48C72 73 49 13 74 26", Y, 6)
    + stroke(B, 5, (44, 25), (94, 7))
    + stroke(B, 5, (49, 28), (96, 15))
    + dot(snow, 70, 50, 8)
    + dot(rose, 70, 49, 4)
    + box(D, 32, 86, 36, 6, 2),
)
model(
    "🍝",
    dot(S, 50, 63, 46, 27)
    + dot(mist, 50, 60, 46, 26)
    + dot(gold, 50, 57, 38, 21)
    + curve("M22 64Q29 36 44 54T75 61", O, 6)
    + dot(red, 45, 46, 19, 13)
    + stroke(S, 6, (61, 47), (90, 8))
    + stroke(S, 4, (52, 43), (66, 53)),
)
model(
    "🧂",
    box("B6DCE5", 25, 27, 50, 63, 10)
    + box(W, 30, 44, 40, 41, 7)
    + box(S, 28, 12, 44, 23, 7)
    + dot(mist, 50, 15, 21, 7)
    + sum((dot(ink, x, 16, 2.4) for x in [41, 50, 59]), [])
    + label("S", N, 50, 62, 20, 22),
)
model(
    "🩴",
    put(
        box(teal, 27, 7, 46, 86, 21)
        + box(cyan, 27, 5, 46, 82, 21)
        + stroke(W, 7, (30, 55), (50, 22), (70, 55))
        + dot(Y, 50, 25, 5),
        angle=30,
    ),
)
for k, c in [("👞", B), ("👟", blue), ("🥾", T), ("🥿", P), ("👢", B), ("👡", O)]:
    a = box(D, 6, 72, 88, 11, 4) + layer(c, "M8 52Q20 57 43 44L69 59Q96 57 94 74H6Z")
    if k in "🥾👢":
        a += box(c, 7, 8 if k == "👢" else 28, 39, 50 if k == "👢" else 34, 4) + box(
            D, 6, 8 if k == "👢" else 28, 41, 8, 3
        )
    if k in "🥾👟👞":
        a += stroke(Y, 4, (49, 51), (42, 58)) + stroke(Y, 4, (57, 56), (50, 63))
    if k == "👟":
        a += layer(A, "M10 51Q24 38 36 45L45 64L9 68Z") + box(mist, 7, 68, 85, 9, 3)
    if k == "🥿":
        a += dot(mouth, 32, 49, 24, 7) + dot(rose, 60, 57, 8)
    if k == "👡":
        a = (
            box(B, 6, 73, 88, 10, 3)
            + stroke(O, 10, (12, 74), (19, 35), (36, 72))
            + stroke(O, 10, (56, 72), (69, 57), (80, 73))
        )
    model(k, a)
model(
    "🧤",
    put(
        [(blue if c == gold else N, d, m) for c, d, m in hands("✋")], 35, 57, 0.76, -24
    )
    + put(
        [(mint if c == gold else teal, d, m) for c, d, m in hands("✋")],
        63,
        45,
        0.8,
        17,
        True,
    ),
)
model(
    "🧦",
    sum(
        (
            put(
                layer(c, "M31 7H69V67L45 90C28 102 9 82 21 68L31 57Z")
                + box(mist, 31, 15, 38, 10)
                + dot(N, 56, 61, 11),
                x,
                y,
                0.76,
                12,
            )
            for x, y, c in [(30, 42, blue), (66, 56, coral)]
        ),
        [],
    ),
)
model(
    "🧣",
    box(red, 13, 10, 74, 34, 12)
    + box(coral, 10, 30, 80, 23, 10)
    + box(red, 53, 35, 26, 50, 4)
    + box(rose, 52, 63, 28, 8)
    + sum((stroke(mouth, 4, (x, 84), (x, 93)) for x in range(54, 80, 6)), []),
)
model(
    "📅",
    box(S, 12, 16, 76, 75, 7)
    + box(mist, 12, 14, 76, 72, 7)
    + box(red, 12, 14, 76, 23, 5)
    + flip(box(N, 25, 7, 7, 15, 3))
    + label("17", ink, 50, 61, 45, 31),
)
model(
    "📆",
    box(S, 10, 21, 80, 73, 6)
    + box(mist, 10, 18, 80, 71, 6)
    + box(blue, 10, 12, 80, 22, 5)
    + label("25", N, 50, 58, 47, 32)
    + layer(W, "M60 89L90 59Q83 83 60 89Z"),
)
model(
    "🗓",
    box(N, 8, 12, 84, 78, 6)
    + box(mist, 10, 12, 80, 75, 6)
    + box(red, 9, 15, 82, 20, 4)
    + sum(
        (
            box(red if x == 50 and y == 58 else S, x - 4, y - 4, 9, 8, 2)
            for x in [22, 36, 50, 64, 78]
            for y in [45, 58, 71]
        ),
        [],
    ),
)
model(
    "📌",
    put(
        box(S, 46, 43, 8, 52, 2)
        + box(red, 33, 12, 34, 40, 4)
        + box(coral, 25, 5, 50, 13, 6)
        + box(mouth, 20, 47, 60, 12, 5)
        + box(rose, 37, 18, 6, 22, 3),
        angle=36,
    ),
)
model(
    "🧹",
    put(
        box(B, 46, 4, 8, 60, 4)
        + layer(gold, "M39 54H61L76 93H24Z")
        + box(O, 35, 58, 30, 8, 2)
        + stroke(T, 3, (42, 76), (39, 92))
        + stroke(T, 3, (54, 76), (57, 92)),
        angle=33,
    ),
)
model(
    "🪠",
    put(
        box(T, 45, 5, 10, 60, 4)
        + dot(red, 50, 75, 26, 20)
        + box(mouth, 14, 77, 72, 13, 5)
        + gleam(red, 40, 66),
        angle=16,
    ),
)
model(
    "⛸",
    layer(mist, "M17 11H47L64 54L92 62V74H14Z")
    + box(S, 14, 70, 78, 6)
    + stroke(N, 5, (28, 76), (28, 87), (73, 87), (73, 76))
    + stroke(N, 5, (12, 86), (86, 86), (94, 80))
    + sum((stroke(S, 4, (36, y), (54, y)) for y in [24, 34, 44]), []),
)
model(
    "🎿",
    flip(put(box(red, 43, 4, 14, 92, 7) + box(N, 44, 41, 12, 24, 3), 42, 50, 1, 28))
    + flip(stroke(S, 3, (9, 16), (79, 83)) + box(ink, 4, 11, 12, 7, 3)),
)
model(
    "🎽",
    layer(blue, "M10 7H34Q50 44 66 7H90L80 35V91H20V35Z")
    + label("7", snow, 50, 57, 28, 38)
    + stroke(mist, 5, (24, 80), (76, 80)),
)
model(
    "🎣",
    curve("M12 86Q39 9 89 10", T, 7)
    + stroke(N, 12, (12, 88), (22, 66))
    + curve("M88 11V61Q86 82 75 71", N, 3)
    + put(direct["🐟"], 64, 76, 0.58),
)
model(
    "🔫",
    box(teal, 6, 26, 82, 28, 7)
    + box(O, 5, 29, 12, 20, 2)
    + box(G, 20, 16, 54, 13, 5)
    + stroke(G, 18, (69, 48), (76, 80))
    + curve("M45 52Q48 76 67 58", teal, 5)
    + box(gold, 24, 32, 35, 11),
)
model(
    "🪅",
    layer(
        cyan,
        "M15 36L31 42L64 42L67 12L87 4L82 26L98 35L93 48L78 43L74 89H60L55 65H33L28 89H16Z",
    )
    + box(rose, 16, 42, 60, 12)
    + box(gold, 16, 54, 59, 12)
    + eye(78, 30)
    + stroke(red, 6, (17, 43), (6, 21)),
)
model(
    "🦇",
    layer(
        D,
        "M5 18Q27 21 41 39L59 39Q73 20 95 18Q88 41 95 60Q77 48 68 70Q55 62 50 84Q39 63 31 70Q22 50 5 60Q15 35 5 18Z",
    )
    + layer(ink, "M35 21L50 34L65 21L62 60H38Z")
    + dot(Y, 44, 43, 3)
    + dot(Y, 56, 43, 3),
)
model(
    "🦫",
    put(dot(B, 50, 50, 13, 32), 23, 66, 1, -39)
    + dot(T, 52, 57, 29, 32)
    + dot(B, 51, 24, 10)
    + dot(T, 66, 37, 23)
    + eye(70, 32)
    + dot(ink, 87, 44, 6)
    + box(snow, 73, 48, 9, 12)
    + box(B, 45, 81, 40, 9, 4),
)
model(
    "🦘",
    layer(
        T,
        "M4 86Q25 78 30 55L53 39L66 8L72 19L95 25L87 34L69 31L60 57L52 74L72 83H42L36 65Q26 83 4 86Z",
    )
    + dot(B, 40, 61, 14)
    + stroke(B, 6, (41, 69), (52, 90), (79, 90))
    + stroke(T, 7, (54, 39), (72, 56))
    + eye(75, 24, 3),
)
model(
    "🦂",
    curve("M52 61C98 76 101 7 66 13L58 23", B, 11)
    + layer(D, "M70 18L53 36L50 17Z")
    + dot(T, 46, 63, 20, 13)
    + flip(stroke(B, 5, (37, 63), (26, 88)))
    + stroke(T, 8, (32, 60), (20, 34))
    + dot(B, 20, 28, 12)
    + eye(31, 60),
)
model(
    "🦟",
    put(
        stroke(ink, 5, (50, 7), (50, 83))
        + flip(
            dot(S, 32, 35, 12, 23)
            + stroke(ink, 3, (14, 78), (29, 54), (50, 46))
            + stroke(ink, 3, (26, 95), (41, 66), (50, 61))
        )
        + dot(D, 50, 32, 8)
        + dot(red, 50, 70, 6, 14),
        angle=-45,
    ),
)
model(
    "🪸",
    curve(
        "M50 89V29M50 68Q22 64 19 38L11 21M20 44L30 26M49 46L74 34L78 10M50 78Q85 79 87 52",
        coral,
        11,
    )
    + box(O, 18, 85, 65, 8, 4),
)
model(
    "🪾",
    curve(
        "M50 92V26M49 68L17 39L10 19M19 41L32 16M50 48L76 34L83 9M76 34L91 32M50 27L42 9",
        B,
        8,
    )
    + box(T, 24, 88, 52, 6, 3),
)
model(
    "🌹",
    curve("M46 35Q63 56 48 94", G, 6)
    + layer(G, "M54 76Q30 83 16 53Q40 52 54 76ZM55 62Q61 38 89 42Q75 66 55 62Z")
    + dot(mouth, 47, 24, 24, 18)
    + layer(red, "M19 12Q38 14 64 33Q59 51 38 48Q19 37 19 12Z")
    + layer(coral, "M77 12Q32 17 42 49Q77 53 77 12Z"),
)
# Structures, boats and landscape
model(
    "🏕",
    layer(G, "M1 82Q40 60 96 76V91H1Z")
    + put(revisions["🌲"], 74, 38, 0.78)
    + layer(O, "M3 83L34 29L68 83Z")
    + layer(gold, "M34 29L64 36L95 83H68Z")
    + layer(D, "M19 83L34 52L46 83Z"),
)
model(
    "🏖",
    dot(Y, 50, 82, 48, 13)
    + put(direct["⛱"], 52, 43, 0.86, 23)
    + dot(red, 78, 73, 11)
    + dot(snow, 76, 69, 4),
)
model(
    "🏜",
    layer(O, "M1 83L20 50H37L45 77L64 39H85L96 86Z")
    + dot(gold, 30, 22, 14)
    + put(direct["🌵"], 46, 61, 0.64)
    + dot(Y, 50, 87, 46, 6),
)
model(
    "🏝",
    dot(cyan, 50, 83, 49, 11)
    + dot(Y, 49, 76, 39, 12)
    + put(revisions["🌴"], 43, 42, 0.79, -13)
    + dot(gold, 82, 25, 11),
)
model(
    "🏞",
    box(A, 5, 4, 90, 90, 12)
    + dot(gold, 72, 25, 12)
    + put(revisions["🏔"], 50, 48, 0.85)
    + box(G, 5, 71, 90, 17, 5)
    + layer(blue, "M43 69Q80 66 64 79L80 94H28L52 76Z")
    + put(revisions["🌲"], 23, 59, 0.56),
)
model(
    "🏗",
    box(gold, 19, 10, 9, 83)
    + box(O, 6, 17, 87, 9)
    + stroke(T, 4, (10, 18), (23, 4), (73, 18))
    + box(N, 6, 23, 14, 14, 2)
    + stroke(ink, 4, (76, 23), (76, 61))
    + put(revisions["🪝"], 73, 68, 0.32)
    + box(S, 9, 86, 30, 8, 2),
)
model(
    "🏟",
    dot(S, 50, 55, 47, 33)
    + dot(mist, 50, 48, 46, 28)
    + dot(N, 50, 48, 40, 21)
    + dot(G, 50, 51, 34, 15)
    + stroke(snow, 3, (50, 37), (50, 65))
    + ring(snow, 50, 51, 9, 2)
    + flip(stroke(S, 3, (19, 26), (19, 5)) + box(red, 19, 5, 16, 10)),
)
model(
    "🏯",
    sum(
        (
            put(
                box(mist, 20, 39, 60, 21)
                + box(D, 43, 43, 14, 17)
                + layer(N, "M3 41Q38 36 50 13Q69 37 97 41L91 45H9Z"),
                50,
                y,
                z,
            )
            for y, z in [(76, 1), (50, 0.8), (28, 0.6)]
        ),
        [],
    )
    + box(B, 47, 3, 6, 15),
)
model(
    "🏰",
    box(S, 21, 35, 58, 50)
    + flip(
        box(mist, 8, 32, 24, 55, 2)
        + layer(N, "M4 35L20 12L36 35Z")
        + box(S, 16, 42, 8, 18, 4)
    )
    + box(mist, 34, 22, 32, 51)
    + layer(red, "M29 24L50 1L71 24Z")
    + box(N, 39, 55, 22, 32, 10),
)
model(
    "🕌",
    box(T, 17, 48, 66, 42)
    + layer(teal, "M28 49Q19 27 50 13Q81 27 72 49Z")
    + box(N, 41, 57, 18, 32, 8)
    + flip(box(Y, 8, 22, 12, 68, 4) + dot(teal, 14, 19, 8))
    + dot(gold, 50, 12, 6),
)
model(
    "⛪",
    box(Y, 18, 35, 64, 54)
    + layer(B, "M8 50L50 15L92 50Z")
    + box(W, 36, 23, 28, 47)
    + box(D, 43, 60, 14, 30, 6)
    + stroke(B, 5, (50, 3), (50, 29))
    + stroke(B, 5, (39, 12), (61, 12))
    + dot(cyan, 50, 40, 7),
)
model(
    "🗼",
    layer(red, "M5 93Q39 68 47 7H53Q61 68 95 93H68Q50 58 32 93Z")
    + box(mist, 22, 60, 56, 8, 3)
    + box(red, 32, 36, 36, 7, 3)
    + box(mist, 40, 26, 20, 8, 3),
)
model(
    "🎠",
    stroke(O, 6, (50, 8), (50, 91))
    + put(revisions["🐎"], 50, 48, 0.76)
    + layer(red, "M8 22L50 3L92 22Z")
    + box(gold, 20, 87, 60, 8, 3),
)
model(
    "🎡",
    flip(stroke(S, 6, (50, 41), (23, 93)))
    + ring(N, 50, 43, 35, 5)
    + sum(
        (
            stroke(
                S, 3, (50, 43), (50 + 35 * sin(i * pi / 4), 43 - 35 * cos(i * pi / 4))
            )
            + dot(c, 50 + 35 * sin(i * pi / 4), 43 - 35 * cos(i * pi / 4), 7)
            for i, c in enumerate([blue, G, red, O] * 2)
        ),
        [],
    )
    + dot(gold, 50, 43, 7),
)
model(
    "🎢",
    sum(
        (
            box(S, x, y, 4, 91 - y)
            for x, y in [(15, 48), (32, 13), (47, 29), (61, 49), (76, 66), (90, 62)]
        ),
        [],
    )
    + curve("M6 80C45 -90 46 99 95 60", red, 7)
    + put(
        box(blue, 34, 38, 32, 21, 4) + dot(N, 42, 60, 5) + dot(N, 58, 60, 5),
        55,
        26,
        0.7,
        50,
    ),
)
model(
    "🛶",
    layer(B, "M2 47Q47 67 98 47Q90 83 16 77Z")
    + stroke(T, 7, (31, 80), (76, 21))
    + stroke(O, 13, (18, 92), (35, 73)),
)
model(
    "⛵",
    stroke(N, 5, (48, 7), (48, 77))
    + layer(red, "M42 13L7 65H42Z")
    + layer(A, "M53 8Q79 30 88 65H53Z")
    + layer(N, "M4 71H96L79 87H21Z")
    + box(cyan, 8, 87, 84, 5, 2),
)
for k, c, level in [
    ("🛳", N, 3),
    ("⛴", blue, 2),
    ("🛥", S, 1),
    ("🚢", red, 2),
    ("🚤", O, 1),
]:
    a = layer(c, "M5 60H96L75 83H14Z") + stroke(cyan, 5, (9, 88), (91, 88))
    if k == "🚢":
        a += box(N, 27, 9, 14, 28, 4) + box(ink, 47, 10, 14, 21, 3)
    elif k == "⛴":
        a += box(red, 25, 18, 14, 26, 3)
    elif k == "🛥":
        a += stroke(N, 4, (32, 51), (32, 8)) + box(blue, 32, 9, 16, 9, 2)
    for i in range(level):
        a += box(mist, 12 + i * 6, 42 - i * 16, 66 - 11 * i, 17, 3) + sum(
            (box(N, 17 + i * 7 + x * 11, 46 - i * 16, 7, 8, 2) for x in range(5 - i)),
            [],
        )
    if k == "🚤":
        a = put(a, angle=-12) + dot(A, 7, 66, 5)
    model(k, a)
model(
    "🛰",
    put(
        flip(box(blue, 3, 30, 27, 39, 2) + box(A, 14, 30, 3, 39) + box(A, 3, 48, 27, 3))
        + box(S, 25, 46, 50, 8)
        + box(N, 36, 23, 28, 54, 6)
        + box(gold, 36, 38, 28, 10)
        + layer(mist, "M25 14Q50 42 75 14Z")
        + stroke(S, 4, (50, 22), (50, 5)),
        angle=-31,
    ),
)
model(
    "🚂",
    wheel(22, 76, 13)
    + wheel(51, 76, 13)
    + wheel(79, 78, 9)
    + box(red, 10, 23, 36, 45, 5)
    + box(N, 5, 15, 46, 10, 3)
    + box(A, 17, 31, 20, 17, 3)
    + box(N, 46, 38, 44, 30, 7)
    + box(ink, 69, 18, 12, 25)
    + box(ink, 64, 15, 22, 9, 2)
    + box(O, 7, 60, 87, 8),
)
model(
    "🏎",
    wheel(19, 70, 15)
    + wheel(82, 73, 11)
    + layer(red, "M12 47L41 40L54 57L95 63L69 74H33Z")
    + box(red, 9, 28, 8, 30)
    + box(N, 4, 24, 25, 8, 2)
    + dot(gold, 47, 41, 11)
    + box(ink, 45, 37, 14, 6, 3),
)
model(
    "🚜",
    wheel(26, 68, 21)
    + wheel(78, 75, 13)
    + box(G, 11, 14, 42, 37, 4)
    + box(A, 18, 19, 26, 26)
    + box("10734F", 47, 40, 42, 22, 3)
    + box(ink, 74, 25, 6, 15)
    + dot(Y, 85, 49, 5),
)
model(
    "🛵",
    wheel(19, 75, 13)
    + wheel(80, 75, 13)
    + layer(cyan, "M4 63Q18 20 41 45L48 62H64L71 25H79L86 67H48Z")
    + box(N, 11, 36, 32, 10, 4)
    + dot(gold, 77, 24, 9)
    + stroke(ink, 5, (58, 22), (74, 22)),
)
model(
    "🏍",
    wheel(20, 71, 17)
    + wheel(80, 71, 17)
    + stroke(N, 7, (20, 71), (49, 54), (62, 36), (80, 71))
    + box(red, 37, 34, 28, 22, 9)
    + box(N, 9, 36, 30, 12, 4)
    + dot(Y, 70, 32, 8)
    + stroke(ink, 5, (57, 42), (57, 21), (43, 19)),
)
model(
    "⛽",
    box(red, 9, 9, 53, 78, 8)
    + box(mist, 16, 17, 39, 25, 4)
    + box(D, 4, 83, 64, 8, 3)
    + curve("M59 49C86 42 65 79 82 79Q91 79 88 59L88 29L76 15", ink, 6)
    + box(N, 81, 27, 12, 20, 3),
)
model(
    "🧳",
    stroke(ink, 5, (37, 24), (37, 6), (62, 6), (62, 24))
    + flip(wheel(33, 89, 6))
    + box(blue, 18, 20, 64, 66, 9)
    + flip(box(N, 30, 22, 6, 61, 3))
    + box(Y, 43, 39, 25, 14, 2),
)
