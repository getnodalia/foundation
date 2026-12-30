"""Builds Nodalia Arco and Nodalia Arco Técnica: every weight, upright and italic.

    python build.py OUT_DIR [Regular Bold ...]
"""
import io
import math
import os
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor

import pathops
from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

import greek_more
import languages
import latin
import letterforms
import marks
import more
import operators
import pictorial
import scripts
import symbols
from face import A, C, D, UPM, WEIGHTS, X, Face
from spacing import Metrics, accents

# characters Unicode keeps only as another name for one we have; not every program knows it
ALIAS = {0x37E: ";", 0x374: "\u02b9", 0x212A: "K", 0x212B: "\u00c5", 0x2126: "\u03a9", 0x1FBE: "\u03b9", 0x1FEE: "\u0385", 0x1FEF: "`", 0x1FFD: "\u00b4", 0x2329: "\u27e8", 0x232A: "\u27e9"}
VERSION = "1.200"
SLANT = 0.17
ASC, DESC, WIN_ASC, WIN_DESC = 970, 260, 1130, 330
COPYRIGHT = "Copyright 2026 The Nodalia Project Authors (https://github.com/getnodalia/foundation)"


def draw(stem, tech, slant):
    f = Face(stem, tech, slant)
    latin.lower(f); latin.upper(f); latin.figures(f)
    scripts.latin_more(f); scripts.cyrillic(f); scripts.greek(f)
    marks.place(f)
    symbols.all_symbols(f, stem)
    more.add(f, stem)
    operators.add(f); letterforms.add(f, stem); greek_more.add(f); pictorial.add(f, stem); languages.add(f)
    return f


def name_of(ch):
    if len(ch) > 1 and "." in ch:
        base, ext = ch.split(".", 1)
        return name_of(base) + "." + ext
    o = ord(ch)
    n = agl.UV2AGL.get(o)
    return n if n and o not in (0xB5, 0x2126, 0x2206) else ("uni%04X" if o < 0x10000 else "u%05X") % o


def tidy(p):
    """One clean outline: no overlaps, counters the right way round."""
    q = pathops.Path()
    p.draw(q.getPen(glyphSet=None))
    q.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
    return q


def blunt(steps, small=10.5):
    """Closes the tiny steps left where two parts meet a unit or two apart: one corner instead of two."""
    def bend(p, q, r):
        a, b = math.atan2(q[1] - p[1], q[0] - p[0]), math.atan2(r[1] - q[1], r[0] - q[0])
        return abs(math.degrees(math.remainder(b - a, math.tau)))

    out, start, sides = [], None, []
    for op, args in steps:
        if op == "moveTo":
            start, sides = args[0], []
            continue
        if op not in ("closePath", "endPath"):
            sides.append([op, *args])
            continue
        if math.dist(sides[-1][-1], start) > 0.01:
            sides.append(["lineTo", start])
        i = 0
        while i < len(sides) and len(sides) > 4:
            prev, side, after = sides[i - 1], sides[i], sides[(i + 1) % len(sides)]
            a, b = prev[-1], side[-1]
            before, then = prev[-2] if len(prev) > 2 else sides[i - 2][-1], after[1]
            if not 0 < math.dist(a, b) < small or any(math.dist(a, c) > small for c in side[1:]) or min(math.dist(before, a), math.dist(b, then)) < 2 \
                    or min(bend(before, a, b), bend(a, b, then)) < 25:
                i += 1
                continue
            at = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            u, v = (a[0] - before[0], a[1] - before[1]), (b[0] - then[0], b[1] - then[1])
            den = u[0] * v[1] - u[1] * v[0]
            if len(prev) == len(after) == 2 and den:    # between straight edges, where they would cross
                k = ((b[0] - a[0]) * v[1] - (b[1] - a[1]) * v[0]) / den
                if math.dist((k * u[0], k * u[1]), (0, 0)) < 2 * small:
                    at = a[0] + k * u[0], a[1] + k * u[1]
            prev[-1] = at
            del sides[i]
        out += [("moveTo", (sides[-1][-1],))] + [(side[0], tuple(side[1:])) for side in sides] + [("closePath", ())]
    return out


def tt(p, dx, slant):
    """Outline to TrueType curves, leaning it for the italic, without crumbs from the boolean step."""
    rec = RecordingPen()
    tidy(p).draw(rec)
    out, cur = RecordingPen(), None
    near = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) < 1.6
    for op, args in rec.value:
        if op == "moveTo":
            cur = args[0]
        elif op == "lineTo":
            if near(args[0], cur):
                continue
            cur = args[0]
        elif op in ("curveTo", "qCurveTo"):
            if near(args[-1], cur) and all(near(a, cur) for a in args):
                continue
            cur = args[-1]
        out.value.append((op, args))
    # drop specks the boolean step leaves behind
    whole, one = [], []
    for step in out.value:
        one.append(step)
        if step[0] in ("closePath", "endPath"):
            at = [q for _, args in one for q in args]
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(at, at[1:] + at[:1])) / 2
            if abs(area) > 90:
                whole += one
            one = []
    out.value = blunt(whole)
    g = TTGlyphPen(None)
    pen = TransformPen(Cu2QuPen(RoundingPen(g), 0.7, reverse_direction=True), (1, 0, slant, 1, dx, 0))
    out.replay(pen)
    return g.glyph()


def features(f, m, names, italic):
    n = lambda c: names[c]
    G = f.G
    has = lambda s: [c for c in s if c in G]
    o = ["languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn ROM; languagesystem latn MOL; languagesystem cyrl dflt; languagesystem grek dflt;"]
    lst = lambda cs: "[" + " ".join(cs) + "]"
    top = {k: v for k, v in marks.COMB.items() if k not in marks.BELOW and k != "horn"}
    low = {k: v for k, v in marks.COMB.items() if k in marks.BELOW}
    soft = [("i", "ı"), ("j", "ȷ"), ("і", "ı"), ("ј", "ȷ")]
    o.append("@TOP=%s;" % lst(n(chr(v)) for v in top.values()))
    o.append("feature ccmp { sub %s' @TOP by %s; } ccmp;" % (lst(n(a) for a, b in soft), lst(n(b) for a, b in soft)))
    ced = [(a, b) for a, b in zip("ŞşŢţ", "ȘșȚț")]
    o.append("feature locl { script latn; language ROM; %s language MOL; %s } locl;" % (("".join("sub %s by %s; " % (n(a), n(b)) for a, b in ced),) * 2))
    figs = "0123456789"
    pn = [(n(c), n(c + ".pnum")) for c in figs]
    o.append("feature pnum { %s } pnum;" % "".join("sub %s by %s; " % p for p in pn))
    o.append("feature tnum { %s } tnum;" % "".join("sub %s by %s; " % (b, a) for a, b in pn))
    if not f.tech:
        o.append("feature zero { sub %s by %s; } zero;" % (n("0"), n("0.zero")))
    else:
        o.append("feature ss01 { sub %s by %s; } ss01;" % (n("0"), n("0.zero")))
    sup, inf = "⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉"
    # every superior and inferior letter there is, in both directions a formula needs
    letters = lambda tag: [(a, c) for c in G if len(c) == 1 for d in [unicodedata.decomposition(c).split()] if len(d) == 2 and d[0] == tag for a in [chr(int(d[1], 16))] if a in G and a.isalpha() and c not in "ªº™℠"]
    first = lambda ps, seen: [p for p in ps if not (p[0] in seen or seen.add(p[0]))]
    more_up, more_dn = first(letters("<super>"), {"n"}), first(letters("<sub>"), set())
    pairs = lambda s: "".join("sub %s by %s; " % (n(a), n(b)) for a, b in list(zip(figs, s)) + (more_up if s == sup else more_dn))
    o.append("feature sups { %s sub plus by %s; sub %s by %s; sub n by %s; } sups;" % (pairs(sup), n("⁺"), n("−"), n("⁻"), n("ⁿ")))
    o.append("feature subs { %s } subs; feature sinf { %s } sinf;" % (pairs(inf), pairs(inf)))
    o.append("feature ordn { sub a by %s; sub o by %s; } ordn;" % (n("ª"), n("º")))
    o.append("lookup NUM { %s } NUM; lookup DEN { %s } DEN;" % ("".join("sub %s by %s; " % (n(a), n(a + ".numr")) for a in figs), "".join("sub %s by %s; " % (n(a), n(a + ".dnom")) for a in figs)))
    o.append("@FIG=%s; @NUMR=%s; @DNOM=%s; feature numr { lookup NUM; } numr; feature dnom { lookup DEN; } dnom;" % (lst(map(n, figs)), lst(n(c + ".numr") for c in figs), lst(n(c + ".dnom") for c in figs)))
    o.append("feature frac { lookup FR1 { sub @FIG' lookup NUM; } FR1; lookup FR2 { sub slash by fraction; } FR2; lookup FR3 { sub [fraction @DNOM] @NUMR' by @DNOM; } FR3; } frac;")
    cs = [c for c in G if c.endswith(".case")]
    o.append("feature case { %s } case;" % "".join("sub %s by %s; " % (n(c[:-5]), n(c)) for c in cs))
    # kerning
    K = m.kerns()
    likes = {}
    for c, gl in G.items():
        if gl.like:
            likes.setdefault(gl.like, []).append(c)
    fam = lambda c: [c] + likes.get(c, [])
    near = accents(m, K)
    lefts, rights = {}, {}
    for (a, b), v in K.items():
        lefts.setdefault(a, {})[b] = v; rights.setdefault(b, {})[a] = v
    lc, rc = {}, {}
    for a, r in lefts.items():
        lc.setdefault(tuple(sorted(r.items())), []).append(a)
    for b, r in rights.items():
        rc.setdefault(tuple(sorted(r.items())), []).append(b)
    rid = {}
    kern = []
    for i, v in enumerate(rc.values()):
        o.append("@R%d=%s;" % (i, lst(n(x) for c in v for x in fam(c))))
        for c in v:
            rid[c] = i
    kern += ["pos %s %s %d;" % (n(a), n(b), v) for (a, b), v in near.items()]
    for i, (r, v) in enumerate(lc.items()):
        o.append("@L%d=%s;" % (i, lst(n(x) for c in v for x in fam(c))))
        seen = {}
        for b, val in r:
            seen[rid[b]] = val
        kern += ["pos @L%d @R%d %d;" % (i, j, val) for j, val in seen.items()]
    o.append("feature kern { lookup K { %s } K; } kern;" % "\n".join(kern))
    # marks
    sl = SLANT if italic else 0
    base = []
    for k, v in {**top, **low}.items():
        y = 0 if k in low else X + 62
        base.append("markClass %s <anchor %d %d> @%s;" % (n(chr(v)), round(sl * y), y, "BOT" if k in low else "ABOVE"))
    o.append("\n".join(base))
    mk = []
    for c, cx in f.anchor.items():
        if c not in names or c not in m.dx:
            continue
        up = c.isupper()
        y = (C + 46) if up else (A + 40 if c in "bdfhklþđħłß" else X + 62)
        if G[c].like:
            y = max(y, G[c].shape.bounds[3] + 24)
        x = cx + m.dx[c] - round(sl * X / 2)
        mk.append("pos base %s <anchor %d %d> mark @ABOVE <anchor %d 0> mark @BOT;" % (n(c), round(x + sl * y), round(y), round(x)))
    o.append("feature mark { %s } mark;" % "\n".join(mk))
    y2 = X + 62 + 176
    o.append("feature mkmk { %s } mkmk;" % "".join("pos mark %s <anchor %d %d> mark @ABOVE;" % (n(chr(v)), round(sl * y2), y2) for v in top.values()))
    return "\n".join(o)


def extras(f, m):
    """Alternates that reuse a drawing: proportional figures, fractions, capital-height marks."""
    from face import Glyph
    from geom import shift
    for c in "0123456789":
        g = f.G[c]
        q = Glyph(g.shape, "C")
        f.G[c + ".pnum"] = q
        m.measure(c + ".pnum", q)
        up, dn = f.G["⁰¹²³⁴⁵⁶⁷⁸⁹"[int(c)]], f.G["₀₁₂₃₄₅₆₇₈₉"[int(c)]]
        for ext, src, y in ((".numr", up, 0), (".dnom", dn, 0)):
            b = src.shape.bounds
            sh = shift(src.shape, 0, (C - b[3]) if ext == ".numr" else -b[1])
            q = f.G[c + ext] = Glyph(sh, "s", lsb=26, rsb=26)
            m.measure(c + ext, q)
    for c in "-–—()[]{}«»‹›·•:@→←↔¡¿":
        g = f.G[c]
        dy = (C - X) / 2 if c not in "()[]{}¡¿@" else (30 if c not in "¡¿" else C - X)
        f.G[c + ".case"] = Glyph(shift(g.shape, 0, dy), "s", lsb=g.lsb, rsb=g.rsb)
        m.adv[c + ".case"], m.dx[c + ".case"] = m.adv[c], m.dx[c]


def build(out, tech, wname, italic):
    stem = WEIGHTS[wname][1]
    slant = SLANT if italic else 0.0
    lean = round(slant * X / 2)     # an italic leans about the middle of the lowercase
    f = draw(stem, tech, slant)
    m = Metrics(f)
    extras(f, m)
    order, glyphs, metrics, cmap, names = [".notdef", "space"], {}, {}, {}, {}
    p = TTGlyphPen(None)
    for q in (((60, 0), (60, C), (440, C), (440, 0)), ((130, 70), (370, 70), (370, C - 70), (130, C - 70))):
        p.moveTo(q[0]); [p.lineTo(z) for z in q[1:]]; p.closePath()
    glyphs[".notdef"], glyphs["space"] = p.glyph(), TTGlyphPen(None).glyph()
    sp = round(260 - f.g * 0.24 + (6 if tech else 0))
    metrics[".notdef"], metrics["space"] = (500, 60), (sp, 0)
    cmap.update({0x20: "space", 0xA0: "space"})
    blanks = {0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167, 0x2007: m.adv["0"], 0x2008: m.adv["."], 0x2009: 160, 0x200A: 80, 0x202F: 160, 0x205F: 222, 0x200B: 0, 0x200C: 0, 0x200D: 0, 0x200E: 0, 0x200F: 0, 0x202A: 0, 0x202B: 0, 0x202C: 0, 0x2066: 0, 0x2067: 0, 0x2068: 0, 0x2069: 0, 0x2060: 0, 0xFEFF: 0}
    for u, w in blanks.items():
        n = "uni%04X" % u
        order.append(n); glyphs[n] = TTGlyphPen(None).glyph(); metrics[n] = (w, 0); cmap[u] = n
    for ch, gl in f.G.items():
        n = names[ch] = name_of(ch)
        if n in glyphs:
            raise SystemExit("two drawings are called " + n)
        order.append(n)
        glyphs[n] = tt(gl.shape, m.dx[ch] - (lean if gl.zone != "m" else 0), slant)
        metrics[n] = (m.adv[ch], 0)
        if len(ch) == 1:
            cmap[ord(ch)] = n
    for code, ch in ALIAS.items():
        cmap[code] = names[ch]
    fam = "Nodalia Arco Técnica" if tech else "Nodalia Arco"
    ps = "NodaliaArcoTecnica" if tech else "NodaliaArco"
    return finish(out, fam, ps, wname, italic, f, order, glyphs, metrics, cmap, features(f, m, names, italic))


def finish(out, fam, ps, wname, italic, f, order, glyphs, metrics, cmap, fea, mono=0):
    """Puts the drawn glyphs in a font file."""
    wclass = WEIGHTS[wname][0]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (w, getattr(glyf[n], "xMin", 0) or 0) for n, (w, _) in metrics.items()})
    fb.setupHorizontalHeader(ascent=ASC, descent=-DESC, lineGap=0, caretSlopeRise=1000 if italic else 1, caretSlopeRun=round(SLANT * 1000) if italic else 0)
    ribbi = wname in ("Regular", "Bold")
    style = (wname + (" Italic" if italic else "")).replace("Regular Italic", "Italic")
    nm = {"copyright": COPYRIGHT, "familyName": fam if ribbi else fam + " " + wname,
          "styleName": style if ribbi else ("Italic" if italic else "Regular"),
          "uniqueFontIdentifier": "%s;NODA;%s-%s" % (VERSION, ps, style.replace(" ", "")),
          "fullName": fam + " " + style, "version": "Version " + VERSION, "psName": ps + "-" + style.replace(" ", ""),
          "manufacturer": "Nodalia", "designer": "The Nodalia Project Authors", "vendorURL": "https://getnodalia.com",
          "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
          "licenseInfoURL": "https://openfontlicense.org"}
    if not ribbi:
        nm["typographicFamily"], nm["typographicSubfamily"] = fam, style
    fb.setupNameTable(nm, mac=False)
    sel = (1 << 7) | (1 if italic else 0) | (1 << 5 if wname == "Bold" else 0) | (1 << 6 if style == "Regular" else 0)
    fb.setupOS2(version=4, usWeightClass=wclass, usWidthClass=5, fsType=0, achVendID="NODA", fsSelection=sel,
                sTypoAscender=ASC, sTypoDescender=-DESC, sTypoLineGap=0, usWinAscent=WIN_ASC, usWinDescent=WIN_DESC,
                sxHeight=X, sCapHeight=C, yStrikeoutPosition=round(X * 0.56), yStrikeoutSize=round(f.t),
                ulCodePageRange1=0b10000000000000001111 | (1 << 8) | (1 << 7) | (1 << 29))
    fb.font["OS/2"].recalcUnicodeRanges(fb.font); fb.font["OS/2"].recalcAvgCharWidth(fb.font)
    pan = fb.font["OS/2"].panose
    pan.bFamilyType, pan.bSerifStyle, pan.bWeight = 2, 11, {300: 3, 400: 5, 500: 6, 600: 7, 700: 8, 800: 9}[wclass]
    fb.setupPost(italicAngle=round(-math.degrees(math.atan(SLANT)), 2) if italic else 0, underlinePosition=-110, underlineThickness=round(f.t * 0.85))
    fb.font["head"].macStyle = (1 if wname == "Bold" else 0) | (2 if italic else 0)
    fb.font["head"].fontRevision = float(VERSION)
    fb.font["head"].flags = 0b11
    fb.font["head"].created = fb.font["head"].modified = 3849120000    # fixed, so builds repeat byte for byte
    fb.font.recalcTimestamp = False
    if mono:
        pan.bProportion = 9
        fb.font["post"].isFixedPitch = 1
        fb.font["OS/2"].xAvgCharWidth = mono
    addOpenTypeFeaturesFromString(fb.font, fea)
    from fontTools.ttLib import newTable
    gasp = fb.font["gasp"] = newTable("gasp"); gasp.gaspRange = {0xFFFF: 0x000A}
    prep = fb.font["prep"] = newTable("prep")
    from fontTools.ttLib.tables.ttProgram import Program
    prep.program = Program(); prep.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    path = os.path.join(out, "%s-%s.ttf" % (ps, style.replace(" ", "")))
    fb.save(path)
    return path, len(order), os.path.getsize(path)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    want = sys.argv[2:] or list(WEIGHTS)
    jobs = [(out, t, w, i) for t in (False, True) for w in want for i in (False, True)]
    if os.environ.get("ONLY"):
        jobs = [j for j in jobs if os.environ["ONLY"] == ("T" if j[1] else "A") + ("i" if j[3] else "r")]
    with ProcessPoolExecutor() as ex:
        for r in ex.map(build, *zip(*jobs)):
            print("%-70s %5d glyphs %4d KB" % (r[0], r[1], r[2] // 1024))
