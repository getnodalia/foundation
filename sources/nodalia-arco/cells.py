"""What terminals draw with: frames, blocks, shades, Braille and prompt separators, edge to edge of the cell."""
import unicodedata

import pathops

from geom import minus, poly, rect, stroke, union, Skel

WEIGHT = {"LIGHT": 1, "SINGLE": 1, "HEAVY": 2, "DOUBLE": 3}
WAYS = {"LEFT": "l", "RIGHT": "r", "UP": "u", "DOWN": "d", "VERTICAL": "ud", "HORIZONTAL": "lr"}


def arms(name):
    """{l, u, r, d: weight} read from the character's own Unicode name."""
    words = name.split()
    first = words[0] in WEIGHT      # the weight comes before its directions, or after them
    out, now, held = {}, None, []
    for w in words:
        if w in WEIGHT:
            now = WEIGHT[w]
            if not first:
                out.update(dict.fromkeys(held, now)); held = []
        elif w in WAYS:
            if first:
                out.update(dict.fromkeys(WAYS[w], now))
            else:
                held += WAYS[w]
    return out


def draw(f, W, top, bot):
    out = {}
    w, h = f.t * 0.92, f.t * 0.92 + 78 + max(f.g, 0) * 0.2
    if f.g > 40:
        w = 0.92 * f.t - (f.g - 40) * 0.35      # frames thicken less than letters
    gap = max(74, w / 2 + 38)
    cx, cy = W / 2, (top + bot) / 2
    lap = 14                                    # past the cell, so no seam shows between two of them
    L, R, T, B_ = -lap, W + lap, top + lap, bot - lap
    thick = {0: 0, 1: w, 2: h, 3: 2 * gap + w}

    def bar(way, half, back):
        """An arm of the given half width, running on past the centre by back."""
        return {"l": rect(L, cy - half, cx + back, cy + half), "r": rect(cx - back, cy - half, R, cy + half),
                "u": rect(cx - half, cy - back, cx + half, T), "d": rect(cx - half, B_, cx + half, cy + back)}[way]

    def frame(a):
        across = lambda way: ("u", "d") if way in "lr" else ("l", "r")
        other = {"l": "r", "r": "l", "u": "d", "d": "u"}
        parts, holes, over = [], [], []
        for way, k in a.items():
            side = max(thick[a.get(q, 0)] for q in across(way)) / 2
            parts.append(bar(way, thick[k] / 2, side))
            if k == 3:
                cross = [a.get(q, 0) for q in across(way)]
                if a.get(other[way]) == 3:
                    back = 0
                elif 3 in cross:
                    back = gap - w / 2
                elif any(cross):
                    back = -w / 2
                else:
                    back = 0
                holes.append(bar(way, gap - w / 2, back))
                if a.get(other[way]) == 3 and all(q == 1 for q in cross):
                    over += [bar(q, w / 2, 0) for q in across(way)]
        shape = minus(union(*parts), *holes) if holes else union(*parts)
        return union(shape, *over) if over else shape

    for u in range(0x2500, 0x2580):
        ch = chr(u)
        name = unicodedata.name(ch)[len("BOX DRAWINGS "):]
        if "DASH" in name:
            n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[1]]
            th = (w if name.startswith("LIGHT") else h) / 2
            flat = "HORIZONTAL" in name
            a, b = (0, W) if flat else (bot, top)
            step = (b - a) / n
            cut = step * (0.30 if flat else 0.24)
            spans = [(a + i * step + cut / 2, a + (i + 1) * step - cut / 2) for i in range(n)]
            out[ch] = union(*[rect(p, cy - th, q, cy + th) if flat else rect(cx - th, p, cx + th, q) for p, q in spans])
        elif "ARC" in name:
            r = 250
            sx, sy = (1 if "RIGHT" in name else -1), (1 if "UP" in name else -1)
            sk = Skel(cx, T if sy > 0 else B_, k=0.5523).L(cx, cy + sy * r).V(cx + sx * r, cy).L(R if sx > 0 else L, cy)
            out[ch] = stroke(sk, w, w)
        elif "DIAGONAL" in name:
            q = w * 0.56 * ((top - bot) ** 2 + W * W) ** 0.5 / (top - bot)
            up, dn = poly((-q, bot), (q, bot), (W + q, top), (W - q, top)), poly((W - q, bot), (W + q, bot), (q, top), (-q, top))
            out[ch] = up if "RIGHT TO LOWER LEFT" in name and "CROSS" not in name else dn if "LEFT TO LOWER RIGHT" in name else union(up, dn)
        else:
            out[ch] = frame(arms(name))
    H = top - bot
    # blocks
    for i in range(1, 9):
        out[chr(0x2580 + i)] = rect(0, bot, W, bot + H * i / 8)
        out[chr(0x2590 - i)] = rect(0, bot, W * i / 8, top)
    out["█"] = rect(0, bot, W, top)
    out["▀"] = rect(0, cy, W, top); out["▐"] = rect(cx, bot, W, top); out["▔"] = rect(0, top - H / 8, W, top); out["▕"] = rect(W * 7 / 8, bot, W, top)
    nx, ny = 6, 12
    a, b = W / nx, H / ny
    sq = lambda i, j, k: rect((i + .5 - k / 2) * a, bot + (j + .5 - k / 2) * b, (i + .5 + k / 2) * a, bot + (j + .5 + k / 2) * b)
    even = [(i, j) for i in range(nx) for j in range(ny) if (i + j) % 2 == 0]
    odd = [(i, j) for i in range(nx) for j in range(ny) if (i + j) % 2]
    out["░"] = union(*[sq(i, j, .70) for i, j in even]); out["▒"] = union(*[sq(i, j, .985) for i, j in even])
    out["▓"] = minus(rect(0, bot, W, top), *[sq(i, j, .70) for i, j in odd])
    q = {1: rect(0, cy, cx, top), 2: rect(cx, cy, W, top), 3: rect(0, bot, cx, cy), 4: rect(cx, bot, W, cy)}
    for ch, n in zip("▖▗▘▙▚▛▜▝▞▟", ((3,), (4,), (1,), (1, 3, 4), (1, 4), (1, 2, 3), (1, 2, 4), (2,), (2, 3), (2, 3, 4))):
        out[ch] = union(*[q[i] for i in n])
    # sextants: two columns of three, in the order Unicode counts them
    codes = [n for n in range(1, 63) if n not in (0b010101, 0b101010)]
    for i, n in enumerate(codes):
        out[chr(0x1FB00 + i)] = union(*[rect(cx * (k % 2), top - H * (k // 2 + 1) / 3, cx * (k % 2 + 1), top - H * (k // 2) / 3) for k in range(6) if n >> k & 1])
    # Braille
    d = 62 + f.g * 0.10
    spot = lambda x, y: f.ring(x - d, y - d, x + d, y + d, d * .5, d * .5, k=.5523)
    disc = lambda x, y: _disc(x, y, d)
    at = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
    for n in range(256):
        out[chr(0x2800 + n)] = union(*[disc(cx + (-1, 1)[x] * W / 4.4, top - H * (y + .5) / 4) for k, (x, y) in enumerate(at) if n >> k & 1]) if n else pathops.Path()
    # prompt separators and signs, where terminals look for them
    out["\ue0b0"] = poly((0, bot), (W, cy), (0, top)); out["\ue0b2"] = poly((W, bot), (W, top), (0, cy))
    e = w * 1.0
    out["\ue0b1"] = minus(poly((0, bot), (W, cy), (0, top)), poly((-e, bot), (W - e * 1.12, cy), (-e, top)), rect(-99, bot - 9, 0, top + 9))
    out["\ue0b1"] = union(_line(e * .8, (0, bot), (W - e, cy), (0, top)))
    out["\ue0b3"] = union(_line(e * .8, (W, bot), (e, cy), (W, top)))
    half = _oval(0, cy, W, H / 2)
    from geom import clip
    out["\ue0b4"] = clip(half, rect(0, bot, W, top)); out["\ue0b6"] = clip(_oval(W, cy, W, H / 2), rect(0, bot, W, top))
    thin = lambda x: minus(_oval(x, cy, W, H / 2), _oval(x, cy, W - e * .8, H / 2 - e * .8))
    out["\ue0b5"] = clip(thin(0), rect(0, bot, W, top)); out["\ue0b7"] = clip(thin(W), rect(0, bot, W, top))
    s, r = f.s, 74 + f.g * .1
    dot = lambda x, y: minus(_disc(x, y, r), _disc(x, y, r - min(s * .62, r * .62)))
    out["\ue0a0"] = union(dot(180, 20), dot(180, 690), dot(430, 560), rect(180 - s * .42, 20 + r * .9, 180 + s * .42, 690 - r * .9),
                          stroke(Skel(430, 560 - r * .9, k=.6).L(430, 430).V(300, 300).L(180, 300), s * .84, f.t * .84))
    lock = stroke(Skel(180, 380, k=.5523).L(180, 520).V(300, 660).H(420, 520).L(420, 380), s * .9, f.t * .9)
    out["\ue0a2"] = union(lock, minus(rect(90, 0, 510, 400), rect(300 - s * .4, 120, 300 + s * .4, 270)))
    return out


def _oval(x, y, a, b):
    k = 0.5523
    p = pathops.Path()
    p.moveTo(x + a, y); p.cubicTo(x + a, y + b * k, x + a * k, y + b, x, y + b); p.cubicTo(x - a * k, y + b, x - a, y + b * k, x - a, y)
    p.cubicTo(x - a, y - b * k, x - a * k, y - b, x, y - b); p.cubicTo(x + a * k, y - b, x + a, y - b * k, x + a, y); p.close()
    return p


def _disc(x, y, r):
    return _oval(x, y, r, r)


def _line(w, *pts):
    from symbols import line
    return line(w, *pts)
