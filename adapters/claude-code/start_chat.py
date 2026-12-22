"""Start a headless Claude Code chat with an order file as its input. Standard library only.

    python start_chat.py <order.md> <out folder> [--model ID] [--effort LEVEL] [--agent NAME]
                         [--permission-mode MODE] [--cwd DIR]
    python start_chat.py --self-test

Waits for the chat, writes out.json and err.txt into the out folder, exits with the chat's exit code. On Windows
the chat gets one hidden console, so its child processes do not open visible windows.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def find_claude(env: dict, home: Path) -> str | None:
    """PATH, then CLAUDE_CODE_EXECPATH, then the newest VS Code extension folder."""
    found = shutil.which("claude", path=env.get("PATH", ""))
    if found:
        return found
    given = env.get("CLAUDE_CODE_EXECPATH", "")
    if given and Path(given).is_file():
        return given

    def version(path: Path) -> list[int]:
        m = re.search(r"claude-code-(\d+(?:\.\d+)*)", path.as_posix())
        return [int(n) for n in m.group(1).split(".")] if m else []

    name = "claude.exe" if os.name == "nt" else "claude"
    builds = home.glob(f".vscode/extensions/anthropic.claude-code-*/resources/native-binary/{name}")
    newest = max(builds, key=version, default=None)
    return str(newest) if newest else None


def run(cmd: list[str], order: Path, out: Path, cwd: str | None = None) -> int:
    out.mkdir(parents=True, exist_ok=True)
    hidden: dict = {}
    if os.name == "nt":
        info = subprocess.STARTUPINFO()
        info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow = subprocess.SW_HIDE
        hidden = {"startupinfo": info, "creationflags": subprocess.CREATE_NEW_CONSOLE}
    with order.open("rb") as stdin, (out / "out.json").open("wb") as stdout, (out / "err.txt").open("wb") as stderr:
        return subprocess.run(cmd, stdin=stdin, stdout=stdout, stderr=stderr, cwd=cwd, **hidden).returncode


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("order", type=Path)
    ap.add_argument("out", type=Path)
    for flag in ("--model", "--effort", "--agent", "--permission-mode", "--cwd"):
        ap.add_argument(flag)
    a = ap.parse_args(argv)
    exe = find_claude(dict(os.environ), Path.home())
    if exe is None:
        print("start_chat: claude not found (PATH, CLAUDE_CODE_EXECPATH, VS Code extensions)")
        return 2
    cmd = [exe, "-p", "--output-format", "json"]
    for flag, value in (("--model", a.model), ("--effort", a.effort), ("--agent", a.agent),
                        ("--permission-mode", a.permission_mode)):
        cmd += [flag, value] if value else []
    started = time.time()
    code = run(cmd, a.order, a.out, a.cwd)
    print(f"start_chat: exit {code}, {time.time() - started:.0f} s, report in {a.out / 'out.json'}")
    return code


# Stands in for claude: echoes its input, says whether a console window is visible, exits 3.
CHILD = """import os, sys
sys.stdout.write(sys.stdin.read())
if os.name == "nt":
    import ctypes
    ctypes.windll.kernel32.GetConsoleWindow.restype = ctypes.c_void_p
    window = ctypes.windll.kernel32.GetConsoleWindow()
    sys.stderr.write("visible=%d" % bool(window and ctypes.windll.user32.IsWindowVisible(ctypes.c_void_p(window))))
raise SystemExit(3)
"""


def _self_test() -> int:
    checks = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        order = root / "F1.md"
        order.write_text("Work order F1\n", encoding="utf-8")
        code = run([sys.executable, "-c", CHILD], order, root / "out", str(root))
        checks.append(("the order reaches the child and its output is kept",
                       (root / "out" / "out.json").read_text(encoding="utf-8").strip() == "Work order F1"))
        checks.append(("the child's exit code is returned", code == 3))
        if os.name == "nt":
            checks.append(("no visible window", (root / "out" / "err.txt").read_text() == "visible=0"))
        name = "claude.exe" if os.name == "nt" else "claude"
        builds = []
        for v in ("2.9.0", "2.10.1"):
            build = root / f".vscode/extensions/anthropic.claude-code-{v}-x/resources/native-binary" / name
            build.parent.mkdir(parents=True)
            build.write_bytes(b"")
            builds.append(str(build))
        checks.append(("newest extension build by version number", find_claude({}, root) == builds[1]))
        checks.append(("CLAUDE_CODE_EXECPATH comes before the extension folder",
                       find_claude({"CLAUDE_CODE_EXECPATH": builds[0]}, root) == builds[0]))
    for label, ok in checks:
        print(("ok   " if ok else "FAIL ") + label)
    print(f"self-test: {sum(ok for _, ok in checks)}/{len(checks)} passed")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
