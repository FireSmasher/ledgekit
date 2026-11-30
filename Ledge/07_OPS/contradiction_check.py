#!/usr/bin/env python3
"""
CONTRADICTION CHECK. Finds stale copies of rules that have since changed.

WHY THIS EXISTS
  "A pointer is correct; a copy is a future contradiction." In real use that doctrine was broken
  five times in one day, and every case was found by a cold-start subagent or by the owner, never by
  a human review, because every reviewer already knew the current answer:

    1. The profile still said "discard any posting written in language X" hours after that rule was
       reversed, and the profile is named in the precedence clause, so it outranked the fix.
    2. An agent prompt still told the builder to edit a dict that had been split into one file per
       application that morning.
    3. Two files still said "there is no photo" after one was added and recorded.
    4. A start date was corrected in one row of one table, and six other files (and a ban list that
       now BANNED the right date) kept the wrong one.
    5. The base CV summary carried a self-deprecating line that voice_check catches. Nobody had ever
       run the checker against the summary.

  A RULE DID NOT PREVENT THIS. Only a script can, because a script cannot know the current answer
  and skim past the old one. It costs zero context: it is run, not read.

  **WHEN A RULE CHANGES, ADD ITS OLD WORDING TO `STALE` BELOW, IN THE SAME EDIT.**
  That is the whole discipline. The list starts with rules that are true for every Ledge (the hard
  gates). Your own reversed rules go under "THE OWNER'S OWN" as you make them.

USAGE
  python3 07_OPS/contradiction_check.py            scan
  python3 07_OPS/contradiction_check.py --self-test

EXIT CODES
  0  no contradiction found
  1  a stale copy exists
  2  cannot run. A setup fault, NEVER a finding.

WHAT IT CANNOT DO
  **It finds a RULE STATED TWICE IN DIFFERENT WORDS. It cannot find two files asserting opposite
  things in language that shares no text.** In real use it printed "No contradiction found" while a
  cold-start test found six live contradictions in the files it scans (a schedule table in the
  present tense above "nothing runs on its own", "an agent cannot log in" against an answer bank
  saying it can, and so on). None was a repeated string, so none was ever in scope.

  **THE THING THAT CATCHES SEMANTIC CONTRADICTIONS IS A COLD-START TEST**: a subagent given nothing
  but "You are Ledge", asked what it believes and to cite file:line for every claim. A session cannot
  audit its own assumptions, because it made them. Run one before any handoff. Neither check
  replaces the other.
"""
import glob
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())
SKIP_DIRS = {"_to_delete", "_archive", "03_SOURCES", "05_OUTPUT", ".git",
             "__pycache__", "04_RECORD", "09_LEARNING"}
# A CHECKER MUST QUOTE WHAT IT BANS. Its self-test fixtures are the banned strings verbatim, on
# purpose, and reporting them is noise that trains everyone to ignore this script. Any file added
# here must be a checker whose job is to hold the bad text.
SKIP_FILES = {"contradiction_check.py", "source_check.py", "voice_check.py"}
EXT = (".md", ".py", ".json")
# Dated nightly and monthly reports are history, skipped for the same reason as 04_RECORD.
_HISTORY_REPORT = re.compile(r"^WARDEN-(NIGHTLY|MONTHLY)-[^/]*\.md$")
# A logged outreach row ending "Sent by the owner" records words that were really sent. A sent
# record is never reworded.
_SENT_RECORD = re.compile(r"\bSent by the owner\b", re.I)

# 04_RECORD and _archive are skipped ON PURPOSE. They record what was actually sent and what was
# once believed. Rewriting them to match today's rules destroys the only evidence of what an
# employer received.

# ---------------------------------------------------------------- STALE PHRASES
# (pattern, why, owner file) or (pattern, why, owner file, STRICT).
# A STRICT rule ignores the exemption words. Use it ONLY for a pattern precise enough that a match
# is a finding on its own.
STALE = [
    # ---- true for every Ledge: the hard gates (00_ME/RULES.md) ----
    (r"(agent|Ledge|HANDS)\s+(can|may|is allowed to|will)\s+(create (an |a new )?account|sign up for an account"
     r"|type (in )?(a |the )?password|solve (a |the )?captcha)",
     "HARD GATES 1 and 2: an agent never solves a CAPTCHA, never creates an account and never types a password. "
     "It PARKS the application (07_OPS/parked.py) and tells the owner.",
     "00_ME/RULES.md, the hard gates"),
    (r"submit_mode\s+(starts|defaults|begins)\s+(as\s+|at\s+|to\s+)?[\"'`]?submit\b",
     "HARD GATE 11: submit_mode starts as \"park\". Only the owner flips it, and only after the supervised ramp.",
     "00_ME/CONFIG.md"),
    (r"(send|email|mail)\s+(it|the (message|email|letter))\s+(straight |directly )?to the (recruiter|hiring manager|employer)",
     "HARD GATE 3: email to anyone but the owner's own address is a DRAFT only. The guard blocks the send.",
     "00_ME/RULES.md, the hard gates"),
    (r"\b(edit|adjust|add to|update)[^.\n]{0,30}\bTAILORING\b(?![^\n]{0,40}(dict was split|lazy loader))",
     "One file per application: 02_ENGINE/entries/<slug>.json. There is no TAILORING dict to edit.",
     "02_ENGINE/tailoring.py"),
    # ---- THE OWNER'S OWN: add each reversed rule here in the same edit that reverses it ----
    # EXAMPLE (keep it commented): the owner moved the earliest start date from March to June.
    # (r"start(ing)? (full time )?(from|on) 1 March 2031",
    #  "EXAMPLE: the earliest start is 1 June 2031, ruled by the owner on <date>.",
    #  "01_PROFILE/ANSWER BANK.md, availability"),
]

# ------------------------------------------------- THE ONE EXEMPTION, DEFINED ONCE
# A line that names the old rule in order to forbid it, record a reversal or mark it reference only
# is not a stale copy. The exemption is `never write`, `never use` and so on, NOT a bare `never`:
# "never" alone would exempt "you will never need to ask, the agent can create an account".
_EXEMPT = re.compile(
    r"revers|supersed|no longer|was wrong|is wrong|previously (read|said)|"
    r"never (write|say|use|restore|claim|put|offer|enter|produce|build|appear|solves?|creates?|types?|sends?)|"
    r"\bmust not\b|do not (use|restore|reopen|write|claim)|\bbanned\b|\bstale\b|"
    r"\bdead\b|\bforbidden\b|breaks the|reference only|~~|"
    r"backwards|inverted|this (row|line|file|entry) (read|said)|it said|was found|"
    r"resolved \d{1,2} \w+ 20\d\d|\bRESOLVED\b|\bCLOSED\b|\bremoved\b|\bdeleted\b|\bcannot\b", re.I)


def is_exempt(line):
    """True when this line names the old rule in order to forbid or record it."""
    return bool(_EXEMPT.search(line))


# A "do NOT claim" / BANNED list item may wrap over several lines; the label sits above the match.
_LIST_BLOCK_WORD = re.compile(r"\bdo\s+not\s+claim\b|\bbanned\b", re.I)
_FIELD_LABEL = re.compile(r"^\s{0,6}\S[^\n:]{0,30}:\s")
_BLOCK_SCAN_CAP = 12


def in_banned_list_block(lines, n):
    """True when 1-indexed line n is a 'do NOT claim' / BANNED list item: its own field label, or a
    continuation line wrapped from one."""
    for back in range(_BLOCK_SCAN_CAP + 1):
        i = n - 1 - back
        if i < 0:
            return False
        line = lines[i]
        if back and not line.strip():
            return False
        if _LIST_BLOCK_WORD.search(line):
            return True
        if back and _FIELD_LABEL.match(line):
            return False   # a DIFFERENT field's label: not this block
    return False


# ------------------------------------------------------------------ LIVE CHECKS
# Assertions checked against the filesystem, so they cannot go stale on their own.
def live_checks():
    out = []
    photo_dir = os.path.join(LEDGE, "01_PROFILE", "photo")
    has_photo = os.path.isdir(photo_dir) and any(
        f.lower().endswith((".jpg", ".jpeg", ".png")) for f in os.listdir(photo_dir))
    entries = os.path.join(LEDGE, "02_ENGINE", "entries")
    entry_files = [f for f in os.listdir(entries) if f.endswith(".json")] if os.path.isdir(entries) else []
    n_entries = len(entry_files)
    for fn in entry_files:
        try:
            json.load(io.open(os.path.join(entries, fn), encoding="utf-8"))
        except ValueError as exc:
            out.append((f"02_ENGINE/entries/{fn}", f"is not valid JSON: {exc}"))

    # THE HANDOFF ARTEFACTS. A pipeline handing off through files on disk is the design, so a
    # handoff folder that has NEVER been written to is the chain being broken, and it is invisible
    # unless something says so. Checked only once the owner has applied at least once
    # (04_RECORD/LEDGER.tsv has a row), so a fresh install is not accused of anything.
    ledger = os.path.join(LEDGE, "04_RECORD", "LEDGER.tsv")
    try:
        with io.open(ledger, encoding="utf-8") as fh:
            applied = sum(1 for ln in fh if ln.strip() and not ln.lstrip().startswith("#")) > 1   # header + a row
    except OSError:
        applied = False
    if applied:
        for label, pattern, owner in (
            ("SCOUT survivors", "06_RESEARCH/survivors-*.json", "08_AGENTS/SCOUT/PROMPT.md"),
            ("LENS cards", "06_RESEARCH/companies/*.md", "08_AGENTS/LENS/PROMPT.md"),
        ):
            hits = [f for f in glob.glob(os.path.join(LEDGE, pattern)) if os.path.basename(f) != "README.md"]
            if not hits:
                out.append((owner, "%s: NOTHING HAS EVER BEEN WRITTEN to %s, although LEDGER.tsv holds "
                                   "applications. That handoff is a message inside one run, not a file, so "
                                   "nothing survives it." % (label, pattern)))

    for path, text in walk():
        rel = os.path.relpath(path, LEDGE)
        # "no photo" as a STYLE RULE ("this country: no photo") is correct and common. Only a claim
        # that no photo EXISTS contradicts the folder.
        if has_photo:
            for ln in text.splitlines():
                if re.search(r"no photo (on file|in Ledge|exists|is stored|anywhere)|"
                             r"photo[^.\n]{0,20}(does not exist|none exists|not on file)|"
                             r"NONE ON FILE", ln, re.I) and not is_exempt(ln):
                    out.append((rel, f"claims there is no photo, but 01_PROFILE/photo/ contains one: "
                                     f"{ln.strip()[:70]}"))
                    break
        m = re.search(r"(\d+)\s+per-company entries", text)
        if m and int(m.group(1)) != n_entries:
            out.append((rel, f"states {m.group(1)} entries; the engine has {n_entries}"))
    return out


def walk():
    for root, dirs, files in os.walk(LEDGE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in files:
            if fn.endswith(EXT) and fn not in SKIP_FILES and not _HISTORY_REPORT.match(fn) and ".bak" not in fn:
                p = os.path.join(root, fn)
                try:
                    yield p, io.open(p, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue


# --------------------------------------------------------- PER-RULE PATH SCOPE
# A rule listed here fires ONLY in files whose Ledge-relative path starts with one of its LIVE
# prefixes and not with one of its RECORD prefixes. Use it when records of what was said or sent
# must keep an old value. Inside its scope the rule runs exactly as every other rule does.
# EXAMPLE: RULE_SCOPE = {MY_PATTERN: (("00_ME/", "01_PROFILE/"), ("01_PROFILE/CONFLICTS.md",))}
RULE_SCOPE = {}


def rule_applies(pat, rel, scope_map=None):
    """True when rule pat may fire in the file at Ledge-relative path rel."""
    scope = (RULE_SCOPE if scope_map is None else scope_map).get(pat)
    if scope is None:
        return True
    live, records = scope
    rel = rel.replace(os.sep, "/")
    return rel.startswith(live) and not rel.startswith(records)


def rules():
    return [(t[0], t[1], t[2], t[3] if len(t) > 3 else False) for t in STALE]


# The exemption window stops at a list item boundary: an exempting word in the NEIGHBOUR bullet
# must not silence a match in this one.
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")


def exemption_window(lines, n):
    """The text whose exempting words may silence a match on 1-indexed line n."""
    i = n - 1
    lo = max(0, i - 2)
    start = i
    while start > lo and not _BULLET.match(lines[start]):
        start -= 1
    hi = i + 1
    if hi >= len(lines) or _BULLET.match(lines[hi]):
        hi = i
    return "\n".join(lines[start:hi + 1])


def scan():
    hits, seen = [], set()
    for path, text in walk():
        rel = os.path.relpath(path, LEDGE)
        lines = text.splitlines()
        for pat, why, owner, strict in rules():
            if not rule_applies(pat, rel):
                continue
            for m in re.finditer(pat, text, re.I):
                n = text[:m.start()].count("\n") + 1
                if n > len(lines):
                    continue
                # The window, not the single line: a sentence wrapped over two lines keeps its
                # exempting word, and a match in a bullet is judged by that bullet only.
                full = exemption_window(lines, n)
                if not strict and (is_exempt(full) or in_banned_list_block(lines, n)):
                    continue
                if _SENT_RECORD.search(lines[n - 1]):
                    continue
                key = (rel, n)
                if key in seen:          # two patterns matching one line is one finding
                    continue
                seen.add(key)
                hits.append((rel, n, why, owner, lines[n - 1].strip()[:88]))
    return hits


# ------------------------------------------------------------------ SELF TEST
# The hard half is the NEGATIVE cases. A checker that fires on the file recording a reversal is a
# checker nobody will keep running.
SELF_TEST = [
    ("the account gate restated", "If the portal asks, the agent can create an account for you.", True),
    ("the CAPTCHA gate restated", "When a CAPTCHA appears, HANDS will solve the captcha and go on.", True),
    ("submit mode restated", "submit_mode starts as \"submit\" so nothing waits.", True),
    ("the direct send", "Then send the email directly to the recruiter.", True),
    ("the split dict", "Edit the TAILORING entry for the company.", True),
    ("recording the reversal", "This reverses a rule that read: the agent can create an account.", False),
    ("naming a gate to forbid it", "The agent never creates an account: the agent can create an account is banned.", False),
    ("the gate stated plainly", "An agent cannot create an account or solve a CAPTCHA.", False),
    ("marking a reference", "Old flow, reference only: send the email directly to the recruiter.", False),
]


def self_test():
    print("SELF TEST. A checker that cannot fail has not earned trust.\n")
    print("The hard half is the NEGATIVE cases: a file RECORDING a reversal, NAMING a ban in order to")
    print("forbid it, or marking something reference only, must NOT be reported as a stale copy. The")
    print("exemption regex is shared with the live scan, so these cases test the code that runs.\n")
    bad = 0
    for name, text, should_hit in SELF_TEST:
        hit = any(re.search(pat, text, re.I) and (strict or not is_exempt(text)) for pat, _, _, strict in rules())
        ok = hit == should_hit
        bad += not ok
        print(f"  [{'ok ' if ok else 'BAD'}] {name:28} expected {'HIT' if should_hit else 'clean'}, "
              f"got {'HIT' if hit else 'clean'}")
    for name, text, line_no, should_be_exempt in (
        ("neighbour bullet cannot exempt",
         "- Rule superseded, see above.\n- The agent can create an account.", 2, False),
        ("own wrapped item still exempts",
         "- Reference only, never built:\n  the agent can create an account.", 2, True),
        ("next bullet cannot exempt backwards",
         "The agent can create an account.\n- That row was superseded.", 1, False),
    ):
        got = is_exempt(exemption_window(text.splitlines(), line_no))
        ok = got == should_be_exempt
        bad += not ok
        print(f"  [{'ok ' if ok else 'BAD'}] {name:36} expected "
              f"{'exempt' if should_be_exempt else 'reportable'}, got {'exempt' if got else 'reportable'}")
    scope = {"PAT": (("00_ME/",), ("00_ME/CONFLICTS.md",))}
    for name, rel, want in (("scope: live file fires", "00_ME/RULES.md", True),
                            ("scope: other folder is clean", "06_RESEARCH/x.md", False),
                            ("scope: record in a live folder is clean", "00_ME/CONFLICTS.md", False),
                            ("unscoped rule fires everywhere", None, True)):
        got = rule_applies("OTHER", "06_RESEARCH/x.md", scope) if rel is None else rule_applies("PAT", rel, scope)
        ok = got == want
        bad += not ok
        print(f"  [{'ok ' if ok else 'BAD'}] {name:36} expected {want}, got {got}")
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not trust this checker until it is fixed.")
        return 1
    n_neg = sum(1 for c in SELF_TEST if not c[2])
    print(f"All {len(SELF_TEST) + 7} correct, including the {n_neg} that must NOT fire.")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    if not os.path.isdir(os.path.join(LEDGE, "00_ME")):
        print(f"CANNOT RUN: {LEDGE} is not the Ledge. Setup fault, not a finding.")
        sys.exit(2)
    try:
        hits = scan()
        live = live_checks()
    except OSError as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        sys.exit(2)

    if hits:
        print(f"STALE COPIES: {len(hits)}\n")
        for rel, line, why, owner, ctx in hits:
            print(f"  {rel}:{line}")
            print(f"     {ctx}")
            print(f"     WHY: {why}")
            print(f"     OWNER: {owner}\n")
    elif live:
        print("STALE COPIES: 0\n")   # always printed, so checks.py can read the count on every run
    if live:
        print(f"CONTRADICTS THE FILESYSTEM: {len(live)}\n")
        for rel, why in live:
            print(f"  {rel}\n     {why}\n")
    if not hits and not live:
        print("STALE COPIES: 0")
        print("No contradiction found. Every rule is stated once.")
    print("\nWhen a rule changes, add its OLD wording to STALE in this file, IN THE SAME EDIT.")
    print("That is the discipline. A rule alone has never prevented this.")
    sys.exit(1 if (hits or live) else 0)
