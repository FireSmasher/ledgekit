#!/usr/bin/env python3
"""LEDGE SUBMIT GUARD. PreToolUse hook on the browser tools.

The rule (hard gate 11): Ledge starts in submit_mode "park". It fills the whole form and stops before the
Submit button; the owner presses it. Ledge may press Submit itself only when ledgecfg.submit_allowed()
is True: submit_mode is exactly "submit" (set by the owner, never by an agent, see config_guard.py), the
supervised ramp is done, and there is no STOP file. The session must also be a Ledge session (its folder
is inside LEDGE_HOME).

What counts as a Submit
  computer          a click or key whose action_summary names submit, apply, send, or the same in other
                    languages (SUBMIT_WORDS below), or confirm, finish, done next to an application or form
                    word; the Enter key (or typed text with a line break) unless it goes into a search or
                    address box
  form_input        an action_summary with the same words
  Playwright and Puppeteer: a click whose element names the same words, Enter pressed, typing with
                    submit or a line break, and evaluated code as for javascript_tool
  javascript_tool   form.submit(), requestSubmit(), a dispatched submit event, or .click() near a submit word
  browser_batch     every item above, checked one by one
  find, read_page   reads only, never a Submit

Every allowed Submit is logged as one JSON line to 04_RECORD/submit_log.jsonl. If the line cannot be
written, the Submit is refused.

Fails CLOSED: a Submit-shaped call is refused when the config cannot be read, this script hits its own
error, or the input cannot be read.

Test: python3 -B guards/test_guards.py
"""
import datetime
import json
import re
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

TAG = "LEDGE SUBMIT GUARD"
# Claude in Chrome tools, then the Playwright and Puppeteer ones.
CLICK_TOOLS = ("browser_click", "puppeteer_click", "browser_mouse_click_xy", "browser_mouse_drag_xy")
KEY_TOOLS = ("browser_press_key", "puppeteer_press", "puppeteer_press_key")
TYPE_TOOLS = ("browser_type", "puppeteer_fill", "puppeteer_type")
CODE_TOOLS = {"javascript_tool": "text", "browser_evaluate": "function", "browser_run_code": "code",
              "puppeteer_evaluate": "script"}
CLICKY = {"left_click", "double_click", "triple_click", "right_click", "key", "left_click_drag", "click"}
# A computer-use server names each action as its own tool (mcp__computer-use__left_click).
BROWSER_ACTIONS = ("computer", "form_input", "javascript_tool", "browser_batch", "navigate") + CLICK_TOOLS + \
    KEY_TOOLS + TYPE_TOOLS + ("browser_evaluate", "browser_run_code", "puppeteer_evaluate") + tuple(sorted(CLICKY))
# Bare final-button verbs. A Submit on their own, in any context. Each one is checked by the tests.
SEND_VERBS = ("send", "senden", "envoyer", "enviar", "invia", "inviare", "verstuur", "skicka", "wyślij",
              "wyslij", "lähetä", "indsend", "send inn", "gönder")
# Verbs that are a Submit when the same text names an application or a form.
CONFIRM_RE = re.compile(r"\b(confirm\w*|bestätig\w*|bevestig\w*|bekräfta|conferma\w*|finish|finalis\w*|finaliz\w*|"
                        r"done|complete|fertig|terminer|terminar)\b", re.I)
CONTEXT_RE = re.compile(r"applica|candidat|bewerb|solicitud|sollicit|ansök|søknad|ansøgning|hakemus|aplikac|"
                        r"başvuru|\bform|formul|\bjob|\brole\b|position|vacanc|stelle|posting", re.I)
# Enter submits a form. It is a Submit unless the text says it goes into a search or address box.
SEARCHY_RE = re.compile(r"search|filter|query|keyword|address bar|url bar|location bar|omnibox|suche|recherche|"
                        r"buscar", re.I)
APPLY_NOT_SUBMIT = ("filter", "filters", "coupon", "code", "change", "changes", "discount")
# Words that mean "send the application" in other languages. Each one is checked by the tests.
SUBMIT_WORDS = (
    "absenden", "abschicken", "bewerben", "bewerbung senden", "einreichen",
    "postuler", "envoyer ma candidature", "envoyer candidature", "valider ma candidature",
    "enviar candidatura", "enviar solicitud", "enviar postulación", "postularse", "postular", "inscribirse",
    "candidatar", "candidatar-se", "candidatarsi", "invia candidatura", "inviare candidatura",
    "solliciteren", "sollicitatie versturen", "verzenden", "versturen",
    "skicka ansökan", "ansök", "søk", "send søknad", "send ansøgning", "lähetä hakemus",
    "wyślij aplikację", "aplikuj", "odeslat", "odeslat přihlášku", "başvur", "başvuruyu gönder",
) + SEND_VERBS
SUBMIT_RE = re.compile(
    r"\b(submit\w*|send(s|ing)? (the |my |this |our )?application|"
    r"appl(y|ying|ies)(?! (a |the )?(" + "|".join(APPLY_NOT_SUBMIT) + r")\b)|"
    r"finish(es)? (the |my )?application|complete(s)? (the |my )?application|"
    + "|".join(re.escape(w) for w in sorted(SUBMIT_WORDS, key=len, reverse=True)) + r")(?!\w)",
    re.I)
# Page code that holds the word submit at all (form.submit, prototype.submit.call, ['submit']()), once string
# pieces such as 'sub'+'mit' are joined, is a Submit.
JS_SUBMIT_RE = re.compile(r"submit", re.I)
JOIN_RE = re.compile(r"['\"`]\s*\+\s*['\"`]")
BARE_SEND_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in SEND_VERBS) + r")(?!\w)", re.I)
# Page code that hides what it calls (a name decoded at run time, a prototype call, a computed [ ] call).
JS_HIDDEN_RE = re.compile(r"\batob\b|fromCharCode|fromCodePoint|\bprototype\b|\\u[0-9a-f]{4}|\\x[0-9a-f]{2}|\beval\s*\(|"
                          r"\bFunction\s*\(|\bReflect\b|requestSubmit|dispatchEvent", re.I)
NAV_OK = ("http", "https", "file", "about")
JS_WORDS_RE = re.compile(r"submit|apply|absenden|bewerb|einreich|postul|candidat|sollicit|ansök|aplikuj", re.I)


def _deny_raw(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": f"{TAG}: {reason}"}}))
    sys.exit(0)


def is_submit_text(text):
    return bool(SUBMIT_RE.search(text) or (CONFIRM_RE.search(text) and CONTEXT_RE.search(text)))


def is_enter(key, text):
    return bool(re.search(r"(^|[+\s])(return|enter|kp_enter)($|[+\s])", str(key or "").strip(), re.I)) \
        and not SEARCHY_RE.search(text)


def item_submit(name, ti, in_ledge=False):
    """A short description when this one action is a Submit, else None. In a Ledge session a click with no
    description, and any click in page code, counts as a Submit (fails closed)."""
    if not isinstance(ti, dict):
        return None
    n = (name or "").rsplit("__", 1)[-1]
    summary = " ".join(str(ti.get(k) or "") for k in ("action_summary", "element", "selector")).strip()
    if n == "navigate":
        # cleaned the way a browser does: tabs and newlines taken out, control characters and spaces cut off
        url = re.sub(r"[\t\n\r]", "", str(ti.get("url") or "")).strip("".join(map(chr, range(0x21)))).lower()
        scheme = re.match(r"([a-z][a-z0-9+.\-]*):(?!\d)", url)   # localhost:3000 is a host, not a scheme
        return f"a {scheme.group(1)}: address" if scheme and scheme.group(1) not in NAV_OK else None
    if n == "computer" or n in CLICKY:
        act = ti.get("action") if n == "computer" else n
        if in_ledge and act in CLICKY and act != "key" and not summary:
            return "a click with no action_summary"
        if in_ledge and act == "key" and not summary and \
                re.search(r"(^|[+\s])(space|return|enter|kp_enter)($|[+\s])|^ $", str(ti.get("text") or ""), re.I):
            return "a Space or Enter key press with no action_summary"
        if act == "key" and is_enter(ti.get("text"), summary):
            return summary or "the Enter key"
        if act == "type" and re.search(r"[\r\n]", str(ti.get("text") or "")) and not SEARCHY_RE.search(summary):
            return summary or "typed text that ends with Enter"
        return summary if act in CLICKY and is_submit_text(summary) else None
    if n == "form_input" or n in CLICK_TOOLS:
        if in_ledge and n in CLICK_TOOLS and not summary:
            return "a click with no description"
        return summary if is_submit_text(summary) else None
    if n in KEY_TOOLS:
        key = str(ti.get("key") or ti.get("text") or "")
        if in_ledge and not summary and re.search(r"(^|[+\s])(space|spacebar)($|[+\s])|^ $", key, re.I):
            return "a Space key press with no description"
        return "the Enter key" if is_enter(key, summary) else None
    if n in TYPE_TOOLS:
        if ti.get("submit") is True or re.search(r"[\r\n]", str(ti.get("text") or ti.get("value") or "")):
            return "typed text that is then submitted"
        return None
    if n in CODE_TOOLS:
        code = JOIN_RE.sub("", str(ti.get(CODE_TOOLS[n]) or ""))
        if JS_HIDDEN_RE.search(code) or (in_ledge and re.search(r"\]\s*\(", code)):
            return "page code that hides the name of what it calls"
        if in_ledge and re.search(r"\.click(?![\w$])", code):     # .click(), .click?.(), .click.call(el)
            return "a click in page code"
        if in_ledge and re.search(r"\bfetch\s*\(|XMLHttpRequest|FormData|sendBeacon", code):
            return "page code that sends a request (fetch, XMLHttpRequest, FormData or sendBeacon)"
        if JS_SUBMIT_RE.search(code) or re.search(r"press\s*\(\s*['\"](enter|return)", code, re.I):
            return "javascript form submit"
        if re.search(r"\.click\s*\(", code) and JS_WORDS_RE.search(code):
            return "javascript click on a submit or apply control"
    return None


def find_submits(tool, ti, in_ledge=False):
    if tool.rsplit("__", 1)[-1] == "browser_batch":
        out = []
        for it in (ti.get("actions") or []) if isinstance(ti, dict) else []:
            if isinstance(it, dict):
                hit = item_submit(it.get("name") or "", it.get("input") or {}, in_ledge)
                if hit:
                    out.append((it.get("input") or {}, hit))
        return out
    hit = item_submit(tool, ti, in_ledge)
    return [(ti, hit)] if hit else []


def decide(payload):
    import _common
    tool = payload.get("tool_name") or ""
    if not _common.is_browser(tool) or _common.short(tool) not in BROWSER_ACTIONS:
        return None
    ti = payload.get("tool_input") or {}
    try:
        hits = find_submits(tool, ti, _common.session_in_ledge(payload))
    except Exception:  # noqa: BLE001
        raw = json.dumps(ti)[:20000]
        if SUBMIT_RE.search(raw) or JS_WORDS_RE.search(raw):
            return "could not read this browser call, and it looks like a Submit. Refused (fail closed)."
        return None
    if not hits:
        return None
    cfg = _common.ledgecfg
    if cfg.stopped():
        return "the STOP file is in LEDGE_HOME. Nothing is submitted until the owner moves it away."
    if not _common.session_in_ledge(payload):
        return f"this session's folder is not inside LEDGE_HOME ({_common.home()}). Only a Ledge session may submit."
    if not cfg.submit_allowed():
        c = cfg.config()
        ramp = c.get("supervised_ramp") or {}
        return (f"submit_mode is {c.get('submit_mode')!r} and the supervised ramp is {ramp.get('done')} of "
                f"{ramp.get('required_supervised_submits')}. Ledge fills the form and stops here. Park it and tell "
                "the owner the form is ready for him to check and submit. Only the owner changes submit_mode.")
    for _, what in hits:
        if BARE_SEND_RE.search(what) and not CONTEXT_RE.search(what):
            return (f"{what!r} names Send with no application word, so it may send a message, not an application. "
                    "Ledge never sends messages. Describe the click with the application it submits.")
    log = cfg.path("04_RECORD", "submit_log.jsonl")
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a", encoding="utf-8") as fh:
            for item_ti, what in hits:
                fh.write(json.dumps({
                    "time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "url": item_ti.get("url") if isinstance(item_ti, dict) else None,
                    "session": payload.get("session_id"), "tool": tool,
                    "tab_id": item_ti.get("tabId") if isinstance(item_ti, dict) else None,
                    "action": what}, ensure_ascii=False) + "\n")
    except Exception as exc:  # noqa: BLE001
        return f"the Submit could not be logged to {log} ({exc}). Refused: every allowed Submit is logged."
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("payload is not an object")
    except Exception:  # noqa: BLE001
        _deny_raw("could not read the hook input. Refused (this guard fails closed).")
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001, fail closed on a Submit-shaped call
        reason = None
        try:
            looks = bool(find_submits(str(payload.get("tool_name") or ""), payload.get("tool_input") or {}))
        except Exception:  # noqa: BLE001
            looks = True
        if looks:
            reason = f"internal error ({type(exc).__name__}: {exc}). Submit refused (fail closed)."
    if reason:
        _deny_raw(reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
