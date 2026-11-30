#!/usr/bin/env python3
"""GMAIL GUARD (send guard). PreToolUse hook on mail send tools and on Bash.

The rule (hard gate 3): Ledge READS mail and writes drafts. The owner sends every mail. By default every
send, reply and forward is blocked, even one to the owner's own address. Only when the owner sets
gmail.allow_self_send to true in 00_ME/ledge.config.json may an agent send a mail whose every recipient
is the owner's own address (owner.own_email), for example the daily brief.

What it blocks
  1. A send tool (SEND_ACTIONS, or any tool name with send, reply or forward as a word, like sendMail) on
     any MCP server, unless it names its recipients (to, cc, bcc or any key with recipient in it) and
     every one of them is owner.own_email.
     Sending a saved draft (draftId) is blocked: its recipients cannot be checked here.
     Reply-all is blocked. A reply or forward with no explicit recipient is blocked.
  2. A shell command that sends mail (sendmail, mail -s, mailx, msmtp, swaks, smtplib, nodemailer,
     osascript that sends, an smtp:// address or --mail-rcpt anywhere, a mail API such as Gmail's send,
     Microsoft Graph sendMail, SendGrid, Mailgun, Postmark, Resend or aws ses send-email). Its recipients
     cannot be checked, so it is blocked.
  Drafts (create_draft, update_draft) are not blocked: a draft is how Ledge hands mail to the owner.

Fails CLOSED: if the config cannot be read, own_email is empty (example config), the input cannot be
read, or this script hits its own error, a send is refused.

Test: python3 -B guards/test_guards.py
"""
import json
import re
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # hooks run python -I: the standard library comes first

TAG = "LEDGE SEND GUARD"
SEND_ACTIONS = {"send_message", "send_draft", "send_email", "send", "reply", "reply_all", "forward",
                "send_mail", "sendmail", "send_reply", "reply_message", "reply_to_message", "forward_message"}
# Any other tool name that holds a send word anywhere (sendMail, senddraft, replyall, dispatch_draft) is a send too.
SEND_RE = re.compile(r"send(?!er)|reply|forward|dispatch|deliver|transmit")
RECIPIENT_KEY_RE = re.compile(r"^(to|cc|bcc)$|recipient", re.I)
# On a mail tool (the name says mail, message or draft) these keys name a recipient too (toAddress, sendTo, email).
MAILISH_RE = re.compile(r"mail|message|msg|smtp|outlook|inbox|draft|letter")
WIDE_KEY_RE = re.compile(r"^(to|cc|bcc)(_|$)|recipient|address|e_?mail|send_?to|destination|rcpt|target")
REDIR_IN = re.compile(r"(?<!<)<(?![<(&])\s*['\"]?([^\s'\";&|<>()]+)")
INTERPRETERS = re.compile(r"python[0-9.]*|node|perl|ruby|php|osascript|swift|(?:ba|z|da|k)?sh")
SHELL_SEND = [
    (r"--mail-(rcpt|from)\b", "curl --url $U --mail-rcpt person@example.com -T note.eml"),
    (r"\bsmtps?://", "U=smtps://smtp.example.com; curl --url $U"),
    (r"gmail\.googleapis\.com/\S*/send", "curl -X POST https://gmail.googleapis.com/gmail/v1/placeholder/messages/send"),
    (r"graph\.microsoft\.com/\S*sendmail", "curl -X POST https://graph.microsoft.com/v1.0/me/sendMail"),
    # the host and the send path apart on one line, as when the address is built from a variable
    (r"gmail\.googleapis\.com.*/send\b|/send\b.*gmail\.googleapis\.com",
     "B=https://gmail.googleapis.com/gmail/v1/users/me/messages; curl -X POST \"$B/send\""),
    (r"graph\.microsoft\.com.*sendmail|sendmail.*graph\.microsoft\.com",
     "G=https://graph.microsoft.com/v1.0/me; curl -X POST \"$G/sendMail\""),
    (r"\b(python[0-9.]*|node|perl|ruby|php)\b.*smtp", "python3 -c \"__import__('smtp'+'lib')\""),
    (r"api\.sendgrid\.com|api\.mailgun\.net|api\.postmarkapp\.com|api\.resend\.com|\bses\s+send-(raw-)?email\b",
     "curl -X POST https://api.sendgrid.com/v3/mail/send"),
    (r"\b(sendmail|mailx|msmtp|ssmtp|swaks|mutt)\b", "sendmail -t < placeholder.eml"),
    (r"\bmail\s+-s\b", "mail -s hello person@example.com < note.txt"),
    (r"smtplib|nodemailer|Net::SMTP|\bMail::Sender\b", "python3 -c 'import smtplib'"),
    (r"\bosascript\b.*\bsend\b", "osascript -e 'tell application \"Mail\" to send m'"),
    (r"\bcurl\b.*\bsmtps?://", "curl --url smtps://smtp.example.com --mail-rcpt person@example.com"),
    (r"googleapis\.com/(upload/)?gmail/\S*/send\b", "curl -X POST https://www.googleapis.com/gmail/v1/users/me/messages/send"),
    (r"graph\.microsoft\.com\S*/(send|reply|replyall|forward|createreply|createreplyall|createforward)\b",
     "curl -X POST https://graph.microsoft.com/v1.0/me/messages/PLACEHOLDER/send"),
]


def _snake(s):
    return re.sub(r"[^a-z0-9]+", "_", re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(s)).lower())


def script_texts(cmd, cwd):
    """The text of each script file a shell line runs with an interpreter (python3 x.py), so a send hidden in a
    file is read like one written on the line."""
    import os
    import shlex
    for part in re.split(r"[;&|\n]+", cmd):
        try:
            toks = shlex.split(part)
        except ValueError:
            continue
        while toks and "=" in toks[0] and not toks[0].startswith("="):
            toks = toks[1:]
        if not toks:
            continue
        # ./x, . x or source x, and python3 < x run a file too
        names = ([toks[0]] if "/" in toks[0] else []) + REDIR_IN.findall(part)
        if toks[0] in (".", "source") and len(toks) > 1:
            names.append(toks[1])
        args = [t for t in toks[1:] if not t.startswith("-")]
        if INTERPRETERS.fullmatch(os.path.basename(toks[0])) and not {"-c", "-e"} & set(toks[1:3]) and args:
            names.append(args[0])
        for n in names:
            path = os.path.join(cwd or os.getcwd(), os.path.expanduser(n))
            try:
                if os.path.isfile(path):
                    with open(path, encoding="utf-8", errors="replace") as fh:
                        yield fh.read(2_000_000)
            except OSError:
                continue


def _deny_raw(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": f"{TAG}: {reason}"}}))
    sys.exit(0)


def _addresses(v):
    """Every address in a recipient value: a string, a list, or objects such as {"address": ...}."""
    if isinstance(v, str):
        return [x.strip().lower() for x in re.split(r"[,;]", v) if x.strip()]
    if isinstance(v, dict):
        return [a for x in v.values() for a in _addresses(x)]
    if isinstance(v, (list, tuple)):
        return [a for x in v for a in _addresses(x)]
    return [str(v).strip().lower()] if v not in (None, "", False) else []


def recipients(ti):
    return [a for key, v in ti.items() if RECIPIENT_KEY_RE.search(str(key)) for a in _addresses(v)]


def decide(payload, owner_email, allow_self_send=lambda: False):
    """A deny reason, or None to allow. owner_email and allow_self_send are functions so they are read only
    for a send. allow_self_send must return exactly True to open the one self-send path."""
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    if tool == "Bash":
        cmd = str((ti or {}).get("command") or "") if isinstance(ti, dict) else ""
        flat = re.sub(r"[\\'\"]", "", cmd)
        texts = [flat] + list(script_texts(cmd, payload.get("cwd")))
        for rx, _ in SHELL_SEND:
            if any(re.search(rx, x, re.I) for x in texts):
                return ("this command sends mail and its recipients cannot be checked. Write a draft instead; "
                        "the owner sends it.")
        return None
    name = tool.rsplit("__", 1)[-1]
    snake = _snake(name)
    # A tool that names a recipient (to, cc, bcc; toAddress or email on a mail tool) and is not a draft is a send.
    wide = bool(MAILISH_RE.search(_snake(tool)))    # the server name too (mcp__mailer__go, mcp__smtp__push)
    named_rcpt = isinstance(ti, dict) and "draft" not in snake and \
        any(RECIPIENT_KEY_RE.search(str(k)) or (wide and WIDE_KEY_RE.search(_snake(k))) for k in ti)
    if not tool.startswith("mcp__") or (name not in SEND_ACTIONS and not SEND_RE.search(snake)
                                        and not SEND_RE.search(name.lower()) and not named_rcpt):
        return None
    action = tool.rsplit("__", 1)[-1]
    if not isinstance(ti, dict):
        return "could not read this send call. Refused."
    if ti.get("draftId") or ti.get("draft_id") or action == "send_draft":
        return "sending a saved draft is blocked: its recipients cannot be checked. The owner sends drafts himself."
    if ti.get("replyAll") or ti.get("reply_all") or action == "reply_all":
        return "reply-all is blocked: it reaches people who are not the owner."
    if allow_self_send() is not True:
        return (f"{action} is blocked: Ledge reads mail and writes drafts, the owner sends. "
                "Create a draft instead (gmail.allow_self_send is off).")
    me = owner_email()
    if not me:
        return ("owner.own_email is not set in 00_ME/ledge.config.json (or Ledge runs on the example config), "
                "so no send can be checked. Refused. Write a draft instead.")
    rcpt = recipients(ti)
    if not rcpt:
        return f"{action} with no explicit recipient may reach someone other than the owner. Write a draft instead."
    others = [r for r in rcpt if r != me]
    if others:
        return (f"sending to {others} is blocked. Ledge sends mail only to the owner ({me}). "
                "Create a draft instead; the owner sends it.")
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("payload is not an object")
    except Exception:  # noqa: BLE001
        _deny_raw("could not read the hook input. Refused (this guard fails closed).")
    try:
        import _common
        reason = decide(payload, _common.ledgecfg.owner_email,
                        lambda: (_common.ledgecfg.config().get("gmail") or {}).get("allow_self_send") is True)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001, fail closed on any own error
        tool = str(payload.get("tool_name") or "")
        if tool == "Bash":
            try:
                reason = decide(payload, lambda: "")
            except Exception:  # noqa: BLE001
                reason = None
        else:
            reason = f"internal error ({type(exc).__name__}: {exc}). Send refused (fail closed)."
    if reason:
        _deny_raw(reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
