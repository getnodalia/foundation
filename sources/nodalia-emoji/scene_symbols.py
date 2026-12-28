# SPDX-License-Identifier: OFL-1.1
"""Objects, signs and lettering from Nodalia Arco."""

from studio import *
from pathlib import Path
import json

letters = json.loads(Path(__file__).with_name("labels.json").read_text())


def label(t, c=snow, x=50, y=49, w=68, h=55):
    length = sum(letters[a][0] for a in t) + 13 * (len(t) - 1)
    s = min(w / length, h / 100)
    start = x - length * s / 2
    result = []
    for a in t:
        advance, path = letters[a]
        result.append((c, path, Transform(s, 0, 0, s, start, y - 50 * s)))
        start += s * (advance + 13)
    return result


for k, c in zip("📔📕📗📘📙📓📒", [T, red, G, blue, O, ink, gold]):
    a = (
        box(shade(c), 14, 7, 72, 86, 8)
        + box(mist, 20, 73, 64, 16, 5)
        + box(snow, 22, 74, 62, 11, 5)
        + box(c, 14, 7, 72, 71, 7)
        + box(shade(c), 21, 7, 5, 71, 2)
    )
    if k in "📔📓":
        a += box(snow, 32, 19, 41, 20, 3) + stroke(S, 2, (38, 27), (65, 27))
    if k == "📔":
        a += layer(red, "M62 7H74V62L68 55L62 62Z")
    if k == "📒":
        for y in range(17, 78, 13):
            a += box(ink, 8, y, 19, 6, 3)
    add(k, a)
for k in "📃📄📑":
    a = (
        box(S, 16, 5, 68, 90, 7)
        + box(mist, 16, 4, 68, 86, 7)
        + seq("sL13363 sL13565 sL13757")
    )
    if k == "📄":
        a += layer(S, "M61 4L84 27H65Q61 27 61 23Z")
    if k == "📃":
        a += layer(snow, "M8 75H68Q68 95 78 95H20Q8 95 8 75Z")
    if k == "📑":
        for i, c in enumerate([red, gold, blue]):
            a += box(c, 65, 20 + 21 * i, 28, 12, 3)
    add(k, a)
for k, c, t in zip("💴💵💶💷💸", [Y, mint, blue, P, mint], "¥$€£$"):
    a = (
        box(shade(c), 5, 24, 90, 57, 6)
        + box(c, 5, 19, 90, 53, 6)
        + box(mix(c, snow, 0.68), 11, 25, 78, 41, 4)
        + dot(c, 50, 45, 19)
        + label(t, ink, 50, 45, 28, 30)
    )
    if k == "💸":
        a = put(a, 50, 55, 0.8, -24) + layer(
            mist, "M25 51Q2 54 3 19Q20 33 32 33Z M69 30Q75 8 99 6Q97 32 80 38Z"
        )
    add(k, a)
for k in "📫📪📬📭":
    a = seq("fR4469 bR1286 nO3435")
    if k in "📬📭":
        a += seq("mR2455 hL1243554 bR1676")
    lift = k in "📫📬"
    a += dot(ink, 65, 44, 7) + (
        seq("rL26461 rR6181") if lift else seq("rL26484 rR8384")
    )
    add(k, a)
entries("""
🏅 bP11614818 rP31815848 yO466 oS464
✉ sR1287 mR1286 wP128245 nL1124582
🚪 fR2179 jR3268 yO561
🛗 nR1188 mR2277 sL14547 kL13436 kO331 kL15456 kO531 wP213141 wP516271
🪞 jO4589 aO4567 wL22552 wL24664
🪟 jR1188 aR2277 wL14447 fL24148 fL21484
🛏 fL41418 fL38688 bR1586 wR1435 cR4586
🛋 nR1287 bR1376 nR1476 cR1566 bR1126 bR7187
🪑 fL32128 fL37578 jR2575 jR2153
🚽 sL33767 mR1325 mR2585 wP2585654676 sL22585
🪠 jL34146 rO4563 dL21777
🚿 nL213217178 sP132342 cL21637 cL22546 aL21526
🛁 nL3132171 aO3463 mR1586 sO271 sO771 wL20595
🪤 jP18228578 sL22721727727 yP265343
🪒 nL33866 sL33274 mL33173
🧴 cR2278 bR4152 nL24171 wR3466
🧷 sL2283172463868 nR6284
🧹 jL33681 yP18345748 fL33646
🧺 jP14847727 fL31484 fL23537 fL25557 fL27577 fL214317184
🧻 mR3288 wR1266 sO3446 wO3424 sL14767
🪣 bP12827727 nO4562 aO4362 sL214287884
🧼 pR12778 iR13666 wO431 aO712 aO821
🫧 cO356 aO355 wO241 bO623 aO622 cO762 wO761
🪥 cL41872 mL25341 mL26351 mL27361
🧽 oR1287 yR1286 oO241 oO451 oO531 oO651
🧯 nL2326273 rR3278 nR3475 mR4455 sL23151
🛒 nL203135885 mL23575 cP23837636 kO371 kO771
🚬 wL41476 mL41455 jL36586 hO141 sL1142231
⚰ fP31417468582714 jL24246 jL23353
🪦 sR2378 sO434 nR1888 nL13464 nL14346
⚱ yR3152 jO4567 fR3768 yL22565
🧿 bO458 wO456 cO454 kO452 wO341
🪬 cR3367 cL32427 cL33337 cL34147 cL35257 cL36367 cO455 wO453 bO451
🗿 sP138271881826 nP6272785675 kL23354 kO361 nL23757
🪧 fL34449 jR1285 uR2374
🪪 nR1287 mR1286 bO332 bO3521 sL15373 sL15575
""")
for k, t in zip(
    "🔠🔡🔢🔣🔤🅰🆎🅱🆑🆒🆓ℹ🆔Ⓜ🆕🆖🅾🆗🅿🆘🆙🆚🔟",
    "ABCD abcd 1234 #@*! abc A AB B CL COOL FREE i ID M NEW NG O OK P SOS UP! VS 10".split(),
):
    c = red if k in "🅰🆎🅱🆑🅾🆘" else plum if k in "🆔" else O if k == "🆚" else blue
    add(
        k,
        (badge(c) if k == "Ⓜ" else tile(c))
        + (
            label(t[:2], snow, 50, 31, 56, 26) + label(t[2:], snow, 50, 65, 56, 26)
            if k in "🔠🔡🔢🔣"
            else label(t)
        ),
    )
for c in "*#0123456789":
    add(c + "\u20e3", tile(N) + label(c))
for k, t in zip(
    "🈁🈂🈷🈶🈯🉐🈹🈚🈲🉑🈸🈴🈳㊗㊙🈺🈵", ["ココ", *"サ月有指得割無禁可申合空祝秘営満"]
):
    c = (
        blue
        if k in "🈁🈂🈳"
        else G
        if k == "🈯"
        else red
        if k in "🉐🈹🈲🈴㊗㊙🈵"
        else O
    )
    add(k, (badge(c) if k in "㊗㊙🉑🉐" else tile(c)) + label(t, snow, 50, 48, 68, 62))
for k, t in zip("©®™❓❔❕❗‼⁉♾💲", "© ® ™ ? ? ! ! !! !? ∞ $".split()):
    add(
        k,
        label(
            t,
            S if k in "❔❕" else red if k in "❓❗‼⁉" else G if k == "💲" else ink,
            50,
            50,
            86,
            85,
        ),
    )


def ring(c, x, y, r, w=7):
    return layer(
        c,
        f"M{x - r} {y}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0Z M{x - r + w} {y}a{r - w} {r - w} 0 1 0 {2 * (r - w)} 0a{r - w} {r - w} 0 1 0 {-2 * (r - w)} 0Z",
    )


def orbit(n, a):
    return sum((put(a, 50, 50, 1, 360 * i / n) for i in range(n)), [])


def mark(k, a, c=blue):
    add(k, tile(c) + put(seq(a) if isinstance(a, str) else a, 50, 49, 0.86))


def person(f=False, c=snow):
    return (
        dot(c, 50, 21, 9)
        + stroke(c, 10, (50, 39), (50, 56))
        + stroke(c, 7, (32, 57), (38, 36), (62, 36), (68, 57))
        + stroke(c, 8, (42, 80), (42, 56), (58, 56), (58, 80))
        + (layer(c, "M39 39H61L71 65H29Z") if f else [])
    )


mark("🚹", person())
mark("🚺", person(True), plum)
mark("🚻", put(person(), 28, 50, 0.87) + put(person(True), 72, 50, 0.87), N)
mark("🚼", "wO433 wL4244664 wL4374657 wL44446", O)
mark("♿", ring(snow, 39, 62, 23) + seq("wO321 wL43435556877 wL33454"))
for k, t in zip("🏧🚾", ["ATM", "WC"]):
    mark(k, label(t, w=80))
mark("🚮", put(person(), 32, 51, 0.93) + seq("wP56687786 wO641 wL24463"))
mark("🚰", "wL4146456 wL23252 wL24244 wL215172747 wO671")
mark("🛂", "wR1247 wO332 wL12343 wL12646 wO631 wL36772")
mark("🛃", "wO321 wL43337 wL33463 wR5567 wL22777")
case = seq("wL235336365 wR2577")
mark("🛄", case + seq("wL21888"))
mark("🛅", case + seq("wO712 wL27274"))
add(
    "⚠",
    layer(gold, "M43 12Q50 0 57 12L97 81Q101 92 90 92H10Q-1 92 3 81Z")
    + label("!", ink, 50, 58, 18, 47),
)
add(
    "🚸",
    layer(gold, "M50 0L100 50L50 100L0 50Z")
    + put(person(False, ink), 39, 50, 0.65)
    + put(person(True, ink), 62, 56, 0.48),
)
add("⛔", badge(red) + box(snow, 16, 42, 68, 16, 5))
add("⭕", ring(red, 50, 50, 45, 11))
for k, a in zip(
    "🚫🚳🚭🚯🚱🚷📵🔞",
    [
        [],
        ring(ink, 28, 60, 14, 5)
        + ring(ink, 71, 60, 14, 5)
        + seq("kL22633466426526276"),
        direct["🚬"],
        direct["🚮"],
        direct["🚰"],
        person(False, ink),
        seq("kR3168 mR4266"),
        label("18", ink),
    ],
):
    if k in "🚯🚱":
        a = [(ink, d, m) for c, d, m in a if c == snow]
    add(
        k,
        dot(snow, 50, 50, 44)
        + put(a, 50, 50, 0.78)
        + ring(red, 50, 50, 46, 9)
        + stroke(red, 9, (22, 22), (78, 78)),
    )
mark(
    "☢",
    dot(ink, 50, 50, 8) + orbit(3, layer(ink, "M44 39L31 16Q50 5 69 16L56 39Z")),
    gold,
)
mark(
    "☣",
    ring(ink, 50, 50, 23, 5)
    + orbit(
        3,
        layer(
            ink,
            "M46 9C19 14 29 47 50 47C71 47 81 14 54 9C74 25 58 34 50 34C42 34 26 25 46 9Z",
        ),
    ),
    gold,
)
for k, t in zip("🔙🔚🔛🔜🔝", "BACK END ON SOON TOP".split()):
    a = layer(ink,"M10 50L34 28V43H80V57H34V72Z")
    if k == "🔛":
        a += layer(ink,"M90 50L66 28V72Z")
    add(
        k,
        put(a, 50, 29, 0.92, 90 if k == "🔝" else 0, k == "🔜")
        + label(t, ink, 50, 80, 87, 23),
    )
for i, k in enumerate("↩↪⤴⤵"):
    a = (
        layer(
            snow,
            "M9 39L39 14V33H57C99 33 99 81 60 81H44V68H59C81 68 81 46 57 46H39V65Z",
        )
        if i < 2
        else layer(
            snow, "M12 82V69Q12 32 49 32H60V12L90 39L60 66V46H49Q26 46 26 69V82Z"
        )
    )
    mark(k, put(a, 50, 50, 1, 90 if i == 3 else 0, i == 1))
for i, k in enumerate("🔃🔄🔁🔂"):
    a = orbit(2, layer(snow, "M10 48Q10 19 39 19H65V6L89 24L65 42V30H39Q21 30 21 48Z"))
    mark(
        k,
        put(a, 50, 50, 1, 45 if i < 2 else 0, i == 1)
        + (label("1", snow, 50, 49, 15, 28) if i == 3 else []),
        blue if i < 2 else O,
    )
mark("🔀", "wL414357575 wL417366363 wP736264 wP756466", O)
for k, angle, n, bars in [
    ("▶", 0, 1, 0),
    ("◀", 180, 1, 0),
    ("🔼", -90, 1, 0),
    ("🔽", 90, 1, 0),
    ("⏩", 0, 2, 0),
    ("⏪", 180, 2, 0),
    ("⏫", -90, 2, 0),
    ("⏬", 90, 2, 0),
    ("⏭", 0, 2, 1),
    ("⏮", 180, 2, 1),
    ("⏯", 0, 1, 2),
]:
    w = (72 - bars * 14) / n
    a = []
    for i in range(n):
        x = 14 + w * i
        a += layer(snow, f"M{x} 17L{x + w} 50L{x} 83Z")
    for i in range(bars):
        a += box(snow, 76 - i * 14, 17, 10, 66, 2)
    mark(k, put(a, 50, 50, 1, angle), O)
for k, d in zip(
    "⏸⏹⏺⏏🎦📶📳📴",
    [
        "wL73237 wL76267",
        "wR2277",
        "wO446",
        "wP164176 wL32777",
        "wO233 wO533 wR2567 wP648488",
        "wL52726 wL54744 wL56762 wL58781",
        "wR3267 oR4356 wL11416 wL18486",
        "wR3267 oR4356",
    ],
):
    mark(
        k,
        seq(d)
        + (
            box(O, 14, 42, 72, 29) + label("OFF", snow, 50, 56, 62, 22)
            if k == "📴"
            else []
        ),
        N if k == "🎦" else O,
    )
for k, r in zip("🔅🔆", [12, 21]):
    add(
        k,
        ring(O, 50, 50, r, 6)
        + orbit(8, stroke(O, 7, (50, 46 - r - 7), (50, 46 - r - 16))),
    )
mark(
    "🛜",
    dot(snow, 50, 78, 7)
    + sum(
        (
            layer(
                snow,
                f"M{50 - r} {80 - r}Q50 {80 - r * 1.94} {50 + r} {80 - r}l-6 7Q50 {94 - r * 1.94} {56 - r} {87 - r}Z",
            )
            for r in [18, 30, 42]
        ),
        [],
    ),
)


# Hand-drawn line signs
def curve(d, c=snow, w=7):
    from fontTools.pens.basePen import BasePen
    from fontTools.svgLib.path import parse_path

    class Trace(BasePen):
        def _moveTo(self, p):
            self.last = p

        def _lineTo(self, p):
            nonlocal a
            a += stroke(c, w, self.last, p)
            self.last = p

        def _curveToOne(self, p, q, end):
            start = self.last
            for i in range(1, 13):
                t = i / 12
                self._lineTo(
                    tuple(
                        (1 - t) ** 3 * x
                        + 3 * t * (1 - t) ** 2 * y
                        + 3 * t * t * (1 - t) * z
                        + t**3 * u
                        for x, y, z, u in zip(start, p, q, end)
                    )
                )

    a = []
    parse_path(d, Trace(None))
    return a


for k, d in zip(
    "♈♉♊♋♌♍♎♏♐♑♒♓⛎",
    [
        "M22 44C-4 18 44 -1 50 53V85M50 53C56 -1 104 18 78 44",
        "M14 14Q50 71 86 14M50 42C16 42 16 88 50 88C84 88 84 42 50 42",
        "M16 14Q50 29 84 14M16 86Q50 71 84 86M32 20V80M68 20V80",
        "M85 33C54 6 2 29 16 52C27 71 54 42 28 34M15 67C46 94 98 71 84 48C73 29 46 58 72 66",
        "M38 58C15 36 4 77 30 77C63 77 10 18 53 16C100 14 36 108 85 77",
        "M12 21Q22 20 22 42V73M22 37Q41 5 41 36V73M41 37Q60 5 60 36V67Q60 81 85 88M60 48C91 10 97 64 48 88",
        "M15 81H85M12 64H38C-5 5 105 5 62 64H88",
        "M10 20Q20 21 20 35V73M20 33Q41 3 41 34V73M41 34Q61 3 61 34V66Q61 80 89 76L79 65M89 76L79 87",
        "M14 86L84 16H52M84 16V48M21 43L57 79",
        "M11 26Q25 12 31 63Q59 -20 56 52Q55 95 81 74C99 57 60 39 53 70Q50 84 37 86",
        "M11 40L30 25L40 40L60 25L70 40L89 25M11 75L30 60L40 75L60 60L70 75L89 60",
        "M20 13Q55 50 20 87M80 13Q45 50 80 87M14 50H86",
        "M20 20V58C20 99 80 99 80 58V20M9 56Q24 29 50 48T91 32",
    ],
):
    mark(k, curve(d), plum)
for k, d in [
    ("✝", "wL54148 wL52363"),
    ("☦", "wL44148 wL32464 wL33252 wL33657"),
    ("🛐", "wP054185 wL31518 wL38588 wO431 wL335556767 wL34636"),
    ("🕎", "wL24148 wL211177781 wL231365661 wL23868"),
    ("🪯", "wL44148 wL3286137 wL3682137"),
]:
    mark(k, d, plum)
mark(
    "☮",
    ring(snow, 50, 50, 40)
    + stroke(snow, 6, (50, 10), (50, 90))
    + stroke(snow, 6, (22, 77), (50, 50), (78, 77)),
    plum,
)
mark(
    "☸",
    ring(snow, 50, 50, 32)
    + dot(snow, 50, 50, 10)
    + orbit(8, stroke(snow, 5, (50, 8), (50, 46))),
    plum,
)
mark(
    "⚛",
    dot(snow, 50, 50, 6) + orbit(3, curve("M6 50C6 30 94 30 94 50S6 70 6 50", snow, 4)),
    plum,
)
moon = layer(snow, "M65 11C-6 15 -5 85 65 89C17 73 18 27 65 11Z")
mark("☪", moon + star(snow, 66, 50, 20, 5), plum)
mark(
    "☯",
    dot(snow, 50, 50, 41)
    + layer(plum, "M50 12A38 38 0 0 1 50 88A19 19 0 1 1 50 50A19 19 0 1 0 50 12Z")
    + dot(plum, 50, 31, 6)
    + dot(snow, 50, 69, 6),
    plum,
)
david = orbit(2, stroke(snow, 5, (50, 8), (87, 71), (13, 71), (50, 8)))
mark("✡", david, plum)
mark("🔯", david + dot(snow, 50, 50, 8), plum)
mark(
    "🕉",
    curve(
        "M16 33C54 8 64 54 28 51C80 45 32 114 10 54M46 57C99 -6 92 94 60 60M53 16Q63 30 82 16"
    )
    + dot(snow, 68, 9, 5),
    plum,
)
add(
    "⚧",
    ring(plum, 50, 49, 21)
    + stroke(plum, 7, (50, 70), (50, 94))
    + stroke(plum, 7, (35, 83), (65, 83))
    + stroke(plum, 7, (35, 34), (12, 11))
    + stroke(plum, 7, (65, 34), (88, 11))
    + stroke(plum, 6, (67, 11), (88, 11), (88, 32))
    + stroke(plum, 6, (14, 30), (30, 14))
    + stroke(plum, 6, (12, 11), (30, 11))
    + stroke(plum, 6, (12, 11), (12, 29)),
)
add("〰", curve("M8 54Q26 26 50 50T92 46", ink, 11))
add(
    "💱",
    label("$", G, 24, 34, 32, 49)
    + label("¥", G, 76, 66, 32, 49)
    + seq("gL25282 gP738271 gL21747 gP161827"),
)
add(
    "♻",
    orbit(
        3, layer(G, "M20 31L32 10Q38 1 53 5L68 27L78 21L72 45L48 39L55 34L42 13L30 37Z")
    ),
)
add(
    "⚜",
    layer(
        gold,
        "M50 4Q29 28 45 56C19 1 -12 47 23 62Q20 38 40 63L31 81L46 74L50 95L56 74L69 81L60 63Q80 38 77 62C112 47 81 1 55 56Q71 28 50 4Z",
    )
    + box(O, 28, 58, 44, 9, 4),
)
add(
    "🔱",
    stroke(gold, 9, (15, 27), (20, 57), (50, 66), (80, 57), (85, 27))
    + stroke(gold, 10, (50, 15), (50, 92))
    + sum(
        (
            layer(gold, f"M{x - 12} {y}l12 -24l12 24Z")
            for x, y in [(15, 38), (85, 38), (50, 26)]
        ),
        [],
    ),
)
add("📛", seq("rO458 rS4598 wR2465"))
add(
    "🔰",
    layer(G, "M12 8L50 29L88 8V66L50 95L12 66Z") + layer(gold, "M12 8L50 29V95L12 66Z"),
)
add("➰", curve("M7 79C132 8 8 4 38 47Q55 68 93 73", ink, 10))
add("➿", curve("M8 27C8 117 67 44 31 44C-6 44 96 114 75 50C60 21 24 65 93 76", ink, 8))
add("〽", seq("yL41722476488"))
mark("✳", orbit(8, stroke(snow, 9, (50, 50), (50, 13))), G)
mark("✴", star(snow, 50, 50, 43, 8, 0.59), O)
mark("❇", orbit(8, layer(snow, "M50 41L42 20L50 9L58 20Z")), G)
add(
    "🫟",
    star(plum, 48, 53, 46, 9, 0.55)
    + dot(plum, 88, 17, 7)
    + dot(plum, 22, 10, 5)
    + dot(P, 34, 45, 7),
)
