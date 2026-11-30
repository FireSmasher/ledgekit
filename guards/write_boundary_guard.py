#!/usr/bin/env python3
"""WRITE BOUNDARY GUARD. PreToolUse hook on Write, Edit, MultiEdit, NotebookEdit and Bash.

The rule (hard gate 9): in a Ledge session (its folder is inside LEDGE_HOME), Ledge writes only inside
LEDGE_HOME. Downloads, Desktop and the rest of the computer belong to the owner.

What it refuses, in a Ledge session
  1. A file tool whose path is outside LEDGE_HOME (links followed, names compared the macOS way).
  2. A shell command that writes outside LEDGE_HOME through a redirect (> or >>), tee, touch, mkdir,
     cp, mv, ln, rsync, install, ditto, scp, dd of=, sed -i, -o / --output (curl, wget), tar -C or
     tar -cf, unzip -d, git clone <folder>, or a script (python, node, ruby, perl, ...) whose code holds
     a quoted path outside LEDGE_HOME and a write word. A relative path is read from the folder a cd or
     pushd earlier in the same line moved into.
  3. A shell write whose target holds a variable other than $HOME or $LEDGE_HOME, or a relative write
     after a cd this guard cannot follow, because the guard cannot tell where it lands.
  /dev/null, /dev/stdout, /dev/stderr and /dev/tty are always fine.
Sessions outside LEDGE_HOME are not touched: they are not Ledge.

Test: python3 -B guards/test_guards.py
"""
import os
import re
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

import _common

TAG = "LEDGE WRITE BOUNDARY"
LAST_ARG_WRITERS = ("cp", "mv", "ln", "rsync", "install", "ditto", "scp")
ALL_ARG_WRITERS = ("tee", "touch", "mkdir")
OUTPUT_FLAGS = ("-o", "-O", "--output", "--output-document")
# Writers that name their target folder with a flag: (command, flag). Each one is checked by the tests.
DIR_FLAG_WRITERS = (("tar", "-C"), ("tar", "--directory"), ("unzip", "-d"), ("bsdtar", "-C"))
INTERPRETERS = re.compile(r"python[0-9.]*|node|ruby|perl|php|osascript|swift|deno|bun")
WRITE_HINT = re.compile(r"write|['\"][wax]b?\+?['\"]|mkdir|makedirs|rename|replace\s*\(|copy|move|link|touch|"
                        r"appendfile|dump|save|extract", re.I)
PATH_LITERAL = re.compile(r"['\"]((?:/|~/|\.\./)[^'\"\n]*)['\"]")
REDIRECT = re.compile(r"(?:^|[^<>&\d-])(?:\d|&)?>{1,2}\|?\s*([^\s;&|()<>]+)")


def bash_targets(cmd, cwd=None):
    """Every path a shell line would write to, as (path as written, folder it is read from)."""
    out = []
    c = re.sub(r"\d?>&\d", " ", str(cmd))
    interp = None
    for raw, toks, cur in _common.parts_with_cwd(c, cwd):
        out += [(m.group(1).strip("'\""), cur) for m in REDIRECT.finditer(raw)]
        if not toks:
            continue
        word = os.path.basename(toks[0])
        args = [t for t in toks[1:] if not t.startswith("-")]
        if word in LAST_ARG_WRITERS and len(args) >= 2:
            out.append((args[-1], cur))
            hard = word == "ln" and not any(re.fullmatch(r"-[A-Za-z]*s[A-Za-z]*", x) or x == "--symbolic" for x in toks[1:])
            hard = hard or (word == "cp" and any(re.fullmatch(r"-[A-Za-z]*l[A-Za-z]*", x) or x == "--link" for x in toks[1:]))
            if hard:   # a hard link shares the source file: every later write to it lands in the source
                out.extend((a, cur) for a in args[:-1])
        elif word in ALL_ARG_WRITERS:
            out.extend((a, cur) for a in args)
        elif word == "dd":
            out.extend((t[3:], cur) for t in toks[1:] if t.startswith("of="))
        elif word in ("sed", "gsed", "perl") and any(re.fullmatch(r"-[A-Za-z]*i.*", t) for t in toks[1:]) and len(args) >= 1:
            out.append((args[-1], cur))
        elif word in ("tar", "bsdtar") and toks[1:] and "c" in toks[1].lstrip("-") and "f" in toks[1] and len(toks) > 2:
            out.append((toks[2], cur))
        elif word == "git" and toks[1:2] == ["clone"] and len(args) >= 3:
            out.append((args[-1], cur))
        for i, t in enumerate(toks[1:], 1):
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if t in OUTPUT_FLAGS and nxt:
                out.append((nxt, cur))
            elif t.startswith("--output=") or t.startswith("--output-document="):
                out.append((t.split("=", 1)[1], cur))
            for w, flag in DIR_FLAG_WRITERS:
                if word == w and t == flag and nxt:
                    out.append((nxt, cur))
                elif word == w and flag.startswith("--") and t.startswith(flag + "="):
                    out.append((t.split("=", 1)[1], cur))
        if interp is None and INTERPRETERS.fullmatch(word):
            interp = cur
    if interp is not None or any(INTERPRETERS.fullmatch(os.path.basename(t[0])) for t in _common.segments(c)):
        if WRITE_HINT.search(c):
            out += [(m.group(1), interp if interp is not None else cwd) for m in PATH_LITERAL.finditer(c)]
    return [(t, d) for t, d in out if t]


def outside(target, cwd, base):
    """A reason when target lands outside base, else None."""
    if target in _common.SAFE_DEVICES or target.startswith("/dev/fd/"):
        return None
    full = _common.resolve(target, cwd)
    if full is None:
        return (f"cannot tell where {target!r} lands (it holds a variable, or follows a cd this guard cannot "
                f"read). Write to a plain path inside {base}.")
    if full in _common.SAFE_DEVICES:
        return None
    if not _common.inside(full, base):
        return f"{full} is outside LEDGE_HOME ({base}). Ledge writes only inside its own folder."
    try:
        if os.path.isfile(full) and os.stat(full).st_nlink > 1:
            return (f"{full} is a hard link (the same file sits somewhere else too), so a write could land outside "
                    "LEDGE_HOME. Write a new file instead.")
    except OSError:
        pass
    return None


def decide(payload):
    if not _common.session_in_ledge(payload):
        return None
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    if not isinstance(ti, dict):
        return None
    cwd = payload.get("cwd") or os.getcwd()
    base = str(_common.home())
    if tool in _common.WRITE_TOOLS:
        p = ti.get("notebook_path") if tool == "NotebookEdit" else ti.get("file_path")
        return outside(str(p), cwd, base) if p else None
    if tool == "Bash":
        for t, d in bash_targets(str(ti.get("command") or ""), cwd):
            r = outside(t, d, base)
            if r:
                return r
    return None


def main():
    payload = _common.read_payload(TAG, fail_closed=True)
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        reason = f"internal error ({type(exc).__name__}: {exc}). Write refused." if payload.get("tool_name") in _common.WRITE_TOOLS else None
    if reason:
        _common.deny(TAG, reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
