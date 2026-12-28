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
    colr = dict(f["COLR"].ColorLayers)
    from types import SimpleNamespace
    import json
    for key,sequence in json.loads(Path(source).with_name("materials.json").read_text()).items():
        colr[key]=[SimpleNamespace(name=n,colorID=c) for n,c in sequence]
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
        if group == "Flags":
            # Consistent fabric highlights in flag space across adjoining fields.
            return dict(
                Format=PF.PaintLinearGradient,
                ColorLine=stops(
                    [
                        (0, mix(c, "22274A", 0.09)),
                        (0.19, mix(c, snow, 0.185)),
                        (0.53, c),
                        (0.81, mix(c, "182341", 0.21)),
                        (1, mix(c, snow, 0.06)),
                    ]
                ),
                x0=85,
                y0=390,
                x1=915,
                y1=390,
                x2=85,
                y2=1220,
            )
        if min(w, h) < 39 or c in ["77859D", "8190A9"] or (c == snow and w < 130):
            return solid(c)
        # One key light above and left. Keep pigment in the lights and a cool
        # edge in the shade. Faces and skin use warmer reflected colour.
        warm = c in skins or c in ("794836","F6CCAE") or c in ["FFCB42", "FFE5AA", "FFDF77", "FFDE6C"]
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
        if c in skins[3:] or c=="794836":
            light = 0.13
            low = "401D2A"
        if c=="794836":light,depth=.15,.12
        if c=="F6CCAE":light,depth=.145,.22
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

    # Groups selected during the light/dark proof, one treatment per family,
    # including all the tones even if a single tone triggered the review.
    dark_surfaces={*range(1635,1743),*range(1779,1797),*range(1931,1949),*range(1985,2021),*range(2189,2225),*range(2255,2359),2972,2990,2996,2997,2999,3001,3003,3004,3005,3006,115,166,*range(483,489),507,508,*range(529,535),*range(613,619),
        *range(715,733),*range(877,895),*range(913,931),*range(1147,1207),
        *range(1273,1291),*range(1393,1411),*range(1797,1803),
        2667,2697,2712,2729,2731,3016,3129,3184,3196,3199,3212,3249,3275,3317,
        3411,3676,3685,3687,3689,3691,3706,3710}
    pale_surfaces={44,60,114,133,149,157,161,165,167,169,170,171,*range(293,323),
        504,505,506,*range(1291,1309),*range(1357,1375),2610,2648,2662,2663,2669,
        2679,2681,2685,2686,2689,2696,2698,2746,2753,2777,2804,2832,2836,2843,
        2849,2850,2851,2858,2861,2863,2879,2888,2897,2899,2911,*range(3054,3078),
        3092,3131,3154,3157,3170,3190,3202,3214,3302,3327,3335,3345,3351,3372,
        3376,3380,3383,3384,3462,3598,3677,3688,3690,3692}
    positions={e:i for i,e in enumerate(rows,1)}
    def r3(c,shape,group,sub,proof):
        # Distinguish the relief of the material from the local hue. Near-black
        # details and very small counters retain their original unlit ink.
        x,y,u,v = shape.xMin,shape.yMin,shape.xMax,shape.yMax
        w,h=u-x,v-y
        r,g,b=bytes.fromhex(c)
        Y=(.2126*r+.7152*g+.0722*b)/255
        sat=max(r,g,b)-min(r,g,b)
        def band(points,a=x,b=v,A=x,B=y):
            return dict(Format=PF.PaintLinearGradient,ColorLine=stops(points),
                        x0=a,y0=b,x1=A,y1=B,x2=a+b-B,y2=b+A-a)
        if group=="Flags":
            # Keep all subdivisions in the same fabric space. A dark fold
            # never cuts a small charge or letter in an otherwise flat field.
            d=.18 if w>=125 else .105
            return band([(0,mix(c,'162140',.105)),(.085,mix(c,snow,.042)),
                         (.22,mix(c,'FFFCEF',.195)),(.38,mix(c,snow,.12)),
                         (.545,c),(.795,mix(c,'141A39',d)),(.93,mix(c,'273053',d*.37)),
                         (1,mix(c,'EDF5FF',.09))],77,455,930,411)
        # The broad masses retain their hue. Light edges grade into blue-grey,
        # dark fabric catches light along its top. Pupils and lettering are exempt.
        if proof=='suit' and min(w,h)>62:
            base=mix(c,'A6BCE1',.275 if c=='222339' else .115)
            return band([(0,mix(base,"DCEEFF",.19)),(.35,base),(.66,mix(base,c,.10)),(.93,c),
                         (1,mix(base,"DCEEFF",.20))],x,v,u,y)
        if proof=='paper' and min(w,h)>88 and Y>.8:
            return sphere((x+u)/2,(y+v)/2,max(w,h)*.565,
                 [(0,snow),(.30,c),(.55,mix(c,'697EA5',.19)),(.8,mix(c,'7385AB',.43)),
                  (.98,mix(c,'566F95',.56)),(1,mix(c,'667C9C',.4))])
        if proof and min(w,h)>112 and w*h>30000:
            if proof=='dark' and Y<.32:
                if c in skins or r>b*1.27:
                    return band([(0,mix(c,'FFBB87',.24)),(.33,mix(c,'FFBB87',.15)),
                                 (.66,c),(1,mix(c,'321627',.12))],x,v,u,y)
                lift=max(.03,min(.29,(.306-Y)*1.35))
                base=mix(c,'A6BAD5',lift)
                return band([(0,mix(base,'B2C7E9',.18)),(.21,mix(base,'8F9FCD',.11)),
                             (.56,base),(.88,mix(c,'1D2338',.14)),(1,mix(c,'96A8C9',.23))],
                             x,v,x+round(.31*w),y)
            if proof=='light' and Y>.807:
                shadow='9D5629' if r>b+30 else '7C91B2'
                return sphere((x+u)/2,(y+v)/2,max(w,h)*.60,[(0,mix(c,snow,.24)),
                    (.38,c),(.65,mix(c,shadow,.19)),(.9,mix(c,shadow,.40)),(1,mix(c,shadow,.53))])
        if min(w,h)<27 or (c==snow and (w<121 or group=='Symbols')):
            return solid(c)
        if group=='Symbols' and (w<650 or h<610):
            if Y>.75:return solid(c)
            return band([(0,mix(c,'EBFAFF',.13)),(.31,c),(.89,mix(c,'162348',.19)),(1,mix(c,'10213D',.26))])
        if group=='Symbols' and w>722 and h>690 and shape.numberOfContours==1 and len(shape.coordinates)<=24:
            # The larger circular buttons use the same enamel as the face.
            isround=abs(w-h)<35 and len(shape.coordinates)<19
            if not isround:
                return band([(0,mix(c,'F0FFFF',.24)),(.09,mix(c,snow,.105)),(.32,c),
                            (.88,mix(c,'111E47',.24)),(.97,mix(c,'131836',.31)),(1,mix(c,'263351',.19))],
                            x,v,x+round(w*.15),y)
        bright=Y>.86 and sat<50
        dark=Y<.32
        warm=(r>g*1.14 and g>b*1.12 and Y>.4) or c in skins
        metal=sat<72 and b>=r and group in ("Travel & Places","Objects","Activities")
        skin=group=="People & Body" and (c in skins or c in ("794836","F6CCAE","FFCC47","FFC342","FFB936","F2AE78","FFD2B4","DD854F","AF6543","824738","C98654","FFBA35","ECAE78","CD8856","9F593B"))
        lit="FFF5C9" if warm or skin else "E8FAFF" if metal else 'FFFCFA'
        ground='772837' if skin or warm else '102B49' if b<g and g>r else '24234B'
        if skin and Y<.54:ground='371428'
        if warm and g>158:ground='A64211'
        if dark and not skin:ground='0C0D20'
        strength=.20 if not dark else .095
        depth=.23 if not dark else .27
        if skin:strength=.17 if Y<.64 else .30;depth=.29
        if bright:strength=.07;depth=.16
        if metal:strength=.3 if not dark else .115;depth=.275
        if min(w,h)<70:strength*=.6;depth*=.76
        if group=='Food & Drink' and warm:ground='9F3210'
        if c==gold:strength=.43;depth=.36
        if shape.numberOfContours==1 and .71<=w/h<=1.39 and min(w,h)>50:
            light=mix(c,lit,strength)
            # A broad shoulder and a small reflected light along the lower edge.
            return sphere((x+u)/2,(y+v)/2,max(w,h)*.54,
                       [(0,light),(.31,mix(c,lit,strength*.46)),(.56,c),
                        (.8,mix(c,ground,depth*.49)),(.96,mix(c,ground,depth)),
                        (1,mix(c,ground,depth*.88))])
        if skin and h>w*1.53 and w>52 and shape.numberOfContours==1:
            return band([(0,mix(c,ground,.13)),(.28,mix(c,lit,strength*.8)),(.55,c),
                         (.92,mix(c,ground,.24)),(1,mix(c,ground,.17))],x,v,u,v-round(.1*w))
        if metal and min(w,h)>68:
            return band([(0,mix(c,lit,strength)),(.29,mix(c,lit,.09 if not dark else .03)),
                         (.36,mix(c,lit,strength*.61)),(.57,c),(.92,mix(c,ground,depth)),
                         (1,mix(c,ground,depth*.71))],x,v,x+round(.25*w),y)
        return band([(0,mix(c,lit,strength)),(.38,mix(c,lit,strength*.25)),(.54,c),
                     (.93,mix(c,ground,depth)),(1,mix(c,ground,depth*.87))],x,v,x+round(.22*w),y)

    def paint(glyph, fill):
        return dict(Format=PF.PaintGlyph, Glyph=glyph, Paint=fill)

    result = {}
    cache = {}
    from material22 import shade22
    from revision23 import shade23,notes as changed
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
            if positions[e] in changed and c.startswith('AC'):
                stack.append(paint(n,shade23(positions[e],c,index)))
                i+=1
                continue
            if positions[e] in (35,51,52,53,87) or 395<=positions[e]<=400:
                specific=shade22(positions[e],c,g,index,solid)
                if specific is not None:
                    stack.append(paint(n,specific))
                    i+=1
                    continue
            if group=='Smileys & Emotion' and c in ('FF9941','FF9942'):
                # A warm falloff on each cheek, with no solid oval edge.
                cx=(g.xMin+g.xMax)//2
                cy=(g.yMin+g.yMax)//2
                radius=(g.xMax-g.xMin)//2
                colorline=dict(ColorStop=[dict(StopOffset=t,PaletteIndex=index('FC593C'),Alpha=a) for t,a in ((0,.72),(.56,.48),(1,0))])
                fill=dict(Format=PF.PaintRadialGradient,ColorLine=colorline,x0=cx,y0=cy,x1=cx,y1=cy,r0=0,r1=radius)
                stack.append(paint(n,dict(Format=PF.PaintTransform,Paint=fill,Transform=dict(xx=1.,xy=0.,yx=0.,yy=.59,dx=0.,dy=cy*.41))))
                i+=1
                continue
            if e=='🫪' and c in ('FFF1A3','FFFFFE','150F19'):
                def band(points,a,b,A,B):
                    return dict(Format=PF.PaintLinearGradient,ColorLine=stops(points),x0=a,y0=b,x1=A,y1=B,x2=1400,y2=b)
                if c=='FFF1A3':
                    fill=band([(0,'FFF5BC'),(.52,'FFFBD9'),(1,'FFF1A1')],500,g.yMax,500,g.yMin)
                elif c=='FFFFFE':
                    fill=band([(0,'F2F1EE'),(.29,'FFFFFF'),(.73,'FFFFFF'),(1,'E7E6E4')],500,g.yMax,500,g.yMin)
                else:
                    fill=solid('150F19')
                stack.append(paint(n,fill))
                i+=1
                continue
            if e=='😱'  and c=='3167B5':
                fill=dict(Format=PF.PaintLinearGradient,ColorLine=stops(
                    [(0,'2457B6'),(.24,'408BDD'),(.46,'87D5FA'),(.64,'FFF0A3'),(.84,'FFBA30'),(1,'DF741B')]),
                    x0=500,y0=g.yMax,x1=500,y1=g.yMin,x2=1400,y2=g.yMax)
                stack.append(paint(n,fill))
                i+=1
                continue
            if e=='😨' and c=='FCD046':
                fill=dict(Format=PF.PaintLinearGradient,ColorLine=stops(
                    [(0,'426DC5'),(.17,'73A4E2'),(.36,'FFE793'),(.55,'FFD345'),(.82,'FFBB23'),(1,'FF8C16')]),
                    x0=500,y0=g.yMax,x1=500,y1=g.yMin,x2=1400,y2=g.yMax)
                stack.append(paint(n,fill))
                i+=1
                continue
            if e.startswith('🫵'):
                # The foreshortened tip reflects a broad round key. The three
                # flexed fingers receive narrower, cylindrical highlights.
                from edition999 import tones as skin_ramps
                ramp=next((q for q in skin_ramps if c==q[3]),None)
                if ramp:
                    edge,shade0,mid,base,light,glint=ramp
                    w,h=g.xMax-g.xMin,g.yMax-g.yMin
                    if 300<w<372 and 300<h<371:
                        fill=sphere((g.xMin+g.xMax)/2,(g.yMin+g.yMax)/2,w*.58,
                            [(0,mix(base,glint,.59)),(.37,mix(base,glint,.36)),(.64,mix(base,glint,.22)),(.78,base),(1,mid)])
                        stack.append(paint(n,fill))
                        i+=1
                        continue
                    if h>300 and w<306:
                        fill=dict(Format=PF.PaintLinearGradient,ColorLine=stops(
                            [(0,mid),(.34,mix(base,light,.57)),(.64,base),(1,mix(mid,shade0,.18))]),
                            x0=g.xMin,y0=g.yMax,x1=g.xMax,y1=g.yMax+round(w*.07),
                            x2=g.xMin+round(w*.07),y2=g.yMax-w)
                        stack.append(paint(n,fill))
                        i+=1
                        continue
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
                if face==gold and e not in ("🫪","😳"):
                    stops_face=[(0,"FFF3A1"),(.305,"FFE366"),(.555,"FFCF3F"),(.78,"FFB421"),(.94,"F18914"),(1,"DC6C17")]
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
            hold = e in ("🫪","😳") or e.startswith("🫵")
            proof='dark' if positions[e] in dark_surfaces else 'light' if positions[e] in pale_surfaces else None
            if 1797<=positions[e]<=1802 and c in ('222339','52617B','503448'):
                proof='suit'
            if positions[e] in (44,2850,3462):proof='paper'
            # Reflect light on the outer planes of the darkest paired hands
            # and on the dancers' exposed arms. Preserve garment and eye tones.
            if 401<=positions[e]<=406 and c in ('371C26','562A25','6A372D','824738'):
                c=mix(c,'F4AC7B',.113 if c!='371C26' else .067)
            if 1803<=positions[e]<=1880 and c in ('794836','643330'):
                c=mix(c,'F8BA82',.095)
            if 1803<=positions[e]<=1880 and '🏿' in e and c=='503448':
                proof='suit'
            if 179<=positions[e]<=202 and c=='FFD2B4':
                proof='light'
            k = (n,c,group,hold,proof)
            if k not in cache:
                cache[k] = paint(n,material(c,g,group) if hold else r3(c,g,group,sub,proof))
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
