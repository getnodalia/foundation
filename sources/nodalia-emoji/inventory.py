# SPDX-License-Identifier: OFL-1.1
from pathlib import Path
from collections import Counter
import re


def read(path):
    out = {}
    for l in Path(path).read_text().splitlines():
        if l.startswith("# group:"):
            group = l[9:].strip()
        if l.startswith("# subgroup:"):
            sub = l[12:].strip()
        if not l or l.startswith("#"):
            continue
        a, b = l.split(";", 1)
        status, spec = b.split("#", 1)
        name = re.split(r" E\d+\.\d+ ", spec, maxsplit=1)[1]
        emoji = "".join(chr(int(c, 16)) for c in a.split())
        out[emoji] = (group, sub, status.strip(), name)
    assert Counter(d[2] for d in out.values()) == {
        "fully-qualified": 3963,
        "component": 9,
        "minimally-qualified": 1029,
        "unqualified": 243,
    }
    return out


all_rows = read("test18.txt")
rows = {k: v for k, v in all_rows.items() if v[2] in ["fully-qualified", "component"]}
tones = "🏻🏼🏽🏾🏿"
if __name__ == "__main__":
    for sub, n in Counter(v[1] for v in rows.values()).items():
        print(
            sub,
            n,
            "".join(
                k
                for k, v in rows.items()
                if v[1] == sub and not any(t in k for t in tones)
            ),
        )
