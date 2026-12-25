# SPDX-License-Identifier: MIT
"""Plan future Unicode imports and review the actual full-em artwork."""
from pathlib import Path
import argparse, csv, hashlib, json, re, subprocess, base64, html
from collections import Counter

def inventory_diff(new,folder):
    from inventory import all_rows, read, rows
    raw=new.read_bytes()
    version=re.search(r"^# Version: (\d+\.\d+)\s*$",raw.decode(),re.M)
    if version is None:
        raise ValueError("Expected the Version header of an emoji-test.txt release")
    draft=read(new)
    statuses=Counter(r[2] for r in draft.values())
    if not set(statuses)<={"unqualified","minimally-qualified","fully-qualified","component"}:
        raise ValueError("Unsupported sequence status")
    if set(all_rows)-set(draft):
        raise ValueError("Removed sequences require a migration before promotion")
    if any(draft[e][2]!=all_rows[e][2] for e in all_rows):
        raise ValueError("Qualification changes need explicit alias review")
    if folder.exists() and any(folder.iterdir()):raise FileExistsError("Choose an empty staging directory")
    folder.mkdir(exist_ok=True,parents=True)
    file="test"+version[1].removesuffix(".0").replace(".","_")+".txt"
    info=dict(version=version[1],file=file,sha256=hashlib.sha256(raw).hexdigest(),counts=statuses)
    new_bases=[e for e,r in draft.items() if e not in rows and r[2] in ("fully-qualified","component")]
    from inventory import manifest
    info["new_bases"]=manifest.get("new_bases",[])+new_bases
    with (folder/"queue.csv").open("x",newline="") as output:
        writer=csv.writer(output)
        writer.writerow(["sequence","codepoints","name","subgroup","action"])
        for e,r in draft.items():
            if e not in all_rows:
                writer.writerow([e,code(e),r[3],r[1],"draw" if e in new_bases else "test spelling"])
    (folder/file).write_bytes(raw)
    (folder/"inventory.json").write_text(json.dumps(info,indent=2)+"\n")
    with (folder/"draft.py").open("x") as f:
        f.write("# SPDX-License-Identifier: OFL-1.1\nfrom additions import register\nfrom signature import paths, disc, line, rect, sparkle, put, mirror\n")
        for e in new_bases:
            f.write(f"\n# {code(e)} {draft[e][3]}\n# register({e!r}, [])\n")
    print(version[1],len(new_bases),"drawings",len(draft)-len(all_rows)-len(new_bases),"additional spellings")

def code(e):
    return " ".join(f"U+{ord(ch):04X}" for ch in e)

def audit(folder):
    from inventory import rows
    from hands import hand
    from objects import refinements
    from flags import codes
    from heraldry import updated
    from signature import masters
    from additions import custom
    from fontTools.ttLib import TTFont
    from build import name
    f=TTFont("out/NodaliaEmojiPreview-Regular.ttf")
    colr=f["COLR"].ColorLayers
    folder.mkdir(exist_ok=True,parents=True)
    changed={codes[c] for c in updated}
    result=[]
    for e,(group,sub,_,label) in rows.items():
        k=e.replace("\ufe0f","")
        layers=colr[name(e)]
        shapes=[f["glyf"][g.name] for g in layers]
        n=sum(g.numberOfContours for g in shapes)
        palette=len(set(g.colorID for g in layers))
        width=max(g.xMax for g in shapes)-min(g.xMin for g in shapes)
        height=max(g.yMax for g in shapes)-min(g.yMin for g in shapes)
        thin=sum(min(g.xMax-g.xMin,g.yMax-g.yMin)<31 for g in shapes)
        route=("additions" if k in custom else "hands" if hand(k) else "heraldry" if k in changed else
               "objects" if k in refinements else "signature" if k in masters else "base")
        flags=[]
        if n<9 and palette<=4:flags.append("simple")
        if min(width,height)<260:flags.append("narrow")
        if thin>len(layers)*.4:flags.append("fine")
        result.append([e,code(e),label,group,sub,route,len(layers),palette,n,width,height,thin," ".join(flags)])
    assert len(result)==len(colr)
    with (folder/"audit.csv").open("w",encoding="utf-8-sig",newline="") as h:
        w=csv.writer(h)
        w.writerow(["emoji","unicode","name","category","subgroup","source","layers","colors","contours","width","height","thin","review"])
        w.writerows(result)
    print(Counter(r[5] for r in result))
    print("Layer records remaining",65535-sum(r[6] for r in result))
    data=json.dumps(result,ensure_ascii=False).replace("</","<\\/")
    page=Path("review-template.html").read_text()
    for tag,path in [("VOLUME","light/NodaliaEmoji-Regular.woff2"),("CLASSIC","out/NodaliaEmojiPreview-Regular.woff2")]:
        page=page.replace(tag,base64.b64encode(Path(path).read_bytes()).decode())
    (folder/"Nodalia-Emoji.html").write_text(page.replace("GLYPHDATA",data).replace("FONTLICENSE",html.escape(Path("OFL.txt").read_text()+Path("UNICODE-LICENSE.txt").read_text())))
    for e in ("🫪","🫶","👍","👎","🤝","🇪🇸","🇵🇹","🇲🇽"):
        assert name(e) in colr
    for symbol in ("🫪","😳"):
        from signature import masters
        assert masters[symbol]

def proof(text,path):
    from inventory import rows
    keys=text.split()
    if not keys or any(e not in rows for e in keys):
        raise ValueError("Separate fully qualified emoji with spaces")
    path.mkdir(exist_ok=True,parents=True)
    for folder in ("light","out"):
        ttf=next(Path(folder).glob("Nodalia*.ttf"))
        for size in (12,16,24,48,128):
            for bg in ("FFFFFF","191F2B"):
                dest=path/f"{folder}-{size}-{bg}.png"
                subprocess.run(["hb-view",ttf,"--paint","--background="+bg,"--font-size="+str(size),"-o",dest],input="\n".join("".join(keys[i:i+10]) for i in range(0,len(keys),10)).encode(),check=True)

if __name__=="__main__":
    cmd=argparse.ArgumentParser()
    modes=cmd.add_subparsers(dest="mode",required=True)
    diff=modes.add_parser("diff")
    diff.add_argument("file",type=Path)
    diff.add_argument("folder",type=Path)
    modes.add_parser("audit")
    sheet=modes.add_parser("proof")
    sheet.add_argument("text")
    sheet.add_argument("folder",type=Path)
    args=cmd.parse_args()
    if args.mode=="diff": inventory_diff(args.file,args.folder)
    if args.mode=="proof": proof(args.text,args.folder)
    if args.mode=="audit": audit(Path("review"))
