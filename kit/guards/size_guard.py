"""Size guard: records stay small by construction. Standard library only.

    python size_guard.py [project folder]      CLEAN (exit 0) or RED lines (exit 1); LOOK lines never fail
    python size_guard.py --self-test

Limits come from noslip/profile.json (see _profile.DEFAULTS). Why: in the origin project the roadmap grew to 452 KB
(about 200k tokens) and ate every new orchestrator's context; a second project's roadmap reached 270 KB and could
not be read whole; the handoff note grew to 261 KB. Rules saying 'keep it short' did not stop any of them.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _profile import _report, find_root, load, utf8_stdout  # noqa: E402

SEPARATOR = re.compile(r"^\|[\s:|-]+\|\s*$")


def table_rows(text: str) -> int:
    """Data rows of the first Markdown table in `text` (header and separator not counted)."""
    rows, started = 0, False
    for line in text.splitlines():
        if line.startswith("|"):
            if not started:
                started = True
                continue  # header
            if not SEPARATOR.match(line):
                rows += 1
        elif started:
            break
    return rows


def section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}.*$", text, re.M | re.I)
    if not m:
        return ""
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]


def check(root: Path, prof: dict) -> tuple[list[str], list[str]]:
    red: list[str] = []
    look: list[str] = []
    for rel, limit in prof["limits_bytes"].items():
        p = root / rel
        if p.is_file() and p.stat().st_size > limit:
            red.append(f"{rel} is {p.stat().st_size} bytes (> {limit}): shorten it or move old parts to noslip/archive/")
    for rel, limit in prof["limits_lines"].items():
        p = root / rel
        if p.is_file():
            n = len(p.read_text(encoding="utf-8", errors="replace").splitlines())
            if n > limit:
                red.append(f"{rel} has {n} lines (> {limit}): one line per rule, procedures belong in noslip/procedures/")
    records = prof["records"]
    for rel in [*records.values(), *prof["limits_bytes"].keys()]:
        p = root / rel
        if p.is_file():
            bad = sum(ord(c) < 32 and c not in "\n\t\r" for c in p.read_text(encoding="utf-8", errors="replace"))
            if bad:
                red.append(f"{rel} holds {bad} control characters (a shell escape broke a backslash?)")
    roadmap = root / records["roadmap"]
    if roadmap.is_file():
        rows = table_rows(section(roadmap.read_text(encoding="utf-8"), "Order of work"))
        if rows > prof["max_order_rows"]:
            red.append(f"'Order of work' has {rows} rows (> {prof['max_order_rows']}): the order of work is a short list")
    trials = root / records["trials"]
    if trials.is_file():
        rows = table_rows(trials.read_text(encoding="utf-8"))
        if rows > prof["max_open_trials"]:
            look.append(f"{rows} owed trials open (> {prof['max_open_trials']}): no new feature work until the owner "
                        "has tried some; repairs and measurements go on")
    handbook = root / records["handbook"]
    if handbook.is_file():
        for part in re.split(r"^(?=## )", handbook.read_text(encoding="utf-8"), flags=re.M):
            if part.startswith("## ") and len(part) > prof["max_lesson_chars"]:
                title = part.splitlines()[0][3:60]
                red.append(f"lesson '{title}' is {len(part)} characters (> {prof['max_lesson_chars']}, half a page)")
    return red, look


def _fixture(root: Path) -> None:
    (root / "noslip").mkdir(parents=True, exist_ok=True)
    (root / "noslip" / "profile.json").write_text("{}", encoding="utf-8")
    (root / "AGENTS.md").write_text("# rules\n" * 20, encoding="utf-8")
    (root / "noslip" / "HANDOFF.md").write_text("# Handoff\n- next: F1\n", encoding="utf-8")
    rows = "".join(f"| {i} | F{i} | why | small |\n" for i in range(1, 4))
    (root / "noslip" / "ROADMAP.md").write_text(
        "# Roadmap\n\n## Order of work\n\n| # | Job | Why now | Tier |\n|---|---|---|---|\n" + rows + "\n## Open items\n",
        encoding="utf-8")
    (root / "noslip" / "TRIAL_DEBT.md").write_text("| # | Path |\n|---|---|\n| 1 | a |\n", encoding="utf-8")
    (root / "noslip" / "HANDBOOK.md").write_text("# Handbook\n\n## Lesson 1 — short (2026-01-05)\ntext\n", encoding="utf-8")


def _self_test() -> int:
    checks = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _fixture(root)
        prof = load(root)
        red, look = check(root, prof)
        checks.append(("clean fixture is CLEAN", not red and not look))
        (root / "noslip" / "HANDOFF.md").write_text("x" * 5000, encoding="utf-8")
        checks.append(("handoff over 4 KB is RED", any("HANDOFF.md is 5000" in r for r in check(root, prof)[0])))
        _fixture(root)
        rm = root / "noslip" / "ROADMAP.md"
        rm.write_text(rm.read_text(encoding="utf-8").replace(
            "| 3 | F3 | why | small |\n", "".join(f"| {i} | F{i} | w | s |\n" for i in range(3, 12))), encoding="utf-8")
        checks.append(("11 rows in Order of work is RED", any("has 11 rows" in r for r in check(root, prof)[0])))
        _fixture(root)
        (root / "noslip" / "TRIAL_DEBT.md").write_text(
            "| # | Path |\n|---|---|\n" + "".join(f"| {i} | a |\n" for i in range(4)), encoding="utf-8")
        red, look = check(root, prof)
        checks.append(("4 owed trials is LOOK, not RED", not red and any("4 owed trials" in x for x in look)))
        _fixture(root)
        (root / "noslip" / "HANDBOOK.md").write_text("## Lesson 2 — long\n" + "a" * 3000, encoding="utf-8")
        checks.append(("lesson over half a page is RED", any("lesson" in r for r in check(root, prof)[0])))
        _fixture(root)
        rm.write_text(rm.read_text(encoding="utf-8") + "\\frac turned into \x0c", encoding="utf-8")
        checks.append(("control character is RED", any("control" in r for r in check(root, prof)[0])))
        _fixture(root)
        (root / "AGENTS.md").write_text("x\n" * 151, encoding="utf-8")
        checks.append(("AGENTS.md over 150 lines is RED", any("151 lines" in r for r in check(root, prof)[0])))
        (root / "noslip" / "profile.json").write_text(json.dumps({"limits_lines": {"AGENTS.md": 200}}), encoding="utf-8")
        checks.append(("profile can raise a limit", not any("lines" in r for r in check(root, load(root))[0])))
    return _report(checks)


def main() -> int:
    utf8_stdout()
    if "--self-test" in sys.argv:
        return _self_test()
    start = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    root = find_root(start)
    if root is None:
        print(f"size_guard: no noslip/profile.json at or above {start}")
        return 2
    red, look = check(root, load(root))
    for r in red:
        print("RED:", r)
    for x in look:
        print("LOOK:", x)
    print("size_guard: CLEAN" if not red else f"size_guard: RED ({len(red)})")
    return 1 if red else 0


if __name__ == "__main__":
    raise SystemExit(main())
