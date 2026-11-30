"""Shared helpers for the Ledge guards. Standard library only.

Every guard is a Claude Code PreToolUse hook: it reads one JSON payload on stdin and either stays silent
(the call goes ahead) or prints a deny decision. A guard never writes a file, except the submit guard's
log line in 04_RECORD/submit_log.jsonl.

Names are compared the way the macOS disk compares them: fold() on both sides, never a plain compare
or .lower(), so TESTS, Tests, a name with ss and one with the sharp s, and accent marks written either
way all count as the same name.
"""
import json
import os
import re
import shlex
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _find_ledgecfg():
    cands = [HERE.parent / "Ledge" / "07_OPS"]
    env = os.environ.get("LEDGE_HOME", "").strip()
    if env:
        cands.append(Path(env).expanduser() / "07_OPS")
    for c in cands:
        if (c / "ledgecfg.py").is_file():
            if str(c) not in sys.path:
                sys.path.append(str(c))   # after the standard library, never before it
            return
    raise ImportError("ledgecfg.py not found next to the guards (../Ledge/07_OPS) or in $LEDGE_HOME/07_OPS")


_find_ledgecfg()
import ledgecfg  # noqa: E402

READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS", "TodoWrite", "TodoRead", "ToolSearch"}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
SAFE_DEVICES = {"/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty"}
# A tool of an MCP server whose name holds one of these words is a browser tool.
BROWSER_SERVERS = ("chrome", "browser", "playwright", "puppeteer", "computer")


def fold(name):
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", str(name)).casefold())


def deny(tag, reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"{tag}: {reason}"}}))
    sys.exit(0)


def read_payload(tag, fail_closed):
    """The hook payload as a dict. Unreadable input: deny when fail_closed, else stay silent."""
    try:
        p = json.load(sys.stdin)
        if isinstance(p, dict):
            return p
    except Exception:  # noqa: BLE001, any broken input is handled the same way
        pass
    if fail_closed:
        deny(tag, "could not read the hook input. Refused (this guard fails closed).")
    sys.exit(0)


def short(tool):
    return (tool or "").rsplit("__", 1)[-1]


def is_browser(tool):
    """A browser tool from Claude in Chrome, Playwright, Puppeteer or another browser MCP server."""
    if not (tool or "").startswith("mcp__"):
        return False
    server = fold(tool.split("__")[1] if tool.count("__") >= 2 else "")
    return any(w in server for w in BROWSER_SERVERS)


def home():
    return Path(ledgecfg.home())


def expand(p, cwd=None):
    """An absolute, resolved path string. $HOME, ${HOME}, $LEDGE_HOME and ~ are expanded.
    Returns None when the path holds any other variable or a command substitution."""
    s = str(p).strip()
    for var in ("${HOME}", "$HOME"):
        s = s.replace(var, os.path.expanduser("~"))
    if "$LEDGE_HOME" in s or "${LEDGE_HOME}" in s:
        s = s.replace("${LEDGE_HOME}", str(home())).replace("$LEDGE_HOME", str(home()))
    if "$" in s or "`" in s:
        return None
    s = os.path.expanduser(s)
    if not os.path.isabs(s):
        s = os.path.join(cwd or os.getcwd(), s)
    return os.path.realpath(s)


def inside(p, base):
    """True when path p is base or sits under it, names compared the macOS way."""
    a = [fold(x) for x in Path(os.path.realpath(str(p))).parts]
    b = [fold(x) for x in Path(os.path.realpath(str(base))).parts]
    return a[:len(b)] == b


def same_name(a, b):
    return fold(a) == fold(b)


def session_in_ledge(payload):
    cwd = payload.get("cwd") or os.getcwd()
    return inside(cwd, home())


def unquote(cmd):
    """The command with backslashes and quote marks removed, so r\\m and 'r''m' read as rm."""
    return re.sub(r"[\\'\"]", "", str(cmd))


def segments(cmd):
    """Simple commands of a shell line, split on ; && || | and newlines, as token lists."""
    out = []
    for part in re.split(r"\|\||&&|[;|\n]", str(cmd)):
        try:
            toks = shlex.split(part, posix=True)
        except ValueError:
            toks = part.split()
        while toks and (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", toks[0]) or toks[0] in ("sudo", "command", "exec", "nohup", "time")):
            toks = toks[1:]
        if toks:
            out.append(toks)
    return out


def written_texts(tool, ti):
    """The new text a file tool would write: [(path, text)]."""
    if not isinstance(ti, dict):
        return []
    if tool == "Write":
        return [(ti.get("file_path"), str(ti.get("content") or ""))]
    if tool == "Edit":
        return [(ti.get("file_path"), str(ti.get("new_string") or ""))]
    if tool == "MultiEdit":
        return [(ti.get("file_path"), str(e.get("new_string") or "")) for e in ti.get("edits") or [] if isinstance(e, dict)]
    if tool == "NotebookEdit":
        return [(ti.get("notebook_path"), str(ti.get("new_source") or ""))]
    return []


def split_parts(cmd):
    """The raw simple commands of a shell line, split on ; && || | and newlines."""
    return [p for p in re.split(r"\|\||&&|[;|\n]", str(cmd)) if p.strip()]


def parts_with_cwd(cmd, cwd):
    """(raw part, tokens, folder it runs in) for each simple command, following cd and pushd.
    The folder is None once a cd goes somewhere this guard cannot read (a variable, cd -)."""
    out, cur = [], cwd
    for raw in split_parts(cmd):
        toks = segments(raw)
        toks = toks[0] if toks else []
        if toks:
            toks[0] = toks[0].lstrip("({")
        word = os.path.basename(toks[0]) if toks else ""
        if word in ("cd", "pushd"):
            args = [t for t in toks[1:] if not t.startswith("-")]
            if "-" in toks[1:] or cur is None:
                cur = None
            else:
                cur = expand(args[0] if args else "~", cur)
            continue
        out.append((raw, toks, cur))
    return out


def fed_files(raw, toks, cur):
    """Files a simple command hands to a program as code: the first word when it is a path (./x), the file
    after . or source, and the file after a < redirect (python3 < x)."""
    if cur is None or not toks:
        return []
    names = [toks[0]] if "/" in toks[0] else []
    if toks[0] in (".", "source") and len(toks) > 1:
        names.append(toks[1])
    names += re.findall(r"(?<!<)<(?![<(&])\s*['\"]?([^\s'\";&|<>()]+)", str(raw))
    out = []
    for n in names:
        p = os.path.join(cur, os.path.expanduser(n))
        if os.path.isfile(p) and p not in out:
            out.append(p)
    return out


def script_text(path):
    """The first 2 MB of a script file as text, or "" when it cannot be read."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read(2_000_000)
    except OSError:
        return ""


def kit_code_hashes():
    """sha256 of every script the kit ships for the Ledge folder: the installer's list, else the kit's own copy."""
    import hashlib
    man = HERE.parent / "ledge-code.sha256"
    if man.is_file():
        return {ln.split()[0] for ln in man.read_text(encoding="utf-8").splitlines() if ln.strip()}
    return {hashlib.sha256(f.read_bytes()).hexdigest() for f in (HERE.parent / "Ledge").rglob("*.py")
            if ".bak-" not in f.name}


def is_kit_script(path):
    import hashlib
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest() in kit_code_hashes()
    except OSError:
        return False


def resolve(target, cwd):
    """expand() that refuses to guess: a relative path in an unknown folder is None."""
    s = os.path.expanduser(str(target).strip())
    if cwd is None and not (os.path.isabs(s) or s.startswith("$HOME") or s.startswith("${HOME}")
                            or "LEDGE_HOME" in s):
        return None
    return expand(target, cwd)


def same_file(a, b):
    """True when a and b are the same file on disk (hard links included), or the same name the macOS way."""
    try:
        sa, sb = os.stat(a), os.stat(b)
        if (sa.st_ino, sa.st_dev) == (sb.st_ino, sb.st_dev):
            return True
    except OSError:
        pass
    return inside(a, b) and inside(b, a)
