"""Dispatch ledger: one row per finished job, and the model-and-effort table derived from it. Stdlib only.

    python ledger.py add --item F3 --provider anthropic --model "<versioned name>" --effort medium \
        --job-class mechanical --tier small --result clean [--r2-owner -] [--error-class -] [--note "..."]
    python ledger.py check          every row valid? (exit 1 if not)
    python ledger.py table          this project's table per job class, the seed fallback, repeated mistakes
    python ledger.py --self-test

Why: model choice was made by habit until a ledger showed structural jobs needing another round 59 % of the
time against 10 % for measurements. Closed value lists, because 50 hand-typed rows once broke the statistics.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _profile import _report, find_root, load, utf8_stdout  # noqa: E402

FIELDS = ("date", "item", "provider", "model", "effort", "job_class", "tier", "result", "r2_owner",
          "error_class", "note")
ENUMS = {
    "provider": {"anthropic", "openai", "google", "other"},
    "effort": {"low", "medium", "high", "max"},
    "job_class": {"measurement", "mechanical", "structural", "test_infra", "ui_feature", "prompt_behaviour",
                  "tooling", "network", "hardware", "docs", "research"},
    "tier": {"small", "medium", "large"},
    "result": {"clean", "R2", "R3"},
    "r2_owner": {"code-chat", "orchestrator", "mixed", "-"},
}
# Seed from the origin project's ledger (989 orders, 20 Sep - 8 Dec 2026): orders, share that needed another
# round in %, model tier.
SEED = {
    "measurement": (178, 10, "mid"), "test_infra": (102, 21, "mid"), "mechanical": (241, 26, "cheap"),
    "ui_feature": (84, 37, "strong"), "prompt_behaviour": (48, 46, "strong"), "structural": (308, 59, "strong"),
}
TIER_ORDER = {"cheap": 0, "mid": 1, "strong": 2}


def validate(row: dict, item_re: re.Pattern) -> list[str]:
    errs = [f"missing field {f}" for f in FIELDS if f not in row]
    if errs:
        return errs
    try:
        dt.date.fromisoformat(str(row["date"]))
    except ValueError:
        errs.append(f"date '{row['date']}' is not YYYY-MM-DD")
    if not item_re.fullmatch(str(row["item"])):
        errs.append(f"item '{row['item']}' does not match the profile's item_pattern")
    if not re.search(r"\d", str(row["model"])):
        errs.append(f"model '{row['model']}' has no version number")
    for field, allowed in ENUMS.items():
        if row[field] not in allowed:
            errs.append(f"{field} '{row[field]}' not one of {sorted(allowed)}")
    if not re.fullmatch(r"-|[a-z0-9][a-z0-9_-]{1,40}", str(row["error_class"])):
        errs.append(f"error_class '{row['error_class']}' must be '-' or a short lower-case slug")
    if row["result"] == "clean" and row["r2_owner"] != "-":
        errs.append("a clean job has r2_owner '-'")
    return errs


def read_rows(path: Path, item_re: re.Pattern) -> tuple[list[dict], list[str]]:
    rows, bad = [], []
    if not path.is_file():
        return rows, bad
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            bad.append(f"line {n}: not JSON")
            continue
        errs = validate(row, item_re)
        if errs:
            bad.append(f"line {n}: " + "; ".join(errs))
        else:
            rows.append(row)
    return rows, bad


def repeated_mistakes(rows: list[dict], guards: dict) -> list[tuple[str, int]]:
    counts = Counter(r["error_class"] for r in rows if r["error_class"] != "-")
    return [(c, n) for c, n in counts.most_common() if n >= 2 and c not in guards]


def table(rows: list[dict], prof: dict) -> list[str]:
    min_rows, models = prof["ledger_min_rows"], prof["models"]
    rank = {name: TIER_ORDER[t] for t, name in models.items() if name}
    by_class: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows:
        cell = by_class[r["job_class"]][r["model"]]
        cell[0] += 1
        cell[1] += r["result"] != "clean"
    out = []
    for cls in sorted(ENUMS["job_class"]):
        seed = SEED.get(cls)
        seed_txt = f"seed {seed[1]} % over {seed[0]} orders -> {seed[2]}" if seed else "no seed -> mid"
        cells = by_class.get(cls, {})
        if not cells and not seed:
            continue
        line = f"{cls}: {seed_txt}"
        if cells:
            line += " | here: " + ", ".join(f"{m} n={c[0]} R2={round(100 * c[1] / c[0])} %" for m, c in cells.items())
        enough = [(round(100 * c[1] / c[0]), rank.get(m, 9), m) for m, c in cells.items() if c[0] >= min_rows]
        if enough:
            line += f" | suggest {min(enough)[2]} (lowest second-round rate with >= {min_rows} jobs)"
        else:
            tier = seed[2] if seed else "mid"
            line += f" | suggest {models.get(tier) or tier + ' tier'} (seed; fewer than {min_rows} jobs here)"
        out.append(line)
    return out


def main(argv: list[str] | None = None) -> int:
    utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["add", "check", "table"])
    ap.add_argument("--root", default=".")
    for f in FIELDS[1:]:
        ap.add_argument("--" + f.replace("_", "-"), default="-" if f in ("r2_owner", "error_class", "note") else None)
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    root = find_root(Path(a.root))
    if root is None:
        print(f"ledger: no noslip/profile.json at or above {a.root}")
        return 2
    prof = load(root)
    item_re = re.compile(prof["item_pattern"])
    path = root / prof["records"]["ledger"]
    if a.command == "add":
        row = {f: getattr(a, f) for f in FIELDS}
        errs = validate(row, item_re)
        if errs:
            print("REFUSED: " + "; ".join(errs))
            return 1
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"added: {row['item']} {row['model']} {row['result']}")
        return 0
    rows, bad = read_rows(path, item_re)
    for b in bad:
        print("BAD ROW:", b)
    if a.command == "check":
        print(f"ledger: {len(rows)} valid, {len(bad)} bad")
        return 1 if bad else 0
    for line in table(rows, prof):
        print(line)
    for cls, n in repeated_mistakes(rows, prof["guards"]):
        print(f"MISTAKE SEEN {n}x WITHOUT A GUARD: {cls} -> write a guard script, list it in profile.json 'guards'")
    return 0


def _self_test() -> int:
    checks = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "noslip").mkdir()
        (root / "noslip" / "profile.json").write_text(json.dumps(
            {"models": {"cheap": "Small 1", "mid": "Mid 2", "strong": "Big 3"}, "ledger_min_rows": 2}), encoding="utf-8")
        base = ["--root", d, "--provider", "anthropic", "--effort", "medium", "--tier", "small"]

        def add(*extra: str) -> int:
            return main(["add", *base, *extra])

        checks.append(("valid row is added", add("--item", "F1", "--model", "Mid 2", "--job-class", "mechanical",
                                                 "--result", "clean") == 0))
        checks.append(("versionless model refused", add("--item", "F2", "--model", "Mid", "--job-class",
                                                        "mechanical", "--result", "clean") == 1))
        checks.append(("unknown job class refused", add("--item", "F2", "--model", "Mid 2", "--job-class", "ui",
                                                        "--result", "clean") == 1))
        checks.append(("bad item code refused", add("--item", "X9", "--model", "Mid 2", "--job-class", "mechanical",
                                                    "--result", "clean") == 1))
        for i, (model, res, err) in enumerate([("Mid 2", "R2", "missed-old-tests"), ("Small 1", "clean", "-"),
                                               ("Small 1", "clean", "-"), ("Mid 2", "R2", "missed-old-tests")], 3):
            add("--item", f"F{i}", "--model", model, "--job-class", "mechanical", "--result", res,
                "--r2-owner", "code-chat" if res != "clean" else "-", "--error-class", err)
        prof = load(root)
        rows, bad = read_rows(root / "noslip" / "ledger.jsonl", re.compile(prof["item_pattern"]))
        checks.append(("ledger holds only the 5 valid rows", len(rows) == 5 and not bad))
        mech = next(x for x in table(rows, prof) if x.startswith("mechanical"))
        checks.append(("table suggests the model with the lower R2 rate", "suggest Small 1" in mech))
        struct = next(x for x in table(rows, prof) if x.startswith("structural"))
        checks.append(("class without rows falls back to the seed tier", "suggest Big 3 (seed" in struct))
        checks.append(("mistake seen twice is reported", repeated_mistakes(rows, {}) == [("missed-old-tests", 2)]))
        checks.append(("a listed guard silences it", repeated_mistakes(rows, {"missed-old-tests": "g.py"}) == []))
    return _report(checks)


if __name__ == "__main__":
    raise SystemExit(main())
