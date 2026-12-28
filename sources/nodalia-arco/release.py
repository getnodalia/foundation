from arco_compact import compress
from fontTools.ttLib import TTFont
from pathlib import Path
import sys, multiprocessing as mp
def run(path):
 f=TTFont(path,recalcTimestamp=False)
 f['head'].fontRevision=1.25
 for n in f['name'].names:
  if n.nameID in (3,5):n.string=n.toUnicode().replace('1.240','1.250').encode(n.getEncoding())
 compress(f)
 out=Path(sys.argv[2])/path.name
 f.save(out)
 assert out.stat().st_size<=512*1024,(path,out.stat().st_size)
 a=TTFont(path);b=TTFont(out)
 def cmap(f):return {k:f.getGlyphID(v)for k,v in f.getBestCmap().items()}
 assert cmap(a)==cmap(b)
 for i,k in enumerate(a.getGlyphOrder()):
  k2=b.getGlyphName(i)
  assert a['hmtx'][k]==b['hmtx'][k2]
  assert a['glyf'][k].getCoordinates(a['glyf'])[:2]==b['glyf'][k2].getCoordinates(b['glyf'])[:2],k
 print('verified',path.name,len(cmap(b)),out.stat().st_size,flush=True)
 for ext in ['woff','woff2']:
  x=Path(sys.argv[3])/path.with_suffix('.'+ext).name
  f.flavor=ext;f.save(x)
  assert cmap(TTFont(x))==cmap(b)
if __name__=='__main__':
 with mp.Pool(3) as pool:pool.map(run,sorted(Path(sys.argv[1]).glob('NodaliaArco*.ttf')),chunksize=1)
