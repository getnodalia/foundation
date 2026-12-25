# SPDX-License-Identifier: OFL-1.1
"""Nodalia Emoji. Compile the shared vector masters with smooth COLR v1 lighting."""

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib.tables.otTables import PaintFormat as PF
import formats
from art import mix, skins, ink, snow, coal, red, plum, gold, sky, coral
from inventory import rows
from build import name


def compile_light(source="out/NodaliaEmojiPreview-Regular.ttf", demo=None):
    f = TTFont(source, recalcTimestamp=False)
    colr = f["COLR"].ColorLayers
    palette = [c.hex()[1:7].upper() for c in f["CPAL"].palettes[0]]
    ids = {c: i for i, c in enumerate(palette)}

    def index(c):
        return ids.setdefault(c, len(ids))

    def stops(points):
        return dict(
            ColorStop=[
                dict(StopOffset=t, PaletteIndex=index(c), Alpha=1.0) for t, c in points
            ]
        )

    def sphere(x, y, r, points):
        return dict(
            Format=PF.PaintRadialGradient,
            ColorLine=stops(points),
            x0=round(x - 0.27 * r),
            y0=round(y + 0.39 * r),
            r0=0,
            x1=round(x),
            y1=round(y),
            r1=round(r),
        )

    def solid(c):
        return dict(Format=PF.PaintSolid, PaletteIndex=index(c), Alpha=1.0)

    def material(c, shape, group):
        x, y, u, v = shape.xMin, shape.yMin, shape.xMax, shape.yMax
        w, h = u - x, v - y
        cx, cy = (x + u) / 2, (y + v) / 2
        if group == "Flags" and w > 100:
            # Consistent fabric highlights in flag space across adjoining fields.
            return dict(
                Format=PF.PaintLinearGradient,
                ColorLine=stops(
                    [
                        (0, mix(c, "22274A", 0.09)),
                        (0.26, mix(c, snow, 0.14)),
                        (0.53, c),
                        (0.73, mix(c, "22274A", 0.12)),
                        (1, mix(c, snow, 0.06)),
                    ]
                ),
                x0=55,
                y0=520,
                x1=926,
                y1=351,
                x2=224,
                y2=1391,
            )
        if min(w, h) < 39 or c in ["77859D", "8190A9"] or (c == snow and w < 130):
            return solid(c)
        # One key light above and left. Keep pigment in the lights and a cool
        # edge in the shade. Faces and skin use warmer reflected colour.
        warm = c in skins or c in ["FFCB42", "FFE5AA", "FFDF77", "FFDE6C"]
        if group == "Flags":
            light, depth = 0.045, 0.065
        elif c == snow:
            light, depth = 0, 0.11
        elif c in (coal, ink, "150F19"):
            light, depth = 0.14, 0.33
        else:
            light, depth = 0.23, 0.19
        low = "923805" if c == gold else "772038" if warm else "14162F"
        hi = "FFF6C5" if warm else snow
        if c in skins[3:]:
            light = 0.13
            low = "401D2A"
        if c == gold:
            depth = 0.35
            light = 0.47
        if group == "Symbols" and c == snow:
            return solid(c)
        if (
            shape.numberOfContours == 1
            and 0.80 <= w / h <= 1.26
            and w >= 66
            and group != "Flags"
        ):
            return sphere(
                cx,
                cy,
                max(w, h) * 0.54,
                [
                    (0, mix(c, hi, light)),
                    (0.5, c),
                    (0.87, mix(c, low, depth * 0.62)),
                    (1, mix(c, low, depth)),
                ],
            )
        dx = round(w * 0.3)
        return dict(
            Format=PF.PaintLinearGradient,
            ColorLine=stops(
                [(0, mix(c, hi, light)), (0.47, c), (1, mix(c, low, depth))]
            ),
            x0=x,
            y0=v,
            x1=x + dx,
            y1=y,
            x2=x + h,
            y2=v + dx,
        )

    def paint(glyph, fill):
        return dict(Format=PF.PaintGlyph, Glyph=glyph, Paint=fill)

    result = {}
    cache = {}
    for e, (group, sub, *_) in rows.items():
        key = name(e)
        if demo and e not in demo:
            continue
        layers = colr[key]
        stack = []
        i = 0
        while i < len(layers):
            layer = layers[i]
            n = layer.name
            c = palette[layer.colorID]
            g = f["glyf"][n]
            # The compatibility master uses nested discs for the face. The
            # same contour takes a single continuous radial material here.
            if (
                e in ("🫪", "😳")
                and c == "FFB433"
                and i + 6 < len(layers)
                and palette[layers[i + 6].colorID] == "FF7149"
            ):
                # The rosy outer falloff is transparent, allowing the cheek to
                # inherit the luminance of the lit face underneath.
                cx = (g.xMin + g.xMax) // 2
                cy = (g.yMin + g.yMax) // 2
                radius = (g.xMax - g.xMin) // 2
                aspect = (g.yMax - g.yMin) / (2 * radius)
                ramp = dict(
                    ColorStop=[
                        dict(StopOffset=t, PaletteIndex=index("FF4245"), Alpha=a)
                        for t, a in [(0, 0.84), (0.5, 0.62), (1, 0.0)]
                    ]
                )
                fill = dict(
                    Format=PF.PaintRadialGradient,
                    ColorLine=ramp,
                    x0=cx,
                    y0=cy,
                    x1=cx,
                    y1=cy,
                    r0=0,
                    r1=radius,
                )
                stack.append(
                    paint(
                        n,
                        dict(
                            Format=PF.PaintTransform,
                            Paint=fill,
                            Transform=dict(
                                xx=1.0,
                                xy=0.0,
                                yx=0.0,
                                yy=aspect,
                                dx=0.0,
                                dy=cy * (1 - aspect),
                            ),
                        ),
                    )
                )
                i += 7
                continue
            face = None
            if (
                group == "Smileys & Emotion"
                and i + 13 < len(layers)
                and g.numberOfContours == 1
                and g.xMax - g.xMin > 460
            ):
                for tint in [gold, coral, "FFB535", "AED658", plum, sky]:
                    from art import shade

                    if c == shade(tint, 0.46) and palette[
                        layers[i + 13].colorID
                    ] == mix(tint, snow, 0.215):
                        face = tint
                        break
            if face:
                stops_face = (
                    [
                        (0, "FFF299"),
                        (0.47, "FFDA4C"),
                        (0.79, "FFBA26"),
                        (0.945, "F69618"),
                        (1, "DE7419"),
                    ]
                    if face == gold
                    else [
                        (0, mix(face, snow, 0.38)),
                        (0.54, face),
                        (0.91, mix(face, "6D2147", 0.18)),
                        (1, mix(face, "69313A", 0.35)),
                    ]
                )
                stack.append(
                    paint(
                        n,
                        sphere(
                            (g.xMin + g.xMax) / 2,
                            (g.yMin + g.yMax) / 2,
                            (g.xMax - g.xMin) / 2,
                            stops_face,
                        ),
                    )
                )
                i += 14
                continue
            k = (n, c, group)
            if k not in cache:
                cache[k] = paint(n, material(c, g, group))
            stack.append(cache[k])
            i += 1
        result[key] = dict(Format=PF.PaintColrLayers, Layers=stack)
    f["COLR"] = buildCOLR(
        result, version=1, glyphMap=f.getReverseGlyphMap(), allowLayerReuse=False
    )
    f["CPAL"] = buildCPAL(
        [[tuple(x / 255 for x in bytes.fromhex(c)) + (1.0,) for c in ids]]
    )
    for r in f["name"].names:
        if r.nameID in (1, 3, 4, 6, 16):
            r.string = (
                r.toUnicode()
                .replace("Emoji Preview", "Emoji")
                .replace("EmojiPreview", "Emoji")
                .encode(r.getEncoding())
            )
    d = Path("light")
    d.mkdir(exist_ok=True)
    for ext in ["ttf"] if demo else ["ttf", "woff", "woff2"]:
        file = d / ("NodaliaEmoji-Regular." + ext)
        f.flavor = None if ext == "ttf" else ext
        f.save(file)
        print(file, len(result), len(ids), file.stat().st_size)


if __name__ == "__main__":
    compile_light()
