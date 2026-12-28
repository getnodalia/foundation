# SPDX-License-Identifier: MIT
"""Compare repertoire with R20. The optional argument is the old TTF."""
from pathlib import Path
import sys
import csv
from fontTools.ttLib import TTFont
from PIL import ImageFont
from extension import examples
root=Path(__file__).resolve().parents[2]
proof=root/'Pruebas'/'CJK'
path=proof/'NodaliaArcoCJKPreview-Regular.ttf'
f=TTFont(path)
cmap=f.getBestCmap()
new=(Path(__file__).parent/'new.txt').read_text(encoding='utf-8').strip()
now=set(map(chr,cmap))
prior=now-set(new)
assert len(now)==9261 and len(prior)==8375 and len(new)==len(set(new))==886
if len(sys.argv)>1:
    old=TTFont(sys.argv[1])
    assert prior==set(map(chr,old.getBestCmap()))
    for ch in prior:
        a,b=old.getBestCmap()[ord(ch)],cmap[ord(ch)]
        assert old['hmtx'][a]==f['hmtx'][b],ch
        assert old['glyf'][a].getCoordinates(old['glyf'])==f['glyf'][b].getCoordinates(f['glyf']),ch
    print('8375 métricas y contornos preservados')
han=sorted(c for c in now if 0x4e00<=ord(c)<=0x9fff or c=='𠮟')
for size in [9,12,16,24,64]:
    font=ImageFont.truetype(str(path),size)
    seen={}
    for ch in han:
        mask=font.getmask(ch,mode='L')
        key=mask.size,bytes(mask)
        assert mask.getbbox() and key not in seen,(size,ch,seen.get(key))
        seen[key]=ch
    assert len(seen)==8886
    print(size,'px, 8886 imágenes Han distintas')
def absent(line,charset):
    return ''.join(dict.fromkeys(c for c in line if c not in charset))
examples+=Path(__file__).with_name('textos.txt').read_text().splitlines()
examples+=Path(__file__).with_name('frases20.txt').read_text().splitlines()
examples+=Path(__file__).with_name('frases21.txt').read_text().splitlines()
assert len(examples)==212 and examples==(proof/'repertoire.txt').read_text(encoding='utf-8').splitlines()[:212]
assert all(not absent(s,now) for s in examples)
with (proof/'Cobertura-R21.tsv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.writer(stream,delimiter='\t')
    writer.writerow(['Muestra','Idioma','Origen','Ausentes en R20','Ausentes en R21'])
    for n,line in enumerate(examples):
        writer.writerow([line,'ja' if n%2 else 'zh-Hans','R18' if n<100 else 'R19' if n<148 else 'R20' if n<180 else 'R21',absent(line,prior),absent(line,now)])
for j,lang in enumerate(['chino','japonés']):
    test=examples[j::2]
    print(lang,len(test),'líneas de ejemplo. Cobertura completa en',sum(not absent(s,prior) for s in test),'de R20 y',len(test),'de R21')

joyo=Path(__file__).with_name('joyo2010.txt').read_text().strip()
assert len(joyo)==len(set(joyo))==2136
assert set(joyo)<=now and len(set(joyo)-prior)==192
with (proof/'Joyo-2010.tsv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.writer(stream,delimiter='\t')
    writer.writerow(['Kanji','Unicode','R20','R21','Glifo'])
    for c in joyo:writer.writerow([c,f'U+{ord(c):04X}',int(c in prior),int(c in now),cmap[ord(c)]])
print('Jōyō 2010 ·',len(set(joyo)&now),'de',len(joyo),'en el mapa de caracteres')
