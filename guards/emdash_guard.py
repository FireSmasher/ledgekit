#!/usr/bin/env python3
"""EM DASH GUARD. PreToolUse hook on Write, Edit, MultiEdit, NotebookEdit and Bash.

The rule (config style.no_em_dashes, true by default): the long dash never goes into a file Ledge writes.
Readers take it as a sign of machine writing. Use a comma, a full stop or the word "and".

What it refuses, while style.no_em_dashes is true (or the config cannot be read)
  1. A file tool whose new text holds the long dash (character code 0x2014) in any form in DASH_FORMS:
     the character itself, its UTF-8 bytes written as escapes, a \\u escape, or an HTML entity.
  2. A shell command holding any of those forms, unless every command in it only reads (READERS) and
     nothing is redirected or teed. So grep for the dash is fine; a script, printf >> or a heredoc is not.
The owner switches it off by setting style.no_em_dashes to false. The CV gate also checks the rendered
PDF for the dash (cv_stress_test.py), so a dash that reaches a CV another way still fails there.

Test: python3 -B guards/test_guards.py
"""
import os
import re
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

import _common

TAG = "LEDGE STYLE GUARD"
EM_DASH = chr(0x2014)
# Every way the long dash is written. Each one is checked by the tests.
DASH_FORMS = (EM_DASH, "\\xe2\\x80\\x94", "\\u2014", "\\U00002014", "\\342\\200\\224", "&mdash;", "&#8212;",
              "&#x2014;", "%E2%80%94")
DASH_RE = re.compile("|".join(re.escape(f) for f in DASH_FORMS), re.I)
READERS = ("grep", "egrep", "fgrep", "rg", "ag", "ack", "cat", "head", "tail", "wc", "less", "ls", "echo",
           "printf", "find", "sort", "uniq", "cut", "diff", "cmp")
QUIET_REDIRECTS = re.compile(r"\d?>&\d|&>\s*/dev/null|\d?>{1,2}\s*/dev/(null|stdout|stderr)")


def enabled():
    try:
        style = _common.ledgecfg.config().get("style") or {}
    except Exception:  # noqa: BLE001, unreadable config keeps the rule on
        return True
    return style.get("no_em_dashes", True) is not False


def shell_writes(cmd):
    quiet = DASH_RE.sub("x", QUIET_REDIRECTS.sub(" ", cmd))
    words = [os.path.basename(t[0]) for t in _common.segments(quiet)]
    return ">" in quiet or bool(re.search(r"\btee\b", quiet)) or any(w not in READERS for w in words)


def decide(payload):
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    if tool in _common.WRITE_TOOLS:
        hit = [p for p, text in _common.written_texts(tool, ti) if DASH_RE.search(text)]
    elif tool == "Bash" and isinstance(ti, dict):
        cmd = str(ti.get("command") or "")
        hit = ["(shell)"] if DASH_RE.search(cmd) and shell_writes(cmd) else []
    else:
        return None
    if hit and enabled():
        return (f"the new text for {hit[0]} holds a long dash (character 0x2014, or an escape or HTML entity for "
                "it). style.no_em_dashes is on: use a comma, a full stop or the word and.")
    return None


def main():
    payload = _common.read_payload(TAG, fail_closed=True)
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        reason = None
    if reason:
        _common.deny(TAG, reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
