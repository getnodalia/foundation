# SPDX-License-Identifier: OFL-1.1
from pathlib import Path
from collections import Counter
import re, json, hashlib

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
DATA = ROOT / "test18.txt"
if manifest["file"] != DATA.name or DATA.is_symlink():
    raise ValueError("Expected the bundled Unicode 18 inventory")


def read(path, expected=None):
    group = sub = None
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
        fields = re.split(r" E\d+\.\d+ ", spec.strip(), maxsplit=1)
        if not (group and sub and len(fields)==2 and fields[1] and re.fullmatch(r"(?:[a-fA-F0-9]{4,6}\s*)+", a.strip())):
            raise ValueError(f"Bad Unicode data line: {l!r}")
        emoji = "".join(chr(int(c, 16)) for c in a.split())
        if fields[0] != emoji or any(0xd800<=ord(c)<=0xdfff for c in emoji):
            raise ValueError(f"Mismatch between code points and sequence: {a}")
        name=fields[1]
        if emoji in out: raise ValueError(f"Repeated sequence {emoji!r}")
        out[emoji] = (group, sub, status.strip(), name)
    if expected is not None and dict(Counter(d[2] for d in out.values())) != expected:
        raise ValueError("Inventory counts do not match inventory.json")
    canonical=[e.replace("\ufe0f","") for e,v in out.items() if v[2] in ("fully-qualified","component")]
    if len(canonical)!=len(set(canonical)):
        raise ValueError("Duplicate canonical emoji")
    if set(e.replace("\ufe0f","") for e in out)-set(canonical):
        raise ValueError("Alias without drawing")
    return out


if hashlib.sha256(DATA.read_bytes()).hexdigest() != manifest["sha256"]:
    raise ValueError("Unicode test file does not match inventory.json")
all_rows=read(DATA,manifest["counts"])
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
