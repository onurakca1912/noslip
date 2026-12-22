"""Work order checker (the format rules that kept drifting, turned into a script). Standard library only.

    python order_check.py <order.md>        CLEAN (exit 0) or one ERROR line per problem (exit 1)
    python order_check.py --write-guard     tool hook: reads the hook JSON on stdin and blocks (exit 2) a Write
                                            that would overwrite an existing order file
    python order_check.py --self-test

Rules come from noslip/profile.json ('order' section; see _profile.DEFAULTS). Why a script: in a project that had
the same rules only in prose, a review of 22 sessions found model names without a version in ~26 of 86 orders
and a drifted section label 40 times; the checker stops both before an order leaves.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _profile import _report, find_root, load, order_header_re, utf8_stdout  # noqa: E402

ROLE_LINE = "YOU ARE THE CODE CHAT."
LAST_LINE = "DO NOT PUSH."
MODEL_LINE = re.compile(r"^Model: (?P<model>.+?) · Effort: (?P<effort>\S+) · Tier: (?P<tier>\S+) [—-] \S")
EFFORTS = {"low", "medium", "high", "max"}
TIERS = {"small", "medium", "large"}


def section(text: str, label: str) -> str:
    i = text.find(label)
    if i < 0:
        return ""
    nxt = re.search(r"^\[[A-Z][A-Z ]+\]", text[i + len(label):], re.M)
    return text[i + len(label): i + len(label) + nxt.start()] if nxt else text[i + len(label):]


def check(text: str, profile: dict) -> list[str]:
    errors: list[str] = []
    order = profile["order"]
    lines = text.strip("\n").split("\n")
    m = order_header_re(profile).match(lines[0])
    code = m.group(1) if m else ""
    if not m:
        errors.append(f"line 1 is not a header like 'Work order <CODE> — <title>' (pattern {order['header']})")
    else:
        title = re.split(r" [—-] ", lines[0], maxsplit=1)[1]
        if len(title.split()) > order["max_title_words"]:
            errors.append(f"title longer than {order['max_title_words']} words")
    mm = MODEL_LINE.match(lines[1]) if len(lines) > 1 else None
    if not mm:
        errors.append("line 2 is not 'Model: <name> · Effort: <level> · Tier: <tier> — <reason>'")
    else:
        model = mm.group("model").strip()
        if not re.search(r"\d", model):
            errors.append(f"model name without a version: '{model}'")
        known = order.get("known_models") or []
        if known and model not in known:
            errors.append(f"model '{model}' is not in the profile's known_models {known}")
        if mm.group("effort") not in EFFORTS:
            errors.append(f"effort '{mm.group('effort')}' not one of {sorted(EFFORTS)}")
        if mm.group("tier") not in TIERS:
            errors.append(f"tier '{mm.group('tier')}' not one of {sorted(TIERS)}")
    body = "\n".join(lines[2:])
    if not any(s.startswith(ROLE_LINE) for s in lines[2:6]):
        errors.append(f"'{ROLE_LINE}' is not among the first lines of the order")
    if text.count(ROLE_LINE) > 1:
        errors.append("more than one work order in this file (one order per file)")
    if lines[-1].strip() != LAST_LINE:
        errors.append(f"last line is not '{LAST_LINE}'")
    if "```" in text:
        errors.append("triple backticks inside the order")
    if re.search(r"^\s*(model|effort)\s*:", body, re.M | re.I):
        errors.append("a model:/effort: line inside the body (it belongs on line 2 only)")
    ctrl = sum(ord(c) < 32 and c not in "\n\t\r" for c in text)
    if ctrl:
        errors.append(f"{ctrl} control characters (a shell escape broke a backslash?)")
    job = re.sub(r"-R\d+$", "", code)
    if job and not re.search(rf"(?:\w+|<type>)\({re.escape(job)}\):", body):
        errors.append(f"commit subject form '<type>({job}): …' missing (close_check reads the job from it)")
    for label in order["sections"]:
        if label not in body:
            errors.append(f"section {label} missing")
    for label in order.get("forbidden_labels", []):
        if label in body:
            errors.append(f"drifted label {label}")
    for any_of, name in order["fixed_lines"]:
        if not any(p in body for p in any_of):
            errors.append(f"{name} missing")
    root = section(body, "[ROOT CAUSE]").strip()
    if "[ROOT CAUSE]" in body and not re.match(r"(measured|HYPOTHESIS):\s*\S", root):
        errors.append("[ROOT CAUSE] must start with 'measured: <evidence>' or 'HYPOTHESIS: <claim>'")
    # The round phrase ('round 1 of at most 2') holds digits too; it must not pass for the criterion.
    done = re.sub(r"round \d+ of at most \d+", "", section(body, "[DONE WHEN]"), flags=re.I)
    if "[DONE WHEN]" in body and not re.search(r"\d", done):
        errors.append("[DONE WHEN] has no number (good enough is written in numbers)")
    rnd = re.search(r"-R(\d+)$", code)
    if rnd and int(rnd.group(1)) == 2 and "Round 2 fixes regressions only" not in body:
        errors.append("round 2 order without 'Round 2 fixes regressions only.'")
    if rnd and int(rnd.group(1)) >= 3 and not re.search(r"^\s*-?\s*OWNER-OK:\s*\S", body, re.M):
        errors.append("round 3+ without an 'OWNER-OK: <date> <their sentence>' line (two-round limit)")
    return errors


def write_guard(stdin_text: str) -> int:
    """PreToolUse hook: an existing order file is never overwritten (they may be git-ignored; no undo)."""
    try:
        data = json.loads(stdin_text or "{}")
    except ValueError:
        return 0
    if data.get("tool_name") != "Write":
        return 0
    path = Path(str((data.get("tool_input") or {}).get("file_path") or ""))
    root = find_root(path.parent) if str(path) else None
    if root is None or path.suffix.lower() != ".md":
        return 0
    orders = (root / load(root)["order"]["dir"]).resolve()
    if path.resolve().parent == orders and path.exists():
        print(f"BLOCKED: {path.name} already exists in {orders.name}/. Write the next round as <CODE>-R<n>.md "
              "or change the file with Edit.", file=sys.stderr)
        return 2
    return 0


GOOD = """Work order F7 — keep the robot on the line
Model: Example Model 4.1 · Effort: medium · Tier: medium — one path changes, root measured

YOU ARE THE CODE CHAT. This order is complete: finish it in one go without asking. The owner does not write code.

[CONTEXT] Owner: 'the robot loses the line in the curve'. Branch job/F7 from main.
[ROOT CAUSE] measured: controller.py:12 clamps the turn rate to 0.2; sim log run 3 shows the error growing.
[DO] 1. Read the clamp from the profile. 2. Commit as 'fix(F7): <what>'.
[DO NOT] Do not weaken, skip or xfail a test. Do not push.
[TEST] tests/test_controller.py; grep -rn clamp tests/.
[DONE WHEN] 18 of 20 seeded sim runs finish the course; round 1 of at most 2.
[REPORT] First line F7 and the hash; done, tests with counts, Could not verify.

DO NOT PUSH."""


def _self_test() -> int:
    prof = load(None)
    cases = [
        ("good order is CLEAN", GOOD, None),
        ("missing last line", GOOD.replace("\n\nDO NOT PUSH.", ""), "last line"),
        ("model without version", GOOD.replace("Example Model 4.1", "Example Model"), "without a version"),
        ("missing section", GOOD.replace("[TEST]", "[TESTS]"), "section [TEST] missing"),
        ("root without label", GOOD.replace("measured: controller", "controller"), "[ROOT CAUSE] must start"),
        ("done-when without number", GOOD.replace("18 of 20 seeded sim runs finish", "it works"), "no number"),
        ("round 2 without regressions line", GOOD.replace("F7 —", "F7-R2 —"), "round 2 order"),
        ("round 3 without owner OK", GOOD.replace("F7 —", "F7-R3 —"), "OWNER-OK"),
        ("two orders in one file", GOOD + "\n" + GOOD, "more than one"),
        ("triple backticks", GOOD.replace("[DO] 1.", "[DO] ```1."), "backticks"),
        ("commit subject form missing", GOOD.replace("fix(F7):", "fix:"), "commit subject form"),
        ("round 2 keeps the job's subject form",
         GOOD.replace("F7 —", "F7-R2 —").replace("[CONTEXT]", "[CONTEXT] Round 2 fixes regressions only."), None),
        ("bad tier", GOOD.replace("Tier: medium", "Tier: huge"), "tier 'huge'"),
    ]
    checks = []
    for name, text, expect in cases:
        errs = check(text, prof)
        ok = (not errs) if expect is None else any(expect in e for e in errs)
        checks.append((name, ok))
        if not ok:
            print("   got:", errs)
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "my projet \u00e9 \u65e5\u672c"  # a space and letters outside every single code page
        (root / "noslip" / "orders").mkdir(parents=True)
        (root / "noslip" / "profile.json").write_text("{}", encoding="utf-8")
        (root / "noslip" / "orders" / "F7.md").write_text(GOOD, encoding="utf-8")
        hook = {"tool_name": "Write", "tool_input": {"file_path": str(root / "noslip" / "orders" / "F7.md")}}
        said = io.StringIO()
        with contextlib.redirect_stderr(said):
            code = write_guard(json.dumps(hook))
        checks.append(("write guard blocks an overwrite and says why", code == 2 and "F7.md already exists" in said.getvalue()))
        run = subprocess.run([sys.executable, __file__, "--write-guard"], capture_output=True,
                             input=json.dumps(hook, ensure_ascii=False).encode("utf-8"))
        checks.append(("the same through stdin, as a tool hook sends it", run.returncode == 2))
        hook["tool_input"]["file_path"] = str(root / "noslip" / "orders" / "F7-R2.md")
        checks.append(("write guard allows a new round file", write_guard(json.dumps(hook)) == 0))
    return _report(checks)


def main() -> int:
    utf8_stdout()
    if "--self-test" in sys.argv:
        return _self_test()
    if "--write-guard" in sys.argv:
        # The hook JSON is UTF-8 whatever the console code page is; a mis-read path would let the overwrite through.
        return write_guard(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    # Seen in a dry run: an order outside the project was silently checked against the defaults.
    root = find_root(path.parent) or find_root(Path.cwd())
    print(f"profile: {root / 'noslip' / 'profile.json'}" if root else
          "profile: DEFAULTS (no noslip/profile.json above the order or the working folder)")
    profile = load(root)
    errors = check(path.read_text(encoding="utf-8"), profile)
    for e in errors:
        print("ERROR:", e)
    print("CLEAN" if not errors else f"order_check: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
