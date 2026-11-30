#!/usr/bin/env python3
"""
SLOP. Layer 1 of the harness, the deterministic half: does this text read as AI, or break a ban?

IT OWNS NO RULE THAT ANOTHER FILE ALREADY OWNS.
  02_ENGINE/voice_check.py   the voice bans (AI tells, self-deprecation) plus the owner's factual
                             bans from 01_PROFILE/facts.json. Imported and called.
  02_ENGINE/source_check.py  the availability date gate, when that file has date_findings().
                             Imported and called. When it is absent the result carries a WARN line
                             saying the date gate did not run, never a silent pass.
  rules/outreach.json        ONLY what outreach prose bans for messages: the REGISTER Avoid line,
                             exclamation and question marks, ALL CAPS, optional contractions, and
                             the flagged phrases and patterns.
A rule that belongs to CVs and letters as well goes into voice_check.py, never here.

check() returns (findings, warnings). A finding is (rule, detail); any finding means Rejected.
Warnings need a human eye and never reject on their own: voice_check's rhythm notes and every
flag_phrases / flag_regex entry.
Raises CannotRun on a setup fault, which is never a finding about the text.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
ENGINE = os.path.join(LEDGE, "02_ENGINE")

DOUBLED_PUNCT = re.compile(r"[!?]{2,}")   # !!, ??, ?!, !? : never, whatever the single-mark limits say


class CannotRun(Exception):
    """A setup fault. Never a finding about the text."""


def engine():
    """(voice_check module, source_check module or None)."""
    if ENGINE not in sys.path:
        sys.path.insert(0, ENGINE)
    try:
        import voice_check
    except SystemExit as exc:
        raise CannotRun(f"02_ENGINE/voice_check.py could not import (exit {exc.code})")
    except ImportError as exc:
        raise CannotRun(f"02_ENGINE/voice_check.py could not import: {exc}")
    source = None
    if os.path.isfile(os.path.join(ENGINE, "source_check.py")):
        try:
            import source_check
        except (SystemExit, ImportError) as exc:
            raise CannotRun(f"02_ENGINE/source_check.py could not import: {exc}")
        if hasattr(source_check, "date_findings"):
            source = source_check
    return voice_check, source


def _gratitude_only_paragraphs(text):
    """Flag (never block) a paragraph of 2+ sentences whose only content is thanks. A single
    thank-you sentence anywhere, including last, is allowed outright."""
    thanks_re = re.compile(r"\b(thank|thanks|grateful|appreciate)\b", re.I)
    out = []
    for para in re.split(r"\n\s*\n", text):
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", para.strip()) if s.strip()]
        if len(sentences) >= 2 and all(thanks_re.search(s) for s in sentences):
            out.append(para.strip()[:80])
    return out


def check(text, rules, today=None, purpose=None):
    voice, source = engine()
    findings, warnings = [], []

    ok, fails, warns = voice.check(text, kind="outreach")
    if ok is None:
        raise CannotRun(fails[0] if fails else "voice_check.py could not run")
    findings += [("VOICE_CHECK", f) for f in fails]
    warnings += warns

    low = text.lower()
    for phrase in rules["register_phrases"]:
        if re.search(r"\b" + re.escape(phrase) + r"\b", low):
            findings.append(("REGISTER", f"{phrase!r} is on the Avoid line of 10_PLAYBOOKS/outreach.md, REGISTER"))
    for word in rules.get("banned_contractions", {}).get("words", []):
        if re.search(r"\b" + re.escape(word) + r"\b", low):
            findings.append(("CONTRACTION", f"{word!r}: the owner writes this in full (rules/outreach.json)"))

    bangs, marks = text.count("!"), text.count("?")
    max_bangs = rules["limits"].get("max_exclamation_marks", 0)
    max_marks = rules["limits"].get("max_question_marks", 999)
    doubled = DOUBLED_PUNCT.search(text)
    if doubled:
        findings.append(("REGISTER", f"doubled punctuation {doubled.group(0)!r}: never, whatever the single-mark limits"))
    elif bangs > max_bangs:
        findings.append(("REGISTER", f"{bangs} exclamation marks, at most {max_bangs} per message"))
    if marks > max_marks and not doubled:
        findings.append(("REGISTER", f"{marks} question marks, at most {max_marks} per message"))

    for word in sorted(set(re.findall(r"\b[A-Z]{4,}\b", text)) - set(rules["all_caps_allow"])):
        findings.append(("REGISTER", f"ALL CAPS word {word!r}. human-voice.md: no ALL CAPS"))

    for group, spec in rules.get("flag_phrases", {}).items():
        for phrase in spec["words"]:
            if phrase in low:
                warnings.append(f"FLAG ({group}): {phrase!r}. {spec['why']}")
    for name, spec in rules.get("flag_regex", {}).items():
        if spec.get("purposes") and purpose not in spec["purposes"]:
            continue
        scope = text
        if name == "found_you_opening":
            sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
            scope = sentences[0] if sentences else ""
        for pattern in spec["patterns"]:
            m = re.search(pattern, scope, re.I)
            if m:
                warnings.append(f"FLAG ({name}): {m.group(0)!r}. {spec['why']}")
                break

    gratitude = _gratitude_only_paragraphs(text)
    if gratitude:
        warnings.append(f"FLAG (gratitude_only_paragraph): {len(gratitude)} paragraph(s) whose only content is "
                        f"thanks, e.g. {gratitude[0]!r}")

    if source is None:
        warnings.append("DATE GATE NOT RUN: 02_ENGINE/source_check.py with date_findings() is not in this Ledge, "
                        "so availability dates in this text were not checked. Read them yourself.")
    else:
        for _where, why, _snippet in source.date_findings("body", text, today=today):
            findings.append(("DATE", why))
    return findings, warnings
