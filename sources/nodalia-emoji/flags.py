# SPDX-License-Identifier: OFL-1.1
"""Small-format flag illustrations. Coats of arms reduced to their main shapes."""

from studio import *
from inventory import rows

codes = {
    "".join(chr(ord(c) - 127397) for c in k): k
    for k, v in rows.items()
    if v[1] == "country-flag"
}
for k, v in rows.items():
    if v[1] == "subdivision-flag":
        codes["".join(chr(ord(c) - 0xE0000) for c in k[1:-1])] = k
F = {
    **C,
    **dict(
        b="1850AC",
        n="152E68",
        r="E52740",
        d="982740",
        g="009457",
        y="FFD045",
        a="58B4EA",
        t="10A7B4",
        o="FF872A",
        k="171924",
        e="00663E",
    ),
}
flags = {}


def rect(c, x=4, y=17, w=92, h=66):
    return box(F[c], x, y, w, h)


def circ(c, x=50, y=50, r=11):
    return dot(F[c], x, y, r)


def sun(c="y", x=50, y=50, r=11, n=5):
    return star(F[c], x, y, r, n, 0.49 if n <= 6 else 0.69)


def poly(c, *coords):
    return layer(
        F[c],
        "M" + "L".join(f"{x} {y}" for x, y in zip(coords[::2], coords[1::2])) + "Z",
    )


def stripe(s, v=False):
    a = []
    for i, c in enumerate(s):
        w = (92 if v else 66) / len(s)
        a += rect(c, 4 + w * i, 17, w, 66) if v else rect(c, 4, 17 + w * i, 92, w)
    return a


def tri(c, x=43):
    return poly(c, 4, 17, x, 50, 4, 83)


def cross(c, w=10, x=36):
    return rect(c, x - w / 2, 17, w, 66) + rect(c, 4, 50 - w / 2, 92, w)


def salt(c, w=10):
    return poly(
        c, 4, 17, 4 + w, 17, 96, 83 - w * 0.7, 96, 83, 96 - w, 83, 4, 17 + w * 0.7
    ) + poly(c, 4, 83, 4 + w, 83, 96, 17 + w * 0.7, 96, 17, 96 - w, 17, 4, 83 - w * 0.7)


def arc(c, x, y, r, n, start=0, end=360, size=4):
    return sum(
        (
            sun(c, x + r * sin(t * pi / 180), y - r * cos(t * pi / 180), size)
            for t in (start + i * (end - start) / n for i in range(n))
        ),
        [],
    )


def cres(c, b, x, y, r, dx=0.39, dy=-0.10):
    return circ(c, x, y, r) + circ(b, x + r * dx, y + r * dy, r * 0.83)


def setflag(ids, a):
    for code in ids.split():
        assert code in codes and code not in flags, code
        flags[code] = a


def bands(s, v=False):
    for pair in s.split():
        code, colors = pair.split(":")
        setflag(code, stripe(colors, v))


bands(
    "AM:rbo AT:rwr BG:wgr BO:ryg CO:yybr DE:kry EE:bnw GA:gya HU:rwg ID:rw LT:ygr LU:rwa LV:ddwdd MC:dw MU:rbyg NL:rwb PL:wr RU:wbr SL:gwa TH:rwnnwr UA:by YE:rwk BW:aawkwaa CR:bwrrwb GM:rwbbwgg"
)
bands(
    "BE:kyr CI:owg FR:bwr GN:ryg IE:gwo IT:gwr ML:gyr NG:gwg PE:rwr RO:byr TD:nyr", True
)
setflag("MF CP", flags["FR"])
for code, c, d, e in [
    ("DK", "r", "w", ""),
    ("FI", "w", "b", ""),
    ("SE", "b", "y", ""),
    ("IS", "b", "w", "r"),
    ("FO", "w", "r", "b"),
    ("NO", "r", "w", "n"),
    ("AX", "b", "y", "r"),
    ("gbeng", "w", "r", ""),
    ("GG", "w", "r", "y"),
]:
    x = 50 if code in ("gbeng", "GG") else 36
    setflag(
        code, rect(c) + cross(d, 16 if e else 12, x) + (cross(e, 7, x) if e else [])
    )
setflag("BV SJ", flags["NO"])
setflag("gbsct", rect("b") + salt("w"))
setflag(
    "GB",
    rect("n") + salt("w", 13) + salt("r", 5) + cross("w", 21, 50) + cross("r", 11, 50),
)
setflag(
    "gbwls",
    stripe("wg")
    + poly(
        "r",
        17,
        39,
        38,
        33,
        51,
        46,
        46,
        22,
        72,
        37,
        61,
        51,
        81,
        46,
        73,
        30,
        89,
        51,
        69,
        57,
        79,
        71,
        57,
        61,
        29,
        70,
        37,
        52,
        13,
        46,
    ),
)
setflag(
    "CH",
    rect("r", 17, 17, 66, 66) + rect("w", 29, 44, 42, 12) + rect("w", 44, 29, 12, 42),
)
setflag("JP", rect("w") + circ("r", 50, 50, 20))
setflag("BD", rect("e") + circ("r", 44, 50, 21))
setflag("PW", rect("a") + circ("y", 43, 50, 19))
setflag(
    "GL",
    stripe("wr") + circ("r", 39, 50, 20) + layer(snow, "M19 50H59A20 20 0 0 1 19 50Z"),
)
setflag("VN", rect("r") + sun(r=22))
setflag("SO", rect("a") + sun("w", r=20))
setflag(
    "CN",
    rect("r")
    + sun("y", 20, 34, 11)
    + sum((sun("y", x, y, 4) for x, y in [(34, 22), (42, 30), (42, 40), (34, 48)]), []),
)
setflag("EU", rect("b") + arc("y", 50, 50, 22, 12))
setflag("FM", rect("a") + arc("w", 50, 50, 19, 4, size=7))
setflag("MA", rect("r") + sun("e", r=23) + sun("r", r=12))
setflag(
    "IL",
    rect("w")
    + rect("b", 4, 24, 92, 6)
    + rect("b", 4, 70, 92, 6)
    + sun("b", r=19, n=6)
    + sun("w", r=11, n=6),
)
setflag("TR", rect("r") + cres("w", "r", 42, 50, 19) + sun("w", 65, 49, 10))
setflag(
    "TN", rect("r") + circ("w", r=21) + cres("r", "w", 48, 50, 14) + sun("r", 56, 50, 7)
)
setflag(
    "SG", stripe("rw") + cres("w", "r", 20, 33, 12) + arc("w", 28, 33, 7, 5, size=3)
)
setflag(
    "PK",
    rect("e")
    + rect("w", 4, 17, 22, 66)
    + cres("w", "e", 59, 50, 19, 0.32, -0.33)
    + sun("w", 71, 38, 8),
)
setflag("DZ", stripe("gw", True) + cres("r", "w", 50, 50, 20) + sun("r", 60, 50, 10))
setflag("MV", rect("r") + rect("g", 18, 29, 64, 42) + cres("w", "g", 50, 50, 14))
setflag(
    "MR", stripe("rggggr") + cres("y", "g", 50, 46, 19, 0, -0.4) + sun("y", 50, 42, 9)
)
setflag("AZ", stripe("brg") + cres("w", "r", 46, 50, 9) + sun("w", 57, 50, 6, 8))
setflag("LY", stripe("rkkg") + cres("w", "k", 46, 50, 12) + sun("w", 59, 50, 6))
setflag(
    "UZ",
    stripe("awg")
    + rect("r", 4, 38, 92, 2)
    + rect("r", 4, 60, 92, 2)
    + cres("w", "a", 15, 27, 8)
    + arc("w", 32, 27, 6, 8, size=2),
)
for code, s, c in [
    ("BF", "rg", "y"),
    ("GH", "ryg", "k"),
    ("MM", "ygr", "w"),
    ("CM", "gry", "y"),
    ("SN", "gyr", "g"),
]:
    setflag(
        code, stripe(s, code in ("CM", "SN")) + sun(c, r=24 if code == "MM" else 11)
    )
setflag("IN", stripe("owg") + circ("n", r=10) + circ("w", r=8) + sun("n", r=8, n=12))
setflag("NE", stripe("owg") + circ("o", r=9))
setflag("LA", stripe("rnnr") + circ("w", r=13))
setflag("AR", stripe("awa") + sun("y", r=10, n=12))
setflag("ET", stripe("gyr") + circ("b", r=16) + sun("y", r=14))
setflag("VE", stripe("ybr") + arc("w", 50, 69, 24, 8, -52, 67, 3.8))
setflag(
    "ES EA",
    stripe("ryyr")
    + rect("r", 28, 44, 12, 12)
    + rect("w", 28, 49, 12, 3)
    + rect("d", 23, 43, 3, 14)
    + rect("d", 42, 43, 3, 14)
    + sun("d", 34, 41, 5, 6),
)
setflag(
    "PT",
    rect("r")
    + rect("e", 4, 17, 37, 66)
    + circ("y", 41, 50, 15)
    + circ("r", 41, 50, 10)
    + rect("w", 35, 43, 12, 12)
    + sun("n", 41, 49, 4),
)
setflag(
    "BR",
    rect("g")
    + poly("y", 10, 50, 50, 23, 90, 50, 50, 77)
    + circ("n", r=17)
    + layer(snow, "M34 44Q51 41 66 53L64 57Q51 45 34 48Z")
    + arc("w", 51, 54, 8, 5, 90, 300, 1.8),
)
setflag(
    "US UM",
    stripe("rwrwrwrwrwrwr")
    + rect("n", 4, 17, 43, 36)
    + sum(
        (
            sun("w", 8 + 6 * j + 3 * (i % 2), 21 + 7 * i, 2.4)
            for i in range(5)
            for j in range(7 - i % 2)
        ),
        [],
    ),
)
setflag(
    "CA",
    stripe("rwwr", True)
    + poly(
        "r",
        50,
        26,
        56,
        39,
        61,
        35,
        59,
        46,
        70,
        41,
        68,
        49,
        73,
        51,
        57,
        61,
        59,
        65,
        52,
        64,
        51,
        74,
        49,
        74,
        48,
        64,
        41,
        65,
        43,
        61,
        27,
        51,
        32,
        49,
        30,
        41,
        41,
        46,
        39,
        35,
        44,
        39,
    ),
)
setflag("CL", stripe("wr") + rect("n", 4, 17, 33, 33) + sun("w", 20, 33, 10))
setflag("PR", stripe("rwrwr") + tri("b") + sun("w", 18, 50, 10))
setflag("CU", stripe("bwbwb") + tri("r") + sun("w", 18, 50, 10))
setflag("CZ", stripe("wr") + tri("b", 50))
setflag(
    "PH",
    stripe("br")
    + tri("w", 50)
    + sun("y", 22, 50, 11, 8)
    + sun("y", 10, 27, 4)
    + sun("y", 10, 73, 4)
    + sun("y", 42, 50, 4),
)
setflag("BS", stripe("tyt") + tri("k"))
setflag("PS", stripe("kwg") + tri("r"))
setflag("JO", stripe("kwg") + tri("r", 50) + sun("w", 20, 50, 7, 7))
setflag("SD", stripe("rwk") + tri("g"))
setflag(
    "EH", stripe("kwg") + tri("r") + cres("r", "w", 56, 50, 9) + sun("r", 64, 49, 5)
)
setflag("SS", stripe("kwrrwgg") + tri("b") + sun("y", 19, 50, 9))
setflag("AE", stripe("gwk") + rect("r", 4, 17, 23, 66))
setflag("KW", stripe("gwr") + poly("k", 4, 17, 28, 39, 28, 61, 4, 83))
setflag("MG", stripe("rg") + rect("w", 4, 17, 30, 66))
setflag("BJ", stripe("yr") + rect("g", 4, 17, 36, 66))
setflag("GW", stripe("yg") + rect("r", 4, 17, 33, 66) + sun("k", 20, 50, 11))
setflag(
    "BH",
    rect("r")
    + rect("w", 4, 17, 24, 66)
    + sum(
        (
            poly("w", 28, 17 + i * 13.2, 38, 23.6 + i * 13.2, 28, 30.2 + i * 13.2)
            for i in range(5)
        ),
        [],
    ),
)
setflag(
    "QA",
    rect("d")
    + rect("w", 4, 17, 28, 66)
    + sum(
        (
            poly(
                "w",
                32,
                17 + i * 66 / 9,
                42,
                17 + (i + 0.5) * 66 / 9,
                32,
                17 + (i + 1) * 66 / 9,
            )
            for i in range(9)
        ),
        [],
    ),
)
setflag(
    "KR",
    rect("w")
    + circ("r", r=17)
    + layer(F["b"], "M33 50Q39 40 50 50T67 50A17 17 0 0 1 33 50Z")
    + sum(
        (
            put(rect("k", 42, 45 + j * 5, 16, 3), x, y, 1, ang)
            for x, y, ang in [(21, 31, -50), (79, 69, -50), (21, 69, 50), (79, 31, 50)]
            for j in range(3)
        ),
        [],
    ),
)
setflag("KP", stripe("bwr" + "rrwb") + circ("w", 34, 50, 13) + sun("r", 34, 50, 12))
setflag("TW", rect("r") + rect("n", 4, 17, 46, 33) + sun("w", 27, 33, 13, 12))
setflag(
    "GR",
    stripe("bwbwbwbwb")
    + rect("b", 4, 17, 37, 37)
    + rect("w", 19, 17, 7, 37)
    + rect("w", 4, 32, 37, 7),
)
setflag(
    "GE",
    rect("w")
    + cross("r", 11, 50)
    + sum(
        (
            rect("r", x - 6, y - 2, 12, 4) + rect("r", x - 2, y - 6, 4, 12)
            for x in [24, 76]
            for y in [33, 67]
        ),
        [],
    ),
)
setflag("JM", rect("g") + tri("k", 50) + put(tri("k", 50), mirror=True) + salt("y"))
setflag(
    "ZA",
    stripe("rb")
    + poly("w", 4, 17, 27, 17, 56, 38, 96, 38, 96, 62, 56, 62, 27, 83, 4, 83)
    + poly("g", 4, 17, 18, 17, 54, 43, 96, 43, 96, 57, 54, 57, 18, 83, 4, 83)
    + tri("y", 40)
    + tri("k", 32),
)


def shield(c, d, x=50, y=50, r=1):
    return put(
        layer(F[c], "M36 35H64V53Q64 62 50 68Q36 62 36 53Z")
        + rect(d, 38, 44, 24, 7)
        + sun("y", 50, 55, 5),
        x,
        y,
        r,
    )


def jack():
    return put(flags["GB"], 27, 33.5, 0.5)


def stars(c):
    return sum(
        (
            sun(c, x, y, r, 7)
            for x, y, r in [
                (73, 28, 5),
                (61, 48, 5),
                (86, 42, 5),
                (73, 71, 5),
                (79, 55, 3),
            ]
        ),
        [],
    )


setflag("AU HM", rect("n") + jack() + sun("w", 27, 66, 11, 7) + stars("w"))
setflag(
    "NZ",
    rect("n")
    + jack()
    + sum(
        (
            sun("w", x, y, 7) + sun("r", x, y, 5)
            for x, y in [(73, 28), (61, 48), (86, 42), (73, 71)]
        ),
        [],
    ),
)
setflag("CK", rect("n") + jack() + arc("w", 73, 50, 16, 15, size=3))
setflag("NU", rect("y") + jack() + circ("n", 27, 33, 7) + sun("y", 27, 33, 6))
setflag(
    "TV",
    rect("a")
    + jack()
    + sum(
        (
            sun("y", x, y, 5)
            for x, y in [
                (29, 74),
                (53, 72),
                (50, 61),
                (65, 58),
                (63, 48),
                (76, 67),
                (80, 44),
                (87, 55),
                (87, 29),
            ]
        ),
        [],
    ),
)
setflag(
    "IO DG",
    stripe("wbwbwbwbwbwbw")
    + jack()
    + rect("f", 69, 43, 5, 30)
    + sun("g", 72, 39, 16, 8)
    + sun("y", 72, 58, 8, 7),
)
for code, b, c, d, top in [
    ("AC", "n", "w", "a", "r"),
    ("AI", "n", "w", "a", "o"),
    ("BM", "r", "w", "g", "r"),
    ("FJ", "a", "w", "r", "y"),
    ("FK", "n", "b", "w", "w"),
    ("GS", "n", "w", "g", "y"),
    ("KY", "n", "g", "w", "r"),
    ("MS", "n", "a", "f", "g"),
    ("PN", "n", "g", "y", "g"),
    ("SH", "n", "a", "w", "y"),
    ("TA", "n", "w", "b", "a"),
    ("TC", "n", "y", "g", "p"),
    ("VG", "n", "g", "w", "y"),
]:
    setflag(
        code, rect(b) + jack() + shield(c, d, 73, 53, 0.92) + sun(top, 73, 38, 8, 6)
    )
setflag(
    "CQ",
    rect("w")
    + cross("r", 11, 50)
    + rect("r", 4, 17, 38, 25)
    + sum(
        (
            put(
                layer(
                    "FFDB4E",
                    "M10 49L14 47L16 49H27Q31 50 32 48Q29 46 27 47Q34 43 35 49L30 51L32 54H25L24 51H19L15 54H9L14 51L10 51Z",
                )
                + circ("y", 12, 48, 2.4),
                50,
                21 + i * 7,
            )
            for i in range(3)
        ),
        [],
    ),
)
setflag("JE", rect("w") + salt("r") + shield("r", "y", 50, 30, 0.5))
setflag(
    "IM",
    rect("r")
    + sum(
        (
            put(
                stroke(mist, 7, (50, 50), (49, 31), (67, 26)) + circ("y", 67, 26, 4),
                angle=i * 120,
            )
            for i in range(3)
        ),
        [],
    ),
)
setflag(
    "DM",
    rect("g")
    + cross("y", 17, 50)
    + cross("k", 11, 50)
    + cross("w", 5, 50)
    + circ("r", r=18)
    + arc("g", 50, 50, 14, 10, size=3)
    + circ("v", 50, 50, 6),
)
setflag(
    "BI",
    rect("r")
    + tri("g", 50)
    + put(tri("g", 50), mirror=True)
    + salt("w")
    + circ("w", r=18)
    + arc("r", 50, 50, 10, 3, size=6),
)
setflag(
    "PA",
    stripe("wr", True)
    + rect("b", 4, 50, 46, 33)
    + rect("w", 50, 50, 46, 33)
    + sun("b", 27, 33, 10)
    + sun("r", 73, 67, 10),
)
setflag(
    "DO",
    stripe("nr", True)
    + rect("r", 4, 50, 46, 33)
    + rect("n", 50, 50, 46, 33)
    + cross("w", 12, 50)
    + shield("n", "r", 50, 50, 0.41),
)
setflag(
    "AL",
    rect("r")
    + sun("k", r=22, n=10)
    + poly("k", 28, 26, 50, 40, 72, 26, 67, 55, 33, 55)
    + sun("k", 40, 32, 9)
    + sun("k", 60, 32, 9),
)
setflag(
    "AF",
    stripe("krg", True)
    + circ("w", r=13)
    + circ("r", r=10)
    + rect("w", 44, 47, 12, 10)
    + sun("w", 50, 45, 6),
)
setflag(
    "AO",
    stripe("rk")
    + sun("y", 55, 50, 18, 12)
    + circ("k", 50, 50, 14)
    + sun("y", 43, 42, 7)
    + poly("y", 34, 42, 68, 61, 64, 65),
)
setflag(
    "AQ",
    rect("b")
    + poly(
        "w",
        27,
        36,
        45,
        38,
        53,
        28,
        75,
        35,
        81,
        53,
        68,
        69,
        44,
        71,
        37,
        57,
        20,
        62,
        33,
        53,
    ),
)
setflag(
    "AS",
    rect("n")
    + poly("r", 4, 50, 96, 17, 96, 83)
    + poly("w", 17, 50, 96, 22, 96, 78)
    + sun("f", 72, 49, 15)
    + circ("y", 64, 47, 4),
)
setflag(
    "AW",
    rect("a")
    + rect("y", 4, 62, 92, 4)
    + rect("y", 4, 71, 92, 4)
    + sun("w", 22, 34, 15, 4)
    + sun("r", 22, 34, 12, 4),
)
setflag(
    "BA",
    rect("b")
    + poly("y", 17, 17, 80, 17, 80, 83)
    + sum((sun("w", 12 + i * 9, 24 + i * 9, 5) for i in range(7)), []),
)
setflag(
    "BB",
    stripe("byb", True)
    + rect("k", 48, 37, 4, 29)
    + poly("k", 38, 35, 45, 49, 55, 49, 62, 35, 59, 54, 41, 54)
    + poly("k", 44, 40, 50, 31, 56, 40),
)
setflag(
    "BN",
    rect("y")
    + poly("w", 4, 20, 96, 57, 96, 77, 4, 40)
    + poly("k", 4, 31, 96, 68, 96, 77, 4, 40)
    + circ("r", r=14)
    + sun("r", 50, 39, 12),
)
setflag(
    "BQ",
    rect("w")
    + poly("b", 4, 82, 96, 36, 96, 83)
    + poly("y", 4, 17, 55, 17, 4, 42)
    + circ("k", 30, 46, 12)
    + circ("w", 30, 46, 10)
    + sun("r", 30, 46, 9, 6),
)
setflag(
    "BT",
    rect("y")
    + poly("o", 4, 83, 96, 17, 96, 83)
    + stroke(snow, 8, (22, 68), (30, 52), (50, 55), (56, 39), (72, 39))
    + sun("w", 73, 36, 11, 6),
)
setflag(
    "BY",
    stripe("rrg")
    + rect("w", 4, 17, 12, 66)
    + sum((sun("r", 10, 23 + i * 11, 6, 4) for i in range(6)), []),
)
setflag("BZ", stripe("rbbbbbr") + circ("w", r=21) + shield("g", "a", 50, 50, 0.68))
setflag(
    "CC",
    rect("g")
    + circ("y", 20, 34, 12)
    + sun("g", 20, 31, 7)
    + cres("y", "g", 48, 50, 12)
    + stars("y"),
)


def diag(c, w):
    return poly(
        c, 4, 83, 4, 83 - w, 96 - w * 1.35, 17, 96, 17, 96, 17 + w, 4 + w * 1.35, 83
    )


setflag("CD", rect("b") + diag("y", 14) + diag("r", 10) + sun("y", 23, 35, 12))
setflag("CG", rect("g") + poly("r", 4, 83, 96, 17, 96, 83) + diag("y", 16))
setflag("GF", rect("g") + poly("y", 4, 83, 96, 17, 96, 83) + sun("r", r=14))
setflag(
    "KN",
    rect("g")
    + poly("r", 4, 83, 96, 17, 96, 83)
    + diag("y", 16)
    + diag("k", 12)
    + sun("w", 30, 64, 8)
    + sun("w", 70, 36, 8),
)
setflag(
    "NA",
    rect("b")
    + poly("g", 4, 83, 96, 17, 96, 83)
    + diag("w", 14)
    + diag("r", 10)
    + sun("y", 23, 35, 10, 12),
)
setflag(
    "SB",
    rect("b")
    + poly("g", 4, 83, 96, 17, 96, 83)
    + diag("y", 3)
    + arc("w", 25, 33, 11, 4, 45, 405, 5)
    + sun("w", 25, 33, 5),
)
setflag(
    "TZ", rect("g") + poly("a", 4, 83, 96, 17, 96, 83) + diag("y", 16) + diag("k", 12)
)
setflag("TT", rect("r") + put(diag("w", 14) + diag("k", 10), mirror=True))
setflag("CF", stripe("bwgy") + rect("r", 42, 17, 16, 66) + sun("y", 21, 25, 7))
setflag("CV", stripe("bbbbwrwbb") + arc("y", 36, 57, 19, 10, size=4))
setflag(
    "CW",
    rect("b") + rect("y", 4, 62, 92, 7) + sun("w", 16, 29, 6) + sun("w", 31, 40, 9),
)
setflag(
    "CX",
    rect("b")
    + poly("g", 4, 17, 96, 17, 96, 83)
    + stars("w")[:2]
    + circ("y", r=12)
    + sun("g", r=7, n=4)
    + sun("y", 78, 31, 10),
)
setflag(
    "CY",
    rect("w")
    + poly("o", 25, 44, 50, 40, 79, 28, 66, 45, 60, 55, 36, 55)
    + stroke(F["g"], 4, (30, 60), (50, 67), (70, 60)),
)
setflag("DJ", stripe("ag") + tri("w") + sun("r", 19, 50, 9))
setflag(
    "ER",
    stripe("gb")
    + tri("r", 96)
    + circ("y", 29, 50, 14)
    + circ("r", 29, 49, 11)
    + sun("y", 29, 53, 8),
)
setflag(
    "AG",
    stripe("kkbw")
    + sun("y", 50, 41, 16, 10)
    + rect("b", 4, 49, 92, 15)
    + poly("r", 4, 17, 50, 83, 4, 83)
    + poly("r", 96, 17, 96, 83, 50, 83),
)
setflag(
    "GD",
    rect("r")
    + rect("y", 13, 26, 74, 48)
    + poly("g", 13, 26, 50, 50, 13, 74)
    + poly("g", 87, 26, 50, 50, 87, 74)
    + circ("r")
    + sun("y", r=9)
    + sum((sun("y", x, y, 4) for x in [30, 50, 70] for y in [22, 78]), []),
)
setflag(
    "GI",
    stripe("wwr")
    + rect("r", 31, 36, 38, 19)
    + sum((rect("r", x, 28, 8, 12) for x in [31, 46, 61]), [])
    + circ("y", 50, 60, 6)
    + rect("y", 48, 62, 4, 12),
)
setflag("GQ", stripe("gwr") + tri("b", 27) + shield("g", "w", 50, 50, 0.6))
setflag(
    "GU",
    rect("r")
    + rect("n", 7, 20, 86, 60)
    + dot(F["r"], 50, 50, 15, 23)
    + dot(F["a"], 50, 50, 12, 20)
    + sun("g", 52, 45, 9)
    + rect("y", 42, 60, 16, 5),
)
setflag("GY", rect("g") + tri("w", 96) + tri("y", 87) + tri("k", 51) + tri("r", 44))
setflag(
    "HK",
    rect("r")
    + sum(
        (
            put(
                layer(snow, "M50 50Q28 33 53 24Q47 31 54 37Q59 45 50 50Z"), angle=i * 72
            )
            for i in range(5)
        ),
        [],
    ),
)
setflag("HN", stripe("awa") + arc("b", 50, 50, 14, 4, 60, 420, 4) + sun("b", r=4))
setflag(
    "HR",
    stripe("rwb")
    + rect("w", 40, 40, 20, 20)
    + sum(
        (
            rect("r", 40 + x * 4, 40 + y * 4, 4, 4)
            for x in range(5)
            for y in range(5)
            if (x + y) % 2 == 0
        ),
        [],
    )
    + rect("a", 40, 34, 20, 6),
)
setflag("HT", stripe("br") + rect("w", 37, 40, 26, 20) + sun("g", r=9))
setflag(
    "IQ",
    stripe("rwk")
    + rect("g", 33, 51, 34, 3)
    + sum((rect("g", x, 45, 3, 7) for x in [33, 41, 48, 52, 59, 64]), []),
)
setflag("IR", stripe("gwr") + sun("r", r=10, n=6))
setflag(
    "KE",
    stripe("kkwrrwgg")
    + dot(snow, 50, 50, 13, 25)
    + dot(F["d"], 50, 50, 10, 24)
    + circ("w", r=4),
)
setflag("KG", rect("r") + sun("y", r=23, n=24) + circ("r", r=13) + sun("y", r=11, n=8))
setflag(
    "KH",
    stripe("brrb")
    + rect("w", 31, 53, 38, 7)
    + sum(
        (
            poly("w", x - 6, 54, x, y, x + 6, 54)
            for x, y in [(38, 43), (50, 36), (62, 43)]
        ),
        [],
    ),
)
setflag(
    "KI",
    stripe("rrrwbwb")
    + sun("y", 50, 44, 12, 14)
    + poly("y", 29, 26, 50, 30, 71, 26, 50, 35),
)
setflag(
    "KM",
    stripe("ywrb")
    + tri("g", 48)
    + cres("w", "g", 18, 50, 12)
    + sum((sun("w", 24, y, 3) for y in range(41, 60, 6)), []),
)
setflag(
    "KZ",
    rect("t")
    + sun("y", 54, 45, 15, 16)
    + poly("y", 29, 56, 54, 62, 79, 56, 54, 69)
    + rect("y", 11, 17, 5, 66),
)
setflag(
    "LB", stripe("rwwr") + poly("g", 50, 34, 32, 61, 68, 61) + rect("g", 47, 57, 6, 9)
)
setflag(
    "LC",
    rect("a")
    + poly("w", 50, 23, 26, 74, 74, 74)
    + poly("k", 50, 31, 31, 74, 69, 74)
    + poly("y", 50, 51, 24, 74, 76, 74),
)
setflag("LI", stripe("br") + sun("y", 24, 34, 11, 7))
setflag(
    "LK",
    rect("y")
    + rect("g", 9, 22, 13, 56)
    + rect("o", 22, 22, 13, 56)
    + rect("d", 39, 22, 52, 56)
    + sun("y", 65, 50, 18, 7)
    + rect("y", 46, 33, 4, 28),
)
setflag("LR", stripe("rwrwrwrwrwr") + rect("n", 4, 17, 30, 30) + sun("w", 19, 32, 10))
setflag(
    "MY",
    stripe("rw" * 7)
    + rect("n", 4, 17, 46, 36)
    + cres("y", "n", 22, 35, 13)
    + sun("y", 35, 35, 9, 14),
)
setflag("LS", stripe("bwg") + poly("k", 50, 40, 40, 57, 60, 57))
setflag(
    "ME",
    rect("y")
    + rect("r", 8, 21, 84, 58)
    + sun("y", r=22, n=9)
    + shield("b", "g", 50, 50, 0.5),
)
setflag(
    "MH",
    rect("b")
    + poly("w", 4, 83, 96, 28, 96, 42)
    + poly("o", 4, 83, 96, 17, 96, 28)
    + sun("w", 25, 36, 14, 16),
)
setflag(
    "MK",
    rect("r") + salt("y", 7) + cross("y", 8, 50) + circ("r", r=16) + circ("y", r=13),
)
setflag(
    "MN",
    stripe("rbr", True)
    + sun("y", 19, 37, 7)
    + rect("y", 11, 46, 16, 18)
    + rect("r", 15, 46, 8, 18)
    + circ("y", 19, 54, 4),
)
setflag(
    "MO",
    rect("g")
    + arc("y", 50, 52, 24, 5, -65, 97, 5)
    + sun("w", r=15, n=6)
    + rect("w", 31, 62, 38, 3),
)
setflag(
    "MP",
    rect("a") + arc("w", 50, 50, 23, 14) + rect("s", 44, 29, 12, 42) + sun("w", r=19),
)
setflag("MQ", stripe("gk") + tri("r"))
setflag("MT", stripe("wr", True) + rect("s", 12, 29, 16, 6) + rect("s", 17, 24, 6, 16))
setflag("MW", stripe("krg") + sun("r", 50, 36, 14, 14) + rect("k", 30, 37, 40, 2))
setflag(
    "MX",
    stripe("gwr", True) + circ("g", r=12) + circ("w", 50, 47, 11) + sun("f", r=11, n=6),
)
setflag(
    "MZ",
    stripe("ggwkkwyy") + tri("r") + sun("y", 21, 50, 12) + rect("k", 15, 48, 12, 5),
)
setflag(
    "NC",
    stripe("brg") + circ("y", r=19) + rect("k", 48, 32, 4, 36) + sun("k", r=7, n=4),
)
setflag(
    "NF",
    stripe("gwg", True) + poly("e", 50, 27, 37, 66, 63, 66) + rect("e", 48, 59, 4, 13),
)
setflag(
    "NP",
    poly("n", 21, 5, 78, 43, 54, 43, 80, 95, 21, 95)
    + poly("r", 25, 13, 67, 40, 44, 40, 74, 91, 25, 91)
    + sun("w", 42, 72, 12, 10)
    + cres("w", "r", 39, 32, 8, 0, -0.4),
)
setflag("NR", rect("n") + rect("y", 4, 47, 92, 6) + sun("w", 25, 66, 11, 12))
setflag("OM", stripe("wrg") + rect("r", 4, 17, 24, 66) + sun("w", 16, 30, 9, 6))
setflag(
    "PG",
    rect("k")
    + poly("r", 4, 17, 96, 17, 96, 83)
    + arc("w", 26, 60, 13, 4, size=5)
    + sun("y", 71, 39, 16, 6),
)
setflag(
    "RE",
    rect("b")
    + poly("r", 4, 83, 50, 50, 96, 83)
    + poly("y", 4, 17, 50, 50, 45, 17, 55, 17, 50, 50, 96, 17, 59, 53, 43, 53),
)
setflag("RW", stripe("aayg") + sun("y", 78, 33, 12, 14))
setflag(
    "SA",
    rect("e")
    + rect("w", 26, 59, 48, 3)
    + rect("w", 26, 47, 48, 3)
    + sum((rect("w", x, 34 + x % 7, 3, 11) for x in range(26, 74, 6)), []),
)
setflag(
    "SC",
    rect("b")
    + poly("y", 4, 83, 34, 17, 96, 17, 96, 83)
    + poly("r", 4, 83, 66, 17, 96, 17, 96, 83)
    + poly("w", 4, 83, 96, 39, 96, 83)
    + poly("g", 4, 83, 96, 60, 96, 83),
)
setflag("ST", stripe("gyyg") + tri("r", 29) + sun("k", 43, 50, 9) + sun("k", 74, 50, 9))
setflag("SR", stripe("ggwrrrwgg") + sun("y", r=12))
setflag("SY", stripe("gwk") + sum((sun("r", x, 50, 8) for x in [28, 50, 72]), []))
setflag(
    "SZ",
    stripe("byrrryb")
    + dot(snow, 50, 50, 20, 11)
    + dot(ink, 43, 50, 12, 10)
    + rect("y", 17, 48, 66, 3),
)
setflag("TG", stripe("gygyg") + rect("r", 4, 17, 37, 39) + sun("w", 22, 36, 13))
setflag(
    "TJ", stripe("rwg") + arc("y", 50, 54, 12, 7, -65, 87, 2) + sun("y", 50, 54, 7, 6)
)
setflag(
    "TK",
    rect("n")
    + poly("y", 29, 66, 86, 23, 86, 66)
    + rect("y", 27, 70, 62, 3)
    + arc("w", 23, 39, 13, 4),
)
setflag("TL", rect("r") + tri("y", 61) + tri("k") + sun("w", 18, 50, 9))
setflag(
    "TM",
    rect("g")
    + rect("r", 14, 17, 18, 66)
    + sum((sun("y", 23, y, 7, 4) for y in range(24, 83, 13)), [])
    + cres("w", "g", 49, 37, 12)
    + arc("w", 59, 36, 7, 5, size=3),
)
setflag(
    "TO",
    rect("r")
    + rect("w", 4, 17, 41, 33)
    + rect("r", 21, 23, 7, 21)
    + rect("r", 14, 30, 21, 7),
)
setflag("UG", stripe("kyrkyr") + circ("w", r=12) + sun("k", r=8, n=4))
setflag(
    "UN",
    rect("a")
    + circ("w", r=21)
    + circ("a", r=18)
    + sun("w", r=15, n=8)
    + arc("w", 50, 50, 27, 15, 90, 280, 4),
)
setflag("UY", stripe("wbwbwbwbw") + rect("w", 4, 17, 37, 37) + sun("y", 22, 35, 14, 12))
setflag(
    "VA",
    stripe("yw", True)
    + stroke(F["y"], 5, (60, 39), (82, 64))
    + stroke(S, 5, (60, 64), (82, 39))
    + sun("r", 71, 36, 7),
)
setflag(
    "VC",
    stripe("byyg", True)
    + sun("g", 40, 46, 11, 4)
    + sun("g", 60, 46, 11, 4)
    + sun("g", 50, 57, 11, 4),
)
setflag(
    "VU",
    stripe("rg")
    + tri("k", 52)
    + rect("k", 32, 43, 64, 14)
    + tri("y", 42)
    + rect("y", 32, 47, 64, 6)
    + tri("k", 34)
    + circ("y", 16, 50, 7),
)
setflag(
    "WS",
    rect("r")
    + rect("b", 4, 17, 48, 36)
    + arc("w", 28, 34, 12, 4, size=5)
    + sun("w", 33, 39, 3),
)
setflag(
    "XK", rect("b") + sun("y", 50, 54, 18, 7) + arc("w", 50, 62, 32, 6, -55, 132, 4)
)
setflag(
    "ZM",
    rect("g")
    + rect("r", 54, 51, 14, 32)
    + rect("k", 68, 51, 14, 32)
    + rect("o", 82, 51, 14, 32)
    + sun("o", 75, 35, 14, 6),
)
setflag(
    "ZW",
    stripe("gyrkryg")
    + tri("k", 41)
    + tri("w", 38)
    + sun("r", 18, 50, 11)
    + sun("y", 18, 50, 6),
)
for code, s, c, d, x, v in [
    ("AD", "byr", "r", "w", 50, 1),
    ("EC", "yybr", "b", "y", 50, 0),
    ("EG", "rwk", "y", "w", 50, 0),
    ("GT", "awa", "g", "w", 50, 1),
    ("IC", "wby", "b", "y", 50, 1),
    ("MD", "byr", "f", "r", 50, 1),
    ("NI", "bwb", "y", "g", 50, 0),
    ("PF", "rwwr", "r", "y", 50, 0),
    ("PY", "rwb", "g", "y", 50, 0),
    ("RS", "rbw", "w", "r", 33, 0),
    ("SI", "wbr", "b", "w", 26, 0),
    ("SK", "wbr", "r", "w", 32, 0),
    ("SM", "wa", "w", "a", 50, 0),
    ("SV", "bwb", "g", "a", 50, 0),
]:
    setflag(
        code,
        stripe(s, v)
        + shield(
            c,
            d,
            x,
            40 if code == "SI" else 50,
            0.52 if code in ("EG", "SI", "PY", "SV", "NI", "GT") else 0.8,
        ),
    )
setflag("BL", rect("w") + shield("b", "r") + sun("y", 50, 32, 8))
setflag(
    "GP",
    stripe("bkk")
    + sun("y", 50, 58, 18, 14)
    + sum((sun("y", x, 28, 8) for x in [20, 50, 80]), []),
)
setflag(
    "PM",
    rect("a")
    + rect("g", 4, 17, 26, 22)
    + rect("w", 4, 39, 26, 22)
    + rect("r", 4, 61, 26, 22)
    + poly("y", 38, 62, 86, 62, 80, 70, 43, 70)
    + poly("y", 61, 26, 42, 58, 78, 58),
)
setflag("SX", stripe("rb") + tri("w") + shield("a", "r", 18, 50, 0.48))
setflag(
    "TF",
    rect("n")
    + put(flags["FR"], 27, 33.5, 0.5)
    + rect("w", 70, 42, 4, 30)
    + rect("w", 61, 42, 22, 4)
    + arc("w", 72, 55, 18, 5, size=4),
)
setflag(
    "VI",
    rect("w")
    + sun("y", r=27, n=8)
    + shield("n", "r", 50, 50, 0.75)
    + rect("b", 77, 40, 4, 20)
    + poly("b", 15, 40, 22, 60, 29, 40, 22, 52),
)
setflag(
    "WF",
    rect("r")
    + put(flags["FR"], 24, 31, 0.42)
    + rect("w", 54, 38, 26, 26)
    + put(salt("r"), 67, 51, 0.34),
)
setflag(
    "YT", rect("w") + shield("r", "b") + circ("s", 24, 51, 9) + circ("s", 76, 51, 9)
)
from heraldry import refine

refine(flags)
assert flags.keys() == codes.keys()


def finish(a):
    # Fine border for white fields.
    return box(S, 3, 16, 94, 68, 1) + a


for code, a in flags.items():
    add(codes[code], a if code in ("NP", "CH") else finish(a))
add(
    "🏁",
    finish(
        sum(
            (
                rect(
                    "k" if (x + y) % 2 == 0 else "w",
                    4 + x * 92 / 6,
                    17 + y * 16.5,
                    92 / 6,
                    16.5,
                )
                for x in range(6)
                for y in range(4)
            ),
            [],
        )
    ),
)
add("🚩", stroke(ink, 6, (19, 10), (19, 92)) + poly("r", 19, 8, 91, 32, 19, 58))
add(
    "🎌",
    stroke(ink, 4, (18, 88), (69, 22))
    + stroke(ink, 4, (82, 88), (31, 22))
    + put(finish(flags["JP"]), 28, 31, 0.51, -32)
    + put(finish(flags["JP"]), 72, 31, 0.51, 32),
)
for k, s in [("🏳", "w"), ("🏴", "k"), ("🏳‍🌈", "roygbv"), ("🏳‍⚧", "apwpa")]:
    add(k, finish(stripe(s)))
add(
    "🏴‍☠",
    rect("k")
    + put(salt("w"), 50, 51, 0.75)
    + circ("w", 50, 45, 19)
    + rect("w", 40, 55, 20, 10)
    + circ("k", 42, 45, 5)
    + circ("k", 58, 45, 5),
)
