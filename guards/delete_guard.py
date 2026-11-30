#!/usr/bin/env python3
"""DELETE GUARD. PreToolUse hook on Bash and on MCP tools.

The rule (hard gate 10): nothing is deleted. A file Ledge no longer needs moves to _to_delete/ with a
manifest line saying what it was and why; the owner empties that folder himself.

What it refuses
  1. A shell command that runs a delete command (DELETE_COMMANDS), even hidden behind a backslash, quotes,
     bash -c, or a find -exec.
  2. A shell command that matches a delete pattern (DELETE_PATTERNS): find -delete, git clean,
     rsync --delete, emptying a file with > or truncate, a script call that removes files (Python, Node,
     Perl, Ruby), erasing a disk, removing database rows or tables, or running decoded text as a command.
  3. An MCP tool whose action name is a delete, trash, remove, purge, erase or destroy.

Test: python3 -B guards/test_guards.py
"""
import re
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

import _common

TAG = "LEDGE DELETE GUARD"
DELETE_COMMANDS = ("rm", "rmdir", "unlink", "shred", "srm", "trash", "rimraf", "wipe")
# (pattern, an example it must catch). The tests run every example.
DELETE_PATTERNS = (
    (r"\bfind\b.*\s-delete\b", "find . -name placeholder -delete"),
    (r"\bgit\s+(clean|rm)\b", "git clean -fdx"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard HEAD"),
    (r"\brsync\b.*--delete", "rsync -a --delete src/ dst/"),
    (r"\btruncate\b", "truncate -s 0 placeholder.txt"),
    (r"(^|[;&|(]\s*)(:|true)?\s*>\s*[^\s>&]", ": > placeholder.txt"),
    (r"\bdd\b.*\bof=", "dd if=/dev/zero of=placeholder.img"),
    (r"\bdiskutil\b.*\b(erase\w*|zeroDisk|secureErase|reformat)\b", "diskutil eraseDisk APFS Blank disk9"),
    (r"\bnewfs\w*\b|\bmkfs\w*\b", "newfs_apfs disk9"),
    (r"shutil\s*\.\s*rmtree|os\s*\.\s*(remove|unlink|rmdir|removedirs)\b|\.unlink\s*\(|\.rmdir\s*\(|send2trash",
     "python3 -c 'import shutil; shutil.rmtree(\"placeholder\")'"),
    (r"\bfrom\s+(os|shutil|pathlib|send2trash)\s+import\b[^\n;]*\b(remove|unlink|rmdir|rmtree|removedirs|send2trash)\b",
     "python3 -c 'from os import remove; remove(\"placeholder\")'"),
    (r"\bfs\s*\.\s*(rm|rmdir|unlink)(Sync)?\b|\bunlinkSync\b|\brmSync\b", "node -e 'require(\"fs\").rmSync(\"placeholder\")'"),
    (r"\bpromises\s*\.\s*(rm|rmdir|unlink)\b|\.rm\s*\(", "node -e 'require(\"fs\").promises.rm(\"placeholder\")'"),
    (r"\bunlink\s*\(|\bFileUtils\s*\.\s*rm|\bFile\s*\.\s*delete\b|\bremove_tree\b|\brmtree\b",
     "perl -e 'unlink(\"placeholder\")'"),
    (r"\bbase64\b.*(-d|--decode|-D)\b.*\|\s*(ba|z|k|da)?sh\b", "echo cGxhY2Vob2xkZXI= | base64 -d | sh"),
    (r"\bcrontab\s+-r\b", "crontab -r"),
    (r"\bcp\b[^\n;&|]*\s/dev/null\s+\S", "cp /dev/null placeholder.txt"),
    (r"\bgit\s+checkout\b[^\n;&|]*\s--(\s|$)|\bgit\s+checkout\s+\.(\s|$)", "git checkout -- ."),
    (r"\bgit\s+restore\b", "git restore --staged --worktree ."),
    (r"\b(getattr|__import__)\b[^\n]*(rm|remove|unlink|rmdir|rmtree)",
     "python3 -c \"getattr(__import__('shutil'),'rm'+'tree')('placeholder_dir')\""),
    (r"\b(drop\s+(table|database|index|view)|delete\s+from|truncate\s+table)\b",
     "sqlite3 placeholder.db 'DELETE FROM placeholder_rows'"),
    (r"\bosascript\b.*\b(delete|empty trash)\b", "osascript -e 'tell application \"Finder\" to delete f'"),
    (r"\bzip\b[^\n]*\s-[a-zA-Z0-9]*m|--remove-files\b|--remove-source-files\b", "zip -rm placeholder.zip placeholder_dir"),
    (r"\beval\b[^\n]*\$\(", "eval \"$(printf placeholder) placeholder_dir\""),
)
# Code that runs a command built from pieces ('r'+'m -rf'), checked on the line as written (quotes kept).
JOINED_RUN_RE = re.compile(r"\b(system|subprocess|popen|spawn\w*|exec\w*|call|run)\b[^\n]*"
                           r"(['\"]\s*\+\s*['\"]|\)\s*\+|\+\s*chr\b|fromCharCode|map\s*\{\s*chr)")
# a delete command at the start of a line of a script file
SH_DELETE_RE = re.compile(r"^\s*(?:sudo\s+)?(?:" + "|".join(DELETE_COMMANDS) + r")\b", re.M)
# Ledge session: a redirect that writes over a file (> but not >>)
OVERWRITE_RE = re.compile(r"(?<![>&<])\d?>\|?(?![>&])\s*['\"]?([^\s'\";&|<>()]+)")
MCP_DELETE_RE = re.compile(r"(^|_)(delete|trash|remove|purge|erase|destroy|wipe)(_|$)", re.I)
CMD_RE = re.compile(r"(^|[\s;&|(`$/{=])(" + "|".join(DELETE_COMMANDS) + r")(\s|$|[;&|)])")


def ledge_overwrite(raw, cwd):
    """In a Ledge session: emptying or replacing a file that is there (> onto it, sed -i, perl -i, mv onto it),
    or running a script file that deletes. Why it is refused, or None."""
    msg = ("this command empties or replaces a file that is already there. Nothing is lost in Ledge: write a new "
           "file, or change it with the Edit tool.")
    for part, toks, cur in _common.parts_with_cwd(raw, cwd):
        if cur is None or not toks:
            continue
        word = os.path.basename(toks[0])
        for t in OVERWRITE_RE.findall(part):
            p = os.path.join(cur, os.path.expanduser(t))
            if t not in _common.SAFE_DEVICES and os.path.isfile(p):
                return msg
        if word in ("sed", "gsed", "perl") and any(re.fullmatch(r"-[a-zA-Z]*i\S*|--in-place\S*", t) for t in toks[1:]):
            return msg
        if word == "mv":
            args = [t for t in toks[1:] if not t.startswith("-")]
            if len(args) >= 2:
                dest = os.path.join(cur, os.path.expanduser(args[-1]))
                if os.path.isfile(dest) or (os.path.isdir(dest) and any(
                        os.path.exists(os.path.join(dest, os.path.basename(a.rstrip("/")))) for a in args[:-1])):
                    return msg
        scripts = _common.fed_files(part, toks, cur)
        args = [t for t in toks[1:] if not t.startswith("-")]
        if re.fullmatch(r"python[0-9.]*|node|perl|ruby|(?:ba|z|da|k)?sh", word) and args and not {"-c", "-e"} & set(toks[1:3]):
            scripts.append(os.path.join(cur, os.path.expanduser(args[0])))
        for s in scripts:
            if not os.path.isfile(s) or _common.inside(s, _common.HERE.parent) or _common.is_kit_script(s):
                continue
            text = _common.script_text(s)
            if JOINED_RUN_RE.search(text) or SH_DELETE_RE.search(text) \
                    or any(re.search(rx, text, re.I | re.M) for rx, _ in DELETE_PATTERNS):
                return (f"{s} is a script that deletes, empties or overwrites files (or runs a command built from "
                        "pieces). Nothing is deleted in Ledge; the owner does it himself.")
    return None


def decide(payload):
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    if tool.startswith("mcp__"):
        if MCP_DELETE_RE.search(_common.short(tool)):
            return f"{_common.short(tool)} deletes something. Nothing is deleted in Ledge; the owner does it himself."
        return None
    if tool != "Bash" or not isinstance(ti, dict):
        return None
    raw = str(ti.get("command") or "")
    for toks in _common.segments(raw):
        names = [x for x in toks if not re.match(r"^[A-Za-z_]\w*=", x)][:1]   # past any VAR=value in front
        word = names[0].replace("${HOME}", "~").replace("$HOME", "~") if names else ""
        if "$" in word or "`" in word:
            return (f"{word} builds the command name from a variable or a command, which can hide a delete "
                    "command. Write the command name in plain letters.")
    if re.search(r"\$'", raw) and CMD_RE.search(re.sub(r"\$'([^']*)'", lambda m: m.group(1).encode().decode("unicode_escape", "replace"), raw)):
        return "an ANSI-C quoted delete command. Nothing is deleted in Ledge; the owner does it himself."
    if JOINED_RUN_RE.search(raw):
        return ("this code runs a command built from pieces, which can hide a delete command. "
                "Write the command in plain letters.")
    flat = _common.unquote(raw)
    if _common.session_in_ledge(payload):
        why = ledge_overwrite(raw, payload.get("cwd") or os.getcwd())
        if why:
            return why
    for toks in _common.segments(flat):
        if toks[0] not in ("[", "[[") and any(c in toks[0] for c in "*?["):
            return (f"{toks[0]} is a pattern used as a command name, which can hide a delete command. "
                    "Write the command name in plain letters.")
    m = CMD_RE.search(flat)
    if m:
        return (f"{m.group(2)} deletes files. Nothing is deleted in Ledge: move the file to _to_delete/ with a "
                "manifest line; the owner empties that folder.")
    for rx, _ in DELETE_PATTERNS:
        if re.search(rx, flat, re.I | re.M):
            return ("this command deletes, empties or overwrites files (or runs hidden text). Nothing is deleted in "
                    "Ledge: move the file to _to_delete/ with a manifest line; the owner empties that folder.")
    return None


def main():
    payload = _common.read_payload(TAG, fail_closed=True)
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        reason = f"internal error ({type(exc).__name__}). Refused." if payload.get("tool_name") == "Bash" else None
    if reason:
        _common.deny(TAG, reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
