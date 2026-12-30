"""Copies built files into fonts/ and writes their manifest.

    python install.py OUT_DIR           # Arco, Técnica and Mono, fonts/nodalia-manifest.txt
    python install.py OUT_DIR korean    # the Korean companions, fonts/nodalia-korean-manifest.txt"""
import hashlib
import shutil
import sys
from pathlib import Path

WEIGHTS = ("Light","Regular","Medium","SemiBold","Bold","ExtraBold")

ROOT = Path(__file__).resolve().parents[2]
HEAD = """# Nodalia's own typefaces (opt-in). Same format as fonts/manifest.txt:
#   family | style | file (relative to the repo root) | scripts (ISO 15924, comma-separated) | licence | licence file | sha256 | source
# Lines starting with '#' and blank lines are ignored. Written by sources/nodalia-arco/install.py.
"""
KOREAN = sys.argv[2:] == ["korean"]
FAMILIES = (("Nodalia Arco KR", "nodalia-arco-kr", "NodaliaArcoKR"), ("Nodalia Arco Mono KR", "nodalia-arco-mono-kr", "NodaliaArcoMonoKR")) if KOREAN else (("Nodalia Arco", "nodalia-arco", "NodaliaArco"), ("Nodalia Arco Técnica", "nodalia-arco-tecnica", "NodaliaArcoTecnica"), ("Nodalia Arco Mono", "nodalia-arco-mono", "NodaliaArcoMono"))
SCRIPTS = "Hang" if KOREAN else "Latn,Cyrl,Grek,Hebr,Geor"
rows = []
for family, folder, ps in FAMILIES:
    (ROOT / "fonts" / folder).mkdir(exist_ok=True)
    for weight in WEIGHTS:
        for style in (weight,) if KOREAN else (weight, "Italic" if weight == "Regular" else weight + " Italic"):
            name = "%s-%s.ttf" % (ps, style.replace(" ", ""))
            to = ROOT / "fonts" / folder / name
            shutil.copyfile(Path(sys.argv[1]) / name, to)
            digest = hashlib.sha256(to.read_bytes()).hexdigest()
            rows.append(" | ".join((family, style, "fonts/%s/%s" % (folder, name), SCRIPTS, "OFL-1.1", "fonts/%s/OFL.txt" % folder, digest,
                                    "https://github.com/getnodalia/foundation/tree/nodalia/fonts/sources/nodalia-arco")))
(ROOT / "fonts" / ("nodalia-korean-manifest.txt" if KOREAN else "nodalia-manifest.txt")).write_text(HEAD + "\n".join(rows) + "\n", encoding="utf-8")
