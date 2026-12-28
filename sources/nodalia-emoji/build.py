# SPDX-License-Identifier: OFL-1.1
from cloth import cloth_mode,ClothPen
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
from portable import shape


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

def main(sample=None):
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
    lighting = {}
    for e, v in rows.items():
        if sample and e not in sample:continue
        a = draw(e, v[1])
        from revision23 import extra,ident as who,notes as changed
        detailed = extra(e, a)
        from revision23 import flat_master
        a = flat_master(e, a)
        def prepare(a):
            if who(e) in changed:return a
            from legibility import adjust
            from curves import smooth
            a=smooth(e,adjust(e,v[0],a))
            if e=="👻":
                from art import put
                a=put(a,50.5,50,1.14)
            if v[0] in ("People & Body","Symbols","Objects","Activities","Travel & Places","Animals & Nature") and len(a)<90 and not e.startswith('🫶'):
                from handforms import pack
                a=pack(a)
            # Leave a gutter for adjacent emoji at the 1000-unit advance. Transform
            # the whole composition once, including all mixed-tone halves.
            from art import put
            if e.startswith('🤼'):
                a=put(a,50,50,.993)
            elif '🫯' in e:
                # The fight cloud has longer rays than the new wrestling poses.
                a=put(a,50,50,.84)
            elif e[0] in '💩🙉🧚':
                a=put(a,50,50,.935)
            elif e[0] in '💫🧞':
                a=put(a,54.8,50)
            return a
        full = prepare(detailed) if detailed!=a else None
        a = prepare(a)
        assert a, (e, v[1])
        n = name(e)
        assigned[norm(e)] = e
        def outlines(a):
            ar = []
            # Merge adjacent fills of the same colour. Keep a consistent winding
            # for overlapping strokes, including the mirrored pieces.
            layers = []
            for c, group in groupby(a, key=lambda part: part[0]):
                key = tuple((d, m) for _, d, m in group)
                mode=cloth_mode(e,v[0],c)
                cachekey=(key,mode)
                if cachekey not in paths:
                    pen = TTGlyphPen(None)
                    for d, m in key:
                        tr = Transform(9, 0, 0, -9, 50, 800).transform(m)
                        area = AreaPen()
                        area.endPath = area.closePath
                        parse_path(d, TransformPen(area, tr))
                        target = pen if area.value < 0 else ReverseContourPen(pen)
                        dst=Cu2QuPen(target,1.15)
                        parse_path(d,TransformPen(ClothPen(dst,mode) if mode else dst,tr))
                    g = pen.glyph()
                    g.recalcBounds(None)
                    assert (
                        g.numberOfContours > 0
                        and 0 <= g.xMin <= g.xMax <= 1000
                        and -210 <= g.yMin <= g.yMax <= 890
                    ), (e, g.xMin, g.xMax, g.yMin, g.yMax)
                    g.flags[0] |= 0x40
                    paths[cachekey] = (f"l{len(paths)}", g)
                ar.append((paths[cachekey][0], colors.setdefault(c, len(colors))))
                layers.append(paths[cachekey][1])
            return ar,layers
        ar,layers=outlines(a)
        # Keep the pre-merge layer boundaries for COLR v1 materials.
        from revision18 import edits,ident,prev
        if (v[0] not in ("Smileys & Emotion","Flags") or ident(e) in edits or ident(e) in prev.edits or ident(e) in prev.prev.edits or ident(e) in prev.prev.prev.edits or ident(e) in prev.prev.prev.prev.edits or ident(e) in prev.prev.prev.prev.prev.edits or ident(e) in prev.prev.prev.prev.prev.prev.edits or ident(e) in prev.prev.prev.prev.prev.prev.prev.edits) and len(a)<135:
            from compact import compact,size
            flat=compact(a)
            if size(flat)<len(ar):
                lighting[n]=ar
                ar,_=outlines(flat)
        if full is not None:
            lighting[n],_=outlines(full)
        art[n] = ar
        base[n] = max(layers, key=lambda g: (g.xMax - g.xMin) * (g.yMax - g.yMin))
    if not sample:assert len(assigned) == len(rows) and len(set(map(tuple, art.values()))) == len(rows)-8
    (out/"materials.json").write_text(json.dumps(lighting,separators=(",",":")))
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
    # The layer bank is bounded after deduplication by shared_table.
    assert len(glyphs) < 65536 and all(0<len(a)<65536 for a in art.values())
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
            uniqueFontIdentifier="1.000;NODA;release;NodaliaEmojiPreview-Regular",
            version="Version 1.000",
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
    font["head"].fontRevision = 1.000
    font.recalcTimestamp = False
    font["CPAL"] = buildCPAL(
        [[tuple(x / 255 for x in bytes.fromhex(c)) + (1.0,) for c in colors]]
    )
    from flat_records import shared_table
    font["COLR"] = shared_table(art, font.getReverseGlyphMap())
    # Independently check the serialized count against the actual number of records.
    import struct
    bank=font["COLR"].data
    version,count,base_off,layer_off,n=struct.unpack_from(">HHIIH",bank)
    assert version==0 and len(bank)==layer_off+4*n and count==len(art)
    assert all(start+size<=n for _,start,size in struct.iter_unpack(">HHH",bank[base_off:layer_off]))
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
    for ext in ["ttf"] if sample else ["ttf", "woff", "woff2"]:
        font.flavor = None if ext == "ttf" else ext
        file = out / ("NodaliaEmojiPreview-Regular." + ext)
        font.save(file)
        f = TTFont(file, checkChecksums=2)
        assert (
            f.getBestCmap() == cmap
            and {k:[(l.name,l.colorID) for l in v] for k,v in f["COLR"].ColorLayers.items()} == art
            and ("GSUB" in f or (sample and not seq))
        )
    if sample:return
    tests = [k for k in all_rows if norm(k) in assigned]
    ttf = str(out / "NodaliaEmojiPreview-Regular.ttf")
    shaped = shape(ttf, tests)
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
