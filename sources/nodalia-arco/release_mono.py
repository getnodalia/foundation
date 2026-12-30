# SPDX-License-Identifier: OFL-1.1
"""Finish the Mono masters of mono.py: python release_mono.py MASTERS DESKTOP WEB

The open 6 and 9, the interface signs, the extra letters, Hebrew and Georgian come from the same
modules as in the other two families, on Mono's own cell. Then hints and shared contours."""

import json
import multiprocessing as mp
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

import georgian
from arco_compact import compress
from letters import expand
from numerals import figures
from polish import SYMBOLS, add_symbol
from portable import shape
from screen import hint

VERSION = "1.300"
TEXT = ["Il1O0=>{}[] áΩЖ─█⠉", "ქართული ᲥᲐᲠᲗᲣᲚᲘ", "Ɓɓ Ƙƙ Ʒʒ Ҕҕ Ԛԛ", "@ⅧⅫ⟷⎇⌕", "שלום עולם"]


def run(job):
    path, out, web = job
    f = TTFont(path, recalcTimestamp=False)
    before = set(f.getBestCmap())
    figures(f)
    for c in SYMBOLS:
        add_symbol(f, c, True)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[0xAD] = t.cmap[45]
    expand(f)
    georgian.expand(f)
    hint(f)
    f["OS/2"].recalcUnicodeRanges(f)
    f["OS/2"].usWinAscent, f["OS/2"].usWinDescent = 1140, 344  # the heaviest stacked accents
    f["head"].fontRevision = float(VERSION)
    old = f["name"].getDebugName(5).split()[-1]
    for rec in f["name"].names:
        if rec.nameID in (3, 5):
            rec.string = rec.toUnicode().replace(old, VERSION).encode(rec.getEncoding())
    compress(f)
    dest = out / path.name
    f.save(dest)
    f = TTFont(dest, checkChecksums=2)
    cmap, cell = f.getBestCmap(), f["hmtx"]["space"][0]
    assert before <= set(cmap)
    assert dest.stat().st_size <= 512 * 1024, (path, dest.stat().st_size)
    assert {a for n, (a, _) in f["hmtx"].metrics.items() if not n.startswith("arco.part")} == {0, cell}
    for line in shape(dest, TEXT):
        assert all(g["ax"] == cell and g["g"] != ".notdef" for g in json.loads(line)), line
    for ext in ("woff", "woff2"):
        f.flavor = ext
        f.save(web / (dest.stem + "." + ext))
        assert TTFont(web / (dest.stem + "." + ext)).getBestCmap().keys() == cmap.keys()
    return "%s %d %d" % (path.name, len(cmap), dest.stat().st_size)


if __name__ == "__main__":
    source, out, web = map(Path, sys.argv[1:4])
    out.mkdir(exist_ok=True, parents=True)
    web.mkdir(exist_ok=True, parents=True)
    with mp.Pool() as pool:
        for line in pool.imap(run, [(p, out, web) for p in sorted(source.glob("NodaliaArcoMono-*.ttf"))]):
            print(line, flush=True)
