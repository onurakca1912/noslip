"""Install NoSlip into a project folder. Never overwrites a file. Python 3.11.4+ standard library only.

    python install.py <project folder> --answers <answers.json> [--tool claude-code|codex|gemini|other] [--apply]
    python install.py --self-test

Without --apply it only prints the plan. With --apply it creates the missing files and prints what it skipped and
what it suggests (lines to add by hand to files that already exist: the owner's rules are never edited).
answers.json fields: see kit/procedures/interview.md; kit/answers.example.json is a start.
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

KIT = Path(__file__).resolve().parent
REPO = KIT.parent
sys.path.insert(0, str(KIT / "guards"))
from _profile import DEFAULTS, _report, merge, utf8_stdout  # noqa: E402

CLAUDE = REPO / "adapters" / "claude-code"
RECORDS = ["ROADMAP.md", "DECISIONS.md", "TRIAL_DEBT.md", "HANDOFF.md", "HANDBOOK.md"]
GIT_FLOW = ("If the project has its own flow (pull requests, CI), it wins. Otherwise code chats commit on a branch "
            "`job/<CODE>` and the orchestrator merges the verified hash after a separate `git log <main>..<hash>` read.")


def render(text: str, values: dict) -> str:
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: str(values.get(m.group(1), m.group(0))), text)


def strip_frontmatter(text: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n+", "", text, flags=re.S)


def values_from(ans: dict) -> dict:
    never = ans.get("never") or []
    done = ans.get("done_definition") or ["(to be written with the owner: proof_recipes.md)"]
    return {
        "PROJECT": ans.get("project", "project"), "PURPOSE": ans.get("purpose", "(to be written)"),
        "RUN": ans.get("run") or "(not known yet)", "TEST": ans.get("test") or "(no tests yet)",
        "WEIGHT": ans.get("weight", "light"), "DATE": ans.get("date") or dt.date.today().isoformat(),
        "PYTHON": ans.get("python_cmd") or "python", "LANGUAGE": ans.get("language") or DEFAULTS["language"], "NEVER": "; ".join(never) if never else "(none given yet)",
        "DONE_DEFINITION": "\n".join(f"- {line}" for line in done), "GIT_FLOW": GIT_FLOW,
    }


def probe_python() -> str:
    """The first of python, python3, py -3 that is new enough and not a virtual environment (that may be another
    project's, or not active next time). Only used when the answers do not name a command."""
    code = "import sys; print(int(sys.version_info >= (3, 11, 4)), int(sys.prefix == sys.base_prefix))"
    in_venv = ""
    for cmd in ("python", "python3", "py -3"):
        exe, *rest = cmd.split()
        if shutil.which(exe) is None:
            continue
        said = subprocess.run([shutil.which(exe), *rest, "-c", code], capture_output=True, text=True).stdout.split()
        if said == ["1", "1"]:
            return cmd
        if said == ["1", "0"]:
            in_venv = in_venv or cmd
    return in_venv or "python"


def main_ref(target: Path) -> str:
    """The project's real main branch. Seen in a dry run: a fresh `git init` made 'master', the kit said 'main'."""
    def git(*args: str) -> str:
        p = subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return p.stdout.strip() if p.returncode == 0 else ""
    if shutil.which("git") is None or not git("rev-parse", "--is-inside-work-tree"):
        return DEFAULTS["main_ref"]
    remote_head = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD")  # e.g. origin/main
    return remote_head or git("symbolic-ref", "--short", "HEAD") or DEFAULTS["main_ref"]


def build_profile(ans: dict, agents_name: str, ref: str = DEFAULTS["main_ref"]) -> dict:
    models, ids = ({k: v for k, v in (ans.get(key) or {}).items() if k in ("cheap", "mid", "strong")}
                   for key in ("models", "model_ids"))
    prof = merge(DEFAULTS, {
        "project": ans.get("project", ""), "language": ans.get("language") or DEFAULTS["language"], "weight": ans.get("weight", "light"), "main_ref": ref,
        "python_cmd": ans.get("python_cmd") or "python", "test_command": ans.get("test", ""),
        "models": models, "model_ids": ids,
        "order": {**DEFAULTS["order"], "known_models": [m for m in models.values() if m]},
    })
    if agents_name != "AGENTS.md":  # the owner's own AGENTS.md is not ours to limit
        prof["limits_bytes"] = {(agents_name if k == "AGENTS.md" else k): v for k, v in prof["limits_bytes"].items()}
        prof["limits_lines"] = {(agents_name if k == "AGENTS.md" else k): v for k, v in prof["limits_lines"].items()}
    return prof


def rules_file(target: Path) -> str:
    """AGENTS.md, or AGENTS.noslip.md beside the owner's own. An AGENTS.md this kit wrote earlier is not the owner's:
    the installed profile limits the file the kit owns, so it knows."""
    if not (target / "AGENTS.md").exists():
        return "AGENTS.md"
    try:
        earlier = json.loads((target / "noslip" / "profile.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "AGENTS.noslip.md"
    return "AGENTS.md" if "AGENTS.md" in earlier.get("limits_bytes", {}) else "AGENTS.noslip.md"


def plan(target: Path, ans: dict, tool: str) -> tuple[list[tuple[Path, str]], list[str]]:
    """(files to write, suggestions). Files that already exist are left out and reported by apply()."""
    v = values_from(ans)
    agents_name = rules_file(target)
    files: list[tuple[Path, str]] = []
    tips: list[str] = []
    if agents_name != "AGENTS.md":
        tips.append("AGENTS.md is yours and stays untouched; the kit's rules went to AGENTS.noslip.md. Suggested line "
                    "for the end of your AGENTS.md: 'Also read AGENTS.noslip.md (NoSlip way of working).'")
    files.append((target / agents_name, render((KIT / "AGENTS.template.md").read_text(encoding="utf-8"), v)))
    prof = build_profile(ans, agents_name, main_ref(target))
    files.append((target / "noslip" / "profile.json", json.dumps(prof, indent=2, ensure_ascii=False) + "\n"))
    files.append((target / "noslip" / "answers.json", json.dumps(ans, indent=2, ensure_ascii=False) + "\n"))
    def probed(src: Path) -> str:  # plain 'python' may be another project's: procedures and agents get the probe's
        return render(src.read_text(encoding="utf-8"), {"PYTHON": v["PYTHON"]})

    for src in sorted((KIT / "procedures").glob("*.md")):
        files.append((target / "noslip" / "procedures" / src.name, probed(src)))
    for src in sorted((KIT / "guards").glob("*.py")):
        files.append((target / "noslip" / "guards" / src.name, src.read_text(encoding="utf-8")))
    for src in sorted((CLAUDE / "agents").glob("noslip-*.md")):
        body = strip_frontmatter(probed(src))
        files.append((target / "noslip" / "agents" / src.name.removeprefix("noslip-"), body))
    names = RECORDS + (["REQUIREMENTS.md"] if ans.get("rule_document") else [])
    for name in names:
        files.append((target / "noslip" / name, render((KIT / "records" / name).read_text(encoding="utf-8"), v)))
    files += [(target / "noslip" / "ledger.jsonl", ""), (target / "noslip" / "orders" / ".gitkeep", ""),
              (target / "noslip" / "archive" / ".gitkeep", ""),
              # Seen in a dry run: running the guards left noslip/guards/__pycache__ and it got committed. The
              # kit's own .gitignore inside noslip/ keeps the owner's .gitignore untouched.
              (target / "noslip" / ".gitignore", "__pycache__/\n*.pyc\n")]
    pointer = "@AGENTS.md\n" + ("@AGENTS.noslip.md\n" if agents_name != "AGENTS.md" else "")
    if tool == "claude-code":
        own = target / "CLAUDE.md"
        missing = [ln for ln in pointer.split() if own.exists() and ln not in own.read_text(encoding="utf-8").split()]
        if missing:
            lines = " and ".join(f"'{ln}'" for ln in missing)
            tips.append(f"CLAUDE.md is yours and stays untouched; until it imports the kit, Claude Code does not read "
                        f"the kit's rules. Suggested lines for it, each on its own line: {lines}")
        else:  # missing, or it already imports the kit: apply() skips a file that exists
            files.append((target / "CLAUDE.md", pointer))
        for src in sorted((CLAUDE / "agents").glob("noslip-*.md")):
            files.append((target / ".claude" / "agents" / src.name, probed(src)))
        hooks = json.loads((CLAUDE / "settings.hooks.json").read_text(encoding="utf-8"))
        text = json.dumps(hooks, indent=2).replace("{{PYTHON}}", json.dumps(v["PYTHON"])[1:-1])
        settings = target / ".claude" / "settings.json"
        if settings.exists() and "noslip/guards/" not in settings.read_text(encoding="utf-8"):
            tips.append("`.claude/settings.json` exists and stays untouched. To turn the guards into hooks, merge "
                        "this by hand (show it to the owner first):\n" + text)
        else:
            files.append((settings, text + "\n"))
    elif tool == "gemini":  # untested: see adapters/other-tools.md
        if (target / "GEMINI.md").exists():
            tips.append("GEMINI.md exists; suggested first line: 'Read AGENTS.md first; it holds every rule.'")
        else:
            files.append((target / "GEMINI.md", "Read AGENTS.md in this folder first" +
                          (" and then AGENTS.noslip.md" if agents_name != "AGENTS.md" else "") +
                          "; it holds every rule for this project.\n"))
    return files, tips


def apply(files: list[tuple[Path, str]], do_write: bool) -> tuple[list[Path], list[Path], list[Path]]:
    created, skipped, leftovers = [], [], []
    for path, content in files:
        if path.exists():
            skipped.append(path)
            continue
        if "{{" in content and path.suffix in (".md", ".json"):
            leftovers.append(path)
        if do_write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
        created.append(path)
    return created, skipped, leftovers


def main(argv: list[str] | None = None) -> int:
    utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--answers", required=True)
    ap.add_argument("--tool", default="other", choices=["claude-code", "codex", "gemini", "other"])
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    target = Path(a.target).resolve()
    if REPO == target or REPO in target.parents or REPO == target / "noslip":
        print(f"install: {target} is, or holds as 'noslip', the kit's own clone. Keep the clone beside your projects.")
        return 2
    ans = json.loads(Path(a.answers).read_text(encoding="utf-8"))
    if not ans.get("python_cmd"):
        ans["python_cmd"] = probe_python()
        print(f"python command for the guards: {ans['python_cmd']} (found here; set 'python_cmd' in the answers to change it)")
    files, tips = plan(target, ans, a.tool)
    created, skipped, leftovers = apply(files, a.apply)
    verb = "created" if a.apply else "would create"
    for p in created:
        print(f"{verb}: {p.relative_to(target).as_posix()}")
    for p in skipped:
        print(f"skipped (exists, untouched): {p.relative_to(target).as_posix()}")
    for p in leftovers:
        print(f"WARNING placeholder left in: {p.relative_to(target).as_posix()}")
    for t in tips:
        print("SUGGEST:", t)
    print(f"install: {len(created)} {verb}, {len(skipped)} skipped, {len(tips)} suggestions"
          + ("" if a.apply else " (dry run; add --apply)"))
    return 1 if leftovers else 0


def _self_test() -> int:
    checks = []
    ans = {"project": "Sample", "purpose": "test", "test": "python -m unittest", "python_cmd": "py -3",
           "models": {"cheap": "Small 1", "strong": "Big 3"}, "model_ids": {"cheap": "small-1"}, "never": ["no real motors"], "language": "Deutsch",
           "done_definition": ["20/20"], "rule_document": True}
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / "my projet \u00e9 \u65e5\u672c"  # a space and letters outside every single code page
        t.mkdir()
        (t / "AGENTS.md").write_text("# my own rules\n", encoding="utf-8")
        (t / "CLAUDE.md").write_text("my claude rules\n", encoding="utf-8")
        files, tips = plan(t, ans, "claude-code")
        created, skipped, leftovers = apply(files, do_write=False)
        checks.append(("dry run writes nothing", not (t / "noslip").exists()))
        created, skipped, leftovers = apply(files, do_write=True)
        checks.append(("existing AGENTS.md untouched", (t / "AGENTS.md").read_text(encoding="utf-8") == "# my own rules\n"))
        checks.append(("existing CLAUDE.md untouched", (t / "CLAUDE.md").read_text(encoding="utf-8") == "my claude rules\n"))
        checks.append(("kit rules beside it in AGENTS.noslip.md", (t / "AGENTS.noslip.md").is_file()))
        checks.append(("pointer suggested, not written", any("@AGENTS.noslip.md" in x for x in tips)))
        prof = json.loads((t / "noslip" / "profile.json").read_text(encoding="utf-8"))
        checks.append(("profile limits follow AGENTS.noslip.md", "AGENTS.noslip.md" in prof["limits_bytes"]
                       and "AGENTS.md" not in prof["limits_bytes"]))
        checks.append(("the owner's language is kept and reaches the rules", prof["language"] == "Deutsch"
                       and "Deutsch" in (t / "AGENTS.noslip.md").read_text(encoding="utf-8")))
        checks.append(("known models from answers", prof["order"]["known_models"] == ["Small 1", "Big 3"]))
        checks.append(("model command id kept beside the name", prof["model_ids"]["cheap"] == "small-1"))
        texts = [p.read_text(encoding="utf-8") for folder in ("noslip/procedures", "noslip/agents", ".claude/agents")
                 for p in (t / folder).glob("*.md")]
        checks.append(("procedures and agents use the probed python",
                       any("py -3 noslip/guards/" in x for x in texts)
                       and not any("python noslip/guards/" in x or "{{PYTHON}}" in x for x in texts)))
        checks.append(("no placeholder left", not leftovers))
        checks.append(("tool-neutral agent copy has no frontmatter",
                       not (t / "noslip" / "agents" / "auditor.md").read_text(encoding="utf-8").startswith("---")))
        hooks = json.loads((t / ".claude" / "settings.json").read_text(encoding="utf-8"))
        checks.append(("hooks use the probed python", "py -3 " in json.dumps(hooks)))
        checks.append(("requirements record when a rule document exists", (t / "noslip" / "REQUIREMENTS.md").is_file()))
        checks.append(("guard caches ignored inside noslip/", "__pycache__/" in (t / "noslip" / ".gitignore").read_text(encoding="utf-8")))
        again, _ = plan(t, ans, "claude-code")
        checks.append(("second run creates nothing", apply(again, do_write=True)[0] == []))
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        files, tips = plan(t, {"project": "Empty"}, "other")
        apply(files, do_write=True)
        checks.append(("empty folder gets AGENTS.md and no tool files",
                       (t / "AGENTS.md").is_file() and not (t / "CLAUDE.md").exists() and not tips))
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        apply(plan(t, ans, "claude-code")[0], do_write=True)
        before = {p: p.read_bytes() for p in t.rglob("*") if p.is_file()}
        files, tips = plan(t, ans, "claude-code")
        checks.append(("second run over the kit's own files creates nothing and suggests nothing",
                       apply(files, do_write=True)[0] == [] and tips == []
                       and before == {p: p.read_bytes() for p in t.rglob("*") if p.is_file()}))
    checks.append(("a python command is found when none is given", probe_python() in ("python", "python3", "py -3")))
    checks.append(("the kit does not install into its own clone", main([str(REPO), "--answers", "-"]) == 2
                   and main([str(REPO / "examples"), "--answers", "-"]) == 2))
    if shutil.which("git"):
        with tempfile.TemporaryDirectory() as d:
            t = Path(d)
            subprocess.run(["git", "init", "-q", "-b", "trunk"], cwd=t, check=True)
            files, _ = plan(t, {"project": "Git"}, "other")
            prof = json.loads(next(c for p, c in files if p.name == "profile.json"))
            checks.append(("main_ref is the repository's own branch", prof["main_ref"] == "trunk"))
    return _report(checks)


if __name__ == "__main__":
    raise SystemExit(main())
