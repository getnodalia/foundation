# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji. Original centre, silhouette and lighting studies, 100 × 100 grid."""

from math import cos, sin, pi, hypot
from fontTools.misc.transform import Transform
from inventory import tones

ink = "262A35"
cyan = "2CC5D3"
teal = "0A8290"
sky = "5CBCFF"
blue = "337FEC"
snow = "FFFFFF"
mist = "E4E6EB"
gold = "FFCB42"
coral = "FF5C4D"
red = "F33E5A"
rose = "FF88AE"
mint = "45C997"
plum = "9565EC"
brown = "834436"
coal = "362536"
mouth = "652739"
hair = "412838"
skins = [gold, "FFD9BC", "ECAE78", "C98654", "995737", "66392F"]


def mix(a, b, t):
    return "".join(
        f"{round(x * (1 - t) + y * t):02X}"
        for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))
    )


def layer(c, d):
    return [(c, d, Transform())]


def put(art, x=50, y=50, s=1, angle=0, mirror=False):
    m = (
        Transform()
        .translate(x, y)
        .rotate(angle * pi / 180)
        .scale(-s if mirror else s, s)
        .translate(-50, -50)
    )
    return [(c, d, m.transform(t)) for c, d, t in art]


def box(c, x, y, w, h, r=0):
    r = min(r, h / 2, w / 2)
    return (
        layer(
            c,
            f"M{x + r} {y}h{w - 2 * r}q{r} 0 {r} {r}v{h - 2 * r}q0 {r} {-r} {r}h{2 * r - w}q{-r} 0 {-r} {-r}v{2 * r - h}q0 {-r} {r} {-r}Z",
        )
        if r
        else layer(c, f"M{x} {y}h{w}v{h}h{-w}Z")
    )


def dot(c, x, y, r, b=None):
    if b is None:
        b = r
    k = 0.55228475
    return layer(
        c,
        f"M{x - r} {y}c0 {-k * b} {(1 - k) * r} {-b} {r} {-b}c{r * k} 0 {r} {b * (1 - k)} {r} {b}c0 {b * k} {-(1 - k) * r} {b} {-r} {b}c{-r * k} 0 {-r} {-b * (1 - k)} {-r} {-b}Z",
    )


def stroke(c, w, *points):
    a = []
    for p, q in zip(points, points[1:]):
        x, y = p
        u, v = q
        l = hypot(u - x, v - y)
        if l:
            dx = (v - y) * w / 2 / l
            dy = (x - u) * w / 2 / l
            a += layer(
                c,
                f"M{x + dx} {y + dy}L{u + dx} {v + dy}L{u - dx} {v - dy}L{x - dx} {y - dy}Z",
            )
    for x, y in points:
        a += dot(c, x, y, w / 2)
    return a


def star(c, x, y, r, n=4, k=0.42):
    pts = [
        (
            x + r * (1 if i % 2 == 0 else k) * sin(pi * i / n),
            y - r * (1 if i % 2 == 0 else k) * cos(pi * i / n),
        )
        for i in range(2 * n)
    ]
    return layer(c, "M" + "L".join(f"{i} {j}" for i, j in pts) + "Z")


def shade(c, t=0.28):
    return mix(c, "5F2035" if c in skins else ink, t)


def heart(c=red):
    d = "M50 92 C39 84 5 61 5 35 C5 9 35 1 50 21 C65 1 95 9 95 35 C95 61 61 84 50 92Z"
    return (
        layer(shade(c, 0.35), d)
        + put(layer(c, d), 50, 47, 0.95)
        + put(layer(mix(c, snow, 0.12), d), 49, 44, 0.84)
        + layer(
            mix(c, snow, 0.68),
            "M16 32Q19 16 33 18Q38 20 33 23Q23 24 20 34Q16 37 16 32Z M62 18Q78 14 84 28Q76 20 62 18Z M14 41Q14 37 18 38Q21 39 19 43Q15 45 14 41Z",
        )
    )


def tile(c):
    return (
        box(shade(c), 5, 6, 90, 90, 24)
        + box(c, 5, 4, 90, 86, 24)
        + layer(
            mix(c, snow, 0.33),
            "M11 33 Q11 9 33 9 H66 Q75 9 80 13 Q63 12 33 15 Q18 16 11 33Z",
        )
    )


def orb(c):
    base = shade(c, 0.46)
    a = dot(base, 50, 51, 46)
    for i in range(13):
        t = i / 12
        a += dot(
            mix(base, c, 0.45 + 0.55 * t**0.45)
            if i < 8
            else mix(c, snow, (i - 7) * 0.043),
            50 - 6 * t,
            49 - 13 * t,
            45 - 21 * t,
        )
    a += layer(
        mix(c, snow, 0.64),
        "M19 31 Q29 13 48 13 Q53 13 50 17 Q33 18 23 33 Q18 37 19 31Z",
    )
    return a


def drop(c=sky):
    return (
        layer(shade(c), "M50 5 Q87 56 82 71 C76 106 23 104 18 71 Q13 56 50 5Z")
        + layer(c, "M50 5 Q85 55 80 70 C73 96 24 96 20 69 Q14 53 50 5Z")
        + dot(mix(c, snow, 0.6), 33, 62, 6, 10)
    )


def eyes(mode):
    a = []
    for x in (32, 68):
        flip = x == 68
        m = ("happy" if flip else "open") if mode == "wink" else mode
        if m == "heart":
            a += put(heart(), x, 42, 0.35, 14 if flip else -14)
        elif m == "star":
            a += star(coral, x, 42, 16, 5, 0.53) + star(gold, x, 41, 11, 5)
        elif m in ("happy", "shut", "angry", "sad", "squint", "cross", "flat"):
            d = {
                "happy": "M38 52 C38 36 62 36 62 52 Q61 56 57 53 Q50 43 43 53 Q39 56 38 52Z",
                "shut": "M38 46 Q50 57 62 46 Q59 63 42 56 Q38 53 38 46Z",
                "angry": "M36 35 L61 44 V48 Q36 45 36 35Z",
                "sad": "M36 36 Q49 38 58 26 Q56 40 36 40Z",
            }
            if m in d:
                a += put(layer(coal, d[m]), x, 43, 1, 0, flip)
            if m in ("angry", "sad"):
                a += dot(coal, x, 42 if m == "angry" else 45, 5, 7)
            if m == "flat":
                a += stroke(coal, 5, (x - 8, 43), (x + 8, 43))
            if m == "squint":
                a += put(
                    stroke(coal, 5, (43, 41), (57, 50), (43, 57)), x, 43, 1, 0, flip
                )
            if m == "cross":
                a += stroke(coal, 5, (x - 7, 35), (x + 7, 49)) + stroke(
                    coal, 5, (x - 7, 49), (x + 7, 35)
                )
        elif m == "glasses":
            a += box(ink, x - 16, 32, 32, 23, 10) + stroke(
                "687590", 4, (x - 10, 46), (x - 2, 37)
            )
        elif m == "none":
            pass
        else:
            if m in ("big", "wet", "roll", "shock"):
                a += dot(snow, x, 42, 13, 14)
            r = {"big": 8, "wet": 11, "roll": 6, "shock": 4}.get(m, 5.7)
            y = 35 if m == "roll" else 42
            a += dot(coal, x, y, r, max(r, 8 if m == "open" else r)) + dot(
                snow, x - 1.8, y - 3, 1.9 if r < 9 else 3.5
            )
            if m == "wet":
                a += dot(sky, x + 4, y + 6, 3)
    if mode == "open":
        # Both pupils share a fill, as do the catchlights.
        a = a[::2] + a[1::2] + [p for x in (32, 68) for p in dot(snow, x + 2, 44, 0.93)]
    if mode == "glasses":
        a += stroke(ink, 5, (44, 38), (56, 38))
    return a


def lips(mode):
    if mode in ("grin", "laugh", "teeth", "tongue"):
        a = layer(mouth, "M23 60 Q50 65 77 60 C74 92 27 92 23 60Z")
        if mode != "tongue":
            a += layer(snow, "M26 61 Q50 65 74 61 L70 68 Q50 72 30 68Z")
        if mode == "teeth":
            a += layer(snow, "M30 70 Q50 73 70 70 Q50 91 30 70Z")
        elif mode == "tongue":
            a += layer(red, "M40 69 Q54 66 66 69 V79 C65 96 40 94 40 78Z") + stroke(
                mouth, 2, (53, 70), (53, 76)
            )
        elif mode == "laugh":
            a += layer("FC7486", "M35 78 Q49 68 65 78 Q51 88 35 78Z")
        return a
    if mode in ("o", "gasp"):
        return dot(mouth, 50, 70, 7 if mode == "o" else 11, 10 if mode == "o" else 15)
    if mode == "flat":
        return stroke(coal, 5, (37, 69), (63, 69))
    if mode == "zip":
        return (
            stroke(ink, 6, (28, 68), (72, 68))
            + sum((box(mist, x, 65, 2, 6) for x in range(33, 70, 5)), [])
            + box(ink, 68, 66, 8, 15, 3)
        )
    if mode == "kiss":
        return layer(
            mouth, "M42 60 Q63 56 54 68 Q62 81 41 78 Q55 73 46 68 Q55 63 42 60Z"
        )
    if mode == "smirk":
        return layer(coal, "M31 73 Q54 73 71 59 Q71 79 31 73Z")
    if mode == "slant":
        return stroke(coal, 5, (36, 65), (63, 73))
    if mode == "none":
        return []
    a = layer(coal, "M29 64 Q50 80 71 64 Q74 63 72 68 Q50 90 28 68 Q26 63 29 64Z")
    if mode == "sad":
        return put(a, 50, 92, 1, 180)
    if mode == "tiny":
        return put(a, 50, 56, 0.61)
    return a


def face(e):
    modes = {
        "😀": "open grin",
        "😃": "big laugh",
        "😄": "happy laugh",
        "😁": "happy teeth",
        "😆": "squint laugh",
        "😅": "happy grin",
        "🤣": "squint laugh",
        "😂": "happy laugh",
        "🙂": "open tiny",
        "🙃": "open tiny",
        "😉": "wink smile",
        "😊": "happy smile",
        "😇": "happy tiny",
        "🥰": "shut smile",
        "😍": "heart grin",
        "🤩": "star laugh",
        "😘": "wink kiss",
        "😗": "open kiss",
        "☺": "happy tiny",
        "😚": "shut kiss",
        "😙": "happy kiss",
        "🥲": "open smile",
        "😋": "shut tongue",
        "😛": "open tongue",
        "😜": "wink tongue",
        "😝": "squint tongue",
        "😐": "open flat",
        "😑": "flat flat",
        "😶": "open none",
        "😏": "flat smirk",
        "😒": "flat slant",
        "🙄": "roll flat",
        "🤐": "open zip",
        "😌": "shut smile",
        "😔": "shut sad",
        "😪": "shut o",
        "🤤": "shut tiny",
        "😴": "shut o",
        "😵": "cross o",
        "😎": "glasses smile",
        "🤓": "big smile",
        "🥸": "big flat",
        "🧐": "open flat",
        "😕": "open slant",
        "🫤": "flat slant",
        "😟": "sad sad",
        "🙁": "open sad",
        "☹": "big sad",
        "😮": "open o",
        "😯": "big o",
        "😲": "big gasp",
        "😳": "shock flat",
        "🥺": "wet sad",
        "🥹": "wet tiny",
        "😦": "shock sad",
        "😧": "sad o",
        "😨": "shock o",
        "😰": "shock sad",
        "😥": "sad flat",
        "😢": "sad sad",
        "😭": "shut gasp",
        "😱": "shock gasp",
        "😖": "squint sad",
        "😣": "squint flat",
        "😞": "shut sad",
        "😓": "shut flat",
        "😩": "shut gasp",
        "😫": "squint gasp",
        "😡": "angry sad",
        "😠": "angry sad",
        "😈": "angry smile",
        "👿": "angry sad",
        "🫫": "open flat",
        "😬": "open flat",
        "🤥": "open flat",
        "🤨": "open flat",
        "🤗": "happy smile",
        "🤢": "shut sad",
        "🤒": "sad flat",
        "😷": "shut flat",
        "🤕": "sad flat",
        "🥶": "shock flat",
        "🥵": "shut tongue",
        "🤠": "open laugh",
        "🥳": "wink o",
        "🤮": "squint gasp",
        "🤔": "open slant",
        "🫡": "open flat",
        "🤫": "open o",
        "🫢": "big o",
        "🤭": "happy o",
        "🫣": "open none",
        "🤬": "angry flat",
        "😤": "angry flat",
        "😶‍🌫": "open none",
        "🙂‍↔": "shut tiny",
        "🙂‍↕": "shut tiny",
        "😮‍💨": "shut o",
        "😺": "open grin",
        "😸": "happy teeth",
        "😹": "happy laugh",
        "😻": "heart smile",
        "😼": "flat smirk",
        "😽": "shut kiss",
        "🙀": "shock gasp",
        "😿": "sad sad",
        "😾": "angry sad",
    }
    if e not in modes:
        return []
    eye, lip = modes[e].split()
    cat = e in "😺😸😹😻😼😽🙀😿😾"
    c = (
        plum
        if e in "😈👿"
        else coral
        if e in "😡🥵🤬"
        else "AED658"
        if e in "🤢🤮"
        else sky
        if e in "🥶"
        else "FFB535"
        if cat or e in "😞🫤😩"
        else gold
    )
    a = orb(c)
    if e in "😈👿" or cat:
        ears = layer("EF922B" if cat else "5D37AD", "M7 39 L7 4 Q26 8 38 21Z") + layer(
            "E86167" if cat else "763FC2", "M12 27 L12 11 L27 19Z"
        )
        a = ears + put(ears, mirror=True) + a
    if e in "😊☺😚😳🥰😓🥵":
        a += dot("FF9667", 22, 56, 10, 5) + dot("FF9667", 78, 56, 10, 5)
    a += eyes(eye) + lips(lip)
    if cat:
        a += layer(brown, "M43 54 H57 L50 60Z")
        for side in (-1, 1):
            for y in (53, 62):
                a += stroke(brown, 2.4, (50 + side * 25, 58), (50 + side * 47, y))
    if e in "😂🤣😹":
        a += put(drop(), 14, 59, 0.32, 48) + put(drop(), 86, 59, 0.32, -48)
    if e in "😅😓😥😰🥵":
        a += put(drop(), 81, 27, 0.31)
    if e in "🥲😢😿":
        a += put(drop(), 25, 61, 0.24, 10)
    if e == "😭":
        for x in (32, 68):
            a += box(sky, x - 6, 50, 12, 39, 5) + box("B6F1FF", x - 3, 52, 3, 33, 1.5)
    if e in "🤤😪":
        a += put(drop(), 64, 78, 0.28, -22)
    if e == "😴":
        for x, y, z in [(64, 31, 9), (73, 21, 13), (84, 9, 16)]:
            a += stroke(
                blue,
                z * 0.22,
                (x - z / 2, y - z / 3),
                (x + z / 2, y - z / 3),
                (x - z / 2, y + z / 3),
                (x + z / 2, y + z / 3),
            )
    if e == "😘":
        a += put(heart(), 74, 68, 0.4, 15)
    if e == "🥰":
        a += (
            put(heart(), 16, 61, 0.32, -20)
            + put(heart(), 78, 19, 0.32, 15)
            + put(heart(), 79, 78, 0.35, 14)
        )
    if e == "😇":
        a = (
            put(a, 50, 56, 0.89)
            + dot(teal, 50, 14, 39, 12)
            + dot(cyan, 50, 12, 39, 11)
            + dot("EEFBFB", 50, 12, 30, 6)
        )
    if e == "😬" or e == "🥶":
        a += (
            box(mouth, 24, 59, 52, 20, 9)
            + box(snow, 26, 61, 48, 16, 7)
            + box("AD9FA8", 27, 68, 46, 2)
        )
        for x in (37, 49, 61):
            a += box("AD9FA8", x, 61, 2, 16)
    if e == "🫫":
        a += layer(
            brown,
            "M62 7 L52 27 L58 26 L49 48 L65 22 L58 22 L70 9Z M24 90 L34 73 L29 73 L34 59 L23 77 L28 77 L20 86Z",
        )
    if e == "🤨":
        a += stroke(coal, 4, (18, 24), (28, 19), (42, 23)) + stroke(
            coal, 4, (56, 31), (78, 28)
        )
    if e == "🤥":
        a += box("EB913A", 41, 48, 59, 12, 6) + box(gold, 42, 48, 56, 8, 4)
    if e in "🤓🥸🧐":
        for x in [68] if e == "🧐" else [32, 68]:
            a += (
                dot(ink, x, 42, 17)
                + dot("D9F5F7", x, 42, 13)
                + dot(coal, x, 43, 5, 7)
                + dot(snow, x - 2, 40, 2)
            )
        if e == "🧐":
            a += stroke(ink, 2, (85, 43), (88, 72), (83, 80))
        else:
            a += stroke(ink, 4, (48, 41), (52, 41))
        if e == "🥸":
            a += layer(
                coal, "M50 59 Q43 49 23 65 Q40 73 50 64 Q61 73 77 65 Q57 49 50 59Z"
            ) + dot("FE9C68", 50, 54, 8, 10)
        if e == "🤓":
            a += box(snow, 42, 72, 16, 9, 2) + box(mist, 49, 72, 2, 9)
    if e == "🤒":
        a += (
            stroke(mist, 8, (56, 70), (89, 85))
            + stroke(red, 3, (70, 76), (89, 85))
            + dot(red, 89, 85, 5)
        )
    if e == "😷":
        a += (
            stroke(snow, 3, (6, 44), (33, 67), (67, 67), (94, 44))
            + box(mist, 22, 55, 56, 30, 8)
            + box(snow, 25, 55, 50, 24, 6)
            + box(mist, 31, 63, 38, 3)
            + box(mist, 31, 70, 38, 3)
        )
    if e == "🤕":
        a += put(box(snow, 9, 39, 82, 21, 8) + box(mist, 10, 49, 80, 3), 50, 24, 1, -12)
    if e == "🤮":
        a += layer(
            "8DBC46", "M36 64 Q57 55 65 68 Q69 89 84 91 Q52 99 23 91 Q36 84 36 64Z"
        ) + dot("D9EA76", 54, 78, 4)
    if e == "🤠":
        a += (
            box(brown, 22, 1, 56, 28, 12)
            + box(coal, 22, 18, 56, 9)
            + dot("A1552C", 50, 26, 49, 7)
        )
    if e == "🥳":
        a += (
            layer(plum, "M69 2 L99 38 L56 24Z")
            + dot(coral, 69, 6, 6)
            + stroke(teal, 8, (50, 68), (80, 81), (86, 73))
            + star(red, 10, 21, 9)
            + star(cyan, 86, 58, 8)
        )
    if e in "😱🤗🫣🤭🫢🤫🤔🫡":
        palm = hands("✋")
        if e == "🫣":
            a += put(palm, 28, 58, 0.64, -15) + put(hands("🖖"), 72, 58, 0.64, 9, True)
        elif e in "😱🤗":
            y = 76
            x = 22 if e == "😱" else 26
            a += put(palm, x, y, 0.49, -18 if e == "😱" else 32) + put(
                palm, 100 - x, y, 0.49, 18 if e == "😱" else -32, True
            )
        elif e == "🤫":
            a += box("E99B3E", 43, 43, 15, 54, 7) + box("FFE577", 44, 43, 13, 50, 6)
        elif e == "🤔":
            a += stroke("DC8038", 14, (40, 90), (65, 80), (77, 60)) + stroke(
                "FFDF70", 11, (40, 88), (65, 78), (77, 58)
            )
        elif e == "🫡":
            a += stroke(brown, 13, (64, 25), (94, 35), (93, 55)) + stroke(
                "FFE577", 10, (64, 24), (94, 34), (93, 54)
            )
        else:
            a += put(palm, 51, 72, 0.52, -53)
    if e == "🤬":
        a += (
            box(ink, 9, 56, 82, 29, 6)
            + star(snow, 27, 70, 10, 6)
            + stroke(snow, 4, (47, 62), (47, 71))
            + dot(snow, 47, 78, 2)
            + star(snow, 68, 70, 10, 5)
        )
    if e in ("😮‍💨", "😶‍🌫", "😤"):
        for x, y in (
            [(21, 73), (79, 73)]
            if e == "😤"
            else [(15, 51), (75, 69), (45, 64)]
            if "🌫" in e
            else [(76, 77)]
        ):
            a += (
                dot(mist, x, y, 17, 11)
                + dot(snow, x - 5, y - 6, 10)
                + dot(snow, x + 7, y - 3, 9)
            )
    if e in ("🙂‍↔", "🙂‍↕"):
        a = put(a, 50, 50, 0.76)
        signs = stroke(blue, 5, (11, 27), (5, 47), (10, 67)) + stroke(
            blue, 5, (89, 27), (95, 47), (90, 67)
        )
        a += put(signs, angle=90 if "↕" in e else 0)
    if e == "🙃":
        return orb(gold) + put(eyes("open")+lips("tiny"),angle=180)
    if e == "🤣":
        return put(a, s=0.91, angle=-26)
    return a


def portrait(kind, skin, style="", mood="smile", shirt=teal):
    girl = kind in "👩👧👵"
    man = kind in "👨👦👴"
    kid = kind in "👶👧👦🧒"
    elder = kind in "🧓👵👴"
    h = (
        "F06637"
        if "🦰" in style
        else mist
        if elder or "🦳" in style
        else "FFDF79"
        if "👱" in style
        else hair
    )
    sh = shade(skin, 0.27)
    a = (
        layer(shirt, "M9 96Q7 75 28 70Q50 64 72 70Q93 75 91 96Q50 101 9 96Z")
        + layer(
            mix(shirt, snow, 0.24),
            "M12 92Q14 78 30 73Q20 81 19 94Z M31 73Q50 90 69 73Q65 87 50 89Q35 87 31 73Z M78 81Q86 85 86 94L82 94Z",
        )

    )
    if girl and "🦲" not in style:
        a += box(h, 11, 7, 78, 67, 24)
    if kind == "👧":
        a += dot(h, 14, 32, 12) + dot(h, 86, 32, 12)
    if kind == "👵":
        a += dot(h, 50, 12, 12)
    a += box(sh, 41, 61, 18, 23, 8)
    a += dot(sh, 18, 46, 8, 10) + dot(sh, 82, 46, 8, 10)
    a += layer(sh, "M18 40C18 -1 82 1 82 40L80 57Q72 79 50 80Q28 79 20 57Z") + layer(
        skin, "M18 39C18 -5 82 -3 82 39L80 54Q73 75 50 77Q27 75 20 54Z"
    )
    a += layer(
        mix(skin, snow, 0.24),
        "M22 51Q17 17 45 14L58 14Q27 17 22 51Z M12 46Q13 39 18 42Q14 42 12 46Z M84 42Q89 40 88 47Z M45 53Q47 49 51 51L50 53Z M27 55Q30 52 35 55Q30 57 27 55Z M66 55Q71 52 74 55Q71 57 66 55Z",
    )
    if "🦲" not in style and kind not in "👴👶":
        if "🦱" in style:
            for x, y in [(21, 28), (29, 19), (44, 14), (60, 14), (74, 20), (79, 30)]:
                a += dot(h, x, y, 12)
            a += dot(mix(h, snow, 0.19), 32, 15, 7, 4)
        else:
            d = (
                "M15 48C3 20 24 2 47 4Q89 0 84 48Q67 39 61 19Q55 32 36 35L41 30Q26 38 20 38Z"
                if girl
                else "M16 45Q6 10 34 8Q53 9 65 3L62 9Q89 8 83 45Q76 40 72 24Q49 32 28 25Q25 37 16 45Z"
                if man
                else "M16 45 Q5 5 41 6 Q63 0 81 14 L90 9 Q88 24 78 28 L83 46 L72 27 Q45 37 30 25Z"
            )
            if style=='under-hat':
                if man:d='M15 47Q7 6 46 9Q89 7 85 48L78 45L75 30Q46 25 25 30L22 44Z'
                elif girl:d='M15 48Q6 10 46 8Q90 7 85 49Q71 42 68 23Q59 35 26 38L19 49Z'
                else:d='M16 45C10 17 30 10 49 12Q86 9 83 46Q75 40 72 26Q47 37 29 25Q26 37 16 45Z'
            a += layer(h, d) + layer(
                mix(h, snow, 0.23),
                "M19 30Q22 10 52 10Q30 15 19 30Z M26 27Q37 14 59 12Q47 17 40 23L45 18Z M66 14Q81 18 80 32Q76 22 66 14Z M70 20Q77 24 77 31Z",
            )
    if kind == "👴":
        a += dot(h, 20, 31, 5, 12) + dot(h, 80, 31, 5, 12)
    if kind == "👶":
        a += layer(h, "M39 19 Q67 17 48 5 Q62 2 62 13 Q60 24 39 19Z")
    if "🧔" in style:
        a += layer(h, "M18 45 Q33 65 50 53 Q68 65 82 45 Q83 79 50 82 Q18 81 18 45Z")
    if elder:
        for x in (35, 65):
            a += dot(ink, x, 44, 12) + dot("D8F6F7", x, 44, 10)
        a += box(ink, 45, 42, 10, 3)
    look = put(eyes("sad" if mood == "sad" else "open"), 50, 51, 0.88 if kid else 0.81)
    if skin == skins[-1]:
        look = [("150F19" if col == coal else col, d, m) for col, d, m in look]
    # Keep nose relief and mouth separate from the glints. Group dark
    # shapes before the two catchlights to fit the COLR v0 layer budget.
    a += layer(sh, "M50 46Q50 53 55 54Q55 58 49 58Q45 57 45 54L50 55Z M22 48Q24 61 36 67Q24 64 22 48Z M78 48Q76 61 64 67Q76 64 78 48Z M13 46Q15 42 18 46L16 50Z M87 46Q85 42 82 46L84 50Z")
    pigment = "1B111E" if skin in skins[-2:] else coal
    if not kid and not elder and mood not in ("sad","sleep","flat"):
        brow = layer(pigment, "M26 38Q33 30 42 35Q44 38 40 37Q33 35 26 38Z")
        a += brow + put(brow, mirror=True)
    if mood in ("sleep","kiss","relax"):
        look = put(eyes("shut"),50,49,0.84)
    a += [(pigment if col==coal else col,d,m) for col,d,m in look if col!=snow]
    if "🧔" in style:
        a += layer(rose, "M39 62 Q50 68 61 62 Q50 74 39 62")
    elif mood == "kiss":
        a += put(lips("kiss"), 50, 52, 0.71)
    elif mood=="sleep":
        a += dot(pigment,50,65,4.4,4.8)
    else:
        a += [(pigment if col==coal else col,d,m)
              for col,d,m in put(lips(mood), 50, 50, 0.64)]
    a += [item for item in look if item[0]==snow]
    if kid:
        a += dot(mix(skin, red, 0.35), 28, 55, 5, 3) + dot(
            mix(skin, red, 0.35), 72, 55, 5, 3
        )
    if kind == "👶":
        a += dot(cyan, 50, 64, 10) + dot(teal, 50, 65, 6) + dot(snow, 50, 65, 3)
    return a


def people(e, sub):
    ts = [skins[tones.index(c) + 1] for c in e if c in tones] or [gold]
    skin = ts[0]
    k = "".join(c for c in e if c not in tones)
    base = k[:1]
    kind = (
        "👩"
        if "♀" in k
        else "👨"
        if "♂" in k
        else base
        if base in "👶🧒👦👧👨👩🧓👴👵"
        else "🧑"
    )
    if sub == "person":
        return portrait(
            kind,
            skin,
            k,
            shirt=blue if kind == "👨" else plum if kind == "👩" else teal,
        )
    if sub == "skin-tone":
        return tile(skin)
    if sub == "hair-style":
        if k == "🦲":
            return (
                dot(shade(gold), 50, 50, 44)
                + dot(gold, 50, 48, 42)
                + dot("FFE9A7", 36, 24, 12, 6)
            )
        return layer(
            "E86038" if k == "🦰" else mist if k == "🦳" else hair,
            "M7 79 Q0 6 50 12 Q98 6 93 79 Q72 67 64 42 Q40 64 21 55 L14 79Z",
        ) + (
            sum(
                (
                    dot(hair, x, y, 16)
                    for x, y in [(19, 52), (27, 35), (50, 26), (73, 35), (81, 52)]
                ),
                [],
            )
            if k == "🦱"
            else []
        )
    if sub in ("family", "person-symbol"):
        pair = {
            "👬": "👨👨",
            "👫": "👩👨",
            "👭": "👩👩",
            "💏": "🧑🧑",
            "💑": "🧑🧑",
            "👪": "👨👩🧒",
        }.get(base, "".join(c for c in k if c in "👨👩👦👧🧑🧒"))
        kiss = "💏" in k or "💋" in k
        love = kiss or "❤" in k or "💑" in k
        if not pair:
            return []
        if len(pair)==2 and pair[1] not in "👦👧🧒":
            from repairs import couple
            return couple(pair,ts,kiss,love)
        bits = []
        for i, p in enumerate(pair):
            bits.append(
                portrait(
                    p,
                    ts[min(i, len(ts) - 1)],
                    "",
                    "kiss" if kiss else "smile",
                    [teal, plum, blue, coral][i],
                )
            )
        if len(pair)>1 and pair[1] in '👦👧🧒':
            if len(pair)==2:
                return put(bits[0],38,44,.78)+put(bits[1],71,71,.56)
            return put(bits[0],50,34,.67)+put(bits[1],28,73,.51)+put(bits[2],72,73,.51)
        if len(bits) > 2:
            a = put(bits[0], 27, 31, 0.58) + put(bits[1], 73, 31, 0.58)
            if len(bits) == 3:
                return a + put(bits[2], 50, 72, 0.54)
            return a + put(bits[2], 29, 74, 0.49) + put(bits[3], 71, 74, 0.49)
        return bits[0]
    if sub == "person-gesture":
        a = put(
            portrait(kind, skin, "", {"🙍":"sad","🙎":"flat","🙇":"relax","🤦":"flat",
                     "🤷":"slant","🙅":"flat"}.get(base,"smile"), {"👩":plum,"👨":blue}.get(kind,teal)),
            50,
            47 if base != "🙇" else 62,
            0.8 if base != "🙇" else 0.74,
        )

        def arm(*pts):
            return (
                stroke({"👩":plum,"👨":blue}.get(kind,teal), 13, *pts)
                + stroke(skin, 11, *pts[-2:])
                + dot(skin, *pts[-1], 7)
            )

        cloth={"👩":plum,"👨":blue}.get(kind,teal)
        ridge=shade(skin,.35)
        light=mix(skin,snow,.36)
        def twin(part):
            return part+put(part,mirror=True)
        if base == "🙅":
            # Forearms pass across the chest. Thumbs stay at the top.
            a+=twin(stroke(cloth,15,(31,70),(21,85)))
            cross=layer(ridge,"M17 81Q24 78 54 62L69 50Q73 48 73 53L80 49C86 47 89 55 84 60L74 67Q66 73 61 73L27 93Q16 95 17 81Z")
            cross+=layer(skin,"M18 82L55 63L69 52Q72 50 71 55L79 51Q88 48 84 58L72 66L61 71L26 91Q16 93 18 82Z")
            cross+=layer(light,"M24 81L62 61L53 68Z M72 56L82 51L78 55Z")
            cross+=layer(ridge,"M59 62L62 69L59 66Z M71 61L83 54L80 57Z")
            a+=cross+put(cross,mirror=True)
        if base == "🙆":
            a=put(a,50,59,.86)
            a+=twin(layer(cloth,"M23 77Q2 53 5 31Q8 23 24 16L32 27L20 37L34 69Z")+
                layer(ridge,"M20 18Q38 3 48 5Q52 6 50 13L38 19L27 28Q19 27 20 18Z")+
                layer(skin,"M21 18Q38 5 47 6Q52 7 47 12L37 18L27 26Q22 25 21 18Z")+
                layer(light,"M23 19Q35 8 47 7L37 11Z")+
                layer(ridge,"M36 15L48 9L46 12Z M27 17Q31 18 32 22Z"))
        if base in "💁🤷":
            cloth={"👩":plum,"👨":blue}.get(kind,teal)
            b = layer(cloth,"M61 68Q78 65 84 78L90 66L94 82Q92 96 70 85Z")+stroke(skin,9,(84,80),(86,57))
            b += layer(shade(skin),"M73 53Q77 51 81 54L96 50Q101 51 96 57Q89 66 80 60Z")
            b += layer(skin,"M73 52Q75 49 82 53L96 49Q100 50 96 54Q86 63 78 56Z")
            b += layer(mix(skin,snow,.38),"M80 54L95 50L90 54L83 56Z")
            b += layer(shade(skin,.22),"M79 55Q84 50 91 47Q95 45 95 50L85 55Z M85 57Q98 52 96 54L89 57Z") + layer(skin,"M79 55Q92 45 94 48L85 55Z")
            a += b
            if base == "🤷":
                a += put(b, mirror=True)
        if base == "🙋":
            a += arm((69, 74), (86, 47), (86, 24)) + put(
                hands("✋" + (e[1] if len(e) > 1 and e[1] in tones else "")),
                86,
                14,
                0.31,
            )
        if base == "🧏":
            from handforms import digit
            a+=digit(skin,(83,49),(77,33),4,1)+dot(shade(skin),83,49,7,8)
            a += stroke(cloth,13,(70,74),(88,58))+stroke(skin,10,(88,58),(83,49))
            a+=layer(skin,"M77 50Q78 40 86 43L91 52L84 59Z")+layer(ridge,"M78 48L85 49L79 50Z M81 52L87 52L82 54Z")
            a+= stroke(
                cyan, 4, (90, 22), (95, 31), (94, 45)
            )
        if base == "🙇":
            a += (
                stroke(blue, 4, (50, 6), (50, 15))
                + stroke(blue, 4, (30, 10), (35, 18))
                + stroke(blue, 4, (70, 10), (65, 18))
                + twin(stroke(cloth,12,(27,81),(14,87))+
                    layer(ridge,"M8 91C7 80 20 79 31 85L37 90Q39 95 31 95H14Z")+
                    layer(skin,"M9 90Q9 79 25 84L32 87L31 89Q43 93 30 93H15Z")+
                    layer(light,"M12 86Q16 82 24 86Z")+
                    layer(ridge,"M23 88L32 89L28 90ZM22 91L34 92L24 92Z"))
            )
        if base == "🤦":
            a += arm((70, 74), (70, 65), (57, 55)) + put(
                hands("🤚" + (e[1] if len(e) > 1 and e[1] in tones else "")),
                48,
                42,
                0.46,
                -29,
            )
        if base == "🙎":
            a += stroke(coal, 3, (29, 35), (42, 39)) + stroke(
                coal, 3, (71, 35), (58, 39)
            )
        return a
    return []


def object_art(e):
    if e == "⚕":
        return (
            box(blue, 45, 6, 10, 88, 5)
            + dot(gold, 50, 9, 9)
            + layer(
                mint,
                "M22 18 Q75 12 77 36 Q80 51 39 54 Q18 61 63 77 L50 88 C-4 64 14 43 57 40 Q81 34 22 30Z",
            )
        )
    if e == "🎓":
        return (
            box(ink, 22, 43, 56, 35, 10)
            + layer("454569", "M1 34 L50 10 L99 34 L50 58Z")
            + stroke(gold, 6, (50, 33), (87, 42), (87, 73))
            + box(coral, 81, 66, 12, 21, 5)
        )
    if e == "🏫":
        return (
            box(coral, 4, 36, 92, 55, 5)
            + box(mist, 31, 25, 38, 66)
            + layer(teal, "M15 34 L50 4 L85 34Z")
            + dot(ink, 50, 46, 10)
            + dot(snow, 50, 46, 7)
            + box(blue, 40, 67, 20, 24)
            + box(sky, 10, 49, 15, 24)
            + box(sky, 75, 49, 15, 24)
        )
    if e == "⚖":
        return (
            stroke(brown, 8, (50, 10), (50, 86))
            + stroke(brown, 9, (27, 88), (73, 88))
            + stroke(gold, 7, (14, 24), (86, 24))
            + stroke(ink, 4, (3, 60), (20, 24), (37, 60))
            + stroke(ink, 4, (63, 60), (80, 24), (97, 60))
            + layer(gold, "M1 59 H39 Q20 90 1 59Z M61 59 H99 Q80 90 61 59Z")
        )
    if e == "🌾":
        a = stroke("B3872B", 6, (50, 14), (50, 94))
        for i in (0, 1, 2):
            for j in (-1, 1):
                a += put(
                    dot(gold, 50, 50, 10, 19), 50 + j * 14, 28 + i * 20, 1, -j * -43
                )
        return a + dot("F9B434", 50, 18, 9, 15)
    if e == "🍳":
        return (
            stroke(ink, 12, (55, 51), (93, 9))
            + dot(ink, 41, 58, 40)
            + dot("626D86", 41, 58, 34)
            + dot(snow, 41, 56, 28, 23)
            + dot("FFA01E", 38, 54, 15)
            + dot(gold, 36, 51, 12)
        )
    if e == "🔧":
        return (
            layer(
                "8898B0",
                "M85 9 Q47 -4 48 32 L8 72 C-8 92 14 106 29 91 L67 49 Q99 50 95 17 L78 32 L64 20Z",
            )
            + dot(ink, 19, 83, 6)
            + stroke("C4D7E6", 5, (30, 68), (59, 39))
        )
    if e == "🏭":
        return (
            box(brown, 77, 8, 14, 75)
            + layer("6A7790", "M4 92 V42 L33 23 V42 L65 23 V42 L95 28 V92Z")
            + sum((box(gold, x, 56, 15, 20) for x in (12, 42, 72)), [])
        )
    if e == "💼":
        return (
            box(coal, 29, 9, 42, 32, 8)
            + box(mist, 37, 17, 26, 13)
            + box(brown, 4, 27, 92, 60, 10)
            + box("B76940", 4, 26, 92, 33, 8)
            + box(gold, 42, 48, 16, 19, 3)
        )
    if e == "🔬":
        return (
            stroke(teal, 10, (14, 89), (86, 89))
            + layer(blue, "M43 32 C102 28 103 88 43 89 V78 C85 78 83 45 43 45Z")
            + stroke(ink, 8, (11, 68), (56, 68))
            + stroke(ink, 13, (23, 9), (44, 55))
            + stroke(sky, 21, (27, 18), (38, 42))
            + dot(teal, 55, 40, 10)
        )
    if e == "💻":
        return (
            box(ink, 9, 13, 82, 61, 7)
            + box(blue, 15, 19, 70, 49, 5)
            + layer(cyan, "M15 55 L85 28 V68 H15Z")
            + layer("B4B8C6", "M9 73 H91 L99 87 H1Z")
            + box("636A7E", 2, 86, 96, 5, 2)
            + stroke(snow, 5, (30, 34), (40, 43), (30, 52))
            + stroke(snow, 5, (48, 52), (61, 52))
        )
    if e == "🎤":
        return (
            stroke(ink, 20, (18, 82), (61, 39))
            + dot("48516D", 66, 32, 30)
            + dot("96A1BE", 63, 29, 24)
            + stroke(ink, 7, (43, 12), (85, 56))
            + dot(mist, 60, 18, 6)
        )
    if e == "🎨":
        a = layer(
            "ECA65D",
            "M51 5 C-9 5 -11 92 39 94 Q61 96 53 73 Q47 54 74 59 C115 67 95 4 51 5Z",
        )
        for x, y, c in [(24, 62, plum), (25, 33, blue), (50, 20, red), (76, 33, gold)]:
            a += dot(c, x, y, 10)
        return a
    if e == "✈":
        return (
            layer(
                "87C6ED",
                "M45 32 Q45 5 50 5 Q55 5 55 32 L96 60 V70 L56 57 L55 79 L70 90 V96 L50 92 L30 96 V90 L45 79 L44 57 L4 70 V60Z",
            )
            + box(blue, 44, 6, 12, 80, 6)
            + box(mist, 46, 8, 6, 57, 3)
        )
    if e == "🚀":
        return put(
            layer(coral, "M33 53 Q14 53 11 89 L34 77 H66 L89 89 Q86 53 67 53Z")
            + layer(gold, "M35 72 Q50 119 65 72Z")
            + layer(mist, "M32 75 Q20 32 50 2 Q80 32 68 75Z")
            + layer(coral, "M34 25 Q39 12 50 2 Q61 12 66 25Z")
            + dot(teal, 50, 44, 14)
            + dot(cyan, 50, 44, 9)
            + dot(snow, 47, 41, 3),
            angle=42,
        )
    if e == "🚒":
        return (
            box(coral, 3, 38, 94, 44, 8)
            + box(sky, 9, 44, 22, 20)
            + box(mist, 42, 47, 47, 24, 3)
            + dot(ink, 23, 81, 11)
            + dot(ink, 76, 81, 11)
            + stroke("798BA6", 6, (27, 31), (93, 16))
            + stroke("798BA6", 6, (23, 21), (89, 6))
            + box(blue, 9, 26, 12, 10)
        )
    if e == "🍼":
        return put(
            box("F8AB71", 39, 2, 22, 29, 10)
            + box("C7EAF7", 23, 23, 54, 73, 15)
            + box(snow, 29, 40, 42, 50, 9)
            + box(cyan, 21, 21, 58, 13, 6)
            + sum((box(teal, 54, y, 16, 4) for y in (47, 59, 71)), []),
            angle=32,
        )
    return []


def role(e):
    ts = [skins[tones.index(c) + 1] for c in e if c in tones] or [gold]
    k = "".join(c for c in e if c not in tones)
    p = k[0]
    gender = (
        "👩"
        if "♀" in k or p in "👩👸🤰🤱"
        else "👨"
        if "♂" in k or p in "👨🤴🫃"
        else "🧑"
    )
    prop = k[-1]
    obj = object_art(prop)
    if obj:
        p = prop
    c = {
        "⚕": cyan,
        "🎓": "3D5274",
        "✈": blue,
        "🚀": mist,
        "🚒": red,
        "👮": blue,
        "👷": gold,
        "🤵": "374766",
        "👰": mist,
        "💻": plum,
        "🎤": rose,
        "🌾": mint,
        "⚖": "475572",
        "🔧": "636A7E",
        "🍳": mist,
        "🥷": "374969",
        "🎨": coral,
    }.get(p, teal)
    a = put(portrait(gender, ts[0], "under-hat" if p in "👷🚒👮🕵👳👲" else "", "smile", c), 44 if obj else 50, 53, 0.9)
    if p == "🚀":
        a = (
            dot("A0B4CF", 44, 48, 44)
            + dot(mist, 44, 45, 43)
            + dot(ink, 44, 45, 38)
            + put(portrait(gender, ts[0], "", "smile", c), 44, 49, 0.765)
            + box("B4B8C6", 6, 76, 73, 17, 7)
        )
    if p=="✈":
        # Wings and a double gold braid distinguish the pilot's cap.
        a+=layer(ink,"M13 25Q-5 12 21 6Q45 -1 69 6Q91 13 74 25L69 31Q43 39 19 31Z")
        a+=layer("354976","M12 18Q6 10 32 7Q76 3 77 17L70 20H18Z")
        a+=layer(gold,"M25 11L43 14L64 11L58 17L44 20L30 17Z M15 22H73V25H15Z")
        a+=dot(ink,44,14,6)+dot(gold,44,14,4)+layer(mist,"M30 78L43 83L58 78L51 89L44 85L37 89Z")
        a+=box(ink,14,80,14,7,2)+box(gold,17,80,2,7)+box(gold,21,80,2,7)
    if p=="👮":
        a += (
            layer("243657","M11 18Q12 11 35 6Q50 1 66 6Q87 10 89 18Q90 26 77 30H23Q10 26 11 18Z")
            + layer("516D98","M14 18Q24 6 49 6Q35 8 26 17Z M60 7Q76 8 85 17L76 15Z")
            + box(blue,17,21,66,8,4)
            + layer(ink,"M23 27H77Q70 39 50 36Q30 39 23 27Z")
            + star(gold,50,16,10,5)
            + layer(gold,"M62 82H74V88Q73 93 68 94Q63 93 62 88Z")
        )
    if p in "🎓🌾":
        a += (
            put(obj, 43, 21, 0.58)
            if p == "🎓"
            else dot("BF8239", 44, 24, 43, 7) + box(gold, 20, 4, 48, 20, 10)
        )
    if p in "🚒👷":
        a += (
            layer(shade(c),"M10 26Q14 5 41 4Q64 2 76 14Q82 20 83 27Z")
            + layer(c,"M13 25Q18 3 48 5Q74 5 79 25Z")
            + layer(mix(c,snow,.52),"M19 21Q24 10 37 9Q28 14 26 21Z M55 8Q69 10 74 20L69 19Q63 10 55 8Z")
            + layer(shade(c),"M6 24Q45 20 86 24Q93 27 84 31Q43 35 8 30Q2 28 6 24Z")
            + layer(gold if p == "🚒" else "ED9432","M39 22L40 7Q41 2 46 2Q52 2 53 7L54 22Z")
            + layer(mix(c,snow,.56),"M43 19Q40 3 48 4Q44 6 43 19Z M9 26Q30 22 70 25Q29 24 9 26Z")
        )
    if p=="🚒":
        a+=layer("AF1628","M30 9L45 5L60 9L58 20L45 26L32 20Z")
        a+=layer(gold,"M35 10L45 8L55 10L53 18L45 22L37 18Z")
        obj+=sum((stroke("798BA6",4,(x,26-.215*x),(x+3,36-.215*x)) for x in (34,52,70,86)),[])
        obj+=box(ink,4,36,33,4,2)+dot(snow,23,81,5)+dot(snow,76,81,5)
    if p=="⚖":
        a+=layer(snow,"M33 78L45 82L58 78L53 93H37Z")+box(mist,44,85,2,9)
        obj+=dot(gold,50,10,7)+box("B06538",31,82,38,5,2)
    if p == "🍳":
        a += (
            box(mist, 18, 13, 53, 18, 6)
            + dot(snow, 26, 13, 13)
            + dot(snow, 45, 12, 15, 12)
            + dot(snow, 63, 13, 13)
        )
    if p in "🔬🔧🏭":
        a += (
            box(ink, 15, 34, 59, 20, 8)
            + box(cyan, 19, 37, 23, 14, 5)
            + box(cyan, 46, 37, 23, 14, 5)
        )
    if p in "⚕💼⚖✈":
        a += layer(coral if p == "💼" else ink, "M38 81 H51 L48 86 L51 95 H38 L41 86Z")
    if p == "🎤":
        a += star(coral, 28, 43, 13, 5)
    if p == "🎨":
        a += dot(red, 41, 15, 33, 12) + box(brown, 39, 1, 5, 10, 2)
    if p in "🫅🤴👸":
        a += (
            layer(gold, "M19 26 L13 3 L36 16 L50 1 L65 16 L87 3 L81 26Z")
            + box("DE8433", 19, 24, 62, 5, 2)
            + dot(red, 50, 17, 6)
        )
    if p == "🕵":
        a += (
            layer(brown,"M19 24L24 9Q26 2 34 3Q51 8 65 3Q73 1 76 11L81 24Z")
            + layer("CB8552","M24 17Q26 5 34 6Q46 10 60 8Q42 14 33 11L30 17Z")
            + layer(coal,"M21 15Q52 20 79 15L80 23H20Z")
            + layer("603844","M5 18C23 25 77 24 95 18Q95 29 69 31Q10 36 5 18Z")
            + layer("AC6442","M8 21Q54 28 92 21Q57 33 8 21Z")
            + stroke(ink, 8, (72, 57), (90, 79))
            + dot(coal, 64, 45, 21)
            + dot(sky, 64, 45, 16)
            + dot(ink, 64, 45, 7)
            + dot(snow, 61, 42, 3)
        )
    if p == "💂":
        a = (
            put(a, 50, 60, 0.78)
            + box("364460", 17, 1, 66, 39, 16)
            + layer("607291","M21 25Q18 1 43 5L40 10L63 6L53 14L32 14Z")+box(ink,18,33,64,7,3)+box(gold,47,30,6,9,2)
            + stroke(gold, 3, (20, 42), (33, 68), (50, 74), (67, 68), (80, 42))
        )
    if p == "🥷":
        a += (
            layer("354463", "M15 46 Q50 60 85 46 L76 86 H23Z")+layer("556B8B","M16 48Q50 63 84 47L80 57Q42 69 16 48ZM25 64L61 81L28 74Z")
            + box("405275", 13, 5, 74, 30, 18)+layer("738AA5","M18 18Q32 0 66 10L40 13Z")
            + box(ink, 15, 24, 70, 10, 4)+box("879DB7",36,22,28,12,4)+star(ink,50,28,6)
        )
    if p == "👳":
        a += layer("8B9DB8","M11 32C2 4 38 1 50 2C70 1 99 9 89 33Q80 41 51 35Q21 43 11 32Z")
        a += layer("E3ECF6","M12 30Q6 10 37 5C61 0 94 9 87 30Q63 39 50 32Q27 40 12 30Z")
        a += layer("AFC2D9","M14 14Q35 28 81 30Q45 35 14 14ZM17 32Q55 28 77 10Q66 29 17 32Z M24 8Q49 17 68 7Q52 24 24 8Z")
        a += layer(snow,"M15 14Q22 5 41 6Q30 7 28 11L47 20Q25 16 15 14Z M15 31Q57 22 75 9L81 13Q56 28 15 31Z")
    if p == "👲":
        a += (
            box(red, 18, 5, 64, 22, 18)
            + box(ink, 14, 22, 72, 8, 4)
            + dot(gold, 50, 7, 6)
        )
    if p == "🧕":
        a = (
            box(teal, 8, 2, 84, 95, 40)
            + a
            + layer(
                mint,
                "M14 33 Q16 0 50 5 Q84 0 86 33 Q75 14 50 27 Q24 17 14 33Z M10 44 Q26 80 82 90 L29 94 Q6 85 10 44Z",
            )
        )
    if p == "🤵":
        a += layer("8496B1","M18 77L32 74L46 97L21 84L27 83ZM82 77L68 74L54 97L79 84L73 83Z")+layer(snow,"M31 74H69L54 97H46Z")+layer(ink,"M35 77L50 82L65 77V90L50 86L35 90Z")+dot("616A80",50,84,3)
    if p == "👰":
        a = (
            box(mist, 6, 3, 88, 95, 36)
            + a
            + sum(
                (dot(snow, x, 20 - abs(x - 50) * -0.2, 7) for x in range(24, 78, 13)),
                [],
            )
            + dot(rose, 50, 19, 6)
        )
    if p in "🤰🫄🫃":
        cloth={"🤰":plum,"🫃":blue,"🫄":teal}[p]
        a=put(portrait(gender,ts[0],shirt=cloth),43,32,.65)
        a+=layer(shade(cloth),"M19 54Q17 70 24 90Q58 104 83 85Q95 63 64 54Z")
        a+=layer(cloth,"M20 53Q22 67 25 86Q49 99 80 83C89 62 69 50 52 54Z")
        a+=layer(mix(cloth,snow,.36),"M46 63Q65 49 78 72Q69 60 46 63Z")
        a+=stroke(ts[0],9,(22,63),(32,81),(54,87))+dot(ts[0],57,86,8,5)
        a+=stroke(shade(ts[0]),2,(51,86),(61,85))
    if p in "🤱🍼":
        # The child rests in the crook of the arm. Keep both faces clear.
        a=put(portrait(gender,ts[0],mood="smile",shirt=c),49,40,.75,-6)
        a+=layer(c,"M18 60Q31 54 46 68Q60 57 78 59L88 91Q45 101 10 92Z")
        a+=layer("8DBED6","M5 74C5 42 39 48 53 73Q76 86 55 96Q13 102 5 74Z")
        a+=layer("E6F8FD","M6 75Q5 50 21 51L46 66L60 84L51 94Q22 94 6 75Z")
        a+=put(portrait("👶",ts[0],mood="sleep" if p=="🤱" else "smile")[2:-3],27,69,.41, -32)
        a+=layer("88C8D6","M8 80Q30 94 45 70L56 80L40 95L18 90Z")
        a+=stroke(ts[0],8,(12,79),(25,90),(44,92))+dot(ts[0],47,91,6,4)
        if p=="🍼":
            a+=put(obj,63,73,.38,78)+dot(ts[0],78,81,7,5)
        else:
            a+=stroke(ts[0],9,(81,73),(73,86),(56,88))+dot(ts[0],54,87,6,5)
        return a
    if not obj and p not in "👮🫅🤴👸🕵💂🥷👷👳👲🧕🤵👰🤰🫄🫃🤱":
        return []
    if obj and p != "🎓":
        if p in "⚖✈🚒🍳":
            a+=put(obj,77,76,.425)
        else:
            a+=put(obj,73,73,.53)
    return a


def symbols(k, sub):
    for series, sq in [("🔴🟠🟡🟢🔵🟣🟤⚫⚪", False), ("🟥🟧🟨🟩🟦🟪🟫⬛⬜", True)]:
        if k in series:
            c = [red, "FF8826", gold, mint, blue, plum, brown, ink, mist][
                series.index(k)
            ]
            return tile(c) if sq else orb(c)
    if k in "◼◻◾◽▪▫":
        return put(
            tile(ink if k in "◼◾▪" else mist),
            s=[0.77, 0.57, 0.35]["◼◻◾◽▪▫".index(k) // 2],
        )
    if k in "🔶🔷🔸🔹":
        return put(
            tile(blue if k in "🔷🔹" else "FF8826"),
            s=0.42 if k in "🔸🔹" else 0.74,
            angle=45,
        )
    if k in "🔺🔻":
        return put(layer(red, "M50 13 L94 87 H6Z"), angle=180 if k == "🔻" else 0)
    if k == "💠":
        return put(tile(sky), s=0.74, angle=45) + dot(snow, 50, 50, 10)
    if k == "🔘":
        return orb(mist) + dot(ink, 50, 50, 23)
    if k in "🔳🔲":
        return tile(mist if k == "🔲" else ink) + box(
            ink if k == "🔲" else mist, 25, 25, 50, 50, 9
        )
    if k in "❤🩷🧡💛💚💙🩵💜🤎🖤🩶🤍":
        return heart(
            [
                red,
                rose,
                "FF802C",
                gold,
                mint,
                blue,
                "86DBFF",
                plum,
                brown,
                ink,
                "989DAC",
                mist,
            ]["❤🩷🧡💛💚💙🩵💜🤎🖤🩶🤍".index(k)]
        )
    if k == "💖":
        return heart() + star("FFFDD8", 22, 28, 17) + star(gold, 75, 53, 14)
    if k == "💝":
        return (
            heart()
            + box(gold, 7, 36, 86, 13, 4)
            + box(gold, 44, 15, 12, 70, 6)
            + dot("FF9E25", 50, 41, 12)
        )
    if k == "💔":
        return layer(
            red,
            "M42 20 Q12 -6 5 31 Q0 53 42 88 L38 59 L52 50 L36 37Z M54 20 Q83 -6 94 27 Q102 54 54 89 L50 65 L67 51 L50 35Z",
        )
    if k == "💟":
        return tile(plum) + put(heart(snow), s=0.73)
    if k == "❣":
        return put(heart(), 50, 35, 0.72) + dot(red, 50, 83, 12)
    if k == "💗":
        return heart(rose) + put(heart("FFBED6"), s=0.75) + put(heart(red), s=0.5)
    if k in "💕💞":
        return (
            put(heart(), 30, 65, 0.63, -15)
            + put(heart(rose), 72, 30, 0.55, 13)
            + (
                layer(
                    plum, "M9 49 Q3 9 44 7 Q15 18 9 49 M90 54 Q99 87 55 95 Q81 85 90 54"
                )
                if k == "💞"
                else []
            )
        )
    if k == "💓":
        return (
            put(heart(), 50, 57, 0.83)
            + stroke(rose, 5, (15, 26), (8, 15))
            + stroke(rose, 5, (85, 26), (92, 15))
            + stroke(rose, 5, (50, 16), (50, 4))
        )
    if k == "💘":
        return (
            put(heart(), s=0.8)
            + stroke(gold, 7, (8, 90), (86, 14))
            + layer(gold, "M70 10 L97 3 L89 29Z")
        )
    if k == "💌":
        return (
            box(mist, 4, 19, 92, 65, 8)
            + layer(snow, "M5 22 L50 61 L95 22Z")
            + put(heart(), 50, 53, 0.42)
        )
    if k == "❤‍🩹":
        return heart() + put(
            box("FFD29C", 15, 40, 70, 22, 10) + box("D28954", 40, 40, 20, 22, 4),
            angle=-35,
        )
    if k == "❤‍🔥":
        return layer(
            "FC8823", "M13 57 L5 21 L33 32 L52 0 L58 26 L87 9 L94 54 L51 94Z"
        ) + put(heart(), 50, 61, 0.77)
    if k in "⬆↗➡↘⬇↙⬅↖":
        return tile(blue) + put(
            stroke(snow, 10, (50, 22), (50, 76))
            + stroke(snow, 10, (26, 46), (50, 22), (74, 46)),
            angle="⬆↗➡↘⬇↙⬅↖".index(k) * 45,
        )
    if k in "♀♂":
        return (
            dot(plum, 43, 43, 34)
            + dot("F5E9FF", 43, 43, 23)
            + (
                stroke(plum, 9, (43, 75), (43, 94))
                + stroke(plum, 8, (26, 85), (60, 85))
                if k == "♀"
                else stroke(plum, 9, (66, 20), (85, 6))
                + stroke(plum, 9, (65, 6), (87, 6), (87, 29))
            )
        )
    if k in "✅☑✔":
        return (tile(mint if k == "✅" else blue) if k != "✔" else []) + stroke(
            ink if k == "✔" else snow, 11, (23, 48), (43, 70), (78, 30)
        )
    if k in "❌❎✖➕➖➗🟰":
        c = red if k == "❌" else snow if k == "❎" else ink
        a = stroke(c, 14, (15, 50), (85, 50))
        if k == "🟰":
            return stroke(c, 14, (15, 35), (85, 35)) + stroke(c, 14, (15, 65), (85, 65))
        if k == "➗":
            return a + dot(c, 50, 18, 10) + dot(c, 50, 82, 10)
        if k == "➖":
            return a
        return (tile(mint) if k == "❎" else []) + put(
            a + stroke(c, 14, (50, 15), (50, 85)), angle=0 if k == "➕" else 45
        )
    if 0x1F550 <= ord(k[0]) <= 0x1F567:
        n = ord(k[0]) - 0x1F550
        a = dot("425570",50,50,46)+dot("869AB1",50,49,43)+dot("BCD0DF",50,49,40)+dot("F1F6FC",50,50,37)
        for i in range(12):
            a += put(box("435779", 47.6, 14, 4.8, 8 if i%3==0 else 5, 2), angle=30 * i)
        return (
            a
            + put(
                stroke(ink, 8.5, (50, 50), (50, 30)),
                angle=30 * (n % 12 + 1) + 15 * (n // 12),
            )
            + put(stroke("0D778E", 5, (50, 50), (50, 21)), angle=180 * (n // 12))
            + dot(coral, 50, 50, 5)
        )
    return []


def draw(e, sub):
    from revision2 import revise
    from revision3 import revise as r3
    from revision4 import revise as r4
    from revision5 import revise as r5
    from revision18 import revise as finish
    return finish(e,r5(e,r4(e,r3(e,revise(e, baseline(e,sub))))))

def baseline(e, sub):
    from edition999 import artworks as current
    if e.replace("\ufe0f","") in current:return current[e.replace("\ufe0f","")][:]
    from edition998 import artworks
    if e.replace("\ufe0f","") in artworks:return artworks[e.replace("\ufe0f","")][:]
    from signature import render

    return render(e.replace("\ufe0f", ""), sub, original)


def original(e, sub):
    k = e.replace("\ufe0f", "")
    from scene import draw_new, fit
    from details import expression

    if part := draw_new(k, sub):
        return fit(part)
    if revised := expression(k):
        return revised
    if sub.startswith("face-") or sub == "cat-face":
        return face(k) or emotion(k)
    if sub in (
        "person",
        "person-gesture",
        "family",
        "person-symbol",
        "skin-tone",
        "hair-style",
    ):
        return people(k, sub) or body(k)
    if sub == "person-role":
        return role(k)
    if k == "👪":
        return people(k, "family")
    if sub in ("person-activity", "person-sport", "person-fantasy", "person-resting"):
        return avatar(k, sub)
    return (
        object_art(k)
        or symbols(k, sub)
        or extras(k)
        or hands(k)
        or accessory(k)
        or emotion(k)
        or body(k)
        or new18(k)
    )


def extras(k):
    if k == "🩹":
        return put(
            box("FFD29C", 7, 32, 86, 36, 16)
            + box("D28954", 34, 35, 32, 30, 4)
            + dot(brown, 21, 50, 3)
            + dot(brown, 79, 50, 3),
            angle=-41,
        )
    if k == "💋":
        return (
            layer(red, "M3 47 Q32 17 50 31 Q66 17 97 47 Q52 99 3 47Z")
            + layer(mouth, "M9 47 Q44 43 50 48 Q74 43 91 47 Q48 65 9 47Z")
            + stroke(rose, 4, (35, 63), (48, 66))
        )
    if k in ("↔", "↕"):
        return tile(blue) + put(
            stroke(snow, 8, (18, 50), (82, 50))
            + stroke(snow, 8, (34, 32), (17, 50), (34, 68))
            + stroke(snow, 8, (66, 32), (83, 50), (66, 68)),
            angle=90 if k == "↕" else 0,
        )
    if k == "🔥":
        return (
            layer(
                coral,
                "M47 98 Q-4 93 11 37 L25 51 Q42 30 39 2 Q65 11 70 42 L82 24 Q111 91 47 98Z",
            )
            + layer("FF9E23", "M49 95 Q13 90 23 55 L34 66 Q55 48 53 24 Q90 84 49 95Z")
            + layer("FFE772", "M50 95 Q29 89 49 61 Q72 85 50 95Z")
        )
    if k == "🌫":
        return sum(
            (
                box(c, x, y, w, 11, 5)
                for c, x, y, w in [
                    (mist, 6, 16, 75),
                    ("B4B8C6", 19, 35, 78),
                    (mist, 3, 54, 78),
                    ("B4B8C6", 15, 73, 73),
                ]
            ),
            [],
        )
    if k == "💨":
        return (
            layer(
                "93CBE3",
                "M10 12 Q23 24 50 26 C93 -6 109 68 80 66 Q63 105 30 71 L4 87 L29 56 L3 47 L29 39Z",
            )
            + dot("D8F6F7", 65, 41, 20)
            + dot("D8F6F7", 50, 57, 18)
        )
    t = [skins[tones.index(c) + 1] for c in k if c in tones] or [gold]
    if k[0] == "🤝" or ("🫱" in k and "🫲" in k):
        a, b = t[0], t[-1]
        return (
            layer(shade(a), "M3 27 L24 14 L41 28 L63 23 L93 64 L62 90 L24 66 L3 71Z")
            + layer(a, "M3 27 L24 14 L44 27 L78 61 L62 85 L24 61 L3 68Z")
            + layer(
                shade(b),
                "M96 26 L79 15 L61 24 L46 24 L26 45 Q24 59 42 54 L54 46 L79 68 L96 55Z",
            )
            + layer(
                b,
                "M96 23 L79 13 L61 20 L46 20 L26 42 Q24 55 42 50 L54 42 L79 64 L96 51Z",
            )
            + sum(
                (
                    stroke(b, 10, (x, y), (x - 7, y + 9))
                    for x, y in [(26, 57), (36, 65), (46, 73)]
                ),
                [],
            )
            + sum(
                (
                    stroke(shade(a), 3, (x, y), (x + 14, y + 11))
                    for x, y in [(57, 56), (52, 65), (46, 74)]
                ),
                [],
            )
        )
    return []


def hands(k):
    from handforms import gesture as modern,pack
    if k and all(t in tones for t in k[1:]) and (a:=modern(k)):return pack(a)
    t = [skins[tones.index(c) + 1] for c in k if c in tones] or [gold]
    c = t[0]
    b = shade(c)
    l = mix(c, snow, 0.36)
    p = k[0]
    if p in "🫱🫲🫳🫴🫷🫸":
        a = box(b, 7, 40, 52, 34, 8) + box(c, 7, 38, 53, 32, 8)
        for i, x in enumerate([85, 94, 91, 78]):
            a += stroke(b, 12, (45, 39 + i * 11), (x, 39 + i * 11)) + stroke(
                c, 10, (45, 37 + i * 11), (x, 37 + i * 11)
            )
        a += stroke(c, 15, (23, 46), (44, 20), (64, 19)) + stroke(
            l, 4, (27, 37), (43, 21)
        )
        if p in "🫷🫸":
            return put(a, 50, 50, 0.96, -80, p == "🫸")
        if p in "🫳🫴":
            return put(a, 50, 50, 0.92, 25 if p == "🫳" else -25, p == "🫴")
        return put(a, mirror=p == "🫲")
    from details import gesture

    return gesture(k)


def avatar(k, sub):
    a=_avatar(k,sub)
    if k[0] in "🏋🤸🤹🤾⛹🤺🏇":
        from athletics import finish
        c=next((skins[tones.index(t)+1] for t in k if t in tones),gold)
        return finish(k[0],a,c,plum if '♀' in k else blue if '♂' in k else teal)
    return a

def _avatar(k, sub):
    toneset = [skins[tones.index(c) + 1] for c in k if c in tones]
    c = toneset[0] if toneset else gold
    m = "".join(i for i in k if i not in tones)
    p = m[0]
    gender = (
        "👩"
        if "♀" in m or p in "👩💃🤶"
        else "👨"
        if "♂" in m or p in "👨🕺🎅"
        else "🧑"
    )
    style = {"👩": plum, "👨": blue, "🧑": teal}[gender]
    if "🐰" in m or "🫯" in m:
        sign = {"👨": "‍♂", "👩": "‍♀", "🧑": ""}[gender]
        base = "👯" if "🐰" in m else "🤼"
        a, b = [avatar(base + c + sign, sub) for c in k if c in tones]
        assert len(a) == len(b) and len(a) % 2 == 0
        return a[: len(a) // 2] + b[len(b) // 2 :]
    if sub == "person-fantasy":
        if "🎄" in m:
            p = "🎅"
        if p == "🧟":
            c = "86BE93"
        if p == "🧞":
            c = sky
        if p == "🫈":
            c = "B67854"
        if p == "🧌":
            c = "A7BD52"
        a = portrait(gender, c, "🦳" if p in "🎅🤶🧙" else "", shirt=style)
        if p == "👼":
            return (
                put(portrait("👶", c), 50, 55, 0.8)
                + dot(cyan, 50, 13, 35, 10)
                + dot("EEFBFB", 50, 13, 28, 5)
                + layer(
                    snow,
                    "M8 84 Q-5 72 3 48 L28 70 L20 88Z M92 84 Q105 72 97 48 L72 70 L80 88Z",
                )
            )
        if p in "🎅🤶":
            from signature import paths, mirror
            a=put(portrait(gender,c,"🦳",shirt=red),48,54,.90)
            a+=paths("""
9E1534 M9 31Q26 -7 66 8Q79 10 95 33L76 30H15Z
F93047 M13 27Q37 -9 76 16L90 30L68 20L71 28Z
FF8082 M22 21Q33 7 59 11Q43 10 31 22Z
""")
            a+=box("BBC9E0",8,22,73,14,7)+box(snow,8,21,73,12,6)+dot("BDCAE0",89,33,10)+dot(snow,88,31,9)
            if "🎄" in m:
                a+=layer("DFEAEF","M11 89L22 77Q48 99 72 77L85 89Q50 102 11 89Z")
                a+=dot(gold,47,91,4)+dot("006648",60,26,6,3)+dot(red,66,28,3.8)
            elif p=="🤶":
                a+=mirror(layer("B4C4D8","M17 33Q4 54 19 70Q10 77 17 85L27 78Q20 65 20 52Z"))
                for x in (34,62):
                    a+=dot("905139",x,52,11)+dot("FFF1C6",x,52,9)+dot(coal,x,51,4,5)+dot(snow,x-1,49,1.8)
                a+=box("975039",44,50,8,3,1)+dot("FF8F80",27,64,5,3)+dot("FF8F80",68,64,5,3)
                a+=layer(snow,"M20 78L48 88L77 78L67 93H31Z")+dot("178664",48,88,6)
            else:
                a+=paths("""
AAB7D5 M11 49Q17 62 35 62L60 62Q78 61 84 47L83 75L76 72C75 94 61 94 48 98Q16 91 18 74L12 78Z
F6FAFF M12 49Q18 61 33 63L65 62Q78 59 83 48L81 71L75 66Q74 86 59 90L61 84L48 95Q25 89 21 68L16 73Z
942545 M36 70Q48 65 60 70Q47 85 36 70Z
BDCBE0 M18 67Q40 52 48 60Q55 52 78 67Q66 77 48 67Q30 77 18 67Z
FFFFFF M16 66Q40 50 48 58Q57 50 80 66Q62 74 48 65Q30 73 16 66Z
""")+dot(mix(c,coral,.49),48,59,8,6)
            return a
        if p in "🦸🦹":
            a += (
                layer(
                    red if p == "🦸" else ink,
                    "M16 32 L50 39 L84 32 L79 54 L51 50 L21 54Z",
                )
                + dot(snow, 35, 44, 9, 4)
                + dot(snow, 65, 44, 9, 4)
                + dot(coal, 35, 44, 4)
                + dot(coal, 65, 44, 4)
            )
            return a + (
                star(gold, 50, 86, 12, 5)
                if p == "🦸"
                else layer(ink, "M18 27 L6 2 L41 19 L59 19 L94 2 L82 27Z")
            )
        if p == "🧙":
            return (
                put(a, 51, 60, 0.75)
                + layer(plum, "M8 35 L27 23 L40 2 L66 4 L53 11 L75 24 L96 35Z")
                + star(gold, 44, 19, 9)
                + stroke(brown, 6, (18, 94), (11, 50))
                + star(cyan, 11, 47, 10)
                + dot(snow,11,47,3)
                + layer(plum,"M14 82L33 88L41 95L19 96Z")
                + box(shade(c),6,73,21,16,7)+box(c,6,72,20,14,6)
                + stroke(shade(c),1.6,(7,78),(17,78))
                + stroke(shade(c),1.6,(8,82),(16,82))
                + dot(c,22,75,5,4)
                + layer("492087","M22 28Q51 22 78 28L89 33H13Z")
                + star(snow,32,21,3.8)
            )
        if p in "🧚🧜🧛":
            from relievo import wings
            return wings(p,a)
        if p == "🧝":
            return (
                a
                + layer(c, "M23 56 L0 22 L25 36Z M77 56 L100 22 L75 36Z")
                + box(mint, 17, 22, 66, 8, 4)
                + star(gold, 50, 26, 10)
            )
        if p == "🧞":
            return (
                put(a, 53, 35, 0.65)
                + layer(c, "M30 64 H73 Q64 77 28 81 L48 91 Q-8 83 30 64Z")
                + box(gold, 36, 87, 51, 10, 5)
                + dot(gold, 59, 84, 20, 6)
            )
        if p == "🧟":
            return (
                a
                + stroke(brown, 3, (29, 30), (44, 22))
                + stroke(brown, 2, (32, 24), (36, 31))
                + dot(mist, 65, 44, 9)
                + dot(red, 65, 44, 3)
                + stroke(coal, 6, (41, 64), (59, 64))
            )
        if p == "🧌":
            return (
                a
                + layer(mist, "M35 69 L29 56 L45 69 M65 69 L71 56 L55 69")
                + dot("7F9435", 50, 53, 13, 10)
            )
        if p == "🫈":
            return (
                box(brown, 6, 2, 88, 96, 34)
                + put(a, 50, 52, 0.76)
                + layer(
                    brown,
                    "M14 49 L29 64 L37 58 L51 72 L66 57 L76 63 L91 47 L75 88 L48 97 L28 88Z",
                )
            )
    if m[-1] in "🦯🦼🦽🩰":
        p = m[-1]
    if "🦯" in m:
        p = "🦯"
    if "🦼" in m:
        p = "🦼"
    if "🦽" in m:
        p = "🦽"

    def head(x, y, scale=0.35):
        from repairs import miniature
        return put(miniature(gender,c),x,y,scale)

    if p in '🏊🚣🏄🤽':
        from athletics import water
        return water(p,c,style,head)
    if p in "💆💇🧖":
        a = put(portrait(gender, c, shirt=style), 50, 55, 0.88)
        if p == "💆":
            a=put(portrait(gender,c,mood="relax",shirt=style),50,59,.86)
            hand=layer(shade(c),"M4 23Q1 13 12 7Q21 -1 32 6C40 11 46 18 47 24Q48 29 43 29Q44 35 38 35Q37 42 31 39Q27 45 21 41L14 34C17 43 8 47 7 39Z")
            hand+=layer(c,"M6 22Q4 14 15 7Q24 1 33 10Q42 17 45 24Q45 29 40 25L30 16L40 29Q43 34 36 32L24 21L35 34Q36 39 31 37L18 26L28 38Q28 42 23 40L11 29Q15 38 10 40Z")
            hand+=layer(mix(c,snow,.46),"M8 23C6 13 21 1 29 9Q19 7 8 23Z M19 15Q24 9 28 14Q24 13 19 15Z M12 22Q16 17 20 20Q17 19 12 22Z")
            return a + hand + put(hand,mirror=True)
        if p == "💇":
            return (
                a
                + layer("697C9E","M59 16L69 22L95 77L89 80Z M97 15L94 30L70 79L65 75Z")
                + stroke("868DA0", 5, (93, 20), (68, 78))
                + dot(ink,79,51,5)+dot(snow,79,51,2)
                + dot(red, 68, 78, 8)
                + dot(red, 91, 78, 8)
                + dot(snow, 68, 78, 4)
                + dot(snow, 91, 78, 4)
            )
        from repairs import sauna
        return sauna(gender,c,style)

    def limb(*pts, leg=False):
        paint = "526587" if leg else c
        x, y = pts[-1]
        a = stroke(paint, 9 if leg else 7.8, *pts) + stroke(
            paint, 11 if leg else 9, *pts[:2]
        )
        if leg:
            if p=="🤸": return a
            sign = -1 if x <= pts[0][0] or p in "🚶🦯" else 1
            a += dot(paint, x + sign * 2.7, y, 7.8, 4.4)
        else:
            a += dot(paint, x, y, 4.9, 5.3) + dot(
                paint, x + (-4 if x < 50 else 4), y - 2, 2.4
            )
        return a

    def figure(x, y, arms, legs, tilt=0):
        s = (x, y + 19)
        hip = (x - tilt, y + 38)
        return (
            limb(hip, *legs[0], leg=True)
            + limb(hip, *legs[1], leg=True)
            + limb(s, *arms[0])
            + limb(s, *arms[1])
            + stroke(style, 21, s, hip)
            + sum(
                (
                    stroke(
                        style,
                        12,
                        s,
                        tuple(
                            start * 0.64 + stop * 0.36 for start, stop in zip(s, arm[0])
                        ),
                    )
                    for arm in arms
                ),
                [],
            )
            + layer(
                mix(style, snow, 0.36),
                f"M{x - 8} {y + 19}l7 4l9 -5q-5 15 -16 1Z M{x - 7} {y + 24}l{-tilt} 13l4 2Z",
            )
            + head(x, y, 0.39)
        )

    def wheel(x, y, r):
        return (
            dot(ink, x, y, r)
            + dot(mist, x, y, r - 4)
            + sum(
                (
                    put(
                        stroke("697990", 1.9, (50, 50 - r + 4), (50, 50 + r - 4)),
                        x,
                        y,
                        1,
                        angle,
                    )
                    for angle in [0, 45, 90, 135]
                ),
                [],
            )
            + dot("697990", x, y, r * 0.27)
            + dot(snow, x - 1, y - 1, r * 0.105)
        )

    if p in "🚶🏃🧍🧎🦯":
        if p in "🚶🏃🦯":
            from optics import stride
            a=stride(p,style,c,head)
        else:
            from motion import posture
            a=posture(p,c,style,head)
        return put(a, mirror="➡" in m)
    if p in "🦼🦽":
        a = figure(
            58,
            21,
            [[(28, 52)], [(62,47),(52,56)]] if p=="🦽" else [[(28,52)],[(45,53)]],
            [[(28, 59), (20, 81)], [(31, 60), (27, 81)]],
        )
        a += stroke(ink,5,(79,35),(70,35),(70,72),(25,72),(25,84),(10,84))
        a += stroke(teal,7,(68,42),(68,70),(32,70))+wheel(28,85,11)
        if p == "🦼":
            a += (
                box("606F80", 38, 67, 48, 20, 4)
                + wheel(72, 81, 15)
                + stroke(ink, 5, (29, 63), (26, 48))
                + dot(coral, 26, 48, 5)
            )
        else:
            a += wheel(67, 72, 25)+stroke(c,7,(62,46),(53,54))+dot(c,53,54,4.6)
        return put(a, mirror="➡" in m)
    if p == "🩰":
        return (
            figure(
                50,
                20,
                [[(27, 20), (47, 7)], [(73, 20), (53, 7)]],
                [[(50, 92)], [(79, 54), (58, 74)]],
            )
            + layer(rose, "M39 48 H61 L88 66 H12Z")
            + dot(rose, 50, 94, 7, 5)
        )
    if p in "💃🕺":
        from motion import dance
        return dance(p,c,style,head)
    if p == "🕴":
        return (
            dot("8A90A3", 50, 94, 24, 4)
            + put(avatar(k.replace("🕴", "🧍"), "person-activity"), 50, 44, 0.82)
            + box("495878", 35, 3, 30, 10, 3)
            + box("6B7A98", 28, 10, 44, 4, 2)
        )
    if p == "👯":
        a = figure(
            50,
            29,
            [[(30, 55), (20, 38)], [(78, 42)]],
            [[(37, 91)], [(74, 69), (65, 82)]],
        )
        a += layer("5C6187", "M37 18C23 -2 41 -5 47 17L54 17C62 -6 79 -1 64 19L59 24H40Z")
        a += layer(rose, "M40 17Q30 2 38 6L45 17Z M57 17Q66 1 66 8L61 17Z")
        a += layer(
            "405370", "M37 59L62 59L69 70Q50 77 30 70Z M38 46L50 49L62 46L61 55L50 51L39 55Z"
        )
        a += dot(red, 50, 50, 3.8) + box(rose, 39, 58, 22, 4, 2)
        a += layer(mist, "M33 87H44V92H31Z M59 79L65 75L72 81L68 85Z")
        return put(a, 25, 51, 0.8) + put(a, 75, 51, 0.8, mirror=True)
    if p in '🧗🏌🤼⛷🏂':
        from athletics import climber,golf,wrestling,blades
        if p=='🧗':return climber(c,style,head)
        if p=='🏌':return golf(c,style,head)
        if p=='🤼':return wrestling(c,head)
        return blades(p,style,c,head,figure)
    if p == "🧘":
        from athletics import lotus
        return lotus(c,style,head)
    if p == "🛀":
        bubbles = [(12,49,6),(26,51,9),(43,47,7),(55,51,10),(73,49,9),(85,48,7),(61,31,9),(83,14,6)]
        return (put(portrait("🧑",c,mood="relax"),31,39,.63)
                + box(teal,19,83,12,10,4)+box(teal,69,83,12,10,4)
                + layer("4274AE","M6 57H94Q90 89 73 89H27Q10 89 6 57Z")
                + layer("8BDAF3","M9 58H91Q87 85 70 85H28Q14 85 9 58Z")
                + layer("E7FAFF","M17 65H23Q24 77 37 81Q19 81 17 65Z")
                + sum((dot("51B7DB",x,y,r) for x,y,r in bubbles),[])
                + sum((dot("C4F5FF",x,y,r-1.6) for x,y,r in bubbles),[])
                + sum((dot(snow,x-1.8,y-2,r*.31) for x,y,r in bubbles),[])
                + box("4B9ABC",2,54,96,10,5)+box("E7FCFF",2,52,96,9,4))
    if p == "🛌":
        return (box(brown,4,27,9,61,4)+box(brown,8,72,86,10,4)+box(brown,87,56,9,32,4)
                + box("B2C7E4",13,55,76,19,5)+box(snow,13,48,39,20,7)
                + put(portrait(gender,c,mood="sleep")[2:],32,46,.45,-38)
                + layer("21529C","M36 67Q39 35 62 41L82 47Q95 52 93 76H40Q34 75 36 67Z")
                + layer(blue,"M36 64Q41 34 62 40L80 46Q93 51 93 72H36Z")
                + layer("9DE4FF","M36 72Q34 42 54 39L65 41Q48 46 49 72Z M64 48Q83 48 88 62Q78 52 64 48Z")
                + layer(teal,"M46 23H60L52 33H61V36H45L53 26H46Z M66 6H86L73 21H86V25H65L77 10H66Z"))
    if p in "🚴🚵":
        # Both wheels share a contact plane. Knees turn about the crank, not the rear axle.
        from optics import wheel as spoked
        a = spoked(22,73,20)+spoked(78,73,20)
        a += stroke("465472",4,(34,41),(22,73))+stroke("465472",4,(63,42),(54,72))
        a += stroke(coral,4,(30,50),(61,48),(78,73),(54,72),(30,50))
        a += stroke(ink,4,(57,44),(68,44))+stroke(ink,4,(34,41),(22,39),(19,46))
        a += dot(ink,54,72,6)+stroke('777D9A',3,(47,80),(61,64))
        a += stroke('465472',7,(61,42),(53,53),(61,64))
        a += stroke(ink,9,(60,42),(39,55),(47,79))+stroke(style,6,(49,80),(40,80))
        a += stroke(style,18,(38,31),(60,40))
        a += layer(mist,"M38 24L61 33L63 36L40 28Z M43 76H50V80H43Z")
        a += stroke(c,7,(41,32),(36,43),(23,40))+dot(c,22,40,4.2)
        a += head(30,18,.38)
        a += layer(red,"M13 16Q17 0 34 1Q49 3 49 14L30 12Z")+layer(mist,"M18 11Q28 2 37 5L29 6Z M39 6L46 11H43Z")
        a+=stroke(ink,5,(15,18),(44,17))+box("47CED1",18,16,10,5,2)+box("47CED1",31,15,10,5,2)
        a+=layer(ink,"M26 5L33 4L26 9L22 10Z M39 5L43 7L35 11Z")+box(mist,44,74,7,4,1)+dot("788EAE",54,72,3)
        if p=="🚵":
            a=put(a,50,45,.90,-15)
            a+=layer("804939","M2 96L13 90L82 71L98 70V98H2Z")
            a+=layer("D69359","M4 96L97 67V74L79 79L65 77L38 89L19 93Z M60 93L72 84L83 93Z")
        return a
    if p in "🏋🤸🤹🤾⛹":
        if p == "🏋":
            return (
                figure(50, 39, [[(27,39),(23,16)], [(73,39),(77,16)]], [[(32,77),(28,93)], [(68,77),(72,93)]])
                + stroke("687689", 5, (4,16), (96,16))
                + box(ink, 7, 1, 11, 31, 3) + box(ink, 82, 1, 11, 31, 3)
                + box(red, 8, 3, 5, 27, 2) + box(red, 87, 3, 5, 27, 2)
                + sum((box(shade(c),x-6,9,12,12,4)+box(c,x-5,10,10,10,3)+layer(shade(c),f"M{x-2} 11v6l1 -4Z M{x+1} 11v6l1 -4Z") for x in (23,77)),[])
                + box(ink,40,67,20,6,3)
            )
        if p == "🤸":
            a=[]
            
            a+=stroke(c,6,(11,93),(20,93))+stroke(c,6,(77,93),(86,93))
            # Flip a conventional figure, then keep the palms on the ground.
            return put(figure(50,27,[[(76,31),(82,8)],[(26,32),(19,8)]],
                              [[(18,85),(10,86)],[(72,84),(86,90)]]),angle=180)+a
        if p=="🤹":
            a=figure(50,40,[[(22,61),(12,44)],[(77,59),(88,44)]],
                     [[(34,90)],[(66,90)]])
            for x,y,col in [(17,25,coral),(46,12,blue),(81,22,gold)]:
                a+=dot(col,x,y,10)+dot(snow,x-3,y-4,2.6,1.8)
            return a+layer("7FA7CA","M5 24Q4 14 17 10Q7 17 5 24Z M60 8Q66 13 61 24Q63 16 60 8Z M86 10Q97 12 96 24Q94 14 86 10Z")
        if p=="⛹":
            a=figure(47,20,[[(24,34),(14,44)],[(75,40),(89,31)]],
                       [[(40,66),(29,89)],[(75,72),(84,89)]],-10)
            a+=layer(style,"M47 54L66 52L77 66L69 74L55 65L45 75L34 68Z M25 85L35 88V95H14L16 91Z M80 87L90 85L97 94H80Z")
            a+=layer(mist,"M15 92H35V95H14Z M80 92H97V95H80Z ")
            a+=dot('EF8935',16,64,14)+stroke(brown,2.5,(3,60),(29,68))
            a+=layer(brown,"M20 51Q16 62 13 78L10 76Q12 62 17 50Z M8 53Q14 64 3 69Q9 63 6 54Z M28 58Q18 65 23 76Q15 67 26 55Z")
            return a+dot("FFD287",12,55,3,1.5)
        if p=="🤾":
            a=figure(44,23,[[(25,44),(9,34)],[(77,41),(80,24)]], [[(29,63),(18,88)],[(68,86),(86,71)]],-7)
            a+=layer(style,"M41 54L59 53L67 70L56 75L49 65L35 73L26 61Z M13 82L23 86L22 94H3L5 90Z M81 68L90 64L96 78L90 82Z")
            a+=layer(mist,"M4 92H22V95H3Z M89 64L92 63L98 77L95 79Z")
        else:
            a=[]
        a += dot(gold, 80, 12, 11)
        a += layer("C36C27","M69 13Q81 11 82 2Q85 14 69 16Z M75 22Q82 15 90 14Q81 20 80 23Z")
        a += dot("FFF6CB",76,7,2.7,1.8)
        return a
    if p == "🤺":
        a=stroke("B4C4D8",11,(64,55),(40,68),(33,89))+stroke("B4C4D8",11,(64,55),(92,88))
        a+=stroke(mist,8,(64,54),(40,67),(33,88))+stroke(mist,8,(64,54),(92,87))
        a+=stroke("B4C4D8",10,(54,39),(26,45))+stroke("B4C4D8",9,(58,38),(77,30),(85,15))
        a+=stroke(mist,6,(54,38),(26,44))+stroke(mist,5,(58,37),(77,29),(85,14))
        a+=stroke("A0B1C8",23,(53,39),(63,56))+stroke(mist,19,(53,39),(63,55))
        a+=layer(blue,"M50 54L68 44L70 48L52 58Z M29 84H37V94H18Q18 89 29 84Z M87 85L94 82L99 92L90 95Z")
        a+=stroke("65728E",2.5,(24,44),(2,9))+dot(ink,48,22,16)+dot("55677A",44,21,11,13)
        a+=layer(mist,"M35 21Q37 10 46 11Q39 15 35 21Z")+dot(ink,27,45,6)+dot("8899B5",22,41,7)+dot(mist,20,39,4)
        return a
    if p == "🏇":
        return (
            layer(
                coal,
                "M78 53Q94 47 98 72L92 67L96 78L79 63Z M34 53Q30 29 18 31L23 24L28 32Q39 34 46 51Z",
            )
            + stroke(coal, 7, (41, 60), (34, 80), (42, 90))
            + stroke(coal, 7, (68, 60), (84, 74), (76, 87))
            + stroke(brown, 8, (33, 58), (19, 64), (9, 81))
            + stroke(brown, 8, (70, 61), (77, 71), (92, 81))
            + layer(
                brown,
                "M7 43L17 32L17 23L24 33Q31 34 36 51L75 48Q94 51 84 66Q66 76 41 70L27 66L19 47Q2 61 7 43Z",
            )
            + layer("D38950", "M23 39L33 58L48 60Q35 65 29 61Z M63 54Q77 46 84 57Z")
            + box(ink, 40, 47, 30, 14, 5)
            + box(red, 42, 49, 26, 10, 4)
            + stroke(ink, 7, (61, 48), (46, 56), (59, 67))
            + stroke(style, 18, (48, 34), (59, 46))
            + stroke(c, 6, (47, 35), (42, 44), (33, 44))
            + stroke(ink, 2, (9, 44), (16, 50), (35, 44))
            + head(46, 20, 0.38)
            + layer(red, "M29 17Q32 0 46 1Q61 2 62 17Z")
            + box(ink, 24, 14, 36, 4, 2)
            + dot(ink, 18, 39, 3)
            + dot(snow, 17, 38, 1)
            + dot(ink, 10, 47, 1.8)
            + layer(ink,"M5 78L14 81L10 88L2 85Z M38 88L44 85L50 90L42 95Z M74 83L81 86L76 93L68 90Z M88 78L96 77L98 86L90 87Z")
            + layer(mist,"M37 9Q41 3 50 5L44 8Z M14 35L16 41L10 43Z M50 36L55 33L60 39L55 42Z")
        )
    return []


def accessory(k):
    if k == "🦯":
        return (
            stroke(ink, 10, (25, 14), (33, 29))
            + stroke("B4B8C6", 7, (33, 29), (73, 94))
            + stroke(red, 7, (59, 72), (73, 94))
            + dot(ink, 73, 94, 5)
        )
    if k == "🩰":
        b = (
            stroke(rose, 4, (34, 4), (67, 38), (33, 73))
            + stroke(rose, 4, (67, 4), (34, 38), (67, 73))
            + box(red, 30, 44, 40, 52, 19)
            + box(rose, 30, 41, 40, 51, 19)
            + dot("B13562", 50, 57, 13, 16)
        )
        return put(b, 29, 50, 0.89, 12) + put(b, 71, 50, 0.89, -12)
    if k == "🎄":
        return (
            box(brown, 43, 76, 14, 22)
            + layer(
                teal, "M48 9 L17 43 H28 L12 64 H23 L4 87 H96 L78 64 H89 L72 43 H83Z"
            )
            + star(gold, 50, 14, 14, 5)
            + dot(coral, 44, 43, 6)
            + dot(gold, 66, 59, 6)
            + dot(cyan, 32, 73, 6)
        )
    if k in "🦼🦽":
        a = (
            stroke(ink, 7, (11, 83), (30, 83), (30, 52), (74, 52), (74, 16), (87, 16))
            + box(blue, 24, 46, 56, 13, 6)
            + box(blue, 66, 7, 12, 39, 5)
            + dot(ink, 24, 83, 12)
            + dot(mist, 24, 83, 6)
        )
        if k == "🦽":
            return (
                a
                + dot(ink, 68, 67, 29)
                + dot(mist, 68, 67, 23)
                + dot("687190", 68, 67, 9)
            )
        return (
            a
            + box("707B90", 35, 58, 56, 23, 4)
            + dot(ink, 75, 79, 17)
            + dot(mist, 75, 79, 9)
            + stroke(ink, 6, (74, 35), (31, 35), (31, 19))
            + dot(red, 31, 18, 6)
        )
    if k == "🐰":
        return (
            dot(mist, 28, 30, 14, 29)
            + dot(mist, 72, 30, 14, 29)
            + dot(rose, 28, 30, 7, 21)
            + dot(rose, 72, 30, 7, 21)
            + dot("F5E9EC", 50, 63, 41, 33)
            + put(eyes("open"), 50, 64, 0.88)
            + dot(rose, 50, 67, 6, 4)
            + put(lips("smile"), 50, 70, 0.46)
        )
    if k == "🫯":
        return (
            star(gold, 50, 50, 49, 11, 0.59)
            + dot("B4B8C6", 53, 51, 39, 32)
            + dot(mist, 24, 49, 20)
            + dot(mist, 52, 35, 25)
            + dot(mist, 74, 60, 22)
            + dot(mist, 36, 64, 23)
            + star(coral, 27, 19, 17, 5)
            + star(coral, 81, 73, 17, 5)
        )
    return []


def emotion(p):
    if p == "🫠":
        return (
            dot("EFA43A", 50, 85, 49, 12)
            + put(face("🙂"), 49, 45, 0.84)
            + dot(gold, 49, 82, 47, 10)
            + stroke(gold, 8, (34, 75), (32, 95))
        )
    if p == "🫥":
        return (
            sum(
                (put(box("BD8634", 46, 5, 8, 4, 2), angle=i * 15) for i in range(24)),
                [],
            )
            + eyes("open")
            + lips("flat")
        )
    if p == "🫨":
        return (
            put(face("😮"), 50, 50, 0.84, 14)
            + stroke(brown, 4, (10, 20), (4, 40), (9, 60), (5, 76))
            + stroke(brown, 4, (90, 24), (96, 40), (91, 60), (95, 80))
        )
    if p == "🫩":
        return (
            orb(gold)
            + dot("D58549", 31, 48, 13, 12)
            + dot("D58549", 69, 48, 13, 12)
            + eyes("shut")
            + lips("sad")
        )
    if p == "🫪":
        return (
            orb(gold)
            + dot(snow, 30, 39, 23)
            + dot(snow, 74, 45, 17)
            + dot(ink, 30, 39, 10)
            + dot(ink, 74, 45, 12)
            + dot(snow, 26, 34, 4)
            + dot(snow, 70, 41, 4)
            + dot(mouth, 51, 70, 7, 5)
        )
    if p == "🥱":
        return (
            orb(gold) + eyes("shut") + lips("gasp") + put(hands("✋"), 67, 76, 0.5, -28)
        )
    if p == "🤪":
        return put(
            face("😛")
            + dot(snow, 32, 40, 17)
            + dot(coal, 36, 45, 8)
            + dot(snow, 68, 42, 10)
            + dot(coal, 68, 38, 5),
            angle=-12,
        )
    if p == "🤑":
        a = orb(gold) + lips("grin") + box(mint, 38, 70, 24, 28, 8)
        for x, y, z in [(32, 42, 0.35), (68, 42, 0.35), (50, 84, 0.2)]:
            a += put(
                layer(
                    teal,
                    "M70 31 Q47 20 41 35 C34 46 89 40 77 70 Q68 88 23 75 L28 62 C57 73 70 60 49 56 C0 50 21 3 75 18Z",
                )
                + box(teal, 45, 5, 10, 89),
                x,
                y,
                z,
            )
        return a
    if p == "🤧":
        return (
            face("😖")
            + layer(snow, "M51 52 L93 87 L66 93 L48 78 L22 97 L9 84Z")
            + dot("E7A449", 28, 73, 10)
        )
    if p == "🥴":
        return put(
            orb(gold)
            + eyes("wink")
            + stroke(mouth, 6, (28, 73), (41, 64), (64, 74), (72, 65)),
            angle=12,
        )
    if p == "😵‍💫":
        a = orb(gold) + lips("o")
        for x in [31, 69]:
            a += put(
                layer(
                    ink,
                    "M56 49 Q50 39 44 47 C34 64 68 70 70 48 C71 19 24 20 24 50 C24 77 66 92 83 61 L90 70 C55 118 -6 74 14 31 C31 -6 92 12 81 57 C73 91 19 75 33 43 Q47 21 64 43Z",
                ),
                x,
                41,
                0.41,
            )
        return a
    if p == "🤯":
        return (
            put(face("😲"), 50, 59, 0.8)
            + star(coral, 50, 31, 34, 10, 0.5)
            + box("FDC486", 38, 14, 24, 20)
            + dot("FE9361", 50, 15, 32, 13)
            + dot("FFCA79", 32, 16, 24, 10)
            + dot("FFCA79", 74, 16, 19, 10)
        )
    if p in "😈👿":
        return face(p)
    if p in "💀☠":
        a = (
            dot("D5D8E1", 50, 41, 41, 36)
            + box("D5D8E1", 27, 52, 46, 41, 12)
            + dot(mist, 50, 37, 38, 30)
            + dot(ink, 32, 47, 13)
            + dot(ink, 68, 47, 13)
            + layer(ink, "M43 69 L50 59 L57 69Z")
            + box(ink, 40, 80, 5, 13)
            + box(ink, 55, 80, 5, 13)
        )
        return (
            a
            if p == "💀"
            else stroke("B4B8C6", 11, (11, 15), (89, 85))
            + stroke("B4B8C6", 11, (89, 15), (11, 85))
            + put(a, s=0.74)
        )
    if p == "💩":
        return (
            layer(
                brown,
                "M15 90 Q-7 78 15 61 Q7 40 32 37 Q21 19 50 20 L41 3 Q74 8 72 35 Q93 38 87 58 Q107 75 87 91Z",
            )
            + dot("A95738", 50, 71, 44, 16)
            + dot("B56545", 51, 47, 33, 12)
            + eyes("big")
            + put(lips("teeth"), 50, 51, 0.88)
        )
    if p == "👻":
        return (
            layer(
                "D5D8E1",
                "M12 47 Q12 6 50 6 Q88 6 88 47 L98 33 Q106 64 86 67 V95 L69 83 L51 95 L34 83 L14 95 V68 Q-4 60 2 34Z",
            )
            + dot("F5F8FE", 50, 44, 35, 36)
            + eyes("big")
            + lips("tongue")
        )
    if p == "🤡":
        return (
            dot(red, 14, 42, 14, 24)
            + dot(red, 86, 42, 14, 24)
            + put(orb(mist), s=0.87)
            + eyes("happy")
            + dot(red, 50, 52, 11)
            + stroke(red, 8, (30, 65), (50, 78), (70, 65))
        )
    if p in "👹👺":
        return (
            orb(coral)
            + eyes("angry")
            + lips("teeth")
            + (
                layer(
                    gold,
                    "M16 28 L7 2 L37 15Z M84 28 L93 2 L63 15Z M35 74 L32 60 L42 62Z M65 74 L68 60 L58 62Z",
                )
                if p == "👹"
                else stroke("BE3728", 13, (48, 54), (93, 43))
            )
        )
    if p == "👽":
        return (
            layer("88D8AE", "M50 95 C18 86 -23 5 50 5 C123 5 82 86 50 95Z")
            + layer(
                ink,
                "M14 32 Q45 37 43 62 Q20 61 14 32Z M86 32 Q55 37 57 62 Q80 61 86 32Z",
            )
            + put(lips("tiny"), 50, 65, 0.51)
        )
    if p == "👾":
        a = []
        for i, row in enumerate(
            [
                "010000010",
                "001000100",
                "011111110",
                "110111011",
                "111111111",
                "101111101",
                "101000101",
                "000101000",
            ]
        ):
            for j, b in enumerate(row):
                if b == "1":
                    a += box(plum, 5 + j * 10, 10 + i * 10, 10, 10)
        return a
    if p == "🤖":
        return (
            stroke(ink, 6, (50, 7), (50, 27))
            + dot(coral, 50, 9, 8)
            + box(teal, 1, 39, 98, 28, 6)
            + box("8A90A3", 9, 20, 82, 73, 18)
            + box(mist, 10, 18, 80, 70, 18)
            + box(ink, 17, 30, 66, 34, 15)
            + dot(cyan, 34, 47, 8)
            + dot(cyan, 66, 47, 8)
            + stroke(teal, 6, (36, 76), (64, 76))
        )
    if p in "🙈🙉🙊":
        a = (
            dot(brown, 12, 48, 12)
            + dot(brown, 88, 48, 12)
            + dot(brown, 50, 50, 42, 44)
            + dot("F7B889", 36, 44, 20)
            + dot("F7B889", 64, 44, 20)
            + dot("F7B889", 50, 65, 31, 22)
            + eyes("open")
            + lips("tiny")
        )
        for x in (-1, 1):
            a += put(
                hands("✋🏼"),
                50 + x * {"🙈": 17, "🙉": 35, "🙊": 12}[p],
                70 if p == "🙊" else 46,
                0.43,
                x * 10,
                x == 1,
            )
        return a
    if p == "💯":
        return (
            stroke(red, 7, (5, 36), (21, 19), (11, 69))
            + put(dot(red, 50, 50, 16, 26) + dot(snow, 50, 50, 9, 19), 44, 41, 1, 17)
            + put(dot(red, 50, 50, 16, 26) + dot(snow, 50, 50, 9, 19), 79, 37, 1, 17)
            + stroke(red, 6, (8, 83), (86, 72))
            + stroke(red, 5, (28, 92), (71, 85))
        )
    if p == "💢":
        return sum(
            (
                put(layer(red, "M6 38 Q34 37 36 7 H45 Q44 43 6 47Z"), angle=i * 90)
                for i in range(4)
            ),
            [],
        )
    if p == "💥":
        return star(coral, 50, 50, 49, 10, 0.48) + star(gold, 50, 50, 35, 9, 0.43)
    if p == "💫":
        return layer(
            "F7AA29",
            "M80 20 C-8 26 7 110 79 63 Q96 48 78 42 Q94 63 58 68 Q-8 56 80 20Z",
        ) + star(gold, 69, 23, 23, 5)
    if p == "💦":
        return (
            put(drop(), 28, 66, 0.55, 38)
            + put(drop(), 69, 66, 0.42, -39)
            + put(drop(), 51, 25, 0.41, -5)
        )
    if p == "🕳":
        return dot("636A7E", 50, 58, 47, 23) + dot("15171E", 50, 60, 44, 20)
    if p in ("💬", "🗨", "🗯", "💭", "👁‍🗨"):
        a = (
            (
                star("B4B8C6", 50, 46, 48, 12, 0.76)
                if p == "🗯"
                else dot("B4B8C6", 50, 45, 47, 37)
            )
            + layer("B4B8C6", "M16 93 L28 65 L54 73Z")
            + dot(mist, 50, 43, 43, 33)
        )
        if p == "💬":
            a += sum((dot(ink, x, 44, 6) for x in (29, 50, 71)), [])
        if p == "💭":
            a = (
                dot(mist, 50, 38, 31)
                + dot(mist, 27, 42, 24)
                + dot(mist, 73, 42, 24)
                + dot(mist, 27, 76, 10)
                + dot(mist, 13, 92, 5)
            )
        if p == "👁‍🗨":
            a += put(body("👁"), 50, 43, 0.77)
        return a
    if p == "💤":
        a = []
        for x, y, z in [(24, 75, 31), (49, 47, 33), (75, 21, 35)]:
            a += stroke(
                blue,
                z * 0.22,
                (x - z / 2, y - z / 3),
                (x + z / 2, y - z / 3),
                (x - z / 2, y + z / 3),
                (x + z / 2, y + z / 3),
            )
        return a
    return []


def body(k):
    c = next((skins[tones.index(t) + 1] for t in k if t in tones), gold)
    sh = shade(c)
    p = k[0]
    if p == "👁":
        return (
            layer(ink, "M2 50 Q50 -9 98 50 Q50 109 2 50Z")
            + layer(snow, "M9 50 Q50 1 91 50 Q50 99 9 50Z")
            + dot(teal, 50, 50, 23)
            + dot(ink, 50, 50, 15)
            + dot(snow, 43, 42, 6)
        )
    if p == "👀":
        return sum(
            (
                dot("B4B8C6", x, 51, 22, 32)
                + dot(snow, x, 49, 21, 30)
                + dot(ink, x - 6, 52, 14, 19)
                + dot(snow, x - 9, 43, 5)
                for x in [27, 73]
            ),
            [],
        )
    if p == "🦷":
        return layer(
            "D5D8E1",
            "M50 13 Q-1 -5 16 44 L24 84 Q31 111 42 73 Q50 43 58 73 Q69 111 76 84 L84 44 Q101 -5 50 13Z",
        ) + dot(snow, 35, 24, 13, 8)
    if p == "🦴":
        return stroke("E4D6BF", 23, (21, 79), (79, 21)) + sum(
            (
                dot("F3E4CD", x, y, 13)
                for x, y in [(15, 69), (31, 85), (69, 15), (85, 31)]
            ),
            [],
        )
    if p in "👄🫦":
        return extras("💋") + (
            box(snow, 52, 43, 22, 13, 4) if p == "🫦" else box(snow, 28, 46, 44, 7, 4)
        )
    if p == "👅":
        return (
            dot(mouth, 50, 39, 44, 26)
            + box("F97888", 22, 37, 56, 56, 27)
            + stroke(red, 5, (50, 41), (50, 68))
        )
    if p == "🫁":
        return (
            stroke("B66061", 9, (50, 10), (50, 44))
            + stroke("B66061", 8, (33, 59), (50, 42), (67, 59))
            + layer(
                "F9808B",
                "M44 69 Q44 91 12 87 C-11 84 19 8 38 27 Q44 34 44 69Z M56 69 Q56 91 88 87 C111 84 81 8 62 27 Q56 34 56 69Z",
            )
        )
    if p == "🫀":
        return (
            stroke(blue, 12, (18, 13), (38, 49), (72, 12))
            + stroke("BD3342", 16, (39, 44), (40, 12), (62, 14), (65, 40))
            + layer(red, "M22 30 Q64 12 83 72 Q93 109 40 84 Q1 64 22 30Z")
            + stroke(mouth, 5, (44, 33), (48, 57), (68, 73))
        )
    if p == "🧠":
        return (
            sum(
                (
                    dot("D95373", x, y + 5, 18) + dot(rose, x, y, 18)
                    for x, y in [
                        (22, 50),
                        (34, 31),
                        (54, 26),
                        (73, 35),
                        (79, 53),
                        (64, 67),
                        (42, 61),
                    ]
                ),
                [],
            )
            + stroke("D95373", 5, (54, 26), (50, 42), (36, 48))
            + stroke("D95373", 5, (63, 46), (67, 55), (55, 68))
        )
    if p == "💪":
        return (
            layer(
                sh,
                "M12 80Q6 45 26 16L46 13L55 29L34 34L35 53Q60 28 84 47Q99 58 92 77Q57 97 12 80Z",
            )
            + layer(
                c,
                "M12 76Q8 48 26 14L45 12L53 27L32 32Q31 52 38 57C49 25 101 39 91 73Q58 92 12 76Z",
            )
            + layer(sh, "M44 69Q64 78 83 60Q74 80 44 69Z M23 29Q27 36 36 33L33 38Z")
            + stroke(mix(c, snow, 0.38), 5, (46, 55), (55, 48), (64, 47))
        )
    if p == "🦵":
        return (
            layer(
                sh,
                "M45 6Q78 0 80 21L57 53Q65 67 54 81L58 92Q46 98 18 93Q12 85 31 82L39 77L32 49Z",
            )
            + layer(
                c,
                "M45 6Q76 0 78 20L54 50Q64 66 51 79L56 90H18Q15 84 39 81L41 75L33 49Z",
            )
            + layer(sh, "M35 48Q41 44 51 50L38 51Z")
        )
    if p in "🦾":
        c = mist if p == "🦾" else c
        return (
            stroke(shade(c), 26, (17, 35), (22, 74), (65, 74))
            + stroke(c, 23, (17, 32), (22, 71), (65, 71))
            + dot(c, 66, 61, 28, 24)
            + box(c, 8, 12, 36, 26, 9)
            + stroke(shade(c), 4, (27, 28), (39, 28))
            + (dot(teal, 24, 72, 11) + dot(ink, 24, 72, 6) if p == "🦾" else [])
        )
    if p in "🦵🦿":
        c = "9AA7BA" if p == "🦿" else c
        return (
            stroke(c, 26, (65, 15), (44, 46))
            + stroke(c, 18, (44, 46), (49, 83), (25, 87))
            + (dot(ink, 44, 46, 13) + dot(cyan, 44, 46, 6) if p == "🦿" else [])
        )
    if p == "🦶":
        return (
            dot(c, 50, 48, 29, 25)
            + dot(c, 54, 72, 19, 23)
            + sum(
                (dot(c, 25 + 13 * i, 15 + 4 * i, 10 - i, 11 - i) for i in range(5)), []
            )
        )
    if p in "👂🦻":
        return (
            layer(c, "M20 50 C7 -11 104 -8 75 52 C55 81 70 94 43 95 Q21 96 20 50Z")
            + layer(sh, "M32 44 C20 15 72 8 66 36 L47 64 L40 59 Q61 18 32 44Z")
            + (
                stroke(teal, 10, (32, 60), (14, 44), (17, 18), (43, 10), (68, 23))
                if p == "🦻"
                else []
            )
        )
    if p == "👃":
        return (
            layer(c, "M41 6 H58 L70 54 Q99 85 61 84 Q51 93 39 84 Q1 85 30 54Z")
            + dot(sh, 33, 80, 10, 6)
            + dot(sh, 67, 80, 10, 6)
        )
    if p in "👤👥🗣🫂":
        b = dot(blue, 50, 31, 24) + box(blue, 10, 56, 80, 39, 21)
        if p == "👤":
            return b
        if p == "🗣":
            return (
                put(b, 37, 52, 0.83)
                + stroke(cyan, 6, (67, 34), (92, 22))
                + stroke(cyan, 6, (71, 45), (97, 45))
                + stroke(cyan, 6, (67, 56), (92, 68))
            )
        return (
            put(b, 64, 43, 0.72)
            + put([(teal, d, m) for _, d, m in b], 35, 54, 0.85)
            + (stroke(cyan, 12, (22, 63), (55, 75), (77, 60)) if p == "🫂" else [])
        )
    if p == "👣":
        return put(body("🦶🏾"), 26, 60, 0.66, -12) + put(
            body("🦶🏾"), 74, 35, 0.66, 12, True
        )
    if p == "🫆":
        return sum(
            (
                put(
                    layer(
                        teal,
                        "M10 60 C-5 -4 105 -4 90 60 L84 80 L79 75 C114 -3 -12 -3 20 68 L14 77Z",
                    ),
                    50,
                    48 + i * 7,
                    1 - i * 0.17,
                )
                for i in range(5)
            ),
            [],
        ) + stroke(teal, 5, (49, 47), (46, 72), (34, 91))
    if p == "🤳":
        return (
            stroke(c, 18, (16, 88), (52, 68), (69, 43))
            + box(ink, 48, 4, 43, 65, 7)
            + box(blue, 52, 9, 35, 56, 6)
            + dot(ink, 60, 17, 6)
            + stroke(c, 11, (49, 45), (42, 67))
        )
    if p == "💅":
        return (
            hands("✋" + k[1:])
            + box(red, 27, 11, 11, 19, 5)
            + box(red, 42, 5, 11, 19, 5)
            + box(red, 57, 10, 11, 19, 5)
            + stroke(ink, 5, (68, 24), (89, 7))
        )
    if p == "✍":
        return (
            put(hands("✊" + k[1:]), 58, 49, 0.8, 45)
            + stroke(blue, 9, (15, 87), (69, 9))
            + stroke(ink, 5, (10, 94), (16, 86))
            + stroke(c, 13, (37, 50), (57, 55))
        )
    return []


def new18(p):
    if p == "🫌":
        wing = (
            layer(ink, "M47 48 C29 -5 -5 -2 6 36 Q13 52 20 57 C-7 96 47 108 47 61Z")
            + layer(
                "FF8826",
                "M42 47 Q23 10 10 15 Q8 50 42 53Z M43 60 Q9 48 18 78 Q34 99 43 60Z",
            )
            + stroke(ink, 3, (11, 21), (29, 42), (42, 49))
            + stroke(ink, 3, (18, 43), (30, 41), (32, 30))
            + stroke(ink, 3, (23, 84), (40, 60))
            + dot(snow, 8, 11, 2)
            + dot(snow, 16, 10, 2)
            + dot(snow, 14, 76, 2)
        )
        return (
            wing
            + put(wing, mirror=True)
            + box(ink, 45, 33, 10, 48, 5)
            + stroke(ink, 3, (43, 21), (50, 37), (57, 21))
        )
    if p == "🫝":
        a = (
            layer(
                "48732D",
                "M9 73 Q10 62 29 60 Q59 58 61 24 Q66 -1 86 13 Q104 29 84 60 Q62 93 26 92 Q9 92 9 73Z",
            )
            + layer(
                "80B93B",
                "M12 73 Q12 65 34 62 Q64 57 64 24 Q72 0 86 20 Q86 76 25 85 Q10 85 12 73Z",
            )
            + layer("C6E673", "M18 72 Q61 64 70 25 Q61 72 18 77Z")
        )
        for x, y in [(31, 81), (54, 73), (63, 60), (80, 25), (77, 45), (47, 65)]:
            a += dot("538B31", x, y, 3)
        return a
    if p == "🛙":
        return (
            layer(gold, "M4 13 L50 29 L4 47Z M96 13 L50 29 L96 47Z")
            + layer(mist, "M35 39 H65 L76 94 H24Z")
            + layer(
                coral,
                "M35 39 H65 L68 55 L30 67Z M28 79 L72 66 L75 80 L25 93Z M24 22 L50 3 L76 22Z",
            )
            + box(ink, 34, 21, 32, 20, 3)
            + box(gold, 40, 23, 20, 16)
            + box(ink, 24, 39, 52, 5, 2)
            + box(teal, 10, 90, 80, 7, 3)
            + box(ink, 45, 75, 10, 16, 5)
        )
    if p == "🪋":
        return (
            layer(coral, "M9 63 L53 7 L52 29 L96 3 L66 56 L86 51 L43 94Z")
            + layer(gold, "M22 64 L80 19 L49 77Z")
            + dot(brown, 31, 68, 28)
            + dot("A97159", 29, 64, 23)
            + dot("6D4444", 17, 62, 7)
            + dot(brown, 36, 51, 5)
            + dot(brown, 36, 76, 9)
            + star(gold, 18, 22, 10)
        )
    if p == "🪌":
        return put(
            box("DA4672", 6, 27, 88, 49, 10)
            + box(rose, 6, 24, 88, 43, 9)
            + box(teal, 39, 24, 30, 52)
            + box(cyan, 39, 24, 30, 43)
            + stroke("FFCEE0", 4, (15, 31), (30, 31)),
            angle=-38,
        )
    if p == "🪍":
        a = (
            stroke(brown, 9, (13, 91), (52, 46))
            + dot(teal, 63, 36, 35)
            + dot("D8F6F7", 63, 36, 29)
        )
        for i in [-2, -1, 0, 1, 2]:
            r = (29**2 - (i * 11) ** 2) ** 0.5
            a += stroke(cyan, 2, (63 + i * 11, 36 - r), (63 + i * 11, 36 + r)) + stroke(
                cyan, 2, (63 - r, 36 + i * 11), (63 + r, 36 + i * 11)
            )
        return a
    return []
