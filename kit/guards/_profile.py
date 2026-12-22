"""Shared profile loading for the NoSlip guards. Python 3.11.4+ standard library only.

The profile lives at <project>/noslip/profile.json and is written by install.py from DEFAULTS plus the owner's
answers. Missing keys fall back to DEFAULTS, so an older profile keeps working when the kit adds a key.
DEFAULTS is the single source of the default limits; the docs name them but do not repeat the numbers.

    python _profile.py --self-test
"""

from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from pathlib import Path

PROFILE_REL = Path("noslip") / "profile.json"

if sys.version_info < (3, 11, 4):  # tarfile's 'data' filter: in 3.12, and in 3.11 since 3.11.4
    raise SystemExit(f"NoSlip guards need Python 3.11.4 or newer; this is {sys.version.split()[0]} ({sys.executable})")

DEFAULTS: dict = {
    "project": "",
    "language": "English",  # what the assistant speaks with the owner; rules, orders and reports stay English
    "weight": "light",  # light: breaker only on large jobs; full: medium and large
    "teach_back": "every_job",  # every_job | daily | off
    "python_cmd": "python",
    "test_command": "",
    "main_ref": "origin/main",  # falls back to HEAD when the ref does not exist
    "item_pattern": r"[FD]\d{1,4}",
    "models": {"cheap": "", "mid": "", "strong": ""},  # readable names (ledger, order line 2)
    "model_ids": {"cheap": "", "mid": "", "strong": ""},  # the same models as the command line wants them
    "order": {
        "dir": "noslip/orders",
        "header": r"^Work order ({item}(?:-R\d+)?) [—-] \S",
        "sections": ["[CONTEXT]", "[ROOT CAUSE]", "[DO]", "[DO NOT]", "[TEST]", "[DONE WHEN]", "[REPORT]"],
        "fixed_lines": [
            [["Do not weaken, skip or xfail"], "the no-weakening line in [DO NOT]"],
            [["Could not verify"], "a 'Could not verify' part asked for in [REPORT]"],
        ],
        "forbidden_labels": [],
        "max_title_words": 8,
        "known_models": [],  # filled at install from models; empty = any versioned name
    },
    "records": {
        "roadmap": "noslip/ROADMAP.md",
        "decisions": "noslip/DECISIONS.md",
        "trials": "noslip/TRIAL_DEBT.md",
        "handoff": "noslip/HANDOFF.md",
        "handbook": "noslip/HANDBOOK.md",
        "ledger": "noslip/ledger.jsonl",
    },
    "limits_bytes": {
        "AGENTS.md": 24000,
        "noslip/HANDOFF.md": 4096,
        "noslip/ROADMAP.md": 40000,
        "noslip/DECISIONS.md": 30000,
        "noslip/TRIAL_DEBT.md": 8000,
        "noslip/HANDBOOK.md": 80000,
    },
    "limits_lines": {"AGENTS.md": 150},
    "max_order_rows": 10,
    "max_open_trials": 3,
    "max_lesson_chars": 2500,
    "ledger_min_rows": 5,
    "guards": {},  # error_class -> guard script path, relative to the project root
}


def utf8_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def find_root(start: Path) -> Path | None:
    """The nearest folder at or above `start` that holds noslip/profile.json."""
    start = start.resolve()
    for folder in (start, *start.parents):
        if (folder / PROFILE_REL).is_file():
            return folder
    return None


def merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = {**out[key], **value}
        else:
            out[key] = value
    return out


def load(root: Path | None) -> dict:
    if root is None or not (root / PROFILE_REL).is_file():
        return copy.deepcopy(DEFAULTS)
    data = json.loads((root / PROFILE_REL).read_text(encoding="utf-8"))
    return merge(DEFAULTS, data)


def order_header_re(profile: dict) -> re.Pattern:
    return re.compile(profile["order"]["header"].replace("{item}", profile["item_pattern"]))


def _self_test() -> int:
    checks = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        checks.append(("no profile -> defaults", load(find_root(root))["max_open_trials"] == 3))
        (root / "noslip").mkdir()
        (root / PROFILE_REL).write_text(json.dumps({"weight": "full", "limits_bytes": {"X.md": 10}}), encoding="utf-8")
        sub = root / "a" / "b"
        sub.mkdir(parents=True)
        found = find_root(sub)
        checks.append(("root found from a subfolder", found is not None and found.resolve() == root.resolve()))
        prof = load(found)
        checks.append(("value overrides default", prof["weight"] == "full"))
        checks.append(("nested dict merged, defaults kept", prof["limits_bytes"]["X.md"] == 10
                       and prof["limits_bytes"]["noslip/HANDOFF.md"] == 4096))
        rx = order_header_re(prof)
        checks.append(("header matches a round-2 code", bool(rx.match("Work order F12-R2 — fix the parser"))))
        checks.append(("header refuses a foreign prefix", not rx.match("Other order F12 — x")))
    return _report(checks)


def _report(checks: list[tuple[str, bool]]) -> int:
    for name, ok in checks:
        print(("ok   " if ok else "FAIL ") + name)
    passed = sum(ok for _, ok in checks)
    print(f"self-test: {passed}/{len(checks)} passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    utf8_stdout()
    if "--self-test" in sys.argv:
        raise SystemExit(_self_test())
    print(__doc__)
