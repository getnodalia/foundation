# SPDX-License-Identifier: OFL-1.1
from art import (
    layer,
    dot,
    mix,
    orb,
    gold,
    put,
    snow,
    mouth,
    coal,
    brown,
    stroke,
    shade,
    box,
    blue,
    skins,
    tones,
    eyes,
    lips,
)


def blush(x, y, r):
    return sum(
        (
            dot(mix("FFBD55", "F6725C", i / 5), x, y, r - i * 0.9, 9 - i * 0.8)
            for i in range(5)
        ),
        [],
    ) + sum(
        (
            stroke("F68159", 1.9, (x + i - 1, y + 2), (x + i + 1, y - 2))
            for i in [-5, 0, 5]
        ),
        [],
    )


def expression(k):
    if k not in (
        "🫪",
        "😳",
        "🥺",
        "🥹",
        "😔",
        "😞",
        "😟",
        "☺",
        "😊",
        "🙁",
        "😯",
        "😮",
        "🫤",
    ):
        return []
    a = orb(gold)
    if k in "🫪☺😊🥹":
        a += blush(23, 60, 14) + blush(77, 60, 14)
    if k == "🫪":
        # Wide, uneven eyes. Inward gaze, warm eyelids and a pinched mouth.
        for x, y, r, dx in [(30, 40, 19, 4), (70, 42, 16, -4)]:
            a += (
                dot("D98536", x, y - 1, r + 1, r + 1)
                + dot("F6E3D0", x, y, r, r)
                + dot(snow, x, y + 1, r - 0.8, r - 1.4)
            )
            a += dot("623741", x + dx, y + 4, r * 0.61) + dot(
                coal, x + dx, y + 3, r * 0.53
            )
            a += dot(snow, x + dx - 3, y, r * 0.2) + dot(
                "EAC8AD", x + dx + 4, y + 8, 1.5
            )
        return (
            a
            + layer(
                brown,
                "M17 25 Q21 15 32 17 Q22 20 17 25Z M63 21 Q75 18 82 30 Q73 23 63 21Z",
            )
            + layer(
                mouth, "M42 70 Q47 67 52 70 Q58 68 60 72 Q57 76 52 75 Q44 76 42 70Z"
            )
            + dot("FF9461", 51, 77, 5, 1.3)
        )
    if k == "😳":
        # Flushed cheeks tucked under the whites. Avoid a smile or an open mouth.
        for x in [24, 76]:
            for i in range(10):
                a += dot(
                    mix("FEB653", "F95854", i / 9), x, 59, 15.7 - 0.85 * i, 14 - 0.8 * i
                )
            for dx in [-5, 0, 5]:
                a += stroke("FF9F79", 2.0, (x + dx - 1, 65), (x + dx + 1, 61))
        for mirrored in [False, True]:
            eye = layer(
                brown, "M19 27C18 23 30 12 39 18Q41 21 38 21Q28 19 21 28Q19 29 19 27Z"
            )
            eye += (
                dot("D67736", 32, 42, 15.3, 17.6)
                + dot("FFEAD3", 32, 43, 15.2, 17)
                + dot(snow, 32, 44, 14.7, 15.8)
            )
            eye += dot("713739", 33, 45, 7.1, 8.5) + dot(coal, 33, 45.4, 6.6, 7.6)
            a += put(eye, mirror=mirrored)
        for x in [33, 67]:
            a += dot(snow, x - 2, 42.4, 2.4) + dot("DFC4A8", x + 2.7, 48, 0.95)
        return (
            a
            + layer(
                mouth,
                "M40 73Q40 70 43 70Q50 69 57 70Q60 70 60 73Q60 75 57 75H43Q40 75 40 73Z",
            )
            + dot("FFAE4C", 50, 77, 8, 1.3)
        )
    if k in "😯😮":
        for x in [32, 68]:
            a += (
                dot("DE8D42", x, 40, 14, 16)
                + dot(snow, x, 42, 14, 15)
                + dot(coal, x, 43, 5.6, 6.6)
                + dot(snow, x - 1, 41, 1.8)
            )
        return a + lips("o" if k == "😯" else "gasp")
    for side in [False, True]:
        brow = layer(brown, "M17 32 C23 31 33 27 38 20 Q41 18 41 22 Q35 34 19 35Z")
        if k not in "😊☺🫤":
            a += put(brow, mirror=side)
    if k in "🥺🥹":
        for x in [32, 68]:
            a += (
                dot(snow, x, 48, 14, 15)
                + dot(coal, x, 47, 12, 13)
                + dot(snow, x - 4, 42, 4)
                + dot(snow, x + 5, 48, 2)
            )
            a += put(
                layer("78CBF3", "M38 52 Q49 58 62 52 Q51 69 38 52Z")
                + dot("D8F6F7", 45, 56, 2),
                x,
                48,
            )
        return a + put(
            lips("tiny" if k == "🥹" else "sad"), 50, 59 if k == "🥹" else 61, 0.67
        )
    return (
        a
        + put(
            eyes("happy" if k in "😊☺" else "shut" if k in "😔😞" else "open"), 50, 54
        )
        + (
            {
                "😔": stroke(mouth, 4, (42, 70), (58, 70)),
                "😊": lips("smile"),
                "☺": lips("tiny"),
                "🫤": lips("slant"),
                "🙁": put(lips("sad"), 50, 57, 0.73),
            }.get(k, lips("sad"))
        )
    )


def gesture(k):
    p = k[0]
    c = next((skins[tones.index(t) + 1] for t in k if t in tones), gold)
    b = mix(c, "642036", 0.34)
    l = mix(c, snow, 0.24)
    g = mix(c, snow, 0.45)

    def finger(*pts, w=14):
        return (
            stroke(b, w + 2, *pts)
            + stroke(c, w, *[(x, y - 1) for x, y in pts])
            + stroke(l, 3, *[(x - 1, y - 4) for x, y in pts])
        )

    def pair(a):
        return a + put(a, mirror=True)

    if p == "🫶":
        a = layer(
            b,
            "M3 73V43Q4 33 11 28L23 18Q38 9 50 31V43Q45 44 39 38C27 26 19 43 29 54L50 74V84Q44 87 36 81L16 71L8 78Z",
        )
        a += layer(
            c,
            "M4 71V44Q4 34 15 26L26 18Q40 13 49 32V41Q46 42 39 35C25 24 17 45 29 57L49 75V82Q44 84 35 77L15 69L8 76Z",
        )
        a += (
            layer(l, "M9 34Q30 5 42 24Q32 17 23 25Z")
            + layer(b, "M6 48Q24 48 30 60Q18 51 6 54Z M10 39Q19 30 26 32Q18 34 10 43Z")
            + stroke(g, 3, (35, 67), (45, 76))
        )
        return pair(a)
    if p == "🙏":
        a = layer(b, "M8 78L23 60L37 15Q42 2 50 11V69L26 94Z") + layer(
            c, "M10 77L25 59L38 15Q43 4 49 12V65L25 90Z"
        )
        a += (
            layer(l, "M26 61L39 15Q42 9 45 13L32 58Z")
            + layer(b, "M26 67L41 40Q48 27 49 42Q45 36 39 53Z")
            + stroke("2852A1", 18, (12, 78), (25, 90))
            + stroke(blue, 14, (12, 76), (25, 87))
        )
        return pair(a)
    if p in "🙌👏👐🤲":
        a = gesture("✋" + k[1:])
        if p == "👏":
            return (
                put(a, 51, 43, 0.74, 36)
                + put(gesture("🤚" + k[1:]), 47, 57, 0.83, 41)
                + stroke(blue, 4, (18, 24), (12, 17))
                + stroke(blue, 4, (27, 19), (24, 10))
                + stroke(blue, 4, (9, 30), (15, 33))
            )
        angle = {"🙌": 6, "👐": -39, "🤲": -17}[p]
        a = pair(put(a, 26, 54, 0.59, angle, p != "🤲"))
        if p == "🙌":
            a += stroke(blue, 4, (50, 7), (50, 16)) + pair(
                stroke(blue, 4, (32, 10), (38, 18))
            )
        if p == "🤲":
            a += pair(layer(b, "M14 54Q26 71 46 61Q33 74 14 54Z"))
        return a
    if p in "👌🤌🤏🫰":
        a = (
            box(b, 34, 44, 47, 45, 19)
            + box(c, 34, 42, 46, 44, 19)
            + box(c, 42, 70, 29, 25, 5)
        )
        if p == "👌":
            a = []
            for x, y, u, v in [(54, 53, 49, 10), (65, 56, 69, 13), (76, 59, 88, 27)]:
                a += finger((x, y), (u, v), w=12)
            a += layer(
                b,
                "M37 94L36 85L13 69C1 60 6 51 14 52Q20 54 30 61C46 68 45 36 29 41Q22 45 16 54Q7 60 5 51C9 35 28 17 46 30L80 50C86 63 77 76 69 84L69 96Z",
            )
            a += layer(
                c,
                "M38 93L37 83L12 66Q2 51 15 53L30 62C49 70 48 34 29 39Q22 42 15 53Q7 57 6 50C10 35 28 18 45 31L80 49C86 62 76 76 67 83V94Z",
            )
            a += layer(
                b, "M10 51Q16 52 21 55L17 50Z M28 66Q47 67 50 83Q44 71 28 66Z"
            ) + stroke(l, 4, (12, 44), (23, 33), (32, 31))
        if p == "🤏":
            a = (
                box(b, 58, 27, 29, 55, 14)
                + box(c, 58, 28, 28, 51, 14)
                + box(c, 58, 63, 29, 30, 7)
            )
            for x, y in [(73, 59), (68, 47), (63, 35)]:
                a += finger((x + 4, y), (x - 16, y), (x - 19, y + 6), w=11)
            a += finger((70, 37), (51, 19), (25, 20), (14, 30), w=13) + finger(
                (69, 74), (37, 73), (15, 54), w=14
            )
            a += dot(g, 15, 51, 6, 4) + layer(c, "M60 68H83V82H55Z")
        if p == "🤌":
            a = put(a, 49, 52, 0.96)
            for x, y, u, v in [
                (77, 61, 60, 21),
                (66, 59, 54, 14),
                (51, 55, 44, 19),
                (37, 59, 35, 26),
            ]:
                a += finger((x, y), (x, y - 19), (u, v), w=13)
            a += (
                layer(b, "M39 84Q10 51 33 25Q42 14 51 26L44 45L51 64Z")
                + finger((39, 74), (30, 51), (42, 28), w=16)
                + dot(g, 42, 27, 6, 8)
                + layer(c, "M34 66Q46 57 64 68L64 88H41Z")
            )
        if p == "🫰":
            for x, y in [(76, 64), (69, 51), (62, 40)]:
                a += finger((x, y), (x - 13, y + 8), w=12)
            a += (
                finger((46, 54), (27, 21), w=14)
                + finger((29, 67), (35, 46), (57, 21), w=16)
                + dot(g, 54, 21, 5, 7)
                + layer(c, "M27 58Q44 58 55 77L46 90Q24 77 27 58Z")
                + layer(b, "M31 55Q48 55 52 75Q43 58 31 55Z")
            )
            a += layer("F43D60", "M22 18Q3 10 11 4Q15 1 19 6Q25 0 29 6Q32 10 22 18Z")
        return a
    if p in "✊👊🤛🤜🫵":
        a = (
            box(b, 14, 30, 73, 55, 19)
            + box(c, 15, 31, 71, 51, 19)
            + box(c, 30, 67, 41, 23, 6)
        )
        for i, (x, y) in enumerate([(22, 33), (40, 28), (58, 26), (76, 31)]):
            a += (
                box(b, x - 10, y - 9, 20, 37, 9)
                + box(c, x - 9, y - 9, 18, 34, 8)
                + dot(l, x - 2, y - 3, 5, 3)
                + box(g, x - 6, y + 11, 12, 11, 4)
            )
        a += finger((20, 56), (34, 67), (60, 62), w=17)
        if p == "🫵":
            a += (
                dot(b, 47, 43, 23)
                + dot(c, 47, 40, 22)
                + box(g, 35, 24, 24, 17, 7)
                + stroke(l, 3, (42, 49), (53, 49))
            )
        if p in "🤛🤜":
            a += finger((23, 41), (24, 64), (46, 73), w=16)
            return put(a, angle=-90 if p == "🤛" else 90, mirror=p == "🤜")
        return put(a, angle=-6) if p == "✊" else put(a, s=0.97, angle=180)
    if p in "👍👎🫹🫺":
        a = layer(
            b,
            "M9 43 Q22 42 30 33 Q44 21 43 9 Q44 0 52 4 Q66 8 58 36 H82 Q96 36 93 51 L82 84 Q80 91 65 91 L30 88 H9 Q4 88 4 82 V50 Q4 43 9 43Z",
        )
        a += layer(
            c,
            "M10 44 Q27 44 43 17 Q45 14 45 7 Q51 1 56 10 Q61 18 53 37 L73 38 L68 88 L11 85 Q7 85 7 80 V49 Q7 44 10 44Z",
        )
        a += layer(l, "M12 46 Q32 42 46 14 Q46 5 51 9 Q56 18 43 33 Q28 49 12 50Z")
        for x, y, u in [(75, 83, 56), (82, 70, 53), (87, 57, 51), (86, 43, 55)]:
            a += (
                stroke(b, 16, (u, y), (x, y))
                + stroke(c, 13, (u, y - 1), (x, y - 1))
                + stroke(l, 4, (u + 1, y - 5), (x - 2, y - 5))
            )
        a += layer(b, "M25 51 Q42 55 42 74 Q37 58 25 51Z") + stroke(
            g, 3, (12, 49), (12, 65)
        )
        return put(a, angle={"👍": 0, "👎": 180, "🫹": -90, "🫺": 90}[p])
    if p in "👋✋🖐🤚🖖✌🤟🤘🤙👆☝🖕👈👉👇🤞":
        tips = {
            "✌": "01",
            "🤟": "03",
            "🤘": "03",
            "🤙": "3",
            "👆": "0",
            "☝": "0",
            "👈": "0",
            "👉": "0",
            "👇": "0",
            "🖕": "1",
            "🤞": "01",
        }.get(p, "0123")
        a = layer(b, "M25 48 L87 43 V65 Q87 78 75 87 L74 96 H40 L39 88 Q24 77 25 48Z")
        a += layer(c, "M26 44 H85 V63 Q85 79 72 85 V94 H42 L41 86 Q24 72 26 44Z")
        for i, (x, y) in enumerate([(33, 16), (49, 10), (65, 15), (80, 25)]):
            dx = {
                "✌": [-13, 11, 0, 0],
                "🖖": [-13, -11, 11, 12],
                "🤞": [21, -14, 0, 0],
            }.get(p, [-10, -5, 3, 7] if p in "👋🖐🤟🤘🤙" else [0] * 4)[i]
            if str(i) in tips:
                a += (
                    stroke(b, 15, (x, 44), (x + dx, y))
                    + stroke(c, 13, (x, 48), (x + dx, y))
                    + stroke(l, 3, (x - 3, 36), (x + dx - 3, y + 1))
                )
                if p in "🤚👆👈👉👇🖕":
                    a += box(g, x + dx - 4, y - 4, 8, 11, 4)
            else:
                a += (
                    stroke(b, 16, (x, 39), (x - 2, 56))
                    + stroke(c, 13, (x, 39), (x - 2, 55))
                    + dot(l, x - 2, 42, 5, 7)
                )
        if p in "🤘☝✌🤞":
            a += (
                layer(b, "M25 67 Q23 58 34 52 L55 49 Q69 52 56 63 L43 67 L46 79Z")
                + stroke(c, 13, (34, 62), (54, 55))
                + stroke(l, 3, (34, 58), (51, 53))
            )
        else:
            a += layer(
                c, "M47 85 C29 86 23 62 9 50 Q3 39 15 40 Q23 40 31 53 L44 57Z"
            ) + stroke(l, 4, (12, 43), (19, 46), (28, 56))
        a += layer(
            b, "M30 59 Q46 63 48 78 Q42 66 30 59Z M54 75 Q68 72 76 65 Q70 74 54 75"
        )
        if p == "👋":
            a += stroke(blue, 4, (6, 26), (10, 16), (16, 11)) + stroke(
                blue, 4, (79, 91), (87, 85), (91, 76)
            )
        return put(
            a,
            s=0.89 if p == "👋" else 0.96,
            angle={"👋": -17, "👈": -90, "👉": 90, "👇": 180}.get(p, 0),
        )
    return []
