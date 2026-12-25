# SPDX-License-Identifier: MIT
"""Round-trip webfonts and audit the gradients using the HarfBuzz paint API."""

import io, json, subprocess, tempfile
from pathlib import Path
from collections import defaultdict, Counter
from PIL import Image
from fontTools.ttLib import TTFont
from inventory import rows, all_rows
from build import name
from additions import custom
import formats

base = Path("light")
names = {name(e) for e in rows}
assert len(names) == len(rows)
report = []


def finding(*args):
    print(*args, flush=True)
    report.append(" ".join(map(str, args)))


for ext in ("ttf", "woff", "woff2"):
    source = base / ("NodaliaEmoji-Regular." + ext)
    f = TTFont(source, checkChecksums=2)
    assert f["COLR"].version == 1
    table = f["COLR"].table
    records = table.BaseGlyphList.BaseGlyphPaintRecord
    assert {g.BaseGlyph for g in records} == names
    assert len(records) == len(names)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "shape.ttf"
        f.flavor = None
        f.save(path)
        runs = subprocess.check_output(
            ["hb-shape", "--output-format=json", str(path)],
            input="\n".join(all_rows) + "\n",
            text=True,
        ).splitlines()
        for e, row in zip(all_rows, runs, strict=True):
            (g,) = json.loads(row)
            assert g["g"] == name(e) and g["ax"] == 1000, (e, row)
    finding(
        source,
        len(records),
        "base glyphs",
        len(table.LayerList.Paint),
        "paints",
        len(runs),
        "sequences OK",
    )


def cells(path, px):
    keys = list(rows)
    out = {}
    for i in range(0, len(keys), 128):
        line = keys[i : i + 128]
        data = subprocess.check_output(
            [
                "hb-view",
                str(path),
                "--paint",
                "--margin=0",
                "--background=00000000",
                "--output-format=png",
                f"--font-size={px}",
            ],
            input="".join(line).encode(),
        )
        raw = Image.open(io.BytesIO(data))
        assert raw.width == px * len(line) and raw.mode == "RGBA", (
            i,
            raw.size,
            raw.mode,
        )
        bits = raw.tobytes()
        stride = raw.width * 4
        for j, k in enumerate(line):
            start = px * 4 * j
            cell = b"".join(
                bits[start + y * stride : start + px * 4 + y * stride]
                for y in range(raw.height)
            )
            assert sum(cell[3::4]) > 255, (px, k)
            out[k] = cell
    return out


allowed = ["🇦🇺 🇭🇲", "🇨🇵 🇫🇷 🇲🇫", "🇩🇬 🇮🇴", "🇪🇦 🇪🇸", "🇧🇻 🇳🇴 🇸🇯", "🇺🇲 🇺🇸"]
for size in (12, 16, 24, 48):
    images = cells(base / "NodaliaEmoji-Regular.ttf", size)
    dup = defaultdict(list)
    for k, data in images.items():
        dup[data].append(k)
    shared = [lst for lst in dup.values() if len(lst) > 1]
    assert all(any(set(lst) <= set(s.split()) for s in allowed) for lst in shared), (
        shared
    )
    finding(
        size, "px", len(images), "visible glyphs", len(shared), "shared flag groups"
    )
finding(len(custom), "new masters registered in additions.py")
prior = Path("prior/NodaliaEmojiPreview-Regular.ttf")
if prior.exists():
    for path in [
        Path("out/NodaliaEmojiPreview-Regular.ttf"),
        base / "NodaliaEmoji-Regular.ttf",
    ]:
        previous = prior if path.parent.name=="out" else Path("original/NodaliaEmoji-Regular.ttf")
        if not previous.exists():continue
        before = cells(previous, 48)
        after = cells(path, 48)
        counts = Counter(rows[e][0] for e in rows if before[e] != after[e])
        finding(
            path,
            "changed rasters vs 0.300 at 48 px",
            sum(counts.values()),
            dict(counts),
        )
(base / "verification.txt").write_text("\n".join(report) + "\n")
