# SPDX-License-Identifier: MIT
"""Compare every layer in the native reader with decoded FontTools records."""

from inventory import rows
import struct, subprocess, tempfile
from pathlib import Path
from fontTools.ttLib import TTFont

f = TTFont("out/NodaliaEmojiPreview-Regular.ttf")
palette = f["CPAL"].palettes[0]
layers = f["COLR"].ColorLayers
expected = bytearray()
for name in f.getGlyphOrder():
    for item in layers.get(name, []):
        c = palette[item.colorID]
        expected.extend(
            struct.pack(
                ">HHBBBB",
                f.getGlyphID(name),
                f.getGlyphID(item.name),
                c.red,
                c.green,
                c.blue,
                c.alpha,
            )
        )
with tempfile.TemporaryDirectory() as d:
    exe = Path(d) / "check-color"
    subprocess.run(
        ["rustc", "--edition=2021", "-Dwarnings", "check_color.rs", "-o", str(exe)],
        check=True,
    )
    actual = subprocess.check_output([str(exe)])
    assert actual == expected and len(layers) == len(rows)
    print(
        len(layers),
        "base glyphs,",
        len(actual) // 8,
        "layer records, order and RGBA match",
    )
