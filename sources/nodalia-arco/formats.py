# SPDX-License-Identifier: OFL-1.1
"""Export web formats, checking glyph maps, advance widths and styles after decoding."""

import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont, woff2

if not woff2.haveBrotli:

    class Brotli:
        MODE_FONT = 2

        @staticmethod
        def compress(data, mode):
            return subprocess.run(
                ["brotli", "-q", "9", "-c"], input=data, capture_output=True, check=True
            ).stdout

        @staticmethod
        def decompress(data):
            return subprocess.run(
                ["brotli", "-d", "-c"], input=data, capture_output=True, check=True
            ).stdout

    woff2.brotli = Brotli
    woff2.haveBrotli = True


def signature(font):
    return [
        (u, font.getGlyphID(g), font["hmtx"][g][0])
        for u, g in font.getBestCmap().items()
    ]


def convert(path, target):
    font = TTFont(path, recalcTimestamp=False, checkChecksums=2)
    original = signature(font)
    mono = "Mono" in path.name
    expected = 2612 if mono else 2196
    revision = round(font["head"].fontRevision * 1000)
    if revision >= 1240:
        expected += 271
    elif revision == 1230:
        expected += 205
    assert len(original) == expected
    if mono:
        assert font["post"].isFixedPitch and font["hhea"].advanceWidthMax == 640
        assert {aw for _, _, aw in original} == {0, 640}
        assert all(
            aw == 640
            for u, _, aw in original
            if 32 <= u < 127 or 0x2500 <= u <= 0x259F or 0x2800 <= u <= 0x28FF
        )
        assert not any(
            t.FeatureTag == "kern" for t in font["GPOS"].table.FeatureList.FeatureRecord
        )
        data = subprocess.check_output(
            ["hb-shape", "--output-format=json", str(path), "Il1O0=>{}[] áΩЖ─█⠉"]
        )
        assert all(
            g["ax"] == 640 and g["g"] != ".notdef"
            for g in __import__("json").loads(data)
        )
    for ext in ("woff", "woff2"):
        font.flavor = ext
        dest = target / (path.stem + "." + ext)
        font.save(dest)
        f = TTFont(dest, checkChecksums=2)
        assert signature(f) == original
        assert f["name"].getDebugName(6) == path.stem
        assert f["OS/2"].usWeightClass == font["OS/2"].usWeightClass
        assert f["head"].macStyle == font["head"].macStyle
        assert len(f["glyf"].glyphs) == len(font["glyf"].glyphs)
    print(path.stem, len(original), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] != ["web"]:
        raise SystemExit("usage: python formats.py web FONT...")
    dest = Path("web")
    if dest.is_symlink():
        raise ValueError("web must be a local directory")
    dest.mkdir(exist_ok=True)
    for path in sys.argv[2:]:
        convert(Path(path), dest)
