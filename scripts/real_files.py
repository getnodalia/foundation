#!/usr/bin/env python3
"""Run a Nodalia app's command line over a folder of real files and report what happened.

    python3 -I scripts/real_files.py --plan status/quality/real-files.toml --app letra \
        --bin /path/to/letra-cli --corpus /path/to/files --out /tmp/letra-report

For every file it opens the original, saves a copy, opens the copy and compares the content of both
(the plan says which commands do that). `--damaged N` also opens damaged copies of N files, which may
be refused but must never crash or hang. Nothing in the corpus is modified and nothing is uploaded.

Each file ends in one of these states:

    ok         opened, saved, reopened, same content
    changed    reopened with different content: possible loss, look at it
    refused    the app reported an error and wrote nothing (right for a damaged file)
    unreadable the app wrote a copy that it cannot open
    crash      killed by a signal, or a panic message on its output
    timeout    did not finish in --timeout seconds
    not run    the --budget of the whole run was spent first: not evaluated, not a pass
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import fnmatch
import hashlib
import json
import os
import random
import re
import resource
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

PANIC = re.compile(rb"panicked at|internal error|stack overflow|memory allocation of \d+ bytes failed", re.I)
SMALL, LARGE = 100 * 1024, 10 * 1024 * 1024
STATES = ("ok", "changed", "refused", "unreadable", "crash", "timeout", "not run")


def tier(size: int) -> str:
    """The size tier of the policy: small < 100 KB <= medium < 10 MB <= large."""
    return "small" if size < SMALL else "medium" if size < LARGE else "large"


def damage(data: bytes, seed: int) -> bytes:
    """A damaged copy: cut short, bytes flipped, or a block zeroed. The same seed gives the same copy."""
    rng = random.Random(seed)
    if len(data) < 8:
        return b""
    kind = seed % 3
    if kind == 0:
        return data[: rng.randrange(1, len(data))]
    out = bytearray(data)
    if kind == 1:
        for _ in range(max(1, min(64, len(out) // 512))):
            out[rng.randrange(len(out))] ^= 1 << rng.randrange(8)
        return bytes(out)
    start = rng.randrange(len(out))
    end = min(len(out), start + rng.randrange(1, 4096))
    out[start:end] = bytes(end - start)
    return bytes(out)


def tidy(value, ignored: frozenset[str], unordered: frozenset[str], key: str = ""):
    """Drop the ignored keys ("name", or "media.name" for those inside "media") and rounding noise."""
    if isinstance(value, dict):
        return {k: tidy(v, ignored, unordered, k) for k, v in value.items()
                if k not in ignored and f"{key}.{k}" not in ignored}
    if isinstance(value, list):
        items = [tidy(v, ignored, unordered, key) for v in value]
        return sorted(items, key=lambda x: json.dumps(x, sort_keys=True)) if key in unordered else items
    if isinstance(value, float):
        return round(value, 4) + 0.0  # + 0.0 turns -0.0 into 0.0
    return value


def content(raw: bytes, job: dict) -> list[str]:
    """What the content command printed, one line per value, without what legitimately differs."""
    text = raw[job.get("skip_bytes", 0):].decode("utf-8", "backslashreplace")
    try:
        value = tidy(json.loads(text), frozenset(job.get("ignore_keys", [])), frozenset(job.get("unordered_keys", [])))
        return json.dumps(value, sort_keys=True, indent=1, ensure_ascii=False).splitlines()
    except ValueError:
        ignored = [re.compile(p) for p in job.get("ignore_lines", [])]
        return [line for line in text.splitlines() if not any(p.search(line) for p in ignored)]


def difference(a: list[str], b: list[str]) -> str:
    """How much changed and the first places where it did."""
    left, right = collections.Counter(a), collections.Counter(b)  # fast on documents of a million lines
    lost, new = left - right, right - left
    first = [f"-{x.strip()[:120]}" for x in list(lost)[:5]] + [f"+{x.strip()[:120]}" for x in list(new)[:5]]
    return f"{lost.total()} lines gone, {new.total()} new of {len(a)}: " + (" | ".join(first) or "only the order")


class Run:
    """One finished command: how it ended, what it said, how long it took and its peak memory."""

    def __init__(self, argv: list[str], cwd: Path, env: dict[str, str], timeout: float, memory: int):
        out, err = cwd / "stdout", cwd / "stderr"
        started = time.monotonic()
        with out.open("wb") as o, err.open("wb") as e:
            child = subprocess.Popen(
                argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=o, stderr=e, start_new_session=True,
                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (memory, memory)),
            )
            self.timed_out = False
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                if time.monotonic() - started > timeout:
                    self.timed_out = True
                    os.killpg(child.pid, signal.SIGKILL)
                    _, status, usage = os.wait4(child.pid, 0)
                    break
                time.sleep(0.01)
            child.returncode = os.waitstatus_to_exitcode(status)
        self.seconds = time.monotonic() - started
        self.peak_mb = usage.ru_maxrss // 1024
        self.code = child.returncode
        self.stdout = out.read_bytes()
        self.stderr = err.read_bytes()[-20000:]
        self.crashed = not self.timed_out and (self.code < 0 or self.code == 101 or bool(PANIC.search(self.stderr)))

    def message(self) -> str:
        text = (self.stderr or self.stdout[-2000:]).decode("utf-8", "replace").strip()
        return f"exit {self.code}: {text[:400]}"


def check(path: Path, name: str, job: dict, opts, damaged_seed: int | None = None) -> dict:
    if time.monotonic() > opts.deadline:
        return {"file": name, "bytes": path.stat().st_size, "tier": tier(path.stat().st_size),
                "damaged": damaged_seed is not None, "seconds": 0.0, "peak_mb": 0, "state": "not run", "stage": "",
                "detail": ""}
    data = path.read_bytes()
    if damaged_seed is not None:
        data = damage(data, damaged_seed)
    result = {"file": name, "bytes": len(data), "tier": tier(len(data)), "damaged": damaged_seed is not None,
              "sha256": hashlib.sha256(data).hexdigest(), "seconds": 0.0, "peak_mb": 0}
    with tempfile.TemporaryDirectory(prefix="real-files-", dir=opts.work) as tmp:
        cwd = Path(tmp)
        for folder in ("a", "b"):  # the same name in two folders: some apps take the title from the name
            (cwd / folder).mkdir()
        original = cwd / "a" / f"document{path.suffix.lower()}"
        copy = cwd / "b" / f"document{job.get('save_as', path.suffix.lower())}"
        if job.get("in_place") and damaged_seed is None:
            original = path.resolve()  # it names other files beside it, such as a library or an include
        else:
            original.write_bytes(data)
        env = {**os.environ, "HOME": tmp, "XDG_CONFIG_HOME": f"{tmp}/.config", "XDG_DATA_HOME": f"{tmp}/.data",
               "XDG_CACHE_HOME": f"{tmp}/.cache", "RUST_BACKTRACE": "0"}

        def step(command: list[str], source: Path) -> Run:
            printed = cwd / f"content{job.get('content_as', '.txt')}"
            printed.unlink(missing_ok=True)
            names = {"{in}": str(source), "{out}": str(copy), "{content}": str(printed)}
            argv = [str(opts.bin)] + [re.sub(r"\{(in|out|content)\}", lambda m: names[m[0]], a) for a in command]
            run = Run(argv, cwd, env, opts.timeout, opts.memory << 30)
            if printed.exists():  # the command writes the content to a file instead of printing it
                run.stdout = printed.read_bytes()
            result["seconds"] = round(max(result["seconds"], run.seconds), 2)
            result["peak_mb"] = max(result["peak_mb"], run.peak_mb)
            return run

        def end(state: str, stage: str, detail: str = "") -> dict:
            return {**result, "state": state, "stage": stage, "detail": detail}

        def failed(run: Run) -> str | None:
            return "timeout" if run.timed_out else "crash" if run.crashed else None

        first = step(job["content"], original)
        if state := failed(first):
            return end(state, "open", first.message())
        if first.code not in job.get("accept", [0]):
            return end("refused", "open", first.message())
        if "save" not in job:
            return end("ok", "open")
        saved = step(job["save"], original)
        if state := failed(saved):
            return end(state, "save", saved.message())
        if saved.code not in job.get("accept", [0]) or not copy.exists():
            return end("refused", "save", saved.message())
        second = step(job.get("content_copy", job["content"]), copy)
        if state := failed(second):
            return end(state, "reopen", second.message())
        if second.code not in job.get("accept_copy", job.get("accept", [0])):
            return end("unreadable", "reopen", second.message())
        if job.get("compare", True) is False:
            return end("ok", "reopen")
        a, b = content(first.stdout, job), content(second.stdout, job)
        if a != b:
            return end("changed", "compare", difference(a, b))
        return end("ok", "compare")


def pick(root: Path, patterns: list[str], limit: int, seed: int) -> list[Path]:
    """The files that match, or a repeatable sample of them that always keeps the smallest and the largest."""
    found = sorted((p for p in root.rglob("*") if p.is_file() and not p.is_symlink() and ".git" not in p.parts
                    and any(fnmatch.fnmatch(p.name.lower(), x) for x in patterns)), key=lambda p: (p.stat().st_size, str(p)))
    if limit <= 0 or len(found) <= limit:
        return found
    ends = found[: max(1, limit // 10)] + found[-max(1, limit // 5):]
    middle = [p for p in found if p not in ends]
    return ends + random.Random(seed).sample(middle, max(0, limit - len(ends)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", type=Path, required=True, help="real-files.toml")
    parser.add_argument("--app", required=True)
    parser.add_argument("--bin", type=Path, required=True, help="the app's command line program")
    parser.add_argument("--corpus", type=Path, required=True, action="append", help="a folder of files; repeatable")
    parser.add_argument("--out", type=Path, required=True, help="folder for report.json")
    parser.add_argument("--limit", type=int, default=0, help="at most this many files per job and folder (0: all)")
    parser.add_argument("--damaged", type=int, default=0, help="also open this many damaged copies per job and folder")
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--budget", type=float, default=float("inf"), help="seconds for the whole run")
    parser.add_argument("--memory", type=int, default=8, help="address space for each command, in GiB")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--work", type=Path, default=None, help="folder for temporary copies")
    opts = parser.parse_args(argv)
    opts.bin = opts.bin.resolve()
    opts.deadline = time.monotonic() + opts.budget
    plan = tomllib.loads(opts.plan.read_text(encoding="utf-8"))
    jobs = plan.get("app", {}).get(opts.app, {}).get("jobs", [])
    if not jobs:
        parser.error(f"{opts.app} has no jobs in {opts.plan}")
    work = []
    for job in jobs:
        for root in opts.corpus:
            files = pick(root, job["files"], opts.limit, opts.seed)
            work += [(p, str(p.relative_to(root)), job, opts, None) for p in files]
            hurt = random.Random(opts.seed).sample(files, min(opts.damaged, len(files)))
            work += [(p, str(p.relative_to(root)), job, opts, opts.seed + i) for i, p in enumerate(hurt)]
    if not work:
        parser.error("no file of the corpus matches this app")
    with concurrent.futures.ThreadPoolExecutor(opts.jobs) as pool:
        results = list(pool.map(lambda w: check(*w), work))
    opts.out.mkdir(parents=True, exist_ok=True)
    (opts.out / "report.json").write_text(json.dumps({"app": opts.app, "results": results}, indent=1), encoding="utf-8")
    for hurt in (False, True):
        rows = [r for r in results if r["damaged"] == hurt]
        if rows:
            counts = {s: sum(r["state"] == s for r in rows) for s in STATES}
            sizes = {t: sum(r["tier"] == t for r in rows) for t in ("small", "medium", "large")}
            print(f"{opts.app} {'damaged' if hurt else 'real'}: {len(rows)} files {sizes} "
                  + " ".join(f"{k}={v}" for k, v in counts.items() if v))
    bad = [r for r in results if r["state"] in ("changed", "unreadable", "crash", "timeout")
           or (r["state"] == "refused" and not r["damaged"])]
    for r in bad:
        print(f"  {r['state']:<10} {r['stage']:<8} {r['file']}{' (damaged)' if r['damaged'] else ''} "
              f"[{r['bytes']} B, {r['seconds']} s] {' '.join(r['detail'].split())[:600]}")
    return 1 if any(r["state"] in ("unreadable", "crash", "timeout") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
