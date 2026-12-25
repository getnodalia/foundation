# SPDX-License-Identifier: MIT
from inventory import rows
from build import name
from pathlib import Path
import subprocess, json
from collections import defaultdict

Path("review").mkdir(exist_ok=True)
groups = defaultdict(list)
ttf = "light/NodaliaEmoji-Regular.ttf"
for k, (group, sub, *_) in rows.items():
    g = (
        group
        if group != "People & Body"
        else sub
        if sub.startswith("person") or sub == "family"
        else "hands"
    )
    groups[g].append(k)
for i, (g, keys) in enumerate(groups.items()):
    n, s = (24, 32) if len(keys) >= 300 else (18, 44) if len(keys) >= 150 else (15, 51)
    if g == "Flags":
        n, s = 18, 46
    lines = [keys[j : j + n] for j in range(0, len(keys), n)]
    p = Path("review") / str(i)
    p.with_suffix(".txt").write_text("\n".join(" ".join(l) for l in lines))
    txt = "\n".join("".join(l) for l in lines) + "\n"
    cmd = ["hb-shape", "--output-format=json", ttf]
    shaped = subprocess.check_output(cmd, input=txt, text=True).splitlines()
    for line, run in zip(lines, shaped, strict=True):
        assert [r["g"] for r in json.loads(run)] == list(map(name, line)), line
    print(i, g, len(keys), n, s)
    subprocess.run(
        [
            "hb-view",
            ttf,
            "--paint",
            "--margin=5",
            f"--font-size={s}",
            "-o",
            str(p) + ".png",
        ],
        input=txt,
        text=True,
        check=True,
    )
