from fontTools.ttLib import TTFont
from pathlib import Path
import uharfbuzz as hb
import io,sys,csv
root=Path(__file__).resolve().parent
here=root.parents[1]/"Pruebas/CJK"
def hbfont(f):
 f.flavor=None;mem=io.BytesIO();f.save(mem)
 return hb.Font(hb.Face(mem.getvalue()))
def layout(h,s,lang):
 b=hb.Buffer();b.add_str(s);b.guess_segment_properties();b.language=lang
 hb.shape(h,b)
 assert all(p.x_advance==1000 for p in b.glyph_positions)
 return [g.codepoint for g in b.glyph_infos]
ret={}
for ext in ('ttf','woff','woff2'):
 f=TTFont(next(here.glob('*.'+ext)),recalcTimestamp=False)
 h=hbfont(f)
 cm=f.getBestCmap();s=''.join(chr(c) for c in sorted(cm) if 0x4e00<=c<=0x9fff or c==0x20b9f)
 joyo=(root/'joyo2010.txt').read_text().strip()
 assert len(set(joyo))==2136 and set(joyo)<=set(s)
 gids=layout(h,joyo,'ja')
 assert len(set(gids))==len(gids)==2136 and min(gids)>0
 print(ext,'Jōyō 2010 · 2136 glifos japoneses distintos')
 default=layout(h,s,'und')
 assert default==[f.getGlyphID(cm[ord(c)])for c in s]
 diff=set()
 for lang,tag in [('zh-Hans','ZHS'),('ja','JAN')]:
  loc=layout(h,s,lang)
  changes=[(c,f.getGlyphName(b)) for c,a,b in zip(s,default,loc,strict=True) if a!=b]
  print(ext,lang,len(changes),''.join(c for c,n in changes))
  assert len(changes)>0 and all(n==cm[ord(c)]+'.'+tag for c,n in changes)
  assert all(f['glyf'][n].xMin>=0 and f['glyf'][n].xMax<=1000 and f['glyf'][n].numberOfContours>0 for c,n in changes)
  diff.update(changes)
  if lang in ret: assert changes==ret[lang]
  ret[lang]=changes
 assert len(diff)==104
with (here/'Regiones.tsv').open('w',encoding='utf-8-sig',newline='') as fh:
 writer=csv.writer(fh,delimiter='\t')
 writer.writerow(['Idioma','Carácter','Unicode','Glifo predeterminado','Glifo localizado'])
 for lang,changes in ret.items():
  for c,n in changes:writer.writerow([lang,c,'U+%04X'%ord(c),cm[ord(c)],n])
