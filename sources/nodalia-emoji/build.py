# SPDX-License-Identifier: OFL-1.1
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.colorLib.builder import buildCPAL, buildCOLR
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.misc.transform import Transform
from inventory import rows, all_rows
from art import draw
import json, subprocess
from itertools import groupby
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.areaPen import AreaPen
import formats


def norm(e):
    return e.replace("\ufe0f", "")


def name(e):
    return "e" + "_".join(f"{ord(c):X}" for c in norm(e))


def glyph(d=None, m=Transform()):
    p = TTGlyphPen(None)
    if d:
        parse_path(
            d,
            TransformPen(
                Cu2QuPen(p, 1.15), Transform(9, 0, 0, -9, 50, 800).transform(m)
            ),
        )
    return p.glyph()


def require_masters(plan, drawn):
    missing=[key for key in plan.get("new_bases",[]) if not drawn.get(norm(key))]
    if missing:
        raise ValueError(f"Draw these first in additions.py: {missing!r}")

def main():
    from inventory import manifest
    from additions import custom
    require_masters(manifest,custom)
    out = Path("out")
    out.mkdir(exist_ok=True)
    colors = {}
    paths = {}
    base = {}
    art = {}
    assigned = {}
    for e, v in rows.items():
        a = draw(e, v[1])
        assert a, (e, v[1])
        n = name(e)
        assigned[norm(e)] = e
        ar = []
        # Merge adjacent fills of the same colour. Keep a consistent winding
        # for overlapping strokes, including the mirrored pieces.
        layers = []
        for c, group in groupby(a, key=lambda part: part[0]):
            key = tuple((d, m) for _, d, m in group)
            if key not in paths:
                pen = TTGlyphPen(None)
                for d, m in key:
                    tr = Transform(9, 0, 0, -9, 50, 800).transform(m)
                    area = AreaPen()
                    area.endPath = area.closePath
                    parse_path(d, TransformPen(area, tr))
                    target = pen if area.value < 0 else ReverseContourPen(pen)
                    parse_path(d, TransformPen(Cu2QuPen(target, 1.15), tr))
                g = pen.glyph()
                g.recalcBounds(None)
                assert (
                    g.numberOfContours > 0
                    and -80 <= g.xMin <= g.xMax <= 1080
                    and -210 <= g.yMin <= g.yMax <= 890
                ), (e, g.xMin, g.xMax, g.yMin, g.yMax)
                g.flags[0] |= 0x40
                paths[key] = (f"l{len(paths)}", g)
            ar.append((paths[key][0], colors.setdefault(c, len(colors))))
            layers.append(paths[key][1])
        art[n] = ar
        base[n] = max(layers, key=lambda g: (g.xMax - g.xMin) * (g.yMax - g.yMin))
    assert len(assigned) == len(rows) and len(set(map(tuple, art.values()))) == len(rows)-8
    (out/"expected.h").write_text(f"#define EXPECTED_EMOJI_COUNT {len(rows)}\n")
    cmap = {ord(k): name(k) for k in assigned if len(k) == 1}
    missing = set("".join(assigned)) - set(map(chr, cmap)) - {"\u200d"}
    from scene_symbols import label

    aux = {}
    invisible = {"joiner"}
    for ch in sorted(missing):
        cp = ord(ch)
        n = "part" + str(cp)
        cmap[cp] = n
        if cp == 0x20E3 or 0xE0020 <= cp <= 0xE007F:
            invisible.add(n)
            aux[n] = glyph()
        else:
            c = chr(cp - 127397) if 0x1F1E6 <= cp <= 0x1F1FF else ch
            ((_, d, t),) = label(c)
            aux[n] = glyph(d, t)
    cmap[8205] = "joiner"
    seq = [k for k in assigned if len(k) > 1]
    uvs = sorted(
        {
            (ord(k[i - 1]), 0xFE0F, None)
            for k in assigned.values()
            for i, c in enumerate(k)
            if c == "\ufe0f"
        }
    )
    glyphs = {
        ".notdef": glyph("M18 16 H82 V84 H18Z M26 24 V76 H74 V24Z"),
        "joiner": glyph(),
        **base,
        **aux,
        **dict(paths.values()),
    }
    assert max(len(glyphs), sum(map(len, art.values()))) < 65536
    print(
        len(base),
        "sequences,",
        len(paths),
        "paths,",
        sum(map(len, art.values())),
        "layers,",
        len(colors),
        "inks",
    )
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap, uvs)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (0 if n in invisible else 1000, g.xMin) for n, g in glyphs.items()}
    )
    fb.setupHorizontalHeader(ascent=900, descent=-220)
    fb.setupNameTable(
        dict(
            familyName="Nodalia Emoji Preview",
            styleName="Regular",
            fullName="Nodalia Emoji Preview Regular",
            psName="NodaliaEmojiPreview-Regular",
            uniqueFontIdentifier="0.400;NODA;NodaliaEmojiPreview-Regular",
            version="Version 0.400",
            copyright="Copyright 2026 The Nodalia Project Authors",
            licenseDescription="SIL Open Font License 1.1",
            licenseInfoURL="https://openfontlicense.org",
        )
    )
    fb.setupOS2(
        sTypoAscender=900,
        sTypoDescender=-220,
        usWinAscent=900,
        usWinDescent=220,
        fsSelection=0x40,
        achVendID="NODA",
    )
    fb.setupPost()
    font = fb.font
    font["head"].created = font["head"].modified = 3881001600
    font["head"].fontRevision = 0.4
    font.recalcTimestamp = False
    font["CPAL"] = buildCPAL(
        [[tuple(x / 255 for x in bytes.fromhex(c)) + (1.0,) for c in colors]]
    )
    font["COLR"] = buildCOLR(art, version=0, glyphMap=font.getReverseGlyphMap())
    rules = [
        "sub " + " ".join(cmap[ord(c)] for c in k) + " by " + name(k) + ";"
        for k in sorted(seq, key=lambda k: -len(k))
    ]
    addOpenTypeFeaturesFromString(
        font,
        "languagesystem DFLT dflt; languagesystem latn dflt; feature rlig { "
        + " ".join(rules)
        + " } rlig;",
    )
    for ext in ["ttf", "woff", "woff2"]:
        font.flavor = None if ext == "ttf" else ext
        file = out / ("NodaliaEmojiPreview-Regular." + ext)
        font.save(file)
        f = TTFont(file, checkChecksums=2)
        assert (
            f.getBestCmap() == cmap
            and len(f["COLR"].ColorLayers) == len(art)
            and "GSUB" in f
        )
    tests = [k for k in all_rows if norm(k) in assigned]
    ttf = str(out / "NodaliaEmojiPreview-Regular.ttf")
    shaped = subprocess.check_output(
        ["hb-shape", "--output-format=json", ttf],
        input="\n".join(tests) + "\n",
        text=True,
    ).splitlines()
    bad = []
    for e, line in zip(tests, shaped, strict=True):
        gs = json.loads(line)
        if len(gs) != 1 or gs[0]["g"] != name(e) or gs[0]["ax"] != 1000:
            bad.append((e, gs))
    print(len(tests), "shaping tests,", len(bad), "errors", bad[:2])
    assert not bad
    data = [[k, *v, norm(k) in assigned] for k, v in all_rows.items()]
    (out / "coverage.json").write_text(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    main()
