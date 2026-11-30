#!/usr/bin/env python3
"""BROWSER CREDENTIALS GUARD. PreToolUse hook on the browser tools.

The rules (hard gates 1, 2, 3 and 4): an agent never types a password, never fills a saved credential or a
one-time code, never presses a button that creates an account, never solves a CAPTCHA, never enters card
or bank details, and never sends a message through a website. It parks the application and tells the owner.

What it reads
  computer          the action_summary of any action, and the typed text of a type action
  form_input        the action_summary and the value's field hints (ref, name, label, field)
  javascript_tool   the code (a password field, a credential, a CAPTCHA)
  browser_batch     every item above, one by one
  Playwright and Puppeteer tools that click, type, fill or run code, the same way.
  Any typed value shaped like a password (looks_secret) is refused unless the field is named as an
  ordinary one (SAFE_FIELD_RE). Words ignore hyphens, so sign-up reads as sign up. This guard reads only
  what the call says; a badly described field is the owner's to spot.
Reading a page (find, read_page, get_page_text, screenshots) is never refused.

Test: python3 -B guards/test_guards.py
"""
import json
import re
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

import _common

TAG = "LEDGE BROWSER GUARD"
# (topic, words). Each word is checked by the tests in an action_summary and in a batch.
TOPICS = (
    ("a password", ("password", "passwort", "passwd", "passcode", "mot de passe", "contraseña", "contrasena",
                    "senha", "wachtwoord", "hasło", "haslo", "lösenord", "salasana", "parola d'ordine",
                    "パスワード", "密码", "비밀번호")),
    ("a saved credential or a one-time code", ("autofill", "saved login", "credential", "one-time code",
                                               "one time code", "otp", "2fa", "two-factor", "verification code",
                                               "security code", "passkey", "keychain", "api key", "secret key",
                                               "security question")),
    ("creating an account", ("create account", "create an account", "create your account", "create a new account",
                             "sign up", "signup", "register", "registrieren", "konto erstellen", "konto anlegen",
                             "créer un compte", "creer un compte", "crear cuenta", "crear una cuenta", "criar conta",
                             "account aanmaken", "registrati", "crea account", "skapa konto", "załóż konto",
                             "join now", "create my account", "registration", "complete registration",
                             "continue with google", "continue with apple", "continue with linkedin",
                             "continue with microsoft", "continue with facebook", "continue with github",
                             "sign in with google", "sign in with apple", "sign in with linkedin",
                             "log in with google", "get started", "create profile", "create a profile",
                             "create your profile", "activate your account")),
    ("a CAPTCHA", ("captcha", "recaptcha", "hcaptcha", "not a robot", "kein roboter", "pas un robot",
                   "no soy un robot", "verify you are human", "verify you're human")),
    ("card or bank details", ("card number", "credit card", "debit card", "cvv", "cvc", "expiry date", "iban",
                              "bic", "swift code", "routing number", "sort code", "bank account", "kreditkarte",
                              "carte bancaire", "tarjeta", "application fee", "payment")),
    ("sending a message", ("send message", "send a message", "send the message", "send inmail", "send an inmail",
                           "send connection", "send invitation", "send invite", "send note", "send email",
                           "send an email", "send dm")),
)
JS_RE = re.compile(r"type\s*=\s*['\"]?password|\.password\b|credential|captcha|autocomplete\s*=\s*['\"]?"
                   r"(current|new)-password|one-time-code", re.I)
HINT_KEYS = ("action_summary", "ref", "name", "label", "field", "selector", "placeholder", "element", "type")
# Browser tools that type or click, and the key their typed value sits under (None: no typed value).
ACTION_TOOLS = {"computer": "text", "form_input": "value", "browser_type": "text", "browser_click": None,
                "puppeteer_fill": "value", "puppeteer_type": "text", "puppeteer_click": None,
                "browser_fill_form": None, "browser_select_option": None}
CODE_KEYS = {"javascript_tool": "text", "browser_evaluate": "function", "browser_run_code": "code",
             "puppeteer_evaluate": "script"}
# A typed value that looks like a password is refused unless the field is named as one of these.
SAFE_FIELD_RE = re.compile(r"name|e-?mail|phone|mobile|linkedin|github|portfolio|website|url|link|city|town|"
                           r"post ?code|zip|address|street|salary|date|reference|ref no|job id|requisition|"
                           r"school|degree|company|employer|title|country|nationality|search", re.I)


def looks_secret(value):
    """True for a value shaped like a password: one word of 8 to 64 characters mixing at least three of
    lower case, upper case, digits and symbols, and not an email, link or number."""
    s = str(value or "").strip()
    if not 8 <= len(s) <= 64 or re.search(r"\s|@|/|\w\.\w{2,}", s) or re.fullmatch(r"[\d+().,-]+", s):
        return False
    kinds = [re.search(r"[a-z]", s), re.search(r"[A-Z]", s), re.search(r"\d", s), re.search(r"[^\w]|_", s)]
    return sum(bool(k) for k in kinds) >= 3


def _rx(word):
    return re.compile(r"(?<!\w)" + re.escape(_common.fold(word)) + r"(?!\w)")


COMPILED = [(topic, [_rx(w) for w in words]) for topic, words in TOPICS]


def item_hit(name, ti):
    """The topic this one browser action touches, or None."""
    if not isinstance(ti, dict):
        return None
    n = _common.short(name)
    if n in CODE_KEYS:
        return ("a password, credential or CAPTCHA (javascript)"
                if JS_RE.search(str(ti.get(CODE_KEYS[n]) or "")) else None)
    if n not in ACTION_TOOLS:
        return None
    parts = [str(ti.get(k) or "") for k in HINT_KEYS]
    typed = []
    if ACTION_TOOLS[n] and (n != "computer" or ti.get("action") == "type"):
        typed.append(str(ti.get(ACTION_TOOLS[n]) or ""))
    for f in ti.get("fields") or [] if isinstance(ti.get("fields"), list) else []:
        if isinstance(f, dict):
            parts += [str(f.get(k) or "") for k in HINT_KEYS]
            typed.append(str(f.get("value") or ""))
    text = _common.fold(" ".join(parts + typed))
    text = text + " " + text.replace("-", " ")
    for topic, rxs in COMPILED:
        if any(r.search(text) for r in rxs):
            return topic
    if any(looks_secret(v) for v in typed) and not SAFE_FIELD_RE.search(" ".join(parts)):
        return "a password (the typed value looks like one and the field is not named)"
    return None


def decide(payload):
    tool = payload.get("tool_name") or ""
    if not _common.is_browser(tool):
        return None
    ti = payload.get("tool_input") or {}
    items = [(it.get("name") or "", it.get("input") or {}) for it in (ti.get("actions") or [])
             if isinstance(it, dict)] if _common.short(tool) == "browser_batch" and isinstance(ti, dict) else [(tool, ti)]
    for name, item in items:
        topic = item_hit(name, item)
        if topic:
            return (f"this browser action touches {topic}. Agents never do that. Park the application and tell the "
                    "owner what is needed; the owner does this step himself.")
    return None


def main():
    payload = _common.read_payload(TAG, fail_closed=True)
    try:
        reason = decide(payload)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        raw = _common.fold(json.dumps(payload.get("tool_input") or {}, ensure_ascii=False))
        risky = any(r.search(raw) for _, rxs in COMPILED for r in rxs)
        reason = f"internal error ({type(exc).__name__}) on a call that names a protected step. Refused." if risky else None
    if reason:
        _common.deny(TAG, reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
