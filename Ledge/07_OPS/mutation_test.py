#!/usr/bin/env python3
"""
MUTATION TEST for the engine's rendered banned-terms gate.

WHY THIS EXISTS
  regression.py only ever proves the engine PASSES. A green regression run is equally consistent
  with the gate working and with the gate having been deleted. This closes that gap.

  The failure it guards against is real (00_ME/RULES.md, the failures this system has already paid
  for): a banned claim reached two real employers because a builder with no banned-terms check
  reported its own output as clean. **A checker that cannot fail loudly is worse than no checker.**

WHAT IT DOES
  Copies the Ledge into a NEW temporary folder (00_ME, 01_PROFILE, 02_ENGINE and ledgecfg.py;
  nothing else), plants banned terms in the COPY's facts.json summary (a plan holds ids only, the
  text comes from facts.json), builds a copy of one plan with LEDGE_HOME pointing at the copy, and
  requires build.py to REFUSE the file naming every planted term. Your own Ledge is never written to and nothing is deleted. The temporary folder is left for
  the system to clear.

    1. mid-sentence, short summary: two of the owner's own factual bans and an en dash, none of
       which meet a line break.
    2. line-wrapped, long summary: ONE multi-word ban placed far enough into a long sentence that
       it is likely to straddle a rendered line break. Case 1 alone is green whether or not the
       gate can see across a wrap, which is how a wrap defect once survived this test.

  The planted bans come from 01_PROFILE/facts.json "banned.never_appears", so the test checks the
  owner's real list. With too few bans on file it plants stand-ins, adds them to the COPY's ban list
  only, and says so.

  It asserts on what build.py PRINTS, not on its exit code.

USAGE
  python3 07_OPS/mutation_test.py

  exit 0  the gate fired correctly and can fail
  exit 1  THE GATE DID NOT FIRE. The engine cannot fail. Do not build anything.
  exit 2  setup fault, not a finding (no entry, no build.py, fpdf2 or pdfplumber absent)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

NAME = "ZZMUTATIONTEST"
SLUG = "zzmutationtest"
EN_DASH = chr(0x2013)   # built from its code point, so this file itself stays clean under no_dashes.py
COPY_DIRS = ("00_ME", "01_PROFILE", "02_ENGINE")
IGNORE = shutil.ignore_patterns("__pycache__", "*.bak-*", "out", "*.pdf")


def setup_fault(msg):
    print("SETUP FAULT, not a finding: " + msg)
    sys.exit(2)


def owner_bans():
    try:
        b = ledgecfg.facts().get("banned") or {}
    except (FileNotFoundError, ValueError) as exc:
        setup_fault(str(exc))
    return [str(x) for x in b.get("never_appears") or [] if str(x).strip()]


def planted_terms(never):
    single = [b for b in never if " " not in b.strip()][:2]
    multi = next((b for b in never if " " in b.strip()), None)
    if len(single) < 2 or multi is None:
        print("NOTE: facts.json banned.never_appears needs two one-word bans and one multi-word ban for a full "
              "test. Planting stand-ins for the missing ones, in the COPY's ban list only.\n")
    while len(single) < 2:
        single.append(["Fortran77", "Quizbowl"][len(single)])
    return single, multi or "no negotiation needed"


def make_copy(extra_bans, poison):
    """A fresh Ledge copy in the system temp area, its facts.json summary replaced by poison.
    A plan holds ids only and the text comes from facts.json, so the poison goes into the copy's facts."""
    src = ledgecfg.home()
    dst = os.path.join(tempfile.mkdtemp(prefix="ledge-mutation-"), "Ledge")
    os.makedirs(dst)
    for d in COPY_DIRS:
        if os.path.isdir(src / d):
            shutil.copytree(src / d, os.path.join(dst, d), ignore=IGNORE)
    os.makedirs(os.path.join(dst, "07_OPS"))
    for p in (src / "07_OPS").glob("*.py"):   # build.py imports ledgecfg and other 07_OPS checks
        shutil.copy2(p, os.path.join(dst, "07_OPS", p.name))
    fp = os.path.join(dst, "01_PROFILE", "facts.json")
    with open(fp, encoding="utf-8") as fh:
        facts = json.load(fh)
    b = facts.setdefault("banned", {})
    b["never_appears"] = list(b.get("never_appears") or []) + extra_bans
    summ = facts.get("summary") if isinstance(facts.get("summary"), dict) else {}
    facts["summary"] = dict(summ, text=poison, verified=True)
    with open(fp, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
    return dst


def run_case(label, planted, poison, extra_bans):
    home = make_copy(extra_bans, poison)
    entries = os.path.join(home, "02_ENGINE", "entries")
    files = sorted(f for f in os.listdir(entries) if f.endswith(".json")) if os.path.isdir(entries) else []
    # A real plan first; a template (name starting with _) only when no real plan exists yet.
    sources = [f for f in files if not f.startswith(("_", SLUG))] or [f for f in files if f.startswith("_")]
    if not sources:
        setup_fault("02_ENGINE/entries/ holds no plan to copy. Build one application plan first; "
                    "only its shape is used.")
    with open(os.path.join(entries, sources[0]), encoding="utf-8") as fh:
        d = json.load(fh)
    d.update(company=NAME, slug=SLUG, summary=True)
    with open(os.path.join(entries, SLUG + ".json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1, ensure_ascii=False)

    print("MUTATION TEST [%s]. Planting %s into the summary, building a copy of %s, in %s\n" %
          (label, ", ".join(repr(p) for p in planted), sources[0], home))
    env = dict(os.environ, LEDGE_HOME=home)
    try:
        r = subprocess.run([sys.executable, "-B", "02_ENGINE/build.py", SLUG], cwd=home,
                           capture_output=True, text=True, env=env, timeout=300)
    except subprocess.TimeoutExpired:
        setup_fault("build.py did not finish in 300 seconds.")
    out = r.stdout + r.stderr

    for line in out.splitlines():
        s = line.strip()
        if s.startswith(("PASS", "FAIL", "WARN", "SKIP", "CANNOT RUN", "REFUSED", "STOPPED")) or "BUILD" in s:
            print("  " + s)
    print()

    for marker in ("CANNOT RUN", "STOPPED", "REFUSED:", "Traceback"):
        if marker in out:
            setup_fault("build.py never reached its checks (%s). Fix that first; a green result here would "
                        "be a lie." % next(ln.strip() for ln in out.splitlines() if marker in ln))
    if "summary" not in out.lower():
        print("NOTE: the build output never mentions the summary. If this country's norms leave the summary "
              "out, the planted terms were never printed: pick a plan for a country whose CVs carry one.\n")

    fails = "\n".join(ln for ln in out.splitlines() if ln.strip().startswith("FAIL"))
    missed = [p for p in planted if p not in fails]
    fired = "voice_check" in fails
    refused = "BUILD FAILED VERIFICATION" in out

    if fired and refused and not missed:
        print("PASS. The gate fired, named every planted term, and REFUSED the file.")
        print("The engine can fail. regression.py's green runs now mean something.")
        return 0

    print("MUTATION TEST FAILED ON CASE [%s]. THE ENGINE CANNOT FAIL. DO NOT BUILD OR SEND ANYTHING." % label)
    if not fired:
        print("  the banned-terms gate did not fire at all")
    if missed:
        print("  planted but never reported: %s" % missed)
    if not refused:
        print("  build.py did NOT refuse the file it had just failed")
    return 1


def main():
    if not os.path.isfile(ledgecfg.path("02_ENGINE", "build.py")):
        setup_fault("no 02_ENGINE/build.py in %s" % ledgecfg.home())
    try:
        import fpdf, pdfplumber  # noqa: F401
    except ImportError as e:
        setup_fault("the renderer or the inspector is missing: %s. Without pdfplumber the gate is SKIPPED, "
                    "not run. pip install -r 02_ENGINE/requirements.txt" % e)
    never = owner_bans()
    single, multi = planted_terms(never)
    extra = [t for t in single + [multi] if t not in never]
    poison = ("I built reporting in %s and %s for the team, and the range was 2020 %s 2024."
              % (single[0], single[1], EN_DASH))
    # About 260 characters with ONE copy of the multi-word ban well past the first line's width, so
    # it crosses a wrap in a normal summary column. A second copy would land mid-line and make this
    # case green without proving anything. If the summary column or body size changes, check by
    # reading which line the term lands on, not by whether the test is green.
    wrap = ("I turned a wholesaler's messy sales records into an expansion report they acted on and I am "
            "flexible on hours and on the start date, %s, so the team can slot me in wherever the "
            "reporting backlog runs deepest this autumn and into the new year." % multi)
    rc = 0
    # The dash is matched by its label ("em dash", "long dash"), because the check names it in words.
    for label, planted, text in (("mid-sentence, short summary", single + ["dash"], poison),
                                 ("line-wrapped, long summary", [multi], wrap)):
        rc |= run_case(label, planted, text, extra)
        print()
    return rc


if __name__ == "__main__":
    sys.exit(main())
