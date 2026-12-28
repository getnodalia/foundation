"""Cross-check Foundation ZIP with Python's zipfile and its independent zlib."""

import io
import json
import random
import subprocess
import sys
import zipfile


def corpus():
    block = 256 << 10
    rng = random.Random(20261228)
    rows = (f'<row r="{n}"><c r="A{n}"><v>{n * 17 % 421}</v></c></row>' for n in range(6000))
    shapes = [{"id": n, "type": "rect", "x": n % 250, "y": n // 250} for n in range(5000)]
    noise = rng.randbytes(block)
    parts = {
        "empty": b"",
        "tiny": b"abc",
        "hojas/medición.xml": ("<sheet>" + "".join(rows) + "</sheet>").encode(),
        "diseño/図面.json": json.dumps(shapes, separators=(",", ":")).encode(),
        "media/noise": noise,
        "mixed": b"x" * block + noise + b"end" * 100,
        "window": noise[:32768] * 2,
    }
    for n in (255, 256, 257, 65534, 65535, 65536, block - 1, block, block + 1):
        parts[f"boundary/{n}"] = (b"png-123" * (n // 7 + 1))[:n]
    return parts


def python_archive(parts):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, data in parts.items():
            if name == "media/noise":
                archive.writestr(name, data, compress_type=zipfile.ZIP_STORED)
            else:
                archive.writestr(name, data)
    return buf.getvalue()


def check(binary, level, source, parts):
    result = subprocess.run([binary, str(level)], input=source, stdout=subprocess.PIPE, check=True, timeout=60)
    with zipfile.ZipFile(io.BytesIO(result.stdout)) as archive:
        if archive.namelist() != list(parts):
            raise ValueError(f"name or ordering mismatch at level {level}")
        for name, expected in parts.items():
            info = archive.getinfo(name)
            if info.compress_type != zipfile.ZIP_DEFLATED or archive.read(name) != expected:
                raise ValueError(f"method, CRC or content mismatch for {name} at level {level}")
            if level == 6 and not name.startswith("boundary/"):
                print(f"{name}: {len(expected)} decoded bytes, {info.compress_size} compressed bytes")
    return result.stdout


if __name__ == "__main__":
    data = corpus()
    package = python_archive(data)
    for effort in range(10):
        output = check(sys.argv[1], effort, package, data)
        if effort == 6 and check(sys.argv[1], effort, output, data) != output:
            raise ValueError("recompression must be deterministic")
    print(f"Verified {len(data)} entries at each of 10 levels and deterministic repacking.")
