#!/usr/bin/env python3
"""STOP GUARD (kill switch). PreToolUse hook on every tool.

The rule (hard gate 12): while a file named STOP sits in LEDGE_HOME, Ledge does nothing. Every tool call
is refused except reading (READ_ONLY_TOOLS in _common.py), so the agent can still say what it sees.
That also means an agent cannot move or remove the STOP file. Only the owner does, by hand.

To stop Ledge:   touch "$LEDGE_HOME/STOP"
To start again:  the owner moves the STOP file out of the folder himself.

If the config is broken, it still looks for STOP in $LEDGE_HOME and in the Ledge folder next to the guards.

Test: python3 -B guards/test_guards.py
"""
import json
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first
from pathlib import Path

TAG = "LEDGE STOP"
# The same set as _common.READ_ONLY_TOOLS (the tests check), kept here so a broken _common cannot open the switch.
READ_ONLY = frozenset({"Read", "Grep", "Glob", "LS", "TodoWrite", "TodoRead", "ToolSearch"})


def session_stop(payload):
    """A STOP file in the session folder when that folder is a Ledge folder (a moved or copied one too)."""
    cwd = Path(str((payload or {}).get("cwd") or os.getcwd()))
    for d in (cwd, *cwd.parents):
        if (d / "00_ME" / "ledge.config.json").is_file() and (d / "07_OPS" / "ledgecfg.py").is_file():
            return d / "STOP" if (d / "STOP").exists() else None
    return None


def stop_present():
    try:
        import _common
        return _common.ledgecfg.stopped()
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001, a broken config must not switch the kill switch off
        here = Path(__file__).resolve().parent
        places = [here.parent / "Ledge"]
        if os.environ.get("LEDGE_HOME", "").strip():
            places.insert(0, Path(os.environ["LEDGE_HOME"]).expanduser())
        return any((p / "STOP").exists() for p in places)


def main():
    try:
        payload = json.load(sys.stdin)
        tool = str(payload.get("tool_name") or "") if isinstance(payload, dict) else ""
    except Exception:  # noqa: BLE001
        payload, tool = {}, ""
    if tool in READ_ONLY:
        sys.exit(0)
    here = session_stop(payload if isinstance(payload, dict) else {})
    if here or stop_present():
        where = here or Path(os.environ.get("LEDGE_HOME", "").strip() or "LEDGE_HOME").expanduser() / "STOP"
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": f"{TAG}: the STOP file is there ({where}), so Ledge does nothing, and Claude "
                                        "Code refuses everything but reading in every folder. Tell the owner and "
                                        "wait. Only the owner moves the STOP file away."}}))
    sys.exit(0)


if __name__ == "__main__":
    main()
