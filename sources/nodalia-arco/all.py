# SPDX-License-Identifier: OFL-1.1
import unicodedata as ud
from pathlib import Path

from fontTools.ttLib import TTFont

from fit import fit
from verify import shape

for path in sorted(Path("release").glob("*.ttf")):
    f = TTFont(path)
    if "Mono" not in path.name:
        pad, minimum, _ = fit(f)
        assert not pad and minimum >= 36, (path, minimum, len(pad))
    for feat in ["--features=-kern", "--features=kern"]:
        for px in [11, 13, 16, 24, 48]:
            s = "Título  Perfil  Configuración  Guardar como…  Ábaco  ⎋⌕⏏⌤⟳⟲⏱⤒⤓⎇⏯⏷⏶⭘❯⎵  ψ = Δh₀/U²  ⌀25 ±0,05 mm   1Il0O"
            run = shape(path, s, feat, "--font-size=" + str(px * 64))
            assert all(t["g"] > 0 for t in run)
    print(path.name, "ok", flush=True)
f = TTFont("preview/NodaliaArcoHangulPreview-Regular.ttf")
seen = set()
for cp in range(0xAC00, 0xD7A4):
    g = f["glyf"][f.getBestCmap()[cp]]
    parts = tuple(c.getComponentInfo() for c in g.components)
    assert parts not in seen
    seen.add(parts)
a = "대한민국 안녕하세요 한글 읽기 꽃 값 힣"
assert shape("preview/NodaliaArcoHangulPreview-Regular.ttf", a) == [
    {**g, "cl": k}
    for k, g in enumerate(
        shape("preview/NodaliaArcoHangulPreview-Regular.ttf", ud.normalize("NFD", a))
    )
]
print("Hangul", len(seen), "unique and NFD checked")
