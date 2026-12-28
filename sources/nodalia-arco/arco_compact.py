from fontTools.ttLib import TTFont,newTable
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphComponent,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.otlLib.optimize.gpos import compact as opt
import collections,sys,os
from array import array
def compress(f):
 t=f['glyf']
 groups=collections.defaultdict(list);used={}
 for n in list(f.getGlyphOrder()):
  g=t[n]
  if g.numberOfContours<1:continue
  p=0; z=[]
  for i in g.endPtsOfContours:
   x,y=0,0
   k=tuple((a-x,b-y,c&1)for(a,b),c in zip(g.coordinates[p:i+1],g.flags[p:i+1]))
   groups[k].append(n);z.append((k,x,y));p=i+1
  used[n]=z
 parts={}
 for n,z in used.items():
  g=t[n]
  if len(z)>14:continue
  if len(g.compile(t))-len(g.program.getBytecode())-10 <= sum(8+(0 if k in parts else (18+len(k)*2.7)/len(groups[k]))for k,x,y in z):continue
  v=Glyph();v.numberOfContours=-1;v.components=[];v.program=g.program
  for k,x,y in z:
   if k not in parts:
    u=Glyph();u.numberOfContours=1;u.coordinates=GlyphCoordinates((a,b)for a,b,c in k);u.endPtsOfContours=[len(k)-1];u.flags=array('B',[c for a,b,c in k]);u.program=Program();u.program.fromBytecode(b'')
    u.recalcBounds(t);nn='arco.part%d'%len(parts);t[nn]=u;f['hmtx'][nn]=(0,u.xMin);parts[k]=nn
   c=GlyphComponent();c.glyphName=parts[k];c.x=x;c.y=y;c.flags=0x1000 if not v.components and g.flags[0]&0x40 else 0
   v.components.append(c)
  v.recalcBounds(t);t[n]=v
 if 'Mono' not in f['name'].getDebugName(6):opt(f,7)
 f['post'].formatType=3.0
if __name__=='__main__':
 p='../a21/p/Escritorio/NodaliaArco-ExtraBoldItalic.ttf'
 f=TTFont(p)
 compress(f);f.save('test.ttf')
 print(os.stat('test.ttf').st_size,len(f.getGlyphOrder()))
