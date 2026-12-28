# SPDX-License-Identifier: OFL-1.1
"""Rebuild 1.230 from the 36 unmodified 1.220 files and verify shaping."""

from pathlib import Path
import sys, json, subprocess, unicodedata
from fontTools.ttLib import TTFont
from numerals import figures
from letters import expand
from screen import hint


def shape(path, line, opts=""):
    return json.loads(
        subprocess.check_output(
            ["hb-shape", "--output-format=json", "--features=" + opts, str(path), line]
        )
    )


def build(p, out):
    f = TTFont(p, recalcTimestamp=False, checkChecksums=2)
    assert round(f["head"].fontRevision * 1000) == 1220
    orig = f.getBestCmap().copy()
    old = {n: a for n, (a, x) in f["hmtx"].metrics.items()}
    figures(f)
    added = expand(f)
    assert len(added) == 205
    count = hint(f)
    f["head"].fontRevision = 1.230
    for rec in f["name"].names:
        if rec.nameID in (3, 5):
            rec.string = (
                rec.toUnicode().replace("1.220", "1.230").encode(rec.getEncoding())
            )
    d = out / p.name
    f.save(d)
    f = TTFont(d, checkChecksums=2)
    cmap = f.getBestCmap()
    assert orig.items() <= cmap.items()
    assert all(f["hmtx"][n][0] == w for n, w in old.items())
    assert len(cmap) == len(orig) + 205
    assert {
        u
        for u in [*range(0x20, 0x250), *range(0x1E00, 0x1F00), *range(0x5D0, 0x5EB)]
        if unicodedata.category(chr(u)).startswith("L")
    } <= cmap.keys()
    assert len(
        {tuple(f["glyf"][cmap[ord(c)]].coordinates) for c in added if c.isalpha()}
    ) == sum(c.isalpha() for c in added)
    for kern in ("kern", "-kern", "pnum", "frac"):
        sample = "69 06:39 rS UserSettings 6/9 96.09 Éñ"
        assert shape(p, sample, kern) == shape(d, sample, kern)
    for s in ("Ɓɓ Ɗɗ Ƙƙ Ɛɛ Ɔɔ Ŋŋ Ʒʒ", "שָׁלוֹם עוֹלָם", "Ҕҕ Ԛԛ Ӻӻ"):
        run = shape(d, s)
        assert all(g["g"] != ".notdef" for g in run)
        if "ש" in s:
            assert any(
                g["g"] == "uni05B8" and g["dy"] == -145 and g["ax"] == 0 for g in run
            )
        if "Mono" in p.name:
            assert all(g["ax"] in (0, 640) for g in run)
    assert f["glyf"]["six"].program.getBytecode()
    print(p.stem, len(cmap), count, flush=True)


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    inputs = sorted(src.glob("NodaliaArco*.ttf"))
    assert len(inputs) == 36
    for p in inputs:
        build(p, out)
