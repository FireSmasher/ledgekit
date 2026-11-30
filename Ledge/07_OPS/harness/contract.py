#!/usr/bin/env python3
"""
CONTRACT. Layer 2 of the harness: an outreach draft matches its schema, or it is not done.

WHY THIS EXISTS
  TRACE's rules for a message live as prose: never guess a name, never guess an email address,
  never draft from a name alone, one hook and never two, the exact greeting and sign-off. Prose is
  advice to a model under pressure to finish. This file makes "done" a shape the draft either has
  or does not.

TWO PASSES, IN ORDER
  SCHEMA    schemas/outreach_draft.v1.json, through the small validator below. Stdlib only: a gate
            whose dependency can be missing is a gate that can silently skip. The validator REFUSES
            any keyword it does not implement, so a schema edit can never add a rule that quietly
            does nothing.
  SEMANTIC  what JSON Schema cannot say: greeting and sign-off per channel, length per channel, the
            hook declared against the hook used, a sourced email, profile files that exist.
            Runs only when the schema passed, because it assumes the shape.
  Placeholder values ("TBD", "unknown", "[First name]") are rejected in both cases.

A finding is (rule, detail). Rule ids are stable, because failure records match on them.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
SCHEMA_PATH = os.path.join(HERE, "schemas", "outreach_draft.v1.json")
RULES_PATH = os.path.join(HERE, "rules", "outreach.json")

SUPPORTED = {"$schema", "$id", "title", "description", "type", "required", "properties",
             "additionalProperties", "enum", "const", "minLength", "maxLength", "pattern",
             "minimum", "maximum", "items", "minItems", "maxItems", "allOf", "if", "then", "else"}
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}
TEMPLATE_RE = re.compile(r"\[(first name|name|surname|company|role|title)\]|\{\{[^}]*\}\}|<(first name|name|company)>", re.I)

# Cold first contact by email or InMail carries one disclosure line below the sign-off: where the
# address was found, and an offer to delete it. "Cold" is DERIVED from fields the harness already
# grounds, never a box TRACE can tick for itself. LinkedIn is a platform the recipient is already
# visible on, not an address the owner found and holds.
SOURCE_LINE_CHANNELS = {"email", "inmail"}
WARM_PURPOSES = {"live_thread_reply", "interview_thank_you", "rejection_thank_you"}
WARM_HOW_FOUND = {"gmail_thread"}
WARM_EMAIL_SOURCE = {"inbox_signature"}
SOURCE_LINE_RE = re.compile(
    r"I found your address on .{2,80}\. If you would rather not hear from me, reply and I will delete it\.",
    re.I)


def is_cold_first_contact(d):
    rec = d["recipient"]
    return (d["channel"] in SOURCE_LINE_CHANNELS and d["purpose"] not in WARM_PURPOSES
            and rec.get("how_found") not in WARM_HOW_FOUND and rec.get("email_source") not in WARM_EMAIL_SOURCE)


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def owner_name():
    """The name the sign-off carries, from 01_PROFILE/facts.json. ValueError when it is not there."""
    try:
        ident = ledgecfg.facts().get("identity") or {}
    except FileNotFoundError as exc:
        raise ValueError(str(exc)) from None
    name = str(ident.get("cv_name") or ident.get("full_legal_name") or "").strip()
    if not name:
        raise ValueError("01_PROFILE/facts.json has no identity.cv_name, so the sign-off cannot be checked")
    return name


def _is_type(value, name):
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[name])


def validate(value, schema, path="$"):
    """Error strings for value against schema. Raises ValueError on an unsupported keyword."""
    unknown = set(schema) - SUPPORTED
    if unknown:
        raise ValueError(f"schema at {path} uses keywords this validator does not implement: {sorted(unknown)}")
    errs = []
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_is_type(value, n) for n in names):
            return [f"{path}: expected {' or '.join(names)}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: must be {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than {schema['minLength']} characters")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errs.append(f"{path}: longer than {schema['maxLength']} characters")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if _is_type(value, "number"):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: above {schema['maximum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errs += validate(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errs.append(f"{path}: missing required field {key!r}")
        props = schema.get("properties", {})
        for key, item in value.items():
            if key in props:
                errs += validate(item, props[key], f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: field {key!r} is not in the contract")
    for sub in schema.get("allOf", []):
        errs += validate(value, sub, path)
    if "if" in schema:
        branch = "else" if validate(value, schema["if"], path) else "then"
        if branch in schema:
            errs += validate(value, schema[branch], path)
    return errs


def placeholder_findings(obj, rules, path="$"):
    out = []
    if isinstance(obj, str):
        if obj.strip().lower() in rules["placeholders"] or TEMPLATE_RE.search(obj):
            out.append(("PLACEHOLDER", f"{path} holds a placeholder, {obj.strip()[:40]!r}. "
                                       "A required field filled with junk is a missing field"))
    elif isinstance(obj, dict):
        for key, item in obj.items():
            out += placeholder_findings(item, rules, f"{path}.{key}")
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            out += placeholder_findings(item, rules, f"{path}[{i}]")
    return out


def semantic(d, rules):
    out, warn = [], []
    channel, body, rec = d["channel"], d.get("body"), d["recipient"]

    if rec["email"] is not None and not (rec["email_source"] and rec["email_evidence_ref"]):
        out.append(("EMAIL_SOURCE", "an email address needs email_source and email_evidence_ref. Never guess one: "
                                    "company site, imprint, or a signature already in the owner's inbox"))
    if channel == "email" and rec["email"] is None:
        out.append(("EMAIL_SOURCE", "channel is email but recipient.email is null"))

    for item in d["profile_facts_used"]:
        if not os.path.isfile(os.path.join(LEDGE, item["profile_file"])):
            out.append(("PROFILE_REF", f"{item['profile_file']!r} does not exist. Every claim about the owner "
                                       "comes from 01_PROFILE/"))

    hooks = rules.get("hooks", {})
    if d["hook"] != "none" and d["hook"] not in hooks:
        out.append(("HOOK_UNKNOWN", f"hook {d['hook']!r} is not in rules/outreach.json hooks {sorted(hooks)}"))

    if not isinstance(body, str) or not body.strip():
        return out, warn

    low = body.lower()
    present = sorted(h for h, markers in hooks.items() if any(re.search(m, low) for m in markers))
    if len(present) > 1:
        out.append(("HOOK_STACKED", f"hooks {present} in one message. Pick ONE, never stack them"))
    elif present and present[0] != d["hook"]:
        out.append(("HOOK_UNDECLARED", f"the body uses the {present[0]} hook but the draft declares {d['hook']!r}"))
    if d["hook"] != "none" and d["hook"] in hooks and d["hook"] not in present:
        out.append(("HOOK_MISSING", f"the draft declares the {d['hook']} hook and the body does not use it"))

    lines = body.split("\n")
    core = body
    greeting = rules["greetings"].get(channel)
    if greeting:
        name = rec["name"]
        verified = bool(rec["name_verified"] and name)
        if verified:
            parts = name.split()
            allowed = sorted({form.format(name=n) for form in greeting["named"] for n in (parts[0], parts[-1])})
        else:
            allowed = list(greeting["unnamed"])
        if greeting["own_line"]:
            seen, ok = lines[0].strip(), lines[0].strip() in allowed
        else:
            seen = body.split("\n")[0][:40]
            ok = any(body == a or body.startswith(a + " ") or body.startswith(a + "\n") for a in allowed)
            # "Hi," is a prefix of "Hi, Mara," so an unverified name could slip through.
            if ok and not verified and re.match(r"^\w+,?\s+[^\s,]+,", body):
                ok = False
        if not ok:
            out.append(("GREETING", f"{channel} opens with {seen!r}, expected one of {allowed}. "
                                    "Use the unnamed form when no name is verified. Never guess a name"))
        elif greeting["own_line"]:
            if len(lines) < 2 or lines[1].strip():
                out.append(("GREETING", "the greeting line is followed by one blank line"))
            core = "\n".join(lines[1:])
    cold = is_cold_first_contact(d)
    need_line = bool((rules.get("source_line") or {}).get("required", True))
    if channel in rules["signoff_channels"]:
        tail = body.rstrip()
        sig = rules["signoff"].format(owner_name=owner_name())
        after_signoff = None
        if tail.endswith(sig):
            after_signoff = ""
        else:
            m = re.search(re.escape(sig) + r"\n\n(.+)\Z", tail, re.S)
            if m:
                after_signoff = m.group(1)
        if after_signoff is None:
            out.append(("SIGNOFF", f"must end exactly with {sig!r}, no blank line inside it, nothing after "
                                   "(except the source line on cold first contact, its own paragraph below)"))
        else:
            trimmed = len(sig) + (len(after_signoff) + 2 if after_signoff else 0)
            core = core.rstrip()[:-trimmed] if trimmed else core.rstrip()
            has_line = bool(SOURCE_LINE_RE.fullmatch(after_signoff.strip()))
            if cold and need_line and not has_line:
                out.append(("SOURCE_LINE", "cold first contact (the recipient never gave the owner this address) "
                                           "needs one paragraph below the sign-off: 'I found your address on "
                                           "[source]. If you would rather not hear from me, reply and I will "
                                           "delete it.' Not counted toward the word limit"))
            elif not (cold and need_line) and after_signoff.strip():
                if has_line:
                    warn.append("SOURCE_LINE: the source line is present but this message is not cold first "
                                "contact (warm purpose, or the address came from a live thread). Drop it")
                else:
                    out.append(("SIGNOFF", "text after the sign-off that is not the source line. "
                                           "Nothing follows the sign-off outside cold first contact"))

    limit = rules["limits"].get(channel, {})
    if "max_chars" in limit and len(body) > limit["max_chars"]:
        out.append(("LENGTH", f"{len(body)} characters, the {channel} limit is {limit['max_chars']}"))
    if "max_words" in limit and len(core.split()) > limit["max_words"]:
        # A drafting target, never a block: real people's own good emails go over it.
        warn.append(f"LENGTH: {len(core.split())} words between greeting and sign-off, the {channel} target is "
                    f"{limit['max_words']} (flag only, does not block)")

    subject = d["subject"]
    if channel in rules["subject_channels"]:
        if not subject or not subject.strip():
            out.append(("SUBJECT", f"{channel} needs a subject: a short noun phrase naming the specific thing"))
        else:
            s = subject.strip()
            if not 2 <= len(s.split()) <= 10 or s[-1] in ".?!" or s.lower() in rules["subject_generic"]:
                out.append(("SUBJECT", f"{s!r} is not a short noun phrase naming the specific thing"))
    elif subject is not None:
        out.append(("SUBJECT", f"only {rules['subject_channels']} carry a subject; {channel} must have null"))
    return out, warn


def check(draft, schema=None, rules=None):
    """(findings, warnings) for one draft. Empty findings means the contract is met.
    Raises ValueError on a setup fault (unsupported schema keyword, no owner name)."""
    schema = schema if schema is not None else load_json(SCHEMA_PATH)
    rules = rules if rules is not None else load_json(RULES_PATH)
    if not isinstance(draft, dict):
        return [("SCHEMA", "the draft is not a JSON object")], []
    errs = validate(draft, schema)
    out = [("SCHEMA", e) for e in errs] + placeholder_findings(draft, rules)
    if errs:
        return out, []
    sem_out, sem_warn = semantic(draft, rules)
    return out + sem_out, sem_warn
