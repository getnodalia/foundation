"""Checks on the finished files: metrics, contours, shaping, tabular figures and accents placed by combining marks."""
import collections, glob, sys, unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont
bad=[]
# what a formula, a drawing or a Greek text may ask for: every one of these must be in every file
NEED=[*range(0x2200,0x2300),*range(0x2190,0x21EB),*range(0x391,0x3A2),*range(0x3A3,0x3CA),*range(0x3D0,0x3F7),*range(0x1F00,0x1F16),*range(0x2070,0x2072),*range(0x2074,0x208F),*range(0x2150,0x2180),*range(0x2460,0x2474),*range(0x239B,0x23AE),*map(ord,"ℂℍℕℙℚℝℤℬℰℱℋℐℒℳℛℏℓ℘ℑℜℵℶℷℸ⟨⟩⟪⟫⌈⌉⌊⌋‖⟶⟵⟷⟹⟸⟺⩽⩾")]
NEED=[u for u in NEED if u not in (0x21B8,0x22B0,0x22B1) and not 0x3E2<=u<0x3F0]     # a rare arrow, two rare relations and Coptic are left out
def shape(font,t,feat=None):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font,b,feat or {}); return b
sizes=set()
for p in sorted(glob.glob(sys.argv[1]+'/*.ttf')):
    f=TTFont(p); cm=f.getBestCmap(); n=p.split('/')[-1]; g=f['glyf']; hm=f['hmtx']
    sizes.add((len(cm),len(f.getGlyphOrder())))
    lost=''.join(chr(u) for u in NEED if u not in cm)
    if lost: bad.append((n,'missing',lost))
    w={hm[cm[ord(c)]][0] for c in '0123456789+−×÷=<>≤≥±€$£¥'}
    if len(w)!=1: bad.append((n,'tabular',w))
    for u,gn in cm.items():
        gl=g[gn]
        if gl.numberOfContours==0 and unicodedata.category(chr(u))[0] not in 'ZC': bad.append((n,'empty',hex(u)))
        if gl.numberOfContours and (gl.yMax>1130 or gl.yMin<-330): bad.append((n,'tall',chr(u),gl.yMax,gl.yMin))
        if gl.numberOfContours:
            co,ends,fl=gl.getCoordinates(g); s=0; st=0; area=0
            for e in ends:
                pts=co[st:e+1]; a=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(pts,list(pts[1:])+[pts[0]]))/2; area+=a; st=e+1
                if abs(a)<60: bad.append((n,'crumb',chr(u),round(a)))
            if area>=0: bad.append((n,'winding',chr(u)))
        a,l=hm[gn]
        if gl.numberOfContours and unicodedata.category(chr(u)) in('Ll','Lu') and a<120: bad.append((n,'narrow',chr(u),a))
    font=hb.Font(hb.Face(hb.Blob.from_file_path(p)))
    for t in ('i\u0301','ệ'.encode().decode() and 'e\u0323\u0302','a\u0328','й'):
        b=shape(font,t)
        if any(i.codepoint==0 for i in b.glyph_infos): bad.append((n,'notdef',t))
    # at 13 px a short or steep acute reads as the dot of an i ("Titulo" for "Título")
    ac,dot=g[cm[0x301]],g[cm[0x307]]
    r=(ac.xMax-ac.xMin)/(dot.xMax-dot.xMin)
    if r<1.9: bad.append((n,'acute',round(r,2)))
    k=sum(i.x_advance for i in shape(font,'AV').glyph_positions)-sum(i.x_advance for i in shape(font,'AV',{'kern':False}).glyph_positions)
    if not -95<k<-15: bad.append((n,'AV',k))
    fr=[font.glyph_to_string(i.codepoint) for i in shape(font,'13/24',{'frac':True}).glyph_infos]
    if fr!=['one.numr','three.numr','fraction','two.dnom','four.dnom']: bad.append((n,'frac',fr))
print(sizes, len(bad), collections.Counter(b[1] for b in bad)); [print(*b) for b in bad[:25]]
