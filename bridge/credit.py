"""Keep AI credit lines out of a repository's commits, or take them out again.

CLI (run inside the repository, or add --repo PATH):
  python credit.py status              what is on, and which commits carry credit lines
  python credit.py off                 from now on, commits here carry no AI credit
  python credit.py on                  undo "off"
  python credit.py strip [--pushed]    remove the lines from commits that already exist

Only AI tools' lines are touched: "Co-Authored-By" naming one, and "Generated with ..." lines. People who
co-wrote a commit stay. strip changes only commits that are not on a remote yet, and keeps a backup branch;
--pushed includes the others, which then need a force push that this script never does.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

TOOLS = r"claude|anthropic|codex|openai|chatgpt|copilot|cursor(?:agent)?|gemini|devin(?:-ai)?|aider|windsurf|opencode"
LINE = re.compile(
    r"^\s*(?:co-authored-by:\s*(?:[^<\n]*\b(?:%s)\b[^<\n]*<[^>\n]*>|[^<\n]*<[^>\n]*@(?:anthropic|openai|cursor)\.com>)"
    r"|(?:\U0001F916\s*)?generated (?:with|by)\s+\[?(?:%s)\b.*|claude-session:.*)\s*$" % (TOOLS, TOOLS), re.I)
MARK = "# agent-studio: no AI credit"
HOOK = '#!/bin/sh\n%s\n"%s" "%s" clean "$1"\n'


def clean(message):
    lines = message.split("\n")
    kept = [x for x in lines if not LINE.match(x)]
    if len(kept) == len(lines):
        return message
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).rstrip() + "\n"


def git(repo, *args, check=True, **kw):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if check and p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip() or "git failed")
    return p.stdout.strip()


def hook_file(repo):
    path = Path(git(repo, "rev-parse", "--git-path", "hooks/commit-msg"))
    return path if path.is_absolute() else Path(repo) / path


def settings_file(repo):
    return Path(git(repo, "rev-parse", "--show-toplevel")) / ".claude" / "settings.local.json"


def write_settings(repo, off):
    """Tell Claude Code itself, in this repository's private settings."""
    path = settings_file(repo)
    data = {}
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
    if off:
        data["attribution"] = {"commit": "", "pr": ""}
    elif data.get("attribution") == {"commit": "", "pr": ""}:
        del data["attribution"]
    if data or path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def is_off(repo):
    h = hook_file(repo)
    return h.is_file() and MARK in h.read_text(encoding="utf-8", errors="replace")


def turn_off(repo):
    h = hook_file(repo)
    if h.is_file() and not is_off(repo):
        raise RuntimeError(f"{h} already exists and isn't ours. Add this line to it: python \"{Path(__file__).resolve()}\" clean \"$1\"")
    write_settings(repo, True)
    h.parent.mkdir(parents=True, exist_ok=True)
    h.write_text(HOOK % (MARK, Path(sys.executable).as_posix(), Path(__file__).resolve().as_posix()), encoding="utf-8", newline="\n")
    os.chmod(h, 0o755)


def turn_on(repo):
    if is_off(repo):
        hook_file(repo).unlink()
    write_settings(repo, False)


def credited(repo, pushed):
    """Commits on this branch with credit lines, oldest first."""
    if not git(repo, "rev-parse", "--verify", "-q", "HEAD", check=False):
        return []
    out = git(repo, "log", "--reverse", "--format=%H%x00%B%x01", "HEAD", *([] if pushed else ["--not", "--remotes"]))
    pairs = [c.strip("\n").split("\0", 1) for c in out.split("\x01") if "\0" in c]
    return [h for h, body in pairs if clean(body) != body]


def strip(repo, pushed=False):
    """Rewrite the messages only: same files, authors and dates. Returns (how many, backup branch)."""
    todo = credited(repo, pushed)
    if not todo:
        return 0, None
    if git(repo, "status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("commit or stash your changes first")
    if git(repo, "rev-list", "--merges", "-1", f"{todo[0]}..HEAD") or git(repo, "tag", "--contains", todo[0]):
        raise RuntimeError("these commits include merges or tags; rewrite them by hand so nothing is lost")
    branch = git(repo, "symbolic-ref", "--short", "HEAD")
    old = git(repo, "rev-parse", "HEAD")
    backup = f"backup/before-credit-strip-{time.strftime('%Y%m%d-%H%M%S')}"
    name, n = backup, 2
    while git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{backup}", check=False):  # twice in one second
        backup, n = f"{name}-{n}", n + 1
    parent = git(repo, "rev-parse", "-q", "--verify", f"{todo[0]}^", check=False)
    for h in git(repo, "rev-list", "--reverse", f"{todo[0]}^..HEAD" if parent else "HEAD").split():
        fields = git(repo, "show", "-s", "--format=%an%x00%ae%x00%aI%x00%cn%x00%ce%x00%cI", h).split("\0")
        env = {**os.environ, **dict(zip(("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_AUTHOR_DATE", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "GIT_COMMITTER_DATE"), fields))}
        body = git(repo, "show", "-s", "--format=%B", h) + "\n"
        parent = git(repo, "commit-tree", f"{h}^{{tree}}", *(["-p", parent] if parent else []), "-F", "-", env=env, input=clean(body))
    if git(repo, "rev-parse", f"{parent}^{{tree}}") != git(repo, "rev-parse", f"{old}^{{tree}}"):
        raise RuntimeError("the rewritten branch did not match; nothing was changed")
    git(repo, "branch", backup, old)
    git(repo, "update-ref", "-m", "remove AI credit lines", f"refs/heads/{branch}", parent, old)
    return len(todo), backup


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["status", "off", "on", "strip", "clean"])
    ap.add_argument("file", nargs="?", help=argparse.SUPPRESS)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--pushed", action="store_true")
    a = ap.parse_args(argv)
    if a.action == "clean":  # called by the git hook
        p = Path(a.file)
        text = p.read_bytes().decode("utf-8", "surrogateescape")
        p.write_bytes(clean(text).encode("utf-8", "surrogateescape"))
        return 0
    try:
        git(a.repo, "rev-parse", "--git-dir")
        if a.action == "off":
            turn_off(a.repo)
            print("New commits here will carry no AI credit lines.")
        elif a.action == "on":
            turn_on(a.repo)
            print("AI credit lines are allowed again.")
        elif a.action == "strip":
            n, backup = strip(a.repo, a.pushed)
            print(f"Removed credit lines from {n} commit(s)." + (f" The old version is on branch {backup}." if backup else ""))
            if a.pushed and n:
                print("These commits were already online: GitHub still shows the old ones until you force push.")
        here, all_ = len(credited(a.repo, False)), len(credited(a.repo, True))
        print(f"no-credit mode: {'on' if is_off(a.repo) else 'off'}; commits with credit lines: {here} not pushed, {all_ - here} already pushed")
    except (RuntimeError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
