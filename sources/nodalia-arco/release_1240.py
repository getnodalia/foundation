# SPDX-License-Identifier: OFL-1.1
from pathlib import Path
import sys,json
from fontTools.ttLib import TTFont
import georgian,formats
from portable import shape

def build(path,out,web,short=False):
    f=TTFont(path,recalcTimestamp=False)
    assert round(f['head'].fontRevision * 1000) == 1230
    orig=f.getBestCmap().copy()
    old=dict(f['hmtx'].metrics)
    georgian.expand(f)
    f['head'].fontRevision=1.240
    for rec in f['name'].names:
        if rec.nameID in (3,5):rec.string=rec.toUnicode().replace('1.230','1.240').encode(rec.getEncoding())
    d=out/path.name
    f.save(d)
    f=TTFont(d,checkChecksums=2,recalcTimestamp=False)
    cmap=f.getBestCmap()
    assert orig.items()<=cmap.items()
    assert len(cmap)==len(orig)+66
    assert old.items()<=f['hmtx'].metrics.items()
    assert len({tuple(f['glyf'][cmap[cp]].coordinates) for cp in cmap.keys()-orig.keys()})==66
    with TTFont(path) as prior:
        for code in ('GPOS','GSUB','prep','cvt ','fpgm'):
            if code in prior:assert prior.reader[code]==f.reader[code]
        for name in old:
            g=prior['glyf'][name]
            assert g.getCoordinates(prior['glyf'])==f['glyf'][name].getCoordinates(f['glyf']),name
    samples=['rS 69 96.09 06:39','Ábaco Δp Теория','Técnica 0O 1lI','αβγ', 'שָׁלוֹם']
    assert shape(path,samples)==shape(d,samples)
    ka=''.join(georgian.forms)
    for line in (ka,ka.upper(),'ქართული ენა','საქართველო','გამარჯობა'):
        run=json.loads(shape(d,[line])[0])
        assert [x['g'] for x in run]==[cmap[ord(c)] for c in line]
        if 'Mono' in d.name:assert all(x['ax']==640 for x in run)
    if not short:
        for ext in ('woff','woff2'):
            f.flavor=ext
            f.save(web/(d.stem+'.'+ext))
    print(d.name,len(cmap),'OK',flush=True)

if __name__=='__main__':
    source,out,web=map(Path,sys.argv[1:4])
    out.mkdir(exist_ok=True,parents=True)
    web.mkdir(exist_ok=True,parents=True)
    inputs=sorted(source.glob('NodaliaArco*.ttf'))
    if len(sys.argv)>4:inputs=[source/file for file in sys.argv[4:]]
    else:assert len(inputs)==36
    for path in inputs:build(path,out,web,len(sys.argv)>4)
