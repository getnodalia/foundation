# SPDX-License-Identifier: MIT
"""Generate the Rust and JS lookup tables, then independently check every exported file."""

from pathlib import Path
import tempfile, subprocess, json
from fontTools.ttLib import TTFont
import formats
from inventory import all_rows
from build import name

out = Path("out")
rows = json.loads((out / "coverage.json").read_text())
assert len(rows) == len(all_rows) == 5244
assert set(all_rows) == {e[0] for e in rows}
assert all(
    owned
    for _, group, _, _, _, owned in rows
    if group in ("People & Body", "Component", "Smileys & Emotion")
)


def string(e):
    return '"' + "".join("\\u{" + format(ord(c), "x") + "}" for c in e) + '"'


table = "// Generated from Unicode Emoji 18.0. See UNICODE-LICENSE.txt.\n&[\n"
for k, *_, owned in sorted(rows):
    table += (
        "    (" + string(k) + ", Face::" + ("Nodalia" if owned else "Bridge") + "),\n"
    )
(out / "sequences.in").write_text(table + "]\n")
report = []
for owned, stem in (
    (True, "NodaliaEmojiPreview-Regular"),
    (False, "TwemojiBridge-Regular"),
):
    tests = [k for k, *_, flag in rows if flag == owned]
    keys = {name(k) for k in tests}
    for ext in ["ttf", "woff", "woff2"]:
        path = out / (stem + "." + ext)
        f = TTFont(path, checkChecksums=2)
        assert f["COLR"].version == 0
        layers = f["COLR"].ColorLayers
        assert keys <= layers.keys()

        def art(k):
            return tuple((g.name, g.colorID) for g in layers[k])

        assert all(art(k) for k in keys)
        # Some territories actually fly the same flag. Require an exact
        # list of shared art, with a separate glyph ID per sequence.
        groups = {}
        for key in keys:
            groups.setdefault(art(key), set()).add(key)
        duplicates = {frozenset(g) for g in groups.values() if len(g) > 1}
        shared = ["🇦🇺 🇭🇲", "🇨🇵 🇫🇷 🇲🇫", "🇩🇬 🇮🇴", "🇪🇦 🇪🇸", "🇳🇴 🇸🇯", "🇺🇲 🇺🇸"]
        assert duplicates == (
            set() if owned else {frozenset(map(name, g.split())) for g in shared}
        )
        assert all(
            f["glyf"][layer.name].numberOfContours > 0
            for k in keys
            for layer in layers[k]
        )
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d) / "shape.ttf"
            f.flavor = None
            f.save(raw)
            shaped = subprocess.check_output(
                ["hb-shape", "--output-format=json", str(raw)],
                input="\n".join(tests) + "\n",
                text=True,
            ).splitlines()
            for e, line in zip(tests, shaped, strict=True):
                a = json.loads(line)
                assert len(a) == 1 and a[0]["g"] == name(e) and a[0]["ax"] == 1000, (
                    path,
                    e,
                    line,
                )
        report.append(f"{path.name}  {len(keys)} designs  {len(tests)} shapes OK")
print("\n".join(report))
(out / "verification.txt").write_text("\n".join(report) + "\n")
