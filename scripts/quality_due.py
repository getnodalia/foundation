#!/usr/bin/env python3
"""Report which Nodalia reviews are due, from status/quality/registry.toml.

Usage: quality_due.py [--registry FILE] [--today YYYY-MM-DD] [--check] [--markdown]

Exit status: 0 normally; with --check, 1 when the registry is malformed (unknown field, bad date,
negative count). Nothing here reads the network or any other repository: the registry is the single
source, and only facts a person or a script wrote there count. A missing audit date means "never".
"""
import datetime
import pathlib
import sys
import tomllib

APP_KEYS = {
    "suite", "kind", "version", "scanned_commit", "scanned_on", "audited_commit", "audited_on",
    "last_maintenance_release", "iterations_since_audit", "open_p0", "open_p1", "open_p2", "open_p3",
    "next_review", "ci", "tests", "security", "benchmarks", "real_files", "real_files_on",
}
POLICY_KEYS = {"last_cross_app_audit", "last_deep_audit", "cross_app_every_days", "deep_every_days",
               "max_iterations_without_audit", "real_files_every_days"}
DATES = ("scanned_on", "audited_on", "next_review", "real_files_on")


def parse_date(value):
    return datetime.date.fromisoformat(value) if value else None


def validate(reg):
    errors = []
    for key in reg.get("policy", {}):
        if key not in POLICY_KEYS:
            errors.append(f"policy: unknown field {key}")
    for name, app in reg.get("app", {}).items():
        for key in app:
            if key not in APP_KEYS:
                errors.append(f"app.{name}: unknown field {key}")
        for key in DATES:
            try:
                parse_date(app.get(key, ""))
            except ValueError:
                errors.append(f"app.{name}.{key}: not an ISO date: {app.get(key)!r}")
        for key in ("iterations_since_audit", "open_p0", "open_p1", "open_p2", "open_p3"):
            if key in app and (not isinstance(app[key], int) or app[key] < 0):
                errors.append(f"app.{name}.{key}: must be a non-negative integer")
        if "real_files_on" not in app and not app.get("real_files"):
            errors.append(f"app.{name}: real_files must say what is missing, or why it does not apply")
        if "next_review" not in app:
            errors.append(f"app.{name}: next_review is required")
    return errors


def due(reg, today):
    policy = reg.get("policy", {})
    cap = policy.get("max_iterations_without_audit", 5)
    rows = []
    for name, app in sorted(reg.get("app", {}).items()):
        reasons = []
        nxt = parse_date(app.get("next_review", ""))
        if nxt and nxt <= today:
            reasons.append(f"review date {nxt} reached")
        if app.get("iterations_since_audit", 0) >= cap:
            reasons.append(f"{app['iterations_since_audit']} iterations since the last audit (limit {cap})")
        if app.get("open_p0", 0):
            reasons.append(f"{app['open_p0']} open P0")
        if app.get("open_p1", 0):
            reasons.append(f"{app['open_p1']} open P1")
        tried = parse_date(app.get("real_files_on", ""))
        every = policy.get("real_files_every_days", 92)
        if tried is None and not app.get("real_files", "").startswith("not applicable"):
            reasons.append("never tried with real files")
        elif tried and (today - tried).days >= every:
            reasons.append(f"last tried with real files on {tried}, every {every} days")
        if reasons:
            rows.append((name, app.get("audited_on") or "never", reasons))
    cross = []
    for label, last, every in (("level 3 cross-app audit", policy.get("last_cross_app_audit", ""), policy.get("cross_app_every_days", 31)),
                               ("level 4 deep audit", policy.get("last_deep_audit", ""), policy.get("deep_every_days", 92))):
        d = parse_date(last)
        if d is None:
            cross.append((label, "never"))
        elif (today - d).days >= every:
            cross.append((label, f"last {d}, every {every} days"))
    return rows, cross


def markdown(rows, cross, today):
    out = [f"Quality reviews due on {today} (source: `status/quality/registry.toml`, policy: `standards/maintenance.md`).", ""]
    if cross:
        out += ["**Cross-app cycles**", ""] + [f"- {label}: {why}" for label, why in cross] + [""]
    if rows:
        out += ["**Apps**", "", "| App | Last audit | Why due |", "|---|---|---|"]
        out += [f"| {n} | {last} | {'; '.join(why)} |" for n, last, why in rows]
    elif not cross:
        out.append("Nothing is due.")
    return "\n".join(out)


def main(argv):
    path = pathlib.Path(__file__).resolve().parent.parent / "status" / "quality" / "registry.toml"
    today = datetime.date.today()
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--registry":
            path = pathlib.Path(args.pop(0))
        elif a == "--today":
            today = datetime.date.fromisoformat(args.pop(0))
    reg = tomllib.loads(path.read_text(encoding="utf-8"))
    errors = validate(reg)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        if "--check" in argv:
            return 1
    rows, cross = due(reg, today)
    if "--check" in argv:
        print(f"registry ok: {len(reg.get('app', {}))} apps, {len(rows)} due")
        return 0
    print(markdown(rows, cross, today))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
