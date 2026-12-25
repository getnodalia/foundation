# SPDX-License-Identifier: OFL-1.1
"""Cross-check metrics for actual labels, accents, numbers and neighbouring letters."""

import json
import random
import subprocess
import unicodedata as ud
from pathlib import Path

from fontTools.ttLib import TTFont


def shape(path, s, *flags):
    return json.loads(
        subprocess.check_output(
            [
                "hb-shape",
                "--output-format=json",
                "--no-glyph-names",
                *flags,
                str(path),
                s,
            ]
        )
    )


def test(path):
    oldpath = ("dist" if "Mono" in path.name else "source") / Path(path.name)
    old = TTFont(oldpath)
    f = TTFont(path, checkChecksums=2)
    assert f["name"].getDebugName(5) == "Version 1.210"
    assert f["name"].getDebugName(6) == path.stem
    assert old["OS/2"].usWeightClass == f["OS/2"].usWeightClass
    assert old["head"].macStyle == f["head"].macStyle
    assert set(old.getBestCmap()) <= set(f.getBestCmap())
    assert len(f.getBestCmap()) == len(old.getBestCmap()) + 17
    assert (
        len({f["hmtx"][f.getBestCmap()[ord(c)]][0] for c in "0123456789+−×÷=<>€$£¥"})
        == 1
    )
    assert (
        f["head"].yMax <= f["OS/2"].usWinAscent
        and -f["head"].yMin <= f["OS/2"].usWinDescent
    )
    assert not old["glyf"].glyphs.keys() - f["glyf"].glyphs.keys()
    all_letters = "".join(
        chr(c)
        for c in old.getBestCmap()
        if c < 0x2000 and ud.category(chr(c)) in ("Ll", "Lu", "Lt")
    )
    rng = random.Random(18)
    samples = [
        "".join(rng.choices(all_letters, k=3000)),
        all_letters,
        "Διάμετρος αβγ ϕ Τίτλος Άξονας",
        "Проект Движение Настройки Размер ЖЖ ЁЙ файл",
        "Título Perfil Archivo Íñigo Ángulo opción 1Il| 0O 11,0020 μm f̈ g̊ é ñ",
        "Título f̈́ q́ j̄ x́ ŷ Ǻ ǘ",
    ]
    for sample in samples:
        a, b = [shape(file, sample) for file in (oldpath, path)]
        assert len(a) == len(b)
        for u, v in zip(a, b):
            n = f.getGlyphName(u["g"])
            v["dx"] += f["hmtx"][n][1] - old["hmtx"][n][1]
            assert u == v, (path, n, u, v)
    return sum(map(len, samples))


if __name__ == "__main__":
    files = sorted(Path("release").glob("*.ttf"))
    assert len(files) == 36
    for p in files:
        print(p.name, test(p), flush=True)
