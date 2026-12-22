"""Run the project's tests on an isolated copy of a commit, optionally side by side with a base. Stdlib + git.

    python isolated_run.py <rev> [--base <rev>] [--cmd "<test command>"] [--keep]
    python isolated_run.py --self-test

The copy is made with `git archive`, so uncommitted files in the working folder never enter it and nothing in the
working folder is touched. The command defaults to the profile's test_command. Exit 0 = candidate passed.
Why: a test run in the main folder once deleted production data; and 'red' means little until the same command
was run on the base: a change that turned 9, then 5 unrelated tests red on a new machine failed the same way on
the old code.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _profile import _report, find_root, load, utf8_stdout  # noqa: E402

TAIL = 12


def extract(repo: Path, rev: str, dest: Path) -> None:
    arc = subprocess.run(["git", "archive", rev], cwd=repo, capture_output=True)
    if arc.returncode != 0:
        raise SystemExit(f"git archive {rev} failed: {arc.stderr.decode(errors='replace').strip()}")
    with tarfile.open(fileobj=io.BytesIO(arc.stdout)) as tar:
        tar.extractall(dest, filter="data")


def run_one(repo: Path, rev: str, cmd: str, keep: bool) -> tuple[int, list[str], float, Path]:
    dest = Path(tempfile.mkdtemp(prefix="noslip_iso_"))
    try:
        extract(repo, rev, dest)
        t0 = time.time()
        # stdin closed: a test runner that inherits the caller's stdin can hang or die (seen with node --test).
        p = subprocess.run(cmd, cwd=dest, shell=True, capture_output=True, stdin=subprocess.DEVNULL,
                           text=True, encoding="utf-8", errors="replace")
        lines = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
        return p.returncode, lines[-TAIL:], time.time() - t0, dest
    finally:
        if not keep:
            shutil.rmtree(dest, ignore_errors=True)


SUMMARY = re.compile(r"\bRan \d+ tests?\b|\b\d+ (passed|failed|errors?)\b|^(# |ℹ )?(pass|fail|tests) \d+"
                     r"|^(OK|FAILED)\b", re.M)


def summary(lines: list[str]) -> str:
    """What the runner says it ran; compared across base and candidate before a red base means anything."""
    hits = [ln.strip() for ln in lines if SUMMARY.search(ln)]
    return " | ".join(hits[-3:]) or "no recognised summary line: read the output"


def commit_of(repo: Path, rev: str) -> str:
    p = subprocess.run(["git", "rev-parse", "--verify", "--quiet", rev + "^{commit}"], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout.strip()


def verdict(cand: int, base: int | None, on_main: bool = False) -> str:
    if cand == 0:
        # Seen in a dry run: the base had no tests folder; the runner imported a foreign 'tests' package from the
        # machine's site-packages, ran 26 unrelated tests and failed. That red base was not 'fixed' by the change.
        return "GREEN" + (" (base RED: first check the ran-lines above; a different test set on base proves nothing)"
                          if base not in (None, 0) else "")
    if on_main:
        return "RED: measured the main branch itself, no change was under test: main fails this command here"
    if base is None:
        return "RED: now run it on the base (--base) before blaming the change"
    if base == 0:
        return "RED on candidate, GREEN on base: the change is the first suspect; run the failing tests alone next"
    return "RED on both: not caused by this change (environment or an older failure); compare the failing names"


def main(argv: list[str] | None = None) -> int:
    utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rev")
    ap.add_argument("--base")
    ap.add_argument("--cmd")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--keep", action="store_true", help="keep the copies (their paths are printed)")
    a = ap.parse_args(argv)
    repo = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=a.repo, capture_output=True,
                               text=True, encoding="utf-8", errors="replace").stdout.strip() or a.repo)
    prof = load(find_root(repo))
    cmd = a.cmd or prof["test_command"]
    if not cmd:
        print("isolated_run: no --cmd and no test_command in noslip/profile.json")
        return 2
    results = {}
    for label, rev in (("candidate", a.rev), ("base", a.base)):
        if rev:
            code, tail, secs, dest = run_one(repo, rev, cmd, a.keep)
            results[label] = code
            print(f"--- {label} {rev}: exit {code}, {secs:.0f} s" + (f", copy {dest}" if a.keep else ""))
            print("    " + "\n    ".join(tail))
            print(f"    ran: {summary(tail)}")
    head = commit_of(repo, a.rev)
    on_main = head == commit_of(repo, prof["main_ref"]) and (not a.base or commit_of(repo, a.base) == head)
    print("VERDICT:", verdict(results["candidate"], results.get("base"), on_main))
    return 0 if results["candidate"] == 0 else 1


def _self_test() -> int:
    checks = []
    if shutil.which("git") is None:
        print("git not found: isolated_run needs git; nothing else to test")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "my projet \u00e9 \u65e5\u672c"  # a space and letters outside every single code page
        repo.mkdir()
        d = str(repo)

        def git(*args: str) -> None:
            subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

        git("init", "-q")
        git("config", "user.email", "t@example.invalid")
        git("config", "user.name", "t")
        git("config", "commit.gpgsign", "false")
        (repo / "check.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
        (repo / "noslip").mkdir()
        (repo / "noslip" / "profile.json").write_text('{"main_ref": "trunk"}', encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "good")
        (repo / "check.py").write_text("raise SystemExit(1)\n", encoding="utf-8")
        git("commit", "-qam", "bad")
        (repo / "uncommitted.txt").write_text("must not reach the copy", encoding="utf-8")
        cmd = f'"{sys.executable}" check.py'

        checks.append(("bad candidate vs good base -> exit 1",
                       main(["HEAD", "--base", "HEAD~1", "--cmd", cmd, "--repo", d]) == 1))
        checks.append(("good candidate -> exit 0", main(["HEAD~1", "--cmd", cmd, "--repo", d]) == 0))

        def said(*args: str) -> str:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main([*args, "--cmd", cmd, "--repo", d])
            return out.getvalue().split("VERDICT:")[-1]

        git("branch", "trunk")
        checks.append(("a red run of main itself blames no change", "main branch itself" in said("trunk")))
        git("commit", "-q", "--allow-empty", "-m", "ahead of main")
        checks.append(("a red change is still sent to the base", "--base" in said("HEAD")))
        probe = f'"{sys.executable}" -c "import os,sys; sys.exit(1 if os.path.exists(\'uncommitted.txt\') else 0)"'
        code, _, _, _ = run_one(repo, "HEAD", probe, keep=False)
        in_folder = subprocess.run(probe, cwd=repo, shell=True).returncode  # the probe must see it in the folder
        checks.append(("uncommitted files never enter the copy", code == 0 and in_folder == 1))
        checks.append(("verdict names the base when both are red", "both" in verdict(1, 1)))
        checks.append(("a red base is not read as a fix", "proves nothing" in verdict(0, 1)))
        checks.append(("runner summaries are recognised", summary(["Ran 4 tests in 0.0s", "", "OK"]) == "Ran 4 tests in 0.0s | OK"
                       and "12 passed" in summary(["==== 12 passed in 3.1s ===="])))
        status = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout
        checks.append(("working folder untouched", status.strip() == "?? uncommitted.txt"))
    return _report(checks)


if __name__ == "__main__":
    raise SystemExit(main())
