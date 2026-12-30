"""Accents: drawn once on the baseline around x = 0, then placed on the letters."""
import math
import unicodedata

from face import A, C, D, OV, X
from geom import clip, poly, rect, shift, union

COMB = {"grave": 0x300, "acute": 0x301, "circ": 0x302, "tilde": 0x303, "macron": 0x304, "breve": 0x306, "dot": 0x307,
        "dier": 0x308, "hook": 0x309, "ring": 0x30A, "dacute": 0x30B, "caron": 0x30C, "dgrave": 0x30F, "ibreve": 0x311,
        "commaup": 0x312, "horn": 0x31B, "dotbelow": 0x323, "comma": 0x326, "cedilla": 0x327, "ogonek": 0x328, "macronbelow": 0x331,
        "ringbelow": 0x325, "circbelow": 0x32D, "brevebelow": 0x32E, "tildebelow": 0x330, "dierbelow": 0x324}
NAME = {v: k for k, v in COMB.items()}
BELOW = {"dotbelow", "comma", "cedilla", "ogonek", "macronbelow", "ringbelow", "circbelow", "brevebelow", "tildebelow", "dierbelow"}


def draw(f, cap):
    s = (f.s if not cap else f.sc) * (0.84 - f.g * 0.0010)
    t = (f.t if not cap else f.tc) * (0.86 - f.g * 0.0010)
    S = f.S
    st = lambda sk, a=None, b=None: f.st(sk, a or s, b or t)
    h = 128 if cap else 146
    M = {}
    def slope(x0, x1, y0=0, y1=h, thin=0.80):
        return f.dg(x0, y0, x1, y1, s * thin, s * 1.22)
    # long and well inclined: a short, steep one reads as the dot of an i at 13 px ("Título")
    a = 74 + max(f.g, 0) * 0.10
    M["acute"] = slope(-a, a + 8, y1=h + (8 if cap else 28), thin=0.78)
    M["grave"] = slope(a, -a - 8, y1=h + (8 if cap else 28), thin=0.78)
    M["acute2"], M["grave2"] = slope(-44, 50), slope(44, -50)    # beside or over another accent there is no room for that
    c = 104 + f.g * 0.12
    M["circ"] = clip([f.dg(-c, 0, -4, h, s * 0.94, s), f.dg(c, 0, 4, h, s * 0.94, s)], rect(-400, 0, 400, h))
    M["caron"] = clip([f.dg(-4, 0, -c, h, s, s * 0.94), f.dg(4, 0, c, h, s, s * 0.94)], rect(-400, 0, 400, h))
    nd = f.nd * (0.90 - f.g * 0.0006)
    dy = 6 + nd / 2
    M["dot"] = f.node(0, dy + 2, nd * 1.06)
    off = nd * 0.5 + 34 - f.g * 0.05
    M["dier"] = union(f.node(-off, dy, nd), f.node(off, dy, nd))
    M["macron"] = f.hb(-124, 124, t / 2 + 26, t)
    y0 = t / 2
    M["tilde"] = shift(st(S(-136, y0 - 4).C(-124, h * 0.86, -62, h * 0.86, 0, h * 0.48).C(62, h * 0.10, 124, h * 0.10, 136, h * 0.96 - y0 + 4), t * 0.98 - max(f.g, 0) * 0.22, t * 0.88 - max(f.g, 0) * 0.18), 0, 6 + max(f.g, 0) * 0.16)
    r = 112 + f.g * 0.1
    M["breve"] = st(S(-r, h).L(-r, h - 4).V(0, t / 2, k=0.60).H(r, h - 4, k=0.60).L(r, h), s * (0.92 - max(f.g, 0) * 0.0022), t * (1 - max(f.g, 0) * 0.0014))
    M["ibreve"] = st(S(-r, 0).L(-r, 4).V(0, h - t / 2, k=0.60).H(r, 4, k=0.60).L(r, 0), s * (0.92 - max(f.g, 0) * 0.0022), t * (1 - max(f.g, 0) * 0.0014))
    q = 92 + f.g * 0.30
    M["ring"] = f.ring(-q, -8, q, 2 * q - 14, s * (0.80 - max(f.g, 0) * 0.0026), t * (0.84 - max(f.g, 0) * 0.0026))
    w = max(f.g, 0) * 0.25
    M["dacute"] = shift(union(slope(-104 - w, -26 - w, thin=0.74), slope(38 + w, 116 + w, thin=0.74)), 0, max(f.g, 0) * 0.14)
    M["dgrave"] = union(slope(-26 - w, -104 - w, thin=0.74), slope(116 + w, 38 + w, thin=0.74))
    hs, ht = s * (0.76 - max(f.g, 0) * 0.0028), t * (0.76 - max(f.g, 0) * 0.0028)    # small and open: it cannot carry the letter's weight
    hr = 60 + max(f.g, 0) * 0.22
    M["hook"] = st(S(-hr, 118).V(-2, 184 - ht / 2, k=0.58).H(hr, 124, k=0.58).C(hr, 74, 6, 84, 6, 0), hs, ht)
    M["commaup"] = shift(union(f.comma(0, 0, nd)), 0, nd)
    # below the line: drawn hanging from y = 0
    M["dotbelow"] = f.node(0, -48 - nd / 2, nd)
    cn = nd * (0.94 - max(f.g, 0) * 0.0012)
    M["comma"] = shift(union(f.comma(0, 0, cn)), nd * 0.06, -44 - cn / 2)
    cw, ct = s * 0.74, t * 0.80
    M["cedilla"] = union(rect(-cw / 2, -58, cw / 2, 12), st(S(-cw / 2, -58 + ct * 0.1).L(8, -58 + ct * 0.1).H(98, -122).V(4, -182).L(-82, -182), cw, ct))
    M["ogonek"] = st(S(50, 40).C(-46, -36, -78, -84, -72, -126).C(-66, -172, -10, -186, 56, -166), s * 0.78, t * 0.80)
    M["macronbelow"] = f.hb(-130, 130, -62 - t / 2, t)
    for m, a in {"ringbelow": "ring", "circbelow": "circ", "brevebelow": "breve", "tildebelow": "tilde", "dierbelow": "dier"}.items():
        M[m] = shift(M[a], 0, -52 - M[a].bounds[3])
    return M


def dieresis(f, accent, y):
    """Two dots with an accent standing between them."""
    n = f.nd * (0.86 - max(f.g, 0) * 0.0022)
    b = accent.bounds
    return [f.node(b[0] - 26 - n / 2, y, n), f.node(b[2] + 26 + n / 2, y, n)]


GREEK_ACCENT = "άέήίόύώΐΰϊϋΆΈΉΊΌΎΏΪΫ"

LATIN = ("ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿ"
         "ĀāĂăĄąĆćĈĉĊċČčĎďĒēĔĕĖėĘęĚěĜĝĞğĠġĢģĤĥĨĩĪīĬĭĮįİĴĵĶķĹĺĻļĽľŃńŅņŇňŌōŎŏŐőŔŕŖŗŘřŚśŜŝŞşŠšŢţŤťŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽž"
         "ǍǎǏǐǑǒǓǔǦǧǨǩǪǫǴǵǸǹǺǻǼǽǾǿȀȁȂȃȄȅȆȇȈȉȊȋȌȍȎȏȐȑȒȓȔȕȖȗȘșȚțȞȟȦȧȨȩȮȯȲȳ"
         "ḂḃḊḋḌḍḎḏḞḟḤḥḲḳḶḷḺḻṀṁṂṃṆṇṈṉṖṗṘṙṚṛṞṟṠṡṢṣṪṫṬṭṮṯẀẁẂẃẄẅẆẇẈẉẎẏẐẑẒẓẔẕ")
VIET = "ẠạẢảẤấẦầẨẩẪẫẬậẮắẰằẲẳẴẵẶặẸẹẺẻẼẽẾếỀềỂểỄễỆệỈỉỊịỌọỎỏỐốỒồỔổỖỗỘộỚớỜờỞởỠỡỢợỤụỦủỨứỪừỬửỮữỰựỲỳỴỵỶỷỸỹ"
CYR = "ЁёЙйЎўЇїЃѓЌќЍѝЀѐ"

def composites(G):
    """Every other letter that is a drawn letter and marks we have."""
    out = ""
    for a, b in ((0xC0, 0x250), (0x400, 0x530), (0x1E00, 0x1F00)):
        for ch in map(chr, range(a, b)):
            d = unicodedata.normalize("NFD", ch)
            if len(d) > 1 and ch not in "ơưƠƯ" and ch not in LATIN + VIET + CYR and d[0] in G and all(ord(c) in NAME for c in d[1:]):
                out += ch
    return out


ALT_CARON = "ďľťĽ"


def place(f):
    G = f.G
    low, cap = draw(f, False), draw(f, True)
    f.marks_low, f.marks_cap = low, cap
    s, t, g = f.s, f.t, f.g
    def mid(ch):
        b = G[ch].shape.bounds
        if ch in f.mids:
            return f.mids[ch]
        fix = {"a": (b[0] + b[2]) / 2 - (0 if f.slant else 6), "g": (f.bw) / 2, "u": f.nw / 2, "ư": f.nw / 2, "ơ": f.ow / 2, "Ơ": f.Ow / 2,
               "Ư": (556 + g * 0.9) / 2, "h": s / 2, "d": f.bw / 2, "e": f.ow / 2 - 2, "c": f.ow / 2 - 16, "C": f.Ow / 2 + 4, "G": f.Ow / 2 + 4,
               "L": (f.sc / 2 + 60), "l": s / 2 if not f.tech else 127, "ь": 0, "R": 240 + g * .4, "E": 236 + g * .45, "к": 230 + g * .4, "г": 190 + g * .4,
               "t": 74 + s / 2, "f": 74 + s / 2 + 30, "J": (404 + g * .85) - f.sc / 2, "ȷ": 146 + g * 0.2, "Æ": 560 + g, "æ": (442 + g * .8), "η": f.nw / 2, "α": f.bw / 2,
               "ι": s / 2, "ı": s / 2 if not f.tech else (318 + g * .65) * 0.53 - 6, "І": f.sc / 2, "D": 270 + g * .4, "Г": 230, "К": 300, "K": 290 + g * .4, "k": 250}
        if f.tech and ch in ("I", "І", "Ι"):
            return (b[0] + b[2]) / 2
        return fix.get(ch, (b[0] + b[2]) / 2)
    foot = {**{"a": (442 + g * 0.8) - s * 0.62 if not f.slant else f.bw - s * 0.62, "e": f.ow * 0.62, "u": f.nw - s * 0.62, "i": s * 0.5 if not f.tech else 200, "A": 636 + g * 0.8 - f.sc * 0.7,
            "E": 450 + g * 0.95 - f.sc * 0.8, "I": f.sc * 0.5 if not f.tech else 160, "U": (556 + g * 0.9) * 0.58, "o": f.ow * 0.56, "O": f.Ow * 0.56}, **f.feet}
    dotless = {"i": "ı", "j": "ȷ", "і": "ı"}
    top = lambda ch: G[ch].shape.bounds[3]
    capital = lambda ch: ch.isupper()
    # spacing and combining accents
    f.anchor = {}
    for ch in list(G):
        if len(ch) == 1 and ch.isalpha() and ord(ch) < 0x530:
            f.anchor[ch] = mid(ch)
    for ch in LATIN + VIET + CYR + composites(G):
        d = unicodedata.normalize("NFD", ch)
        base, ms = d[0], [NAME[ord(c)] for c in d[1:]]
        if "horn" in ms:
            base = {"o": "ơ", "O": "Ơ", "u": "ư", "U": "Ư"}[base]
            ms.remove("horn")
        up = capital(base)
        M = cap if up else low
        body = base
        above = [m for m in ms if m not in BELOW]
        if above and base in dotless:
            body = dotless[base]
        g0 = G[body]
        cx = mid(body)
        parts = [g0.shape]
        h = C if up else X
        tall = base in "bdfhklt"
        y = (h + (46 if up else 62)) if not tall else A + 40
        if base == "t":
            y = X + 138 + 40
        if ch in ALT_CARON:
            b = G[base].shape.bounds
            x = f.beside.get(ch) or {"ď": f.bw + 46, "ľ": s + 48 + (100 if f.tech else 0), "ť": 74 + s + 66, "Ľ": 210 + g * 0.3}[ch]
            hi = A if ch != "ť" else A + 24
            hi = C if ch == "Ľ" else hi
            parts.append(clip(f.dg(x - 14, hi - 196, x + 34, hi, s * 0.62, s * 0.98), rect(-900, 0, 2000, hi)))
            above = []
        if ch == "ģ":
            parts.append(shift(turn0(union(low["comma"])), cx, X + 40))
            ms = []
            above = []
        # two accents on a vowel: the second goes beside the circumflex, or over the breve
        if len(above) == 2:
            a1, a2 = above
            m2 = M.get(a2 + "2", M[a2])
            k = 0.86
            if a1 == "circ" and a2 in ("acute", "grave", "hook"):
                parts.append(shift(M["circ"], cx, y - 6))
                dx = {"acute": 172, "grave": -172, "hook": 158}[a2]
                parts.append(shift(m2, cx + math.copysign(abs(dx) + max(g, 0) * (0.90 if a2 != "hook" else 0.95) + min(g, 0) * 0.35, dx), y + (80 if a2 != "hook" else 44)))
            elif a1 == "circ":
                parts += [shift(M["circ"], cx, y - 6), shift(m2, cx, y + (128 if up else 146) + 26)]
            elif a1 == "breve":
                parts += [shift(M["breve"], cx, y - 6), shift(m2, cx, y + (128 if up else 146) + (14 if a2 != "hook" else 4))]
            elif a1 == "ring":
                parts += [shift(M["ring"], cx, y - 14), shift(m2, cx + 10, y + 178 + max(g, 0) * 0.62)]
            elif a1 == "dier":
                parts += [shift(M["dier"], cx, y), shift(m2, cx, y + 150 + max(g, 0) * .32)]
            else:
                parts += [shift(M[a1], cx, y), shift(m2, cx, y + 160 + max(g, 0) * .32)]
        elif len(above) == 1:
            m = above[0]
            yy = y - (14 if m == "ring" else 0)
            if m == "dot" and not up and not tall:
                yy = f.doty - low["dot"].bounds[3] / 2 - low["dot"].bounds[1] / 2
            parts.append(shift(M[m], cx, yy))
        for m in ms:
            if m in ("cedilla", "ogonek"):
                x = foot.get(base, cx) if m == "ogonek" else {"c": f.ow * 0.49, "C": f.Ow * 0.50, "s": (424 + g * .72) * .49, "S": (518 + g * .84) * .49}.get(base, cx)
                parts.append(shift(M[m], x, 0))
            elif m in BELOW:
                x = {"y": cx + 118, "Y": cx, "g": cx, "k": 230 + g * .4, "K": 290, "r": s / 2, "l": s / 2 if not f.tech else 190, "L": 230, "R": 270, "a": cx + 10,
                     "h": f.nw / 2, "b": f.bw / 2, "t": cx + 40, "T": cx, "n": f.nw / 2, **f.unders}.get(base, cx)
                parts.append(shift(M[m], x, 0))
        G[ch] = type(g0)(union(parts), g0.zone, like=body)
        f.anchor[ch] = cx
    # Greek: the tonos is a steeper stroke, and sits before a capital
    s_ = s * 0.92
    def tonos(h, x=0):
        return f.dg(x - 14, 0, x + 26, h, s_ * 0.72, s_ * 1.06)
    ton = tonos(158)
    for ch in GREEK_ACCENT:
        d = unicodedata.normalize("NFD", ch)
        base, ms = d[0], [ord(c) for c in d[1:]]
        up = capital(base)
        g0 = G[base]
        cx = {"α": f.bw / 2 - 8, "ε": 220 + g * .35, "η": f.nw / 2 + 4, "ι": s / 2, "ο": f.ow / 2, "υ": f.nw / 2 + 2, "ω": 360 + g * .65}.get(base, mid(base))
        parts = [g0.shape]
        if up and 0x301 in ms:
            x0 = {"Α": -10, "Ο": -30, "Ω": -34, "Υ": -70}.get(base, -96 - g * .3)
            parts.append(shift(tonos(172), x0 if base != "Α" else 18, C - 172))
        elif up:
            parts.append(shift(cap["dier"], cx, C + 46))
        elif len(ms) == 2:
            parts += [shift(q, cx, X + 62) for q in dieresis(f, ton, low["dier"].bounds[3] / 2)] + [shift(ton, cx, X + 66)]
        elif ms[0] == 0x301:
            parts.append(shift(ton, cx, X + 62))
        else:
            parts.append(shift(low["dier"], cx, X + 62))
        G[ch] = type(g0)(union(parts), g0.zone, like=base if not (up and 0x301 in ms) else None)
    # spacing versions
    for ch, m in {"´": "acute", "`": "grave", "ˆ": "circ", "˜": "tilde", "¯": "macron", "˘": "breve", "˙": "dot", "¨": "dier", "˚": "ring", "˝": "dacute", "ˇ": "caron"}.items():
        f.put(ch, shift(low[m], 0, X + 62), zone="s", lsb=60, rsb=60)
    f.put("¸", low["cedilla"], zone="s", lsb=60, rsb=60)
    f.put("˛", low["ogonek"], zone="s", lsb=60, rsb=60)
    f.put("΄", shift(ton, 0, X + 62), zone="s", lsb=60, rsb=60)
    f.put("΅", shift(union(ton, dieresis(f, ton, 60)), 0, X + 62), zone="s", lsb=60, rsb=60)
    # combining, zero width, anchored
    for m, cp in COMB.items():
        if m == "horn":
            continue
        sh = low[m]
        f.put(chr(cp), shift(sh, 0, 0 if m in BELOW else X + 62), zone="m", adv=0)


def turn0(p):
    from geom import affine
    b = p.bounds
    q = affine(p, a=-1, d=-1)
    return shift(q, 0, -q.bounds[1])
