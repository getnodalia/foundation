# SPDX-License-Identifier: OFL-1.1
"""Additional Arco letters. Stroke paths use the same pen as the kana study."""

from fontTools.otlLib.builder import buildAnchor, buildMarkBasePosSubtable, buildLookup
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.svgLib.path import parse_path
from cjk import Strokes

# A Hebrew text alphabet for unpointed text. Short ascenders, straight cuts.
HEBREW = {
    "א": "M10 612 L490 0 M39 0 V129 Q39 295 194 365 M461 610 V502 Q461 331 309 250",
    "ב": "M10 575 H275 Q413 575 413 436 V40 M0 40 H500",
    "ג": "M86 575 H195 Q270 575 270 476 V260 L356 0 M280 249 Q164 46 0 32",
    "ד": "M0 575 H515 M411 575 V0",
    "ה": "M0 575 H340 Q455 575 455 440 V0 M55 348 V0",
    "ו": "M0 575 H54 Q119 575 119 490 V0",
    "ז": "M0 575 H318 M175 575 Q89 400 150 215 Q177 123 172 0",
    "ח": "M0 0 V575 H319 Q451 575 451 437 V0",
    "ט": "M0 613 V42 H210 Q495 42 495 342 Q495 572 356 572 Q264 572 204 464",
    "י": "M0 575 H80 Q152 575 152 485 V272",
    "ך": "M0 575 H283 Q403 575 403 430 V-211",
    "כ": "M0 575 H192 Q438 575 438 310 Q438 40 192 40 H0",
    "ל": "M0 771 V575 H393 Q392 205 109 23",
    "ם": "M0 0 V575 H324 Q448 575 448 434 V42 H0",
    "מ": "M0 606 Q117 568 145 461 M22 0 L95 395 Q127 578 285 578 Q480 578 480 338 V40 H213",
    "ן": "M0 575 H62 Q122 575 122 484 V-212",
    "נ": "M84 575 H167 Q244 575 244 490 V40 H0",
    "ס": "M0 575 H285 Q483 575 483 348 Q483 33 242 33 Q30 33 30 314 V575",
    "ע": "M29 597 L205 103 M0 4 Q471 75 454 422 V614",
    "ף": "M184 312 Q10 303 10 432 Q10 575 184 575 H297 Q451 575 451 393 V-212",
    "פ": "M193 300 Q10 292 10 435 Q10 575 179 575 H245 Q477 575 477 315 Q477 40 245 40 H0",
    "ץ": "M0 604 L260 230 V-212 M478 610 Q475 321 209 305",
    "צ": "M0 600 L391 40 H0 M450 609 Q438 330 201 317",
    "ק": "M0 575 H500 Q490 180 260 30 M54 357 V-212",
    "ר": "M0 575 H212 Q439 575 439 361 V0",
    "ש": "M0 600 L58 42 H256 Q602 42 602 419 V611 M302 612 V481 Q302 259 48 247",
    "ת": "M0 40 H89 V575 H376 Q526 575 526 424 V0 M5 575 H89",
    "ׯ": "M0 603 L328 0 M20 0 V156 Q20 266 136 355 M475 0 V575 H281 M292 575 Q301 358 195 278",
    "װ": "M0 575 Q100 575 100 496 V0 M257 575 Q357 575 357 496 V0",
    "ױ": "M0 575 Q100 575 100 496 V0 M257 575 Q357 575 357 496 V276",
    "ײ": "M0 575 Q100 575 100 496 V276 M257 575 Q357 575 357 496 V276",
    "־": "M0 575 H345",
    "׳": "M103 641 L20 418",
    "״": "M101 641 L20 418 M313 641 L232 418",
    "׃": "M45 490 V365 M45 167 V42",
}

# Open vowels, click letters, hooked consonants and historical Latin forms.
PATHS = {
    "Ҕ": "M0 0 V673 H443 M-121 361 H202 Q390 361 390 176 V0",
    "ҕ": "M0 0 V494 H352 M-96 263 H167 Q320 263 320 147 V0",
    "Ӻ": "M0 0 V673 H443 M-113 361 H206 Q390 361 390 165 V-90 Q390 -206 225 -163",
    "ӻ": "M0 0 V494 H353 M-100 256 H150 Q325 256 325 133 V-74 Q325 -194 181 -157",
    "Ԝ": "M0 715 L155 0 M155 0 L335 607 M335 607 L522 0 M522 0 L674 715",
    "ԝ": "M0 535 L135 0 M135 0 L281 473 M281 473 L438 0 M438 0 L566 535",
    "Ԛ": "M554 355 C554 783 0 783 0 355 C0 -78 554 -78 554 355 M352 189 L564 -46",
    "ԛ": "M430 -211 V535 M430 260 C430 568 0 568 0 260 C0 -37 430 -37 430 260",
    "Ɛ": "M444 633 C274 760 22 665 22 513 Q22 358 282 365 Q0 369 0 206 C0 11 288 -13 474 106",
    "ɛ": "M366 443 C240 544 28 489 28 391 Q28 280 218 275 Q5 265 5 150 C5 3 260 5 394 97",
    "Ɣ": "M0 715 C24 492 452 169 311 60 Q237 -3 165 60 C24 169 450 493 478 715",
    "ɣ": "M0 535 C12 290 421 23 272 -136 Q193 -207 120 -136 C-16 9 373 308 394 535",
    "Ɩ": "M0 715 V185 Q0 15 231 43",
    "ƛ": "M0 760 Q113 776 158 638 L390 0 M206 472 L0 0 M4 304 L374 542",
    "Ɵ": "M0 358 C0 790 540 790 540 358 C540 -74 0 -74 0 358 M0 358 Q111 442 254 358 Q389 272 540 358",
    "Ƣ": "M188 674 C-67 674 -66 43 188 43 C440 43 439 674 188 674 H482 V-110",
    "ƣ": "M161 495 C-52 495 -52 39 161 39 C376 39 377 495 161 495 H423 V-154",
    "Ʃ": "M475 672 H0 L262 362 L0 43 H483",
    "ʃ": "M347 713 Q139 747 139 550 V-32 Q139 -212 -58 -166",
    "ƪ": "M0 680 Q202 751 202 561 V96 C202 -227 417 -93 304 19 L206 99",
    "Ʊ": "M0 679 H158 C-28 408 -55 35 261 35 C576 35 557 413 370 679 H523",
    "ʊ": "M0 496 H132 C-11 300 -32 38 209 38 C456 38 434 305 287 496 H419",
    "Ʋ": "M0 715 V236 C0 -42 434 -56 469 354 Q491 576 376 697",
    "ʋ": "M0 535 V185 C0 -42 374 -13 400 258 Q413 410 331 513",
    "Ʒ": "M0 673 H416 L176 390 C551 464 554 -107 -2 65",
    "ʒ": "M0 494 H371 L146 179 C509 246 480 -285 -4 -138",
    "ƺ": "M0 494 H371 L146 179 C509 246 480 -285 -4 -138 M221 -151 Q287 -247 419 -218",
    "ƾ": "M0 141 Q-2 17 158 30 Q293 40 293 165 Q293 249 182 328 L182 537 M24 420 H320",
    "ƿ": "M0 -214 V537 M0 435 Q175 582 322 433 Q514 176 0 5",
    "Ƿ": "M0 0 V715 M0 618 Q279 770 426 604 Q589 355 0 204",
    "ǀ": "M0 -100 V751",
    "ǁ": "M0 -100 V751 M217 -100 V751",
    "ǂ": "M153 -100 V751 M0 267 H306 M0 467 H306",
    "ǃ": "M12 750 V145 M12 80 V-26",
    "Ȝ": "M9 673 H393 L108 330 C536 510 541 6 76 -76",
    "ȝ": "M9 495 H334 L95 173 C474 351 481 -133 25 -187",
    "Ȣ": "M26 718 Q227 299 435 718 M223 488 C-69 488 -66 30 223 30 C521 30 519 488 223 488",
    "ȣ": "M18 539 Q181 250 348 539 M181 348 C-58 348 -58 30 181 30 C417 30 417 348 181 348",
    "Ɂ": "M0 512 C25 763 438 730 438 513 Q438 421 262 306 Q183 258 183 159 V0",
    "ɂ": "M0 372 C25 547 356 548 356 377 Q356 308 217 238 Q154 210 154 123 V0",
    "ɲ": "M0 -185 Q161 -191 161 -52 V535 M161 345 Q161 496 346 496 Q508 496 508 322 V0",
    "ŋ": "M0 0 V535 M0 350 Q0 496 182 496 Q362 496 362 317 V-53 Q362 -181 177 -173",
    "ɓ": "M0 0 V595 Q0 761 192 706 M0 258 C0 586 424 586 424 258 C424 -47 0 -47 0 258",
    "ɗ": "M434 0 V595 Q434 761 620 706 M434 258 C434 586 0 586 0 258 C0 -47 434 -47 434 258",
    "ɔ": "M0 430 C292 662 545 278 326 95 Q170 -23 0 101",
    "ɖ": "M420 760 V140 Q420 16 570 43 M420 259 C420 576 0 576 0 259 C0 -42 420 -42 420 259 M252 644 H570",
    "ɦ": "M0 0 V608 Q0 754 -165 716 M0 334 Q0 496 180 496 Q374 496 374 305 V0",
    "ɩ": "M0 535 V154 Q0 6 213 39",
    "Ƅ": "M14 708 V239 C14 -40 444 -36 444 222 C444 471 112 407 14 255 M14 677 H328",
    "ƅ": "M12 545 V181 C12 0 349 -25 349 157 C349 350 86 315 12 188 M12 496 H254",
    "Ƽ": "M397 672 H74 L36 397 C529 565 508 -47 4 52",
    "ƽ": "M320 495 H64 L39 310 C430 419 411 -37 3 50",
    "ƍ": "M34 524 Q333 460 352 227 C352 -74 -61 -8 19 218 Q62 341 289 325",
    "Ʀ": "M93 716 V0 M93 659 C318 728 448 631 432 493 Q411 322 94 331 M250 331 L483 0 M0 676 H103",
    "ƕ": "M0 760 V0 M0 346 Q0 495 125 495 Q251 495 251 341 L360 6 L534 536",
    "Ƕ": "M0 715 V0 M0 370 H300 M300 715 V0 M300 360 L454 0 L616 715",
    "Ʈ": "M0 672 H474 M237 672 V12 Q237 -186 87 -171",
    "Ƭ": "M51 502 Q-59 672 128 672 H529 M287 672 V0",
    "ƭ": "M297 678 Q101 739 101 525 V125 Q101 8 299 45 M0 474 H296",
    "Ƥ": "M-169 537 Q-148 747 62 670 L62 0 M62 670 H254 C555 670 555 289 254 289 H62",
    "ƥ": "M-144 401 Q-138 588 38 496 V-211 M38 271 C38 585 449 585 449 271 C449 -39 38 -39 38 271",
    "ẟ": "M4 706 Q358 608 402 270 C402 -44 -4 -44 -4 270 Q-4 487 281 487",
    "Ỽ": "M0 714 L122 0 M122 0 L268 540 M268 540 L408 0 M408 0 L536 714 M268 540 V714",
    "ỽ": "M0 535 L104 0 M104 0 L231 378 M231 378 L358 0 M358 0 L469 535 M231 378 V535",
    "Ỿ": "M0 715 L234 360 V0 M234 360 Q515 457 397 710",
    "ỿ": "M0 535 L183 47 Q228 -200 10 -162 M183 47 Q448 314 317 526",
}


def expand(f):
    table = f["glyf"]
    cmap = f.getBestCmap().copy()
    mono = "Mono" in f["name"].getDebugName(6)
    weight = f["OS/2"].usWeightClass
    stem = {300: 60, 400: 83, 500: 99, 600: 113, 700: 128, 800: 141}[weight]
    slant = 0.17 if f["head"].macStyle & 2 else 0
    before = set(cmap)

    def create(c, path="", sources=(), factor=1):
        cp = ord(c)
        if cp in cmap:
            return
        pen = TTGlyphPen(None)
        for ref, x, y, w, h, flip in sources:
            g = table[cmap[ord(ref)]]
            raw = [xx - slant * (yy - 355) for xx, yy in g.coordinates]
            sx = (w or (max(raw) - min(raw))) / (max(raw) - min(raw))
            sy = (h or (g.yMax - g.yMin)) / (g.yMax - g.yMin)
            if "x" in flip:
                sx = -sx
            if "y" in flip:
                sy = -sy
            tx = x - sx * (min(raw) if sx > 0 else max(raw)) + 355 * slant * sx
            ty = (g.yMin if y is None else y) - sy * (g.yMin if sy > 0 else g.yMax)
            out = TransformPen(
                ReverseContourPen(pen) if sx * sy < 0 else pen,
                (sx, 0, -slant * sx, sy, tx, ty),
            )
            g.draw(out, table)
        if path:
            # Convert the grid pen's downward y axis to upright font coordinates.
            parse_path(
                path,
                Strokes(
                    TransformPen(ReverseContourPen(pen), (1, 0, 0, -1, 0, 850)),
                    stem * factor / 10,
                    0.1,
                    0,
                    0,
                ),
            )
        glyph = pen.glyph()
        a = glyph.coordinates
        for i, (x, y) in enumerate(a):
            a[i] = x + slant * (y - 355), y
        lo = min(x for x, y in a)
        hi = max(x for x, y in a)
        width = hi - lo
        pad = round(49 + stem * 0.08)
        if mono:
            aw = f["hmtx"]["space"][0]
            sx = min((aw - 76) / width, 1)
        else:
            sx = 1
            aw = round(width) + 2 * pad
        a.scale((sx, 1))
        a.translate(((aw - (lo + hi) * sx) / 2, 0))
        a.toInt()
        if glyph.numberOfContours > 1:
            glyph.flags[0] |= 0x40
        glyph.recalcBounds(table)
        assert glyph.yMin >= -330 and glyph.yMax <= 1130, (c, glyph.yMin, glyph.yMax)
        name = "uni%04X" % cp
        assert name not in table, (name, c)
        table[name] = glyph
        f["hmtx"][name] = (aw, glyph.xMin)
        cmap[cp] = name
        for t in f["cmap"].tables:
            if t.isUnicode():
                t.cmap[cp] = name

    def src(c, x=0, y=None, w=None, h=None, flip=""):
        return (c, x, y, w, h, flip)

    for c, path in HEBREW.items():
        create(c, path, factor=0.96 if c != "ש" else 0.86)
    for c, path in PATHS.items():
        create(c, path, factor=0.91 if c in "ƛƔƕƢƣƩǶỼỽ" else 1)
    for letter, ref in {
        "Ɔ": "C",
        "Ǝ": "E",
        "Ƨ": "S",
        "ƨ": "s",
        "Ƹ": "Ʒ",
        "ƹ": "ʒ",
    }.items():
        create(letter, sources=[src(ref, flip="x")])
    for letter, ref in {
        "Ɯ": "M",
        "ǝ": "e",
        "Ʌ": "V",
        "ɐ": "a",
        "ɹ": "r",
        "ʌ": "v",
    }.items():
        create(letter, sources=[src(ref, flip="xy")])
    for letter, pair in zip(
        "ǄǅǆǇǈǉǊǋǌǱǲǳȸȹỺỻ",
        [
            "DŽ",
            "Dž",
            "dž",
            "LJ",
            "Lj",
            "lj",
            "NJ",
            "Nj",
            "nj",
            "DZ",
            "Dz",
            "dz",
            "db",
            "qp",
            "LL",
            "ll",
        ],
    ):
        create(
            letter,
            sources=[
                src(pair[0], w=385),
                src(pair[1], x=451, w=201 if pair[1] in "jl" else 364),
            ],
        )
    for c, ref, extra in [
        ("ƀ", "b", "M-74 630 H260"),
        ("Ɓ", "B", "M46 675 Q-148 748 -158 550"),
        ("Ƃ", "Б", "M20 676 H484"),
        ("ƃ", "ɓ", "M0 714 H369"),
        ("Ƈ", "C", "M391 646 Q488 723 469 825"),
        ("ƈ", "c", "M307 473 Q421 571 393 670"),
        ("Ɖ", "D", "M-78 368 H278"),
        ("Ɗ", "D", "M50 670 Q-152 743 -156 526"),
        ("Ƌ", "D", "M-152 674 H130"),
        ("ƌ", "d", "M139 718 H494"),
        ("Ƒ", "F", "M46 31 Q30 -195 -170 -150"),
        ("Ɠ", "G", "M428 656 Q543 724 507 825"),
        ("Ɨ", "I", "M-100 369 H224"),
        ("Ƙ", "K", "M42 673 Q-137 751 -133 550"),
        ("ƙ", "k", "M46 711 Q-139 801 -130 604"),
        ("ƚ", "l", "M-83 372 H192"),
        ("Ɲ", "N", "M46 61 Q48 -152 -135 -147"),
        ("ƞ", "n", "M416 149 V-212"),
        ("ƫ", "t", "M128 91 Q112 -46 232 -67 Q375 -93 302 -191"),
        ("Ƴ", "Y", "M447 588 Q488 745 648 674"),
        ("ƴ", "y", "M397 406 Q430 567 578 497"),
        ("Ƶ", "Z", "M73 362 H430"),
        ("ƶ", "z", "M71 269 H358"),
        ("ƻ", "2", "M34 329 H472"),
        ("Ǥ", "G", "M-48 314 H253"),
        ("ǥ", "g", "M259 43 H568"),
        ("Ǯ", "Ʒ", "M94 924 L231 806 L367 924"),
        ("ǯ", "ʒ", "M84 749 L201 632 L318 749"),
        ("Ƞ", "N", "M504 210 V-210"),
        ("ȡ", "d", "M394 65 Q501 -138 609 12"),
        ("Ȥ", "Z", "M435 105 Q547 30 405 -168"),
        ("ȥ", "z", "M300 111 Q459 28 305 -143"),
        ("ȴ", "l", "M127 57 Q248 -80 362 62"),
        ("ȵ", "n", "M421 109 Q427 -98 591 29"),
        ("ȶ", "t", "M213 65 Q303 -89 444 60"),
        ("Ⱥ", "A", "M-24 110 L604 582"),
        ("Ȼ", "C", "M26 -22 L565 741"),
        ("ȼ", "c", "M21 -16 L424 572"),
        ("Ƚ", "L", "M-80 346 H237"),
        ("Ⱦ", "T", "M13 44 L481 566"),
        ("ȿ", "s", "M103 50 Q207 -191 456 -130"),
        ("ɀ", "z", "M184 54 Q267 -172 514 -120"),
        ("Ƀ", "B", "M-91 391 H239"),
        ("Ʉ", "U", "M-81 369 H606"),
        ("Ɇ", "E", "M42 -23 L424 751"),
        ("ɇ", "e", "M41 -41 L450 573"),
        ("Ɉ", "J", "M178 359 H526"),
        ("ɉ", "j", "M-27 228 H326"),
        ("Ɋ", "Q", "M518 134 Q601 -159 408 -158"),
        ("ɋ", "q", "M454 -183 Q602 -187 591 -62"),
        ("Ɍ", "R", "M-88 371 H273"),
        ("ɍ", "r", "M-71 226 H206"),
        ("Ɏ", "Y", "M46 269 H536"),
        ("ɏ", "y", "M14 186 H462"),
        ("ẚ", "a", "M339 790 L246 633"),
        ("ẜ", "ſ", "M-2 40 L310 624"),
        ("ẝ", "ſ", "M0 287 H333"),
    ]:
        create(c, extra, [src(ref)])
    add_points(f, cmap)
    f["OS/2"].recalcUnicodeRanges(f)
    f["OS/2"].recalcCodePageRanges(f)
    return "".join(chr(c) for c in sorted(set(cmap) - before))


def add_points(f, cmap):
    """Attach vowel signs and common upper/inner dots to Hebrew bases."""
    r = round(31 + (f["OS/2"].usWeightClass - 300) * 0.022)

    def dot(x, y):
        return f"M{x - r} {y - r} V{y + r} H{x + r} V{y - r}Z "

    def bar(x, y, w, h):
        return f"M{x} {y} V{y + h} H{x + w} V{y}Z "

    sheva = dot(0, 55) + dot(0, -55)
    segol = dot(-56, 47) + dot(56, 47) + dot(0, -51)
    patah = bar(-116, -24, 232, 48)
    qamats = bar(-105, 27, 210, 48) + bar(-25, -82, 50, 112)
    marks = {
        0x5B0: sheva,
        0x5B1: dot(-115, 48)
        + dot(-6, 48)
        + dot(-61, -50)
        + dot(107, 52)
        + dot(107, -52),
        0x5B2: bar(-157, -18, 193, 44) + dot(124, 52) + dot(124, -52),
        0x5B3: bar(-157, 27, 183, 45)
        + bar(-91, -77, 48, 105)
        + dot(117, 52)
        + dot(117, -52),
        0x5B4: dot(0, 0),
        0x5B5: dot(-60, 0) + dot(60, 0),
        0x5B6: segol,
        0x5B7: patah,
        0x5B8: qamats,
        0x5B9: dot(0, 0),
        0x5BA: dot(0, 0),
        0x5BB: dot(-92, 67) + dot(0, 0) + dot(92, -67),
        0x5BC: dot(0, 0),
        0x5BD: bar(-20, -76, 40, 152),
        0x5BF: patah,
        0x5C1: dot(0, 0),
        0x5C2: dot(0, 0),
        0x5C4: dot(0, 0),
        0x5C5: dot(0, 0),
        0x5C7: bar(-105, 45, 210, 47) + bar(-25, -106, 50, 155),
    }
    markmap = {}
    bases = {}
    classes = f["GDEF"].table.GlyphClassDef.classDefs
    for cp, data in marks.items():
        name = "uni%04X" % cp
        p = TTGlyphPen(None)
        parse_path(data, p)
        g = p.glyph()
        g.flags[0] |= 0x40
        g.recalcBounds(f["glyf"])
        f["glyf"][name] = g
        f["hmtx"][name] = (0, g.xMin)
        cls = {
            0x5B9: 1,
            0x5BA: 1,
            0x5BF: 2,
            0x5C4: 2,
            0x5BC: 3,
            0x5C1: 4,
            0x5C2: 1,
            0x5BD: 5,
        }.get(cp, 0)
        markmap[name] = (cls, buildAnchor(0, 0))
        classes[name] = 3
        cmap[cp] = name
        for t in f["cmap"].tables:
            if t.isUnicode():
                t.cmap[cp] = name
    for cp in sorted(set(cmap).intersection(range(0x5D0, 0x5F3))):
        c = chr(cp)
        n = cmap[cp]
        g = f["glyf"][n]
        classes[n] = 1
        mid = (g.xMin + g.xMax) // 2
        height = max(738, g.yMax + 107)
        center = {
            "ו": g.xMin - 45,
            "י": g.xMin + 12,
            "ש": (mid + g.xMax) // 2,
            "פ": mid + 74,
            "ב": mid - 25,
            "כ": mid - 39,
            "ג": g.xMin + 62,
            "צ": mid + 125,
        }.get(c, mid)
        bottom = -145 if c not in "ןףץ" else -218
        bases[n] = {
            0: buildAnchor(mid, bottom),
            1: buildAnchor(g.xMin + 48, height),
            2: buildAnchor(mid, height),
            3: buildAnchor(center, 294),
            4: buildAnchor(g.xMax - 48, height),
            5: buildAnchor(mid - 232, bottom),
        }
    sub = buildMarkBasePosSubtable(markmap, bases, f.getReverseGlyphMap(rebuild=True))
    table = f["GPOS"].table
    idx = len(table.LookupList.Lookup)
    table.LookupList.Lookup.append(buildLookup([sub]))
    table.LookupList.LookupCount = idx + 1
    for rec in table.FeatureList.FeatureRecord:
        if rec.FeatureTag == "mark":
            rec.Feature.LookupListIndex.append(idx)
            rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)
    # Some shapers fall back to built-in Hebrew heuristics unless this
    # script is explicitly registered in the positioning table.
    from copy import deepcopy

    record = deepcopy(
        next(r for r in table.ScriptList.ScriptRecord if r.ScriptTag == "DFLT")
    )
    record.ScriptTag = "hebr"
    lang = record.Script.DefaultLangSys
    lang.FeatureIndex = [
        i
        for i in lang.FeatureIndex
        if table.FeatureList.FeatureRecord[i].FeatureTag == "mark"
    ]
    lang.FeatureCount = len(lang.FeatureIndex)
    assert lang.FeatureCount
    table.ScriptList.ScriptRecord.append(record)
    table.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)
