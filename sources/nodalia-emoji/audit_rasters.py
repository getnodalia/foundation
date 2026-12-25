# SPDX-License-Identifier: MIT
from fontTools.ttLib import TTFont
from build import name
from inventory import rows
from collections import defaultdict
import subprocess, sys, struct
from pathlib import Path
from tempfile import TemporaryDirectory

tmp = TemporaryDirectory()
exe = Path(tmp.name) / "raster"
src = Path("color_check.c").read_text()
src = (
    src[: src.index("            printf(")]
    + src[src.index("        }\n        FT_Done") :]
)
src = src.replace(
    "n++;",
    """unsigned data[]={id,ppem[j],bitmap.rows,bitmap.width,(unsigned)f->glyph->bitmap_left,(unsigned)f->glyph->bitmap_top};
                fwrite(data,sizeof(data),1,stdout);
                for(unsigned y=0;y<bitmap.rows;y++) fwrite(bitmap.buffer+y*bitmap.pitch,4,bitmap.width,stdout);
                n++;""",
)
subprocess.run(
    [
        "cc",
        "-x",
        "c",
        "-",
        *subprocess.check_output(
            ["pkg-config", "--cflags", "--libs", "freetype2"], text=True
        ).split(),
        "-o",
        exe,
    ],
    input=src,
    text=True,
    check=True,
)
fonts = sys.argv[1:] or ["out"]


def results(folder):
    font = next(Path(folder).glob("*.ttf"))
    f = TTFont(font)
    ids = {f.getGlyphID(name(k)): k for k in rows}
    proc = subprocess.Popen([exe, font], stdout=subprocess.PIPE)
    duplicates = defaultdict(list)
    contrast = defaultdict(list)
    out = {}
    while h := proc.stdout.read(24):
        gid, px, r, w, l, t = struct.unpack("6I", h)
        e = ids[gid]
        a = proc.stdout.read(r * w * 4)
        duplicates[(px, r, w, l, t, a)].append(e)
        if px == 24:
            for bg in [255, 32]:
                n = sum(
                    1
                    for b, g, z, alpha in struct.iter_unpack("4B", a)
                    if alpha > 50
                    and max(abs(j - bg * alpha / 255) for j in [b, g, z]) > 55
                )
                contrast[bg].append((n, e))
        if px == 48:
            out[e] = (r, w, l, t, a)
    assert proc.wait() == 0 and len(out) == len(rows)
    for px in [12, 16, 24, 48]:
        same = [g for k, g in duplicates.items() if k[0] == px and len(g) > 1]
        allowed = ["🇦🇺 🇭🇲", "🇨🇵 🇫🇷 🇲🇫", "🇩🇬 🇮🇴", "🇪🇦 🇪🇸", "🇧🇻 🇳🇴 🇸🇯", "🇺🇲 🇺🇸"]
        assert set(map(frozenset, same)) == {frozenset(s.split()) for s in allowed}
        print(
            folder, px, "identical", len(same), " ".join("".join(g) for g in same[:20])
        )
    for bg in contrast:
        print(
            "Lowest visible pixel counts at 24px, background",
            bg,
            sorted(contrast[bg])[:16],
        )
    return out


data = [results(folder) for folder in fonts]
if len(data) > 1:
    from collections import Counter

    print(Counter(rows[k][0] for k in data[0] if data[0][k] != data[-1][k]))
