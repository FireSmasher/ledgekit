#!/usr/bin/env python3
"""CONFIG GUARD. PreToolUse hook on Write, Edit, MultiEdit and Bash.

The rule (hard gate 11): only the owner changes submit_mode and supervised_ramp in
00_ME/ledge.config.json. An agent may edit the rest of the config (tracks, schedule, style).
The files the guards' own decisions rest on are the owner's too: ledgecfg.py (in LEDGE_HOME/07_OPS and
the copy the guards import), the guards folder, and the Claude Code settings files that switch them on.

What it refuses
  1. A Write, Edit or MultiEdit of the config (a file named ledge.config.json, names compared the macOS
     way, links followed, or any hard link to the real config) whose result changes submit_mode or
     supervised_ramp, or is not valid JSON.
     A brand new config (onboarding) is allowed only with submit_mode "park", supervised_ramp.done 0 and
     required_supervised_submits a whole number of 1 or more.
  2. A Write, Edit or MultiEdit of a protected file (PROTECTED_NAMES, protected()).
  3. A shell command that could write (a redirect, tee, sed -i, cp, mv, ln, a script interpreter, an
     editor) and names the config, submit_mode, supervised_ramp or a protected file, or names any path
     (a glob like 00_ME/*.json, a hard link, a folder a cd moved into) that is one of those files on disk.
     Reading them (cat, grep) and running python3 07_OPS/ledgecfg.py are fine.

It fails CLOSED on these files: if the current config cannot be read to compare, the edit is refused.

Test: python3 -B guards/test_guards.py
"""
import glob
import json
import os
import re
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first
from pathlib import Path

import _common

TAG = "LEDGE CONFIG GUARD"
CONFIG_NAME = "ledge.config.json"
LOCKED_KEYS = ("submit_mode", "supervised_ramp")   # plus gmail.allow_self_send, checked in check_result
SHELL_NAMES = ("ledge.config", "submit_mode", "supervised_ramp", "allow_self_send")
# Text that names a protected file in a shell command. Each one is checked by the tests.
PROTECTED_NAMES = ("ledgecfg", "disableallhooks", ".claude/settings", "settings.local.json")
# Shell words that can write a file. Each one is checked by the tests.
SHELL_WRITERS = ("tee", "sed", "perl", "awk", "gawk", "cp", "mv", "ln", "install", "rsync", "ditto", "dd",
                 "truncate", "python", "python3", "node", "ruby", "php", "osascript", "swift", "jq", "plutil",
                 "ed", "ex", "vi", "vim", "nvim", "nano", "emacs", "open", "touch", "bash", "sh", "zsh")
INTERPRETERS = ("python", "python3", "node", "ruby", "php", "osascript", "swift", "perl", "bash", "sh", "zsh")
WRITE_HINT = re.compile(r"write|['\"][wax]b?\+?['\"]|rename|replace\s*\(|copy|move|link|truncate|dump|chmod|"
                        r"unlink|remove|>", re.I)
QUIET_REDIRECTS = re.compile(r"\d?>&\d|&>\s*/dev/null|\d?>{1,2}\s*/dev/(null|stdout|stderr)")
GLOB_CHARS = "*?["
MAX_GLOB = 20000
CLAUDE_DIR = os.path.expanduser("~/.claude")
APP_DIR = os.path.expanduser("~/.local/share/ledgekit")      # the installed guards and task runner
COPIERS = ("cp", "mv", "rsync", "ditto", "ln", "install")
# Inline code that builds a word from pieces ('ledge.conf'+'ig', chr(), \x41, base64, a reversed string).
# The standing orders every later run reads: only the owner changes them.
LEDGE_ORDERS = ("CLAUDE.md", ".mcp.json", ".claude", os.path.join("08_AGENTS", "_subagents"))
GATES_START, GATES_END = "## THE HARD GATES", "## WHAT IS ANSWERED"
SCRIPT_EXT = (".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".zsh", ".rb", ".pl", ".php", ".swift", ".scpt",
              ".applescript")
PIECES_RE = re.compile(r"['\"]\s*\+\s*['\"]|\bchr\s*\(|\\x[0-9a-f]{2}|b64decode|base64|\[::-1\]|codecs", re.I)


def config_file():
    return os.path.join(str(_common.home()), "00_ME", CONFIG_NAME)


def protected_files():
    return [os.path.join(str(_common.home()), "07_OPS", "ledgecfg.py"),
            os.path.realpath(_common.ledgecfg.__file__)]


def protected(full):
    """What the file is when the hard gates rest on it, else None."""
    if any(_common.same_file(full, p) for p in protected_files()):
        return "ledgecfg.py, which the guards read the config through"
    if _common.inside(full, _common.HERE):
        return "in the guards folder"
    if _common.inside(full, APP_DIR):
        return "in the installed guards folder (~/.local/share/ledgekit)"
    if _common.same_file(full, CLAUDE_DIR):
        return "the Claude Code folder that holds settings.json"
    for o in LEDGE_ORDERS:
        if _common.inside(full, os.path.join(str(_common.home()), o)):
            return f"{o} in the Ledge folder, the standing orders every later run reads"
    parts = [_common.fold(x) for x in Path(full).parts]
    if len(parts) >= 2 and parts[-2] == ".claude" and parts[-1].startswith("settings") and parts[-1].endswith(".json"):
        return "a Claude Code settings file, which switches the guards on and off"
    for s in ("settings.json", "settings.local.json"):
        if _common.same_file(full, os.path.realpath(os.path.join(CLAUDE_DIR, s))):
            return "the file a Claude Code settings link points to, which switches the guards on and off"
    return None


def _gates(text):
    """The text of the HARD GATES part of 00_ME/RULES.md (up to WHAT IS ANSWERED), or None when it is not there."""
    i = text.find(GATES_START)
    return None if i < 0 else text[i:text.find(GATES_END, i) if text.find(GATES_END, i) > 0 else len(text)]


def orders_reason(full, tool, ti):
    """Why this write to RULES.md or a script file in the Ledge folder is refused, or None."""
    rules = os.path.join(str(_common.home()), "00_ME", "RULES.md")
    old = None
    if os.path.isfile(full):
        try:
            with open(full, encoding="utf-8") as fh:
                old = fh.read()
        except OSError as exc:
            return f"{full} cannot be read to compare ({exc}). Refused (fails closed)."
    if tool == "Write":
        new = str(ti.get("content") or "")
    elif old is None:
        return None
    else:
        new = apply_edits(old, [ti] if tool == "Edit" else [e for e in ti.get("edits") or [] if isinstance(e, dict)])
        if new is None:
            return None    # the Edit tool itself fails: nothing is written
    if _common.same_file(full, rules) and old is not None and _gates(old) != _gates(new):
        return "this edit changes THE HARD GATES in 00_ME/RULES.md. Only the owner changes them, by hand."
    scriptish = full.lower().endswith(SCRIPT_EXT) or "." not in os.path.basename(full) or new.startswith("#!")
    if _common.inside(full, _common.home()) and scriptish:
        flat = _common.fold(new)
        if (any(n in flat for n in SHELL_NAMES) or PIECES_RE.search(flat)) and WRITE_HINT.search(flat) \
                and _common.fold(old or "") != flat:
            return (f"{full} is a script that names the Ledge config (or submit_mode, allow_self_send) and could write "
                    "it. Change the config only with the Edit tool.")
    return None


kit_code_hashes = _common.kit_code_hashes
is_kit_script = _common.is_kit_script


def script_reason(script, cwd):
    """Why running this script file is refused, or None. Kit scripts and the guards' own files are not read."""
    if not os.path.isfile(script) or _common.inside(script, _common.HERE.parent) \
            or (_common.inside(script, _common.home()) and is_kit_script(script)):
        return None
    text = _common.fold(_common.script_text(script))
    ledge = _common.inside(script, _common.home()) or (cwd is not None and _common.inside(cwd, _common.home()))
    if WRITE_HINT.search(text) and (any(n in text for n in SHELL_NAMES + PROTECTED_NAMES[1:])
                                    or (ledge and PIECES_RE.search(text))):
        return (f"{script} names the Ledge config or a Claude Code settings file (or builds a name from pieces) "
                "and could write a file. Change the config only with the Edit tool.")
    return None


def is_config(p, cwd):
    full = _common.expand(p, cwd) if p else None
    if not full:
        return False, full
    return _common.same_name(os.path.basename(full), CONFIG_NAME) or _common.same_file(full, config_file()), full


def _self_send(cfg):
    g = cfg.get("gmail") if isinstance(cfg, dict) else None
    return g.get("allow_self_send") if isinstance(g, dict) else None


def _own_email(cfg):
    o = cfg.get("owner") if isinstance(cfg, dict) else None
    return str(o.get("own_email") or "").strip().lower() if isinstance(o, dict) else ""


def _enabled(cfg):
    s = cfg.get("schedule") if isinstance(cfg, dict) else None
    return s.get("enabled") if isinstance(s, dict) else None


def safe_start(new):
    if _self_send(new) is True:
        return False
    ramp = new.get("supervised_ramp")
    if new.get("submit_mode") != "park" or not isinstance(ramp, dict):
        return False
    need, done = ramp.get("required_supervised_submits"), ramp.get("done")
    ints = all(isinstance(v, int) and not isinstance(v, bool) for v in (need, done))
    return ints and done == 0 and need >= 1


def check_result(full, new_text, old_text):
    """A deny reason, or None. old_text is None for a new file."""
    try:
        new = json.loads(new_text)
        if not isinstance(new, dict):
            raise ValueError("not an object")
    except ValueError:
        return f"{full} must stay a valid JSON object. Refused."
    if old_text is None:
        if _enabled(new):
            return ("a new config must start with schedule.enabled empty: every task starts OFF and only the owner "
                    "switches one on (bash install/install.sh --task-on <task>).")
        if safe_start(new):
            return None
        return ('a new config must start with submit_mode "park" and supervised_ramp done 0 '
                "(required_supervised_submits 1 or more). Only the owner changes these later.")
    try:
        old = json.loads(old_text)
    except ValueError:
        old = None
    if not isinstance(old, dict):
        return None if safe_start(new) else f"the current {full} cannot be read to compare. Refused (fails closed)."
    changed = [k for k in LOCKED_KEYS if old.get(k) != new.get(k)]
    if _self_send(old) != _self_send(new):
        changed.append("gmail.allow_self_send")
    if _own_email(old) and _own_email(old) != _own_email(new):
        changed.append("owner.own_email")      # the one address a self-send may go to
    if _enabled(old) != _enabled(new):
        changed.append("schedule.enabled")     # switches on tasks that run unattended
    if old.get("ledge_home") != new.get("ledge_home"):
        changed.append("ledge_home")           # which folder every Ledge script reads
    changed += _loosened(old, new)
    if changed:
        return (f"this edit changes {', '.join(changed)}. Only the owner changes these, by hand. "
                "Tell the owner what you would change and why.")
    return None


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _loosened(old, new):
    """A daily ceiling raised or a salary floor lowered (or taken out), in metrics, tracks and salary."""
    out = []
    def pairs(key, path):
        o, n = old, new
        for k in path:
            o = o.get(k) if isinstance(o, dict) else None
            n = n.get(k) if isinstance(n, dict) else None
        if isinstance(o, list) or isinstance(n, list):
            o, n = o if isinstance(o, list) else [], n if isinstance(n, list) else []
            return [(f"{'.'.join(path)}[{i}].{key}", (a or {}).get(key) if isinstance(a, dict) else None,
                     (n[i] if i < len(n) else {}) .get(key) if isinstance(n[i] if i < len(n) else {}, dict) else None)
                    for i, a in enumerate(o)]
        return [(f"{'.'.join(path)}.{key}", o.get(key) if isinstance(o, dict) else None,
                 n.get(key) if isinstance(n, dict) else None)]
    for name, a, b in pairs("daily_ceiling", ["metrics"]) + pairs("daily_ceiling", ["tracks"]):
        if _num(a) is not None and (_num(b) is None or b > a):
            out.append(name)
    for name, a, b in pairs("floor", ["salary"]) + pairs("floor", ["salary", "per_market"]):
        if _num(a) is not None and (_num(b) is None or b < a):
            out.append(name)
    return out


def apply_edits(text, edits):
    for e in edits:
        old, new = str(e.get("old_string") or ""), str(e.get("new_string") or "")
        if not old or old not in text:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def shell_files(cmd, cwd):
    """Every existing path a shell line names, globs expanded in the folder each part runs in.
    A pattern with more than MAX_GLOB matches yields the config itself, so it is refused (fails closed)."""
    for _, toks, cur in _common.parts_with_cwd(cmd, cwd):
        if cur is None:
            continue
        for t in toks[1:]:
            t = t.lstrip("$(`").rstrip(")`")
            if t.startswith("--") and "=" in t:
                t = t.split("=", 1)[1]
            if not t or t.startswith("-"):
                continue
            pat = os.path.join(cur, os.path.expanduser(t))
            if any(c in t for c in GLOB_CHARS):
                for i, f in enumerate(glob.iglob(pat, recursive=True)):
                    yield config_file() if i >= MAX_GLOB else f
                    if i >= MAX_GLOB:
                        break
            elif os.path.exists(pat):
                yield pat
        if toks and os.path.basename(toks[0]) == "find" and {"-exec", "-execdir", "-ok"} & set(toks):
            starts = [t for t in toks[1:] if not t.startswith(("-", "(", "!"))][:1] or ["."]
            if _common.inside(config_file(), os.path.join(cur, os.path.expanduser(starts[0]))):
                yield config_file()


def without_ledgecfg_runs(cmd):
    """The command with every plain run of ledgecfg.py (python3 -B 07_OPS/ledgecfg.py) taken out."""
    keep = []
    for raw in _common.split_parts(cmd):
        toks = (_common.segments(raw) or [[]])[0]
        args = [t for t in toks[1:] if not t.startswith("-")]
        runs = (toks and re.fullmatch(r"python[0-9.]*", os.path.basename(toks[0]))
                and args and _common.same_name(os.path.basename(args[0]), "ledgecfg.py"))
        if not runs:
            keep.append(raw)
    return "\n".join(keep)


def decide_bash(cmd, cwd):
    cmd = QUIET_REDIRECTS.sub(" ", cmd)
    flat = _common.fold(_common.unquote(cmd))
    words = {os.path.basename(t[0]) for t in _common.segments(cmd)} | set(re.findall(r"[a-z0-9]+", flat))
    plain_writer = ">" in flat or bool(words & (set(SHELL_WRITERS) - set(INTERPRETERS)))
    writes = plain_writer or bool(words & set(SHELL_WRITERS))
    fed = any(_common.fed_files(r, t, c) for r, t, c in _common.parts_with_cwd(cmd, cwd))
    if not writes and not fed:
        return None
    if any(n in flat for n in SHELL_NAMES):
        return ("this command names the Ledge config (or submit_mode, supervised_ramp) and could write it. "
                "Read it with cat or grep; change it with the Edit tool, and never change submit_mode or "
                "supervised_ramp.")
    rest = _common.fold(_common.unquote(without_ledgecfg_runs(cmd)))
    if any(n in rest for n in PROTECTED_NAMES) and (plain_writer or WRITE_HINT.search(rest)):
        return ("this command names a file the guards rest on (ledgecfg.py or a Claude Code settings file) and "
                "could write it. Only the owner changes those, by hand.")
    for f in shell_files(without_ledgecfg_runs(cmd), cwd):
        if _common.same_file(f, config_file()):
            return (f"this command reaches the Ledge config through {f} (a pattern, a link or a folder) and could "
                    "write it. Change the config only with the Edit tool, and never change submit_mode or "
                    "supervised_ramp.")
        why = protected(f)
        if why:
            return f"this command reaches {f}, {why}, and could write it. Only the owner changes it, by hand."
    return owner_dirs_reason(cmd, cwd)


def owner_dirs_reason(cmd, cwd):
    """Copies or moves of a folder that holds ~/.claude or the installed guards, and script runs that
    start inside 00_ME, ~/.claude or the installed guards, or build a file name from pieces."""
    locked = (CLAUDE_DIR, APP_DIR, os.path.join(str(_common.home()), "00_ME"))
    for raw, toks, cur in _common.parts_with_cwd(cmd, cwd):
        word = os.path.basename(toks[0]) if toks else ""
        owner_dir = cur is not None and (any(_common.inside(cur, d) for d in (CLAUDE_DIR, APP_DIR, str(_common.HERE)))
                                         or ".claude" in [_common.fold(x) for x in Path(cur).parts])
        if owner_dir and word in SHELL_WRITERS and any(c in t for t in toks[1:] for c in "$`"):
            return (f"this command writes in {cur} (a Claude Code or guards folder) to a name held in a variable. "
                    "Only the owner changes files there, by hand.")
        if word in COPIERS and cur is not None:
            for t in toks[1:]:
                p = os.path.join(cur, os.path.expanduser(t.rstrip("/") or "/"))
                if not t.startswith("-") and os.path.exists(p) and any(_common.inside(d, p) for d in locked[:2]):
                    return (f"this command copies or moves {p}, which holds the Claude Code settings or the installed "
                            "guards. Only the owner changes those, by hand.")
        for script in _common.fed_files(raw, toks, cur):
            why = script_reason(script, cwd)
            if why:
                return why
        if word not in INTERPRETERS and not re.fullmatch(r"python[0-9.]*", word):
            continue
        if cur is not None and any(_common.inside(cur, d) for d in locked):
            return ("this runs a script from 00_ME, ~/.claude or the installed guards folder. "
                    "Run scripts from the Ledge folder itself.")
        inline = {"-c", "-e"} & set(toks[1:3])
        if inline and PIECES_RE.search(raw) and WRITE_HINT.search(raw):
            return ("this inline code builds a name from pieces and could write a file. Write the plain file name, "
                    "or change the file with the Edit tool.")
        args = [t for t in toks[1:] if not t.startswith("-")]
        script = os.path.join(cur, os.path.expanduser(args[0])) if args and not inline and cur is not None else ""
        why = script_reason(script, cwd) if script else None
        if why:
            return why
    return None


def decide(payload):
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()
    if not isinstance(ti, dict):
        return None
    if tool == "Bash":
        return decide_bash(str(ti.get("command") or ""), cwd)
    if tool not in ("Write", "Edit", "MultiEdit"):
        return None
    hit, full = is_config(ti.get("file_path"), cwd)
    if ti.get("file_path") and full is None:
        return "the file path holds a variable this guard cannot read. Write to a plain path."
    if full and protected(full):
        return f"{full} is {protected(full)}. The hard gates rest on it, so only the owner changes it, by hand."
    if not hit:
        return orders_reason(full, tool, ti) if full else None
    old_text = None
    real = config_file() if _common.same_file(full, config_file()) else full
    if os.path.exists(real):
        try:
            with open(real, encoding="utf-8") as fh:
                old_text = fh.read()
        except OSError as exc:
            return f"{full} cannot be read to compare ({exc}). Refused (fails closed)."
    if tool == "Write":
        return check_result(full, str(ti.get("content") or ""), old_text)
    if old_text is None:
        return f"{full} does not exist, so it cannot be edited. Refused."
    edits = [ti] if tool == "Edit" else [e for e in ti.get("edits") or [] if isinstance(e, dict)]
    new_text = apply_edits(old_text, edits)
    if new_text is None:
        return "the text to replace was not found in the config, so the result cannot be checked. Refused."
    return check_result(full, new_text, old_text)


def main():
    payload = _common.read_payload(TAG, fail_closed=True)
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        ti = payload.get("tool_input") or {}
        raw = _common.fold(json.dumps(ti))
        touches = any(_common.fold(n) in raw for n in ("ledge.config", "00_me", "ledgecfg", ".claude"))
        reason = f"internal error ({type(exc).__name__}). Refused because the call names a protected file." if touches else None
    if reason:
        _common.deny(TAG, reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
