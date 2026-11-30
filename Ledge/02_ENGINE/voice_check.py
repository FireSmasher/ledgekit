#!/usr/bin/env python3
"""VOICE CHECK. Runs on every CV, cover letter, email draft and form answer before it goes out.

Two checks in one pass, on purpose:
  FACTUAL  the owner's own bans, from facts.json "banned" (never_appears, true_but_risky,
           never_about_self). install/FACTS-SCHEMA.md explains them.
  VOICE    the AI tells from 10_PLAYBOOKS/human-voice.md, plus self-deprecation.

They run together because a document that is beautifully written and claims a skill the owner does
not have is worse than a clumsy honest one, and because splitting them is how a check gets skipped.
Lesson kept from real use: two CVs once went out carrying a banned claim after a stripped-down
builder with no banned-terms check reported its output as "verified, no banned terms".

USAGE (from the Ledge folder)
  python3 02_ENGINE/voice_check.py "<full path to a .pdf, .txt or .md>"
  python3 02_ENGINE/voice_check.py --text "some draft text"
  python3 02_ENGINE/voice_check.py --self-test        run this after ANY change to the lists

EXIT CODES
  0  clean (warnings allowed, they need a human eye)
  1  failed a check
  2  cannot run (missing input, missing dependency, no facts.json). NEVER read 2 as a pass.
"""
import os
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# ---------------------------------------------------------------- TIER 1 VOICE: fails the document
TIER1 = [
    "delve", "delved", "delving",
    # The bare verb matters: "I leverage my network" once passed clean because only the
    # inflections were listed.
    "leverage", "leverages", "leveraging", "leveraged",
    "utilise", "utilize", "utilising", "utilizing", "tapestry", "realm", "myriad", "plethora",
    "testament to", "a nuanced understanding", "deep dive", "deep-dive",
    "robust", "seamless", "seamlessly", "cutting edge", "cutting-edge",
    "game changer", "game-changer", "at the forefront",
    "in today's fast-paced", "in today's fast paced",
    "in an era of", "in the ever-evolving", "it is worth noting", "it is important to note",
    "spearhead", "spearheaded", "harness", "harnessing", "elevate", "elevating",
    "empower", "empowering", "streamline", "streamlined", "streamlining",
    "holistic", "synergy", "synergies", "resonate", "resonated",
    "unpack", "unpacking", "foster", "fostering", "unlock", "unlocking",
    "i am excited to", "i'm excited to", "i am thrilled", "i'm thrilled",
    "i am passionate about", "i'm passionate about", "perfectly positioned",
    "uniquely positioned", "a proven track record", "results-driven", "results driven",
    "detail-oriented", "detail oriented", "hit the ground running", "think outside the box",
    "wear many hats", "i would love the opportunity",
    "showcase", "showcases", "showcased", "showcasing",
    "underscore", "underscores", "underscored", "underscoring",
]
TIER1_RE = [
    (chr(0x2014), "em dash"),
    (chr(0x2013), "en dash"),
    # Characters many fonts render as an empty box on the employer's screen.
    (chr(0x2713) + "|" + chr(0x2714), "check mark character (renders as a box in many fonts)"),
    (chr(0x2011), "non-breaking hyphen (renders as a box in many fonts)"),
    (r"\bnot just\b.{0,60}\bbut\b", "'not just X but Y', the loudest AI tell"),
    (r"\bnot only\b.{0,60}\bbut\b", "'not only X but Y'"),
    (r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF←-⇿⬀-⯿]"
     r"|(?<![\w/])[:;]-?[()DPp](?!\w)", "emoji"),
]

# ---------------------------------------------------------------- TIER 2 VOICE: legal in small numbers
TIER2 = ["moreover", "furthermore", "additionally", "crucially", "notably", "ultimately",
         "fundamentally", "essentially", "arguably", "underpin", "pivotal",
         "paramount", "vast array", "a wide range of", "navigate", "landscape"]
TIER2_PER_200 = 1.0

# None alone is a hard ban; two or more together is the tell (a WARN, never a fail).
CLUSTER = ["boasts", "intricate", "testament", "tapestry", "meticulous", "landscape",
           "fostering", "garner", "pivotal"]

# ---------------------------------------------------------------- TIER 3: self-deprecation
# State what the owner built and stop. An application is not the place to apologise.
TIER3 = ["no full-time experience", "no full time experience", "no real experience",
         "with no negotiation needed", "happy to be flexible", "i am aware that i lack",
         "despite my lack of", "although i have not", "i know i am not the typical",
         "i may not have", "i don't have much experience", "i do not have much experience"]
# A ban that only catches the wording it was first written against is not a ban: paraphrases
# of the same self-deprecation once passed in five documents. These catch the shape.
TIER3_RE = [
    (r"economics\s+(broke|stopped working|no longer worked|did ?n[o']t work)",
     "a venture wind-down, in any wording"),
    (r"\b(label|line|company|venture|business|product|startup|shop)\b[^.]{0,40}\b(did ?n[o']t|never) (sell|work out|take off)\b",
     "'it did not sell', self-deprecating"),
    (r"learned the hard way", "'learned the hard way'"),
    (r"before validating demand", "framing the owner's own venture as a mistake"),
    (r"taught me more than the one that worked", "framing the owner's own venture as a mistake"),
    (r"\bwound it down\b", "'wound it down'"),
    (r"\b(only|just) (an? )?(intern|student|junior)\b", "'only an intern', self-deprecating"),
]

MIN_SENT_STDEV = 5.0   # below this, the rhythm is machine flat


def factual_bans():
    """(never_appears, true_but_risky, never_about_self) from facts.json, or None when it cannot load."""
    try:
        import facts as F
        return F.banned(F.load())
    except Exception:  # noqa: BLE001, any failure here means the bans were never checked
        return None


def _flat(s):
    """Collapse line wraps, soft hyphens and hyphens to single spaces.

    A wrapped two-word ban ("Power\\nBI") once walked past a plain substring test while the checker
    printed clean. Hyphens collapse too, so "cutting-\\nedge" cannot hide either.
    """
    return re.sub(r"[\s­\-]+", " ", s).strip()


def pdf_text(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join(p.extract_text() or "" for p in pdf.pages)


def sentence_stdev(text):
    s = [len(x.split()) for x in re.split(r"(?<=[.!?])\s+", text) if len(x.split()) > 2]
    return statistics.pstdev(s) if len(s) > 2 else None


def rule_of_three(text):
    """More than two three-item lists in one document is a fingerprint."""
    return len(re.findall(r"\b\w+,\s+\w+\s+and\s+\w+\b", text))


def _has(phrase, low):
    return re.search(r"(?<!\w)" + re.escape(_flat(phrase.lower())) + r"(?!\w)", low) is not None


def check(text, kind="document", bans=None):
    """(ok, fails, warns). ok is None when the factual bans could not be loaded (exit 2 case).

    bans: (never_appears, true_but_risky, never_about_self); None reads them from facts.json.
    """
    fails, warns, low = [], [], text.lower()
    words = max(len(text.split()), 1)

    if bans is None:
        bans = factual_bans()
    if bans is None:
        return None, ["CANNOT RUN: 01_PROFILE/facts.json did not load, so the owner's factual bans were never "
                      "checked. This is a setup fault, NOT a finding about the document."], []
    never, risky, about_self = bans
    flat_low = _flat(low)
    for b in never:
        if _has(b, flat_low):
            fails.append(f"FACTUAL BAN: {b!r}")
    for r in risky:
        if _has(str(r.get("phrase")), flat_low):
            fails.append(f"TRUE BUT RISKY: {r.get('phrase')!r}. Say instead: {r.get('say_instead', '')!r}")
    for b in about_self:
        if _has(b, flat_low):
            fails.append(f"NEVER ABOUT SELF: {b!r}")

    for p in TIER1:
        if re.search(r"\b" + re.escape(p) + r"\b", low):
            fails.append(f"AI TELL (tier 1): {p!r}")
    for rx, label in TIER1_RE:
        if re.search(rx, text, re.I):
            fails.append(f"AI TELL (tier 1): {label}")
    for p in TIER3:
        if p in low:
            fails.append(f"SELF-DEPRECATING: {p!r}. State what was built and stop.")
    for rx, label in TIER3_RE:
        m = re.search(rx, low)
        if m:
            fails.append(f"SELF-DEPRECATING: {label}, matched {m.group(0)!r}. State what was built and stop.")

    t2 = sum(len(re.findall(r"\b" + re.escape(p) + r"\b", low)) for p in TIER2)
    if t2 / words * 200 > TIER2_PER_200:
        fails.append(f"AI TELL (tier 2): {t2} filler connectives in {words} words, ceiling is {TIER2_PER_200} per 200")

    hit = sorted({w for w in CLUSTER if re.search(r"\b" + re.escape(w) + r"\b", low)})
    if len(hit) >= 2:
        warns.append(f"AI TELL (cluster): {len(hit)} of the cluster words together: {hit}. "
                     "None alone is a ban; two or more together is the tell.")
    sd = sentence_stdev(text)
    if sd is not None and sd < MIN_SENT_STDEV:
        warns.append(f"RHYTHM: sentence length spread {sd:.1f}, under {MIN_SENT_STDEV}. Every sentence is the "
                     "same length. Break one long one, merge two short ones.")
    r3 = rule_of_three(text)
    if r3 > 2:
        warns.append(f"RHYTHM: {r3} three-item lists. More than two in one {kind} is a fingerprint.")
    return (len(fails) == 0), fails, warns


# ------------------------------------------------------------------- SELF TEST
# A check that has never failed has not earned trust. Each case names the marker that MUST appear
# in the failure, so a case that fails for the wrong reason is reported as BAD. (An earlier version
# stayed green while two whole tiers did nothing, because another list caught their cases first.)
TEST_BANS = (["Tableau", "Power BI"], [{"phrase": "led the team", "say_instead": "owned the model"}], ["ninja"])
SELF_TEST = [
    ("clean", "I spent last summer turning a wholesaler's sales records into an expansion report. They "
              "acted on it within a month. My Dutch is A2, so I would work in English.", True, None),
    ("factual ban", "Comfortable with Tableau across large datasets.", False, "FACTUAL BAN"),
    ("factual ban across a line wrap", "Built dashboards in Power\nBI for the team.", False, "FACTUAL BAN"),
    ("true but risky", "I led the team that built the model.", False, "TRUE BUT RISKY"),
    ("never about self", "A data ninja with an eye for detail.", False, "NEVER ABOUT SELF"),
    ("tier1 word", "I am thrilled to bring a proven track record and hit the ground running.", False, "AI TELL (tier 1)"),
    ("tier1 bare leverage", "I leverage my network to find the right person.", False, "AI TELL (tier 1)"),
    ("tier1 regex, isolated", "This is not just a role but a chance to build something.", False, "not just X but Y"),
    ("tier1 emoji", "Thanks for the quick reply, that made my week \U0001F389", False, "emoji"),
    ("tier1 long dash", "I built it" + chr(0x2014) + "fast.", False, "em dash"),
    ("tier1 check mark", "Done " + chr(0x2713) + " on time.", False, "check mark"),
    ("tier3, isolated", "Despite my lack of formal training I learned the tools.", False, "SELF-DEPRECATING"),
    ("tier3 paraphrase", "I closed it when the economics stopped working.", False, "wind-down, in any wording"),
]


def self_test():
    print("SELF TEST. Every case must land on its expected side AND fail for the stated reason.\n")
    bad = 0
    for name, text, should_pass, marker in SELF_TEST:
        ok, fails, _ = check(text, bans=TEST_BANS)
        side_ok = ok == should_pass
        reason_ok = marker is None or any(marker.lower() in f.lower() for f in fails)
        good = side_ok and reason_ok
        bad += not good
        line = f"  [{'ok ' if good else 'BAD'}] {name:32s} expected {'pass' if should_pass else 'fail'}, got {'pass' if ok else 'fail'}"
        if not side_ok:
            line += "   <- WRONG SIDE"
        elif not reason_ok:
            line += f"   <- WRONG REASON, wanted {marker!r}, got {fails[0] if fails else 'nothing'!r}"
        print(line)
    print()
    if bad:
        print(f"{bad} SELF TEST CASE(S) WRONG. The checker is not trustworthy. Do not use it.")
        print("Do NOT loosen a case to make this green. Fix the check.")
        return 1
    print(f"All {len(SELF_TEST)} cases correct, each for the reason it was written to test.")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--text" in argv:
        i = argv.index("--text")
        if i + 1 >= len(argv):
            print("CANNOT RUN: --text needs the text after it.")
            return 2
        text, label = argv[i + 1], "text"
    elif argv:
        path = argv[0]
        if not os.path.exists(path):
            print(f"CANNOT RUN: no file at {path}. This is a setup fault, not a finding.")
            return 2
        try:
            text = pdf_text(path) if path.lower().endswith(".pdf") else open(path, encoding="utf-8").read()
        except ImportError:
            print("CANNOT RUN: pdfplumber is not installed (pip install -r 02_ENGINE/requirements.txt).")
            return 2
        label = os.path.basename(path)
    else:
        print(__doc__)
        return 2
    ok, fails, warns = check(text, label)
    if ok is None:
        print("\n".join(fails))
        return 2
    print(f"VOICE CHECK: {label}")
    for f in fails:
        print(f"  FAIL  {f}")
    for w in warns:
        print(f"  WARN  {w}")
    if ok and not warns:
        print("  PASS  clean on every check")
    elif ok:
        print("  PASS  no hard failures. The warnings above need a human eye.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
