#!/usr/bin/env python3
"""Extract the Arco masters from the fixed local masters folder."""
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
out=[]
root = Path(__file__).resolve().parent
fonts = root / "masters"
for font,chars in [('ExtraBold','n'),('Bold','nodalia')]:
 f=TTFont(fonts / ("NodaliaArco-" + font + ".ttf"))
 assert round(f['head'].fontRevision*1000)==1250
 gs=f.getGlyphSet()
 for c in chars:
  g=gs[f.getBestCmap()[ord(c)]]
  p=SVGPathPen(gs);b=BoundsPen(gs);g.draw(p);g.draw(b)
  out.append([p.getCommands(),g.width,b.bounds])

(root / "arco-paths.json").write_text(json.dumps(out) + "\n", encoding="utf-8")
