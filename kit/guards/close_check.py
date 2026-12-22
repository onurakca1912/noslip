"""Closing check: what a session forgets is checked by a script, not remembered. Stdlib + git.

    python close_check.py [--since YYYY-MM-DD] [--root DIR]   CLEAN (exit 0) or RED lines (exit 1)
    python close_check.py --session-start                     same report at session start; never fails
    python close_check.py --self-test

RED blocks the close; LOOK is read and handled. Why: everything forgotten at the end of a day in the origin
project had one thing in common: it was left to the orchestrator's memory (ledger rows, records, the handoff).
What a tool checked was never forgotten.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import size_guard  # noqa: E402
from _profile import _report, find_root, load, utf8_stdout  # noqa: E402
from ledger import read_rows, repeated_mistakes  # noqa: E402


def git(root: Path, *args: str) -> str | None:
    if shutil.which("git") is None:
        return None
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout if p.returncode == 0 else None


def merged_codes(root: Path, ref: str, since: str, item: str) -> list[str]:
    """Job codes of the work commits since `since`. 'type(CODE): …' names its job; any other subject counts for
    every code it mentions as a whole word. A record commit changes only noslip/; it, or a docs/chore commit that
    merely mentions a code, is not that job's work."""
    log = ["log", ref, f"--since={since} 00:00", "--no-merges", "--format=%H %s"]
    outside = set((git(root, *log, "--", ".", ":(exclude)noslip") or "").splitlines())
    codes: list[str] = []
    for line in (git(root, *log) or "").splitlines():
        subject = line.split(" ", 1)[-1]
        head = re.match(r"(\w+)(?:\(([^)]*)\))?!?:", subject)
        plain = not (head and head.group(1) in ("docs", "chore"))
        declared = re.findall(rf"\b(?:{item})\b", head.group(2) or "") if head else []
        if declared:
            found = declared if plain or line in outside else []
        else:
            found = re.findall(rf"\b(?:{item})\b", subject) if plain and line in outside else []
        codes += [c for c in found if c not in codes]
    return codes


def handoff_stale(root: Path, ref: str, rel: str) -> bool:
    """Is there a work commit that the last commit of the handoff does not contain? History order, not clocks:
    a job faster than any grace period must still be noticed. Uncommitted handoff edits count as newer."""
    if (git(root, "status", "--porcelain", "--", rel) or "").strip():
        return False
    work = ["--format=%H %ct", "--", ".", ":(exclude)noslip"]
    last = (git(root, "log", "-1", "--format=%H", "HEAD", "--", rel) or "").strip()
    if last:
        return bool((git(root, "log", "-1", f"{last}..{ref}", *work) or "").strip())
    newest = (git(root, "log", "-1", ref, *work) or "").split()  # handoff ignored by git: only the clock is left
    return bool(newest) and (root / rel).stat().st_mtime < int(newest[1])


def pending_decisions(text: str) -> list[str]:
    """Rows whose last column (Status) is 'pending'. The word anywhere else ('spending limit') does not count."""
    rows = [line for line in text.splitlines() if line.startswith("|")]
    return [r for r in rows if re.match(r"pending\b", r.rstrip().rstrip("|").rsplit("|", 1)[-1].strip(), re.I)]


def check(root: Path, prof: dict, since: str, session_start: bool, today: dt.date) -> tuple[list[str], list[str]]:
    red, look = size_guard.check(root, prof)
    rec = {k: root / v for k, v in prof["records"].items()}
    item_re = re.compile(prof["item_pattern"])
    rows, bad = read_rows(rec["ledger"], item_re)
    red += [f"ledger {b}" for b in bad]
    roadmap = rec["roadmap"].read_text(encoding="utf-8") if rec["roadmap"].is_file() else ""
    if not roadmap:
        red.append(f"{prof['records']['roadmap']} missing")

    # Mistake seen twice -> a guard, not a longer rule.
    for cls, n in repeated_mistakes(rows, prof["guards"]):
        red.append(f"mistake '{cls}' seen {n} times without a guard: write a guard script, list it in profile 'guards'")
    for cls, rel in prof["guards"].items():
        if not (root / rel).is_file():
            red.append(f"guard for '{cls}' is listed but {rel} does not exist")

    in_git = git(root, "rev-parse", "--is-inside-work-tree") is not None
    if not in_git:
        look.append("no git here (or git missing): merged-work, handoff and ghost checks skipped")
    else:
        ref = prof["main_ref"] if git(root, "rev-parse", "--verify", "--quiet", prof["main_ref"]) else "HEAD"
        merged = merged_codes(root, ref, since, prof["item_pattern"])
        for code in merged:
            if not any(r["item"] == code or re.search(rf"\b{code}\b", r["note"]) for r in rows):
                red.append(f"{code} merged since {since} but has no ledger row (ledger.py add)")
            if not re.search(rf"\b{code}\b", roadmap):
                red.append(f"{code} merged since {since} but the roadmap does not mention it")
        if not session_start:
            if not rec["handoff"].is_file():
                red.append(f"{prof['records']['handoff']} missing: the next session of any tool starts there")
            elif handoff_stale(root, ref, prof["records"]["handoff"]):
                red.append(f"{prof['records']['handoff']} is older than the last work commit: rewrite the handoff")
        for m in re.finditer(rf"^\s*- \[ \] \*\*({prof['item_pattern']})\*\*", roadmap, re.M):
            if git(root, "log", ref, "--oneline", "-1", f"--grep=({m.group(1)})"):
                look.append(f"{m.group(1)}: box still open but a ({m.group(1)}) commit exists: closed? tick it")
        dirty = (git(root, "status", "--porcelain") or "").strip()
        if dirty:
            look.append(f"uncommitted changes: {len(dirty.splitlines())} path(s) (records not committed yet?)")
        # Seen in a dry run: the first tests arrived and nothing said the profile still had no test command.
        tracked = (git(root, "ls-files") or "").splitlines()
        if not prof["test_command"] and any(re.search(r"(^|/)tests?/|(^|/)test_[^/]+$|[._]test\.\w+$", f) for f in tracked):
            look.append("tests are tracked but profile 'test_command' is empty: isolated_run and the verifier need it")

    order = size_guard.section(roadmap, "Order of work")
    if rec["decisions"].is_file():
        for line in pending_decisions(rec["decisions"].read_text(encoding="utf-8")):
            dates = re.findall(r"review:\s*(\d{4}-\d{2}-\d{2})", line)
            if dates and max(dates) < today.isoformat():
                look.append(f"decision review date {max(dates)} passed: {line[:90]}")
            elif not dates and not any(c in order for c in item_re.findall(line)):
                look.append(f"pending decision with no review date and no item in 'Order of work': {line[:90]}")

    week_ago = (today - dt.timedelta(days=7)).isoformat()
    if any(r["date"] >= week_ago for r in rows) and prof["teach_back"] != "off" and rec["handbook"].is_file():
        dated = re.findall(r"^## .*\((\d{4}-\d{2}-\d{2})\)", rec["handbook"].read_text(encoding="utf-8"), re.M)
        if not any(d >= week_ago for d in dated):
            look.append("jobs finished this week but no new lesson in the handbook (teaching is part of the job)")
    return red, look


def main(argv: list[str] | None = None) -> int:
    utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=(dt.date.today() - dt.timedelta(days=1)).isoformat())
    ap.add_argument("--root", default=".")
    ap.add_argument("--session-start", action="store_true")
    a = ap.parse_args(argv)
    root = find_root(Path(a.root))
    if root is None:
        print(f"close_check: no noslip/profile.json at or above {a.root}")
        return 0 if a.session_start else 2
    red, look = check(root, load(root), a.since, a.session_start, dt.date.today())
    print(f"close_check ({'session start' if a.session_start else 'close'}, since {a.since})")
    for r in red:
        print("  RED:", r)
    for x in look:
        print("  LOOK:", x)
    print("RESULT:", "RED" if red else "CLEAN")
    return 0 if a.session_start or not red else 1


def _self_test() -> int:
    if shutil.which("git") is None:
        print("git not found: only the size and ledger parts can run; use size_guard/ledger self-tests")
        return 1
    checks = []
    today = dt.date.today()
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        size_guard._fixture(root)
        prof_path = root / "noslip" / "profile.json"
        prof_path.write_text(json.dumps({"main_ref": "HEAD"}), encoding="utf-8")

        def git_(*args: str) -> None:
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

        git_("init", "-q")
        git_("config", "user.email", "t@example.invalid")
        git_("config", "user.name", "t")
        git_("config", "commit.gpgsign", "false")
        git_("add", ".")
        git_("commit", "-qm", "chore: init")
        (root / "src.py").write_text("x = 1\n", encoding="utf-8")
        git_("add", "src.py")
        git_("commit", "-qm", "fix(F1): repair")
        rm = root / "noslip" / "ROADMAP.md"
        rm.write_text(rm.read_text(encoding="utf-8") + "\n## Recently closed\n- F1 closed\n", encoding="utf-8")
        ledger = root / "noslip" / "ledger.jsonl"
        row = {"date": today.isoformat(), "item": "F1", "provider": "anthropic", "model": "Mid 2", "effort": "medium",
               "job_class": "mechanical", "tier": "small", "result": "clean", "r2_owner": "-", "error_class": "-",
               "note": "-"}
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        handoff = root / "noslip" / "HANDOFF.md"
        handoff.write_text("# Handoff\n- F1 closed\n", encoding="utf-8")
        since = (today - dt.timedelta(days=1)).isoformat()

        def run(session_start: bool = False) -> tuple[list[str], list[str]]:
            return check(root, load(root), since, session_start, today)

        checks.append(("recorded merge is CLEAN", run()[0] == []))
        ledger.write_text("", encoding="utf-8")
        checks.append(("merge without ledger row is RED", any("no ledger row" in r for r in run()[0])))
        r2 = dict(row, result="R2", r2_owner="code-chat", error_class="missed-old-tests")
        ledger.write_text(json.dumps(r2) + "\n" + json.dumps(dict(r2, item="F2")) + "\n", encoding="utf-8")
        checks.append(("mistake twice without guard is RED", any("seen 2 times" in r for r in run()[0])))
        (root / "noslip" / "g.py").write_text("", encoding="utf-8")
        prof_path.write_text(json.dumps({"main_ref": "HEAD", "guards": {"missed-old-tests": "noslip/g.py"}}), encoding="utf-8")
        checks.append(("listed guard clears it", not any("seen 2 times" in r for r in run()[0])))
        git_("checkout", "-q", "--", "noslip/HANDOFF.md")  # fixture repo: back to the handoff older than F1
        checks.append(("stale handoff is RED at close", any("older than the last work" in r for r in run()[0])))
        checks.append(("stale handoff is not RED at session start", not any("older" in r for r in run(True)[0])))
        git_("add", ".")
        git_("commit", "-qm", "chore: records")

        def commit(rel: str, subject: str) -> None:
            (root / rel).write_text(subject + "\n", encoding="utf-8")
            git_("add", rel)
            git_("commit", "-qm", subject)

        def unrecorded() -> set[str]:
            return {r.split()[0] for r in run()[0] if "no ledger row" in r}

        commit("noslip/HANDOFF.md", "chore: handoff")
        checks.append(("committed handoff after the work is fresh", not any("older" in r for r in run()[0])))
        commit("d.py", "feat: add the list (D1)")
        checks.append(("a job faster than a minute still makes the handoff stale", any("older" in r for r in run()[0])))
        checks.append(("code at the end of the subject needs a ledger row", unrecorded() == {"D1"}))
        handoff.write_text("# Handoff\n- D1 closed\n", encoding="utf-8")
        checks.append(("uncommitted handoff edit counts as newer", not any("older" in r for r in run()[0])))
        git_("commit", "-qam", "chore: handoff D1")
        commit("README.md", "docs: explain what D7 will need")
        commit("noslip/n.md", "records: D8 closed")
        commit("noslip/m.md", "docs(D9): record the job")
        checks.append(("docs and record commits that mention a code are not its work", unrecorded() == {"D1"}))
        commit("e.py", "feat: twelfth job (D12)")
        checks.append(("a code matches as a whole word", unrecorded() == {"D1", "D12"}))
        commit("GUIDE.md", "docs(D3): write the guide")
        checks.append(("a docs job with its code in the scope counts", unrecorded() == {"D1", "D12", "D3"}))
        dec = root / "noslip" / "DECISIONS.md"
        head = "| Date | Decision | Whose | Status |\n|---|---|---|---|\n"
        dec.write_text(head + "| 2026-01-05 | x | owner | pending |\n", encoding="utf-8")
        checks.append(("pending decision without date is LOOK", any("pending decision" in x for x in run()[1])))
        dec.write_text(head + "| 2026-01-05 | x | owner | pending, review: 2026-01-06 |\n", encoding="utf-8")
        checks.append(("passed review date is LOOK", any("review date 2026-01-06" in x for x in run()[1])))
        dec.write_text(head + "| 2026-01-05 | spending limit: none | owner | applied |\n", encoding="utf-8")
        checks.append(("'pending' inside another word is not a pending row", not any("decision" in x for x in run()[1])))
    return _report(checks)


if __name__ == "__main__":
    raise SystemExit(main())
