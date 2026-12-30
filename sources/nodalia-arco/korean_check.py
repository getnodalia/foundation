"""A heavier Hangul must keep the shapes of the light one: as many separate strokes, as many open eyes.

    python3 korean_check.py 1 out/NodaliaArcoKR-*.ttf

The first number is the step: 1 checks all 11,172 syllables. It exits with 1 when a stroke touches or an eye closes."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
S=150
def topo(args):
    path, chars = args
    f=ImageFont.truetype(path,S); out=[]
    eight=np.ones((3,3))
    for ch in chars:
        im=Image.new('L',(S+60,S+60),0); ImageDraw.Draw(im).text((20,20),ch,font=f,fill=255)
        a=np.asarray(im)>127
        parts=nd.label(a,eight)[1]
        lab,n=nd.label(~a)
        big=(np.bincount(lab.ravel())[1:]>=12).sum()
        out.append((parts,int(big)-1))
    return out
if __name__=='__main__':
    ref,*others=sorted(sys.argv[2:],key=lambda p:'Light' not in p); step=int(sys.argv[1])       # the light one is the reference
    chars=''.join(chr(u) for u in range(0xAC00,0xD7A4,step))
    cut=[chars[i:i+400] for i in range(0,len(chars),400)]
    wrong=0
    with ProcessPoolExecutor(3) as ex:
        base=sum(ex.map(topo,[(ref,c) for c in cut]),[])
        for o in others:
            got=sum(ex.map(topo,[(o,c) for c in cut]),[])
            bad=[(c,b,g) for c,b,g in zip(chars,base,got) if g[0]<b[0] or g[1]<b[1]]
            t=[x for x in bad if x[2][0]<x[1][0]]; e=[x for x in bad if x[2][1]<x[1][1]]
            wrong+=len(bad)
            print(o.split('/')[-1],'of',len(chars),'touch',len(t),''.join(x[0] for x in t[:60]),'| eyes',len(e),''.join(x[0] for x in e[:60]))
    sys.exit(wrong>0)
