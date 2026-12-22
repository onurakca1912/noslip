"""Fail when the repository points to a private person, project or machine. Standard library + git.

    python tools/check_private.py [--words <file outside the repository>] [--history] [--root DIR]
    python tools/check_private.py --self-test

Looks at every file git tracks or would add (names and contents) for user folders, e-mail addresses and private IP
ranges, and for the words in the given file (one per line, '#' starts a comment, whole words, any case; '_' and '-'
end a word). The word list stays outside the repository because the list itself is private; a list inside it is
refused. --history also reads every commit: message, author, file names and all added or removed lines.
Exit 0 = nothing found, 1 = findings, 2 = could not check.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# A user folder with a real name in it. Placeholders such as <name>, $USER, {user}, * do not start with a letter.
USER_FOLDER = re.compile(r"(?:[A-Za-z]:[\\/]+Users|(?<![\w.])/(?:home|Users)|(?<![\w.])/[a-z]/Users)[\\/]+([A-Za-z0-9][\w.-]*)")
EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
PRIVATE_IP = re.compile(r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])"
                        r"|169\.254)\.\d{1,3}\.\d{1,3}(?![\d.])")
PUBLIC_FOLDERS = {"public", "runner", "you", "name", "user"}
# Reserved test domains, and addresses that reach nobody.
SAFE_EMAIL = re.compile(r"@(?:[\w.-]+\.)?(?:example\.(?:com|org|net)|example|invalid|test)$"
                        r"|^noreply@|@users\.noreply\.github\.com$", re.I)


def word_re(words: list[str]) -> re.Pattern | None:
    if not words:
        return None
    return re.compile(r"(?<![^\W_])(?:" + "|".join(map(re.escape, words)) + r")(?![^\W_])", re.I)


def findings(text: str, words: re.Pattern | None) -> list[str]:
    out = [f"user folder '{m.group()}'" for m in USER_FOLDER.finditer(text) if m.group(1).lower() not in PUBLIC_FOLDERS]
    out += [f"e-mail '{m.group()}'" for m in EMAIL.finditer(text) if not SAFE_EMAIL.search(m.group())]
    out += [f"private address '{m.group()}'" for m in PRIVATE_IP.finditer(text)]
    if words:
        out += [f"listed word '{m.group()}'" for m in words.finditer(text)]
    return out


def git(root: Path, *args: str) -> str:
    p = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True)
    if p.returncode != 0:
        raise SystemExit(f"check_private: git {args[0]} failed: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode("utf-8", errors="replace")


def scan(root: Path, words: re.Pattern | None, history: bool) -> tuple[int, list[str]]:
    names = [n for n in git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if n]
    found: list[str] = []
    for name in names:
        found += [f"{name}: file name: {f}" for f in findings(name, words)]
        path = root / name
        if not path.is_file():
            continue
        for n, line in enumerate(path.read_bytes().decode("utf-8", errors="replace").splitlines(), 1):
            found += [f"{name}:{n}: {f}" for f in findings(line, words)]
    if history:
        commit = "?"
        for line in git(root, "log", "--all", "-p", "--format=commit %h%nauthor %an <%ae>%ncommitter %cn <%ce>%n%B").splitlines():
            if re.fullmatch(r"commit [0-9a-f]{7,}", line):
                commit = line.split()[1]
            line = re.sub(r"^[+-]", "", line)  # the diff's own mark is not part of the text
            found += [f"history {commit}: {f}" for f in findings(line, words)]
    return len(names), found


def load_words(path: Path, root: Path) -> list[str]:
    if root.resolve() in path.resolve().parents:
        raise SystemExit("check_private: the word list is inside the repository; keep it outside")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [w for w in (line.split("#", 1)[0].strip() for line in lines) if w]


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return _self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--words", type=Path)
    ap.add_argument("--history", action="store_true")
    a = ap.parse_args(argv)
    words = load_words(a.words, a.root) if a.words else []
    count, found = scan(a.root, word_re(words), a.history)
    for f in found:
        print("PRIVATE:", f)
    print(f"check_private: {count} files, {len(words)} listed words, history {'read' if a.history else 'not read'}: "
          + (f"{len(found)} finding(s)" if found else "CLEAN"))
    if count == 0:
        print("check_private: no files seen; nothing was proven")
        return 2
    return 1 if found else 0


def _self_test() -> int:
    # The samples are put together at run time, or this file would report itself.
    s, at = "/", "@"
    bad = {
        "windows folder": "C:" + "\\Users\\" + "jane\\kit", "windows folder, slashes": "D:/" + "Users/" + "jane/kit",
        "git bash folder": s + "c/" + "Users/jane", "linux folder": s + "home/" + "jane/kit", "mac folder": s + "Users/" + "jane",
        "e-mail": "jane.doe" + at + "mail.com", "10.x": "10." + "1.2.3", "192.168.x": "192." + "168.1.20",
        "172.16-31": "172." + "20.0.5", "carrier range": "100." + "101.5.6", "listed word, any case": "the SECRETNAME is",
        "listed word before _": "secretname_dev",
    }
    good = {
        "placeholder folder": "C:" + "\\Users\\" + "<name>\\kit and ~/noslip and $HOME/x", "reserved e-mail": "t" + at + "example.invalid",
        "no-reply e-mail": "noreply" + at + "anthropic.com", "public address": "8.8.8.8 and 172.32.0.1",
        "version number": "Python 3.11.4", "word inside a word": "secretnames", "a url path": "example.org/home/page",
    }
    words = word_re(["secretname"])
    checks = [(f"found: {k}", bool(findings(v, words))) for k, v in bad.items()]
    checks += [(f"left alone: {k}", not findings(v, words)) for k, v in good.items()]
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "repo"
        root.mkdir()
        git(root, "init", "-q")
        for key, value in (("user.name", "t"), ("user.email", "t" + at + "example.invalid"), ("commit.gpgsign", "false")):
            git(root, "config", key, value)
        (root / "a.txt").write_text(bad["linux folder"], encoding="utf-8")
        git(root, "add", ".")
        git(root, "commit", "-qm", "one")
        checks.append(("a tracked file is read", len(scan(root, None, False)[1]) == 1))
        (root / "a.txt").write_text(at + "AGENTS.md\n", encoding="utf-8")
        git(root, "commit", "-qam", "two")
        checks.append(("a cleaned file is clean", scan(root, None, False)[1] == []))
        checks.append(("but its history is not", len(scan(root, None, True)[1]) == 2))
        (root / "words.txt").write_text("x", encoding="utf-8")
        try:
            load_words(root / "words.txt", root)
            refused = False
        except SystemExit:
            refused = True
        checks.append(("a word list inside the repository is refused", refused))
    for name, ok in checks:
        print(("ok   " if ok else "FAIL ") + name)
    print(f"self-test: {sum(ok for _, ok in checks)}/{len(checks)} passed")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
