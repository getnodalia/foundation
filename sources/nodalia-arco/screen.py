# SPDX-License-Identifier: OFL-1.1
"""Small-size vertical TrueType fitting for Arco. No horizontal metric changes."""

from array import array
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program
from collections import defaultdict


def bytecode(lines):
    program = Program()
    program.fromAssembly(lines)
    return program


def push(*args):
    return "PUSH[] " + " ".join(str(v) for v in args)


def hint(font):
    # Register shared vertical zones in font units. CVT values are scaled by
    # the interpreter. At low resolutions the prep program snaps each zone
    # once per size; all glyphs then share the same fitted coordinates.
    weight = font["OS/2"].usWeightClass
    stem = {300: 58, 400: 78, 500: 94, 600: 106, 700: 120, 800: 133}[weight]
    values = [
        0,
        535,
        715,
        760,
        -210,
        stem,
        535 - stem,
        715 - stem,
        -210 + stem,
        760 - stem,
        660,
    ]
    font["cvt "] = newTable("cvt ")
    font["cvt "].values = array("h", values)
    code = font["prep"].program.getAssembly() + ["SVTCA[0]"]
    # Coordinates are in 26.6 pixels. Retain some fractional stroke weight
    # instead of forcing all six weights to a single black pixel.
    for size in range(9, 21):
        snap = lambda y: 64 * round(size * y / 1000)
        x = snap(535)
        cap = snap(715)
        asc = max(cap, snap(760))
        desc = snap(-210)
        thickness = max(47 if weight == 300 else 57, round(64 * size * stem / 1000))
        dot = max(x + 42, asc - max(64, thickness))
        fitted = [
            0,
            x,
            cap,
            asc,
            desc,
            thickness,
            x - thickness,
            cap - thickness,
            desc + thickness,
            asc - thickness,
            dot,
        ]
        code.extend(["MPPEM[]", push(size), "EQ[]", "IF[]"])
        for idx, v in enumerate(fitted):
            code.extend([push(idx, v), "WCVTP[]"])
        code.append("EIF[]")
    font["prep"].program = bytecode(code)
    font["head"].flags |= 4
    font["gasp"].version = 1
    font["gasp"].gaspRange = {8: 10, 20: 15, 65535: 10}
    font["maxp"].maxStackElements = 128
    font["maxp"].maxSizeOfInstructions = len(font["prep"].program.getBytecode())
    cmap = font.getBestCmap()
    selected = {
        n
        for u, n in cmap.items()
        if (
            u <= 0x52F
            or 0x530 <= u <= 0x5FF
            or 0x10D0 <= u <= 0x10FF
            or 0x1C90 <= u < 0x2000
        )
        and font["hmtx"][n][0] > 0
    }
    selected.update(n for n in font.getGlyphOrder() if n.endswith((".pnum", ".zero")))
    count = 0
    for name in sorted(selected):
        g = font["glyf"][name]
        if g.numberOfContours <= 0:
            continue
        assert not g.program.getBytecode()
        groups = defaultdict(list)
        start = 0
        for stop in g.endPtsOfContours:
            heights = [y for _, y in g.coordinates[start : stop + 1]]
            lo, hi = min(heights), max(heights)
            # Avoid snapping through a curve or treating a crossbar as an
            # ascender. Keep small accents independent of base-letter zones.
            if hi - lo > 155 or (
                lo > 630 and hi < 790 and name in ("i", "j", "dotaccent", "Idotaccent")
            ):
                for i, y in enumerate(heights, start):
                    for idx, v in enumerate(values):
                        if idx == 10 and lo < 620:
                            continue
                        if (
                            idx >= 5
                            and y not in (lo, hi)
                            and not (y == stem or y == 715 - stem)
                        ):
                            continue
                        if abs(v - y) <= (12 if idx < 5 else 7):
                            groups[idx].append(i)
                            break
            start = stop + 1
        if not groups:
            continue
        # Interpolate untouched points per contour. Avoid dragging a short
        # contour by only its lower edge (e.g. punctuation and accents).
        commands = [
            "MPPEM[]",
            push(9),
            "GTEQ[]",
            "MPPEM[]",
            push(20),
            "LTEQ[]",
            "AND[]",
            "IF[]",
            "SVTCA[0]",
        ]
        for idx, points in groups.items():
            commands.extend([push(points[0], idx), "MIAP[0]"])
            for j in range(1, len(points), 64):
                batch = points[j : j + 64]
                commands.extend([push(*batch, len(batch)), "SLOOP[]", "ALIGNRP[]"])
        commands.extend(["IUP[0]", "EIF[]"])
        g.program = bytecode(commands)
        font["maxp"].maxSizeOfInstructions = max(
            font["maxp"].maxSizeOfInstructions, len(g.program.getBytecode())
        )
        count += 1
    return count


if __name__ == "__main__":
    from fontTools.ttLib import TTFont
    import sys

    f = TTFont(sys.argv[1])
    print(hint(f))
    f.save(sys.argv[2])
