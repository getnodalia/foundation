"""Copies built files into fonts/ and writes their manifest: python install.py OUT_DIR"""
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
rows = []
for family, folder, ps in (("Nodalia Arco", "nodalia-arco", "NodaliaArco"), ("Nodalia Arco Técnica", "nodalia-arco-tecnica", "NodaliaArcoTecnica"), ("Nodalia Arco Mono", "nodalia-arco-mono", "NodaliaArcoMono")):
    for weight in WEIGHTS:
        for style in (weight, "Italic" if weight == "Regular" else weight + " Italic"):
            name = "%s-%s.ttf" % (ps, style.replace(" ", ""))
            to = ROOT / "fonts" / folder / name
            shutil.copyfile(Path(sys.argv[1]) / name, to)
            digest = hashlib.sha256(to.read_bytes()).hexdigest()
            rows.append(" | ".join((family, style, "fonts/%s/%s" % (folder, name), "Latn,Cyrl,Grek,Hebr,Geor", "OFL-1.1", "fonts/%s/OFL.txt" % folder, digest,
                                    "https://github.com/getnodalia/foundation/tree/nodalia/fonts/sources/nodalia-arco")))
(ROOT / "fonts" / "nodalia-manifest.txt").write_text(HEAD + "\n".join(rows) + "\n", encoding="utf-8")
