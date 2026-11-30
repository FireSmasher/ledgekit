#!/usr/bin/env python3
"""pick_fair_variant.py: which of the owner's tracks (CV variants) a posting belongs to, and its availability line.

Each track in 00_ME/ledge.config.json is one kind of search (kind, countries, role_families). A CV is always
tailored per posting (10_PLAYBOOKS/cv-tailor.md); this script only picks the starting point: the track, so the
right availability line, kill rules and language bars apply.

Order of evidence:
  1. the posting's country: a track whose countries list is not empty and does not hold it is skipped
  2. the role title (weight 3) and the job ad (weight 1) against each track's role_families words
  3. the kind the posting names (internship, working student, part time, freelance, remote, full time): +3 to a
     track of that kind
  4. a tie or no signal: the first track in the config, said out loud in the reason

The availability line comes from facts.availability.lines, keyed by the track kind, else "default".
It is never written here: changing facts.json moves every CV and letter at once.

Usage:
  python3 02_ENGINE/pick_fair_variant.py --company "Example GmbH" --role "Data Analyst" [--ad ad.txt] [--country GB]
  prints:  track<TAB><id><TAB><kind><TAB><reason>
           avail<TAB><kind><TAB><line><TAB><reason>
Exit 0 on a pick, 2 when it cannot run (no config, no tracks, no availability line).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "07_OPS"))
import ledgecfg  # noqa: E402

KINDS = ("full-time", "internship", "working-student", "part-time", "remote", "freelance")
# Words a posting uses for each kind. English plus the most common European words; add your own market's here.
KIND_WORDS = {
    "working-student": r"working[ -]students?|werkstudent\w*",
    "internship": r"intern\b|interns\b|internships?|praktik\w*|stagiaire|stage\b|trainee\w*|placement",
    "part-time": r"part[- ]time|teilzeit|temps partiel|deeltijd",
    "freelance": r"freelanc\w*|contractor|contract role|self[- ]employed",
    "remote": r"remote|work from home|telework\w*",
    "full-time": r"full[- ]time|vollzeit|permanent|temps plein|voltijd",
}


def _rx(phrase):
    words = [re.escape(w) for w in re.findall(r"[a-z0-9+#&]+", (phrase or "").lower()) if len(w) > 1]
    return r"\b(?:%s)\b" % "|".join(words) if words else None


def kind_of(role, ad=""):
    """(kind, where) the posting names, the role title first; (None, "") when it names none."""
    for where, text in (("role", role or ""), ("ad", ad or "")):
        for k in ("working-student", "internship", "part-time", "freelance", "full-time", "remote"):
            if re.search(KIND_WORDS[k], text, re.I):
                return k, where
    return None, ""


def pick(cfg, company, role, ad="", country=""):
    """(track dict, reason). Pure: reads only the config dict it is given."""
    tracks = [t for t in (cfg.get("tracks") or []) if isinstance(t, dict) and t.get("id")]
    if not tracks:
        raise ValueError("the config has no tracks. Run onboarding (Q-TRACK) first.")
    cc = ledgecfg.CC_ALIASES.get((country or "").upper(), (country or "").upper())
    if cc:
        fit = [t for t in tracks if not t.get("countries") or cc in [c.upper() for c in t["countries"]]]
        if not fit:
            raise ValueError(f"no track covers {cc}. The posting is outside the search: send it back to SCOUT.")
        tracks = fit
    kind, kwhere = kind_of(role, ad)
    score = {}
    for t in tracks:
        s = 0
        for fam in t.get("role_families") or []:
            rx = _rx(fam)
            if rx:
                s += 3 * len(re.findall(rx, role or "", re.I)) + len(re.findall(rx, ad or "", re.I))
        if kind and t.get("kind") == kind:
            s += 3
        score[t["id"]] = s
    top = max(score.values())
    lead = [t for t in tracks if score[t["id"]] == top]
    scores = ", ".join(f"{k} {v}" for k, v in score.items())
    if top > 0 and len(lead) == 1:
        why = f"role and ad lean track {lead[0]['id']} (scores {scores})"
        if kind:
            why += f"; the {kwhere} says {kind}"
        return lead[0], why
    t = lead[0]
    why = "no clear lead" if top else "no role family or kind signal"
    return t, f"{why} (scores {scores}); took the first such track in the config, {t['id']}. Check it."


def avail_for(facts, kind):
    """(kind, line, reason) from facts.availability.lines. Raises ValueError when there is no line to use."""
    av = facts.get("availability") or {}
    if av.get("verified") is not True:
        raise ValueError("facts.availability is not verified. Ledge never states a start date it has not checked.")
    lines = av.get("lines") or {}
    if kind and lines.get(kind):
        return kind, lines[kind], f"facts.availability.lines[{kind!r}]"
    if lines.get("default"):
        return "default", lines["default"], f"no line for {kind!r}, so facts.availability.lines['default']"
    raise ValueError("facts.availability.lines has no 'default' line. Add one (Q-AVAIL) before building.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company", required=True)
    ap.add_argument("--role", default="")
    ap.add_argument("--ad", help="path to the job-ad text")
    ap.add_argument("--country", default="", help="two-letter code of the posting's country")
    a = ap.parse_args()
    ad = ""
    if a.ad:
        with open(a.ad, encoding="utf-8", errors="replace") as f:
            ad = f.read()
    try:
        t, why = pick(ledgecfg.config(), a.company, a.role, ad, a.country)
        kind, line, awhy = avail_for(ledgecfg.facts(), t.get("kind"))
    except (ValueError, FileNotFoundError) as e:
        print(f"CANNOT RUN: {e}", file=sys.stderr)
        sys.exit(2)
    print(f"track\t{t['id']}\t{t.get('kind', '')}\t{why}")
    print(f"avail\t{kind}\t{line}\t{awhy}")


if __name__ == "__main__":
    main()
