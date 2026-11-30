#!/usr/bin/env python3
"""facts.py: the owner's facts, read from 01_PROFILE/facts.json through ledgecfg. Data access only.

Every CV, letter and form answer is built from this file and nothing else
(install/FACTS-SCHEMA.md). This module never writes a file and never invents a value.

What it gives the other engine scripts
  load()                    the facts dict (ledgecfg.facts(); no fallback to the example, ever)
  Index(facts)              every entry and every line by its id
    .get(id)                the object, or None
    .kind(id)               "experience", "education", "bullet", "skill", ...
    .entry_of(line_id)      the entry a bullet sits under
  usable(obj)               True only when verified is exactly true and source is not empty
  banned(facts)             (never_appears, true_but_risky, never_about_self)
  availability_line(facts, kind)
  permit(facts, cc)         the work_authorisation item for that country, or None
  validate(facts)           a list of problems; empty means the file is sound

Run it
  python3 -B 02_ENGINE/facts.py            check 01_PROFILE/facts.json and print every problem
  python3 -B 02_ENGINE/facts.py --self-test

Exit codes: 0 clean, 1 problems found, 2 cannot run (no facts.json, broken JSON).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "07_OPS"))
import ledgecfg  # noqa: E402

LONG_DASHES = (chr(0x2014), chr(0x2013))
ENTRY_LISTS = ("experience", "education", "projects", "leadership")
LINE_KEYS = ("id", "text", "source", "verified")


def load(lang=None):
    """facts.json, or 01_PROFILE/facts.<lang>.json when a CV in that language is asked for and the file exists.

    A CV in another language needs the same facts written in that language: same ids, same sources,
    translated text. facts.json says which language it is written in with "language" (default "en").
    """
    if lang:
        p = ledgecfg.path("01_PROFILE", f"facts.{str(lang).lower()}.json")
        if p.is_file():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except ValueError as e:
                raise ValueError(f"{p} is not valid JSON: {e}") from None
    return ledgecfg.facts()


def language(facts):
    return str(facts.get("language") or "en").lower()


def usable(obj):
    """A line or entry may reach a document only when verified is exactly True and it names a source."""
    return isinstance(obj, dict) and obj.get("verified") is True and bool(str(obj.get("source") or "").strip())


class Index:
    def __init__(self, facts):
        self.facts = facts
        self._obj, self._kind, self._parent = {}, {}, {}
        self.duplicates = []
        for lst in ENTRY_LISTS:
            for e in facts.get(lst) or []:
                self._add(e, lst)
                for b in e.get("bullets") or []:
                    self._add(b, "bullet", parent=e.get("id"))
        for lst, kind in (("certifications", "certification"), ("skills", "skill")):
            for x in facts.get(lst) or []:
                self._add(x, kind)

    def _add(self, obj, kind, parent=None):
        i = obj.get("id") if isinstance(obj, dict) else None
        if not i:
            return
        if i in self._obj:
            self.duplicates.append(i)
        self._obj[i], self._kind[i] = obj, kind
        if parent:
            self._parent[i] = parent

    def get(self, i):
        return self._obj.get(i)

    def kind(self, i):
        return self._kind.get(i)

    def entry_of(self, i):
        return self._parent.get(i)

    def ids(self):
        return list(self._obj)


def banned(facts):
    b = facts.get("banned") or {}
    never = [str(x) for x in b.get("never_appears") or [] if str(x).strip()]
    risky = [x for x in b.get("true_but_risky") or [] if isinstance(x, dict) and str(x.get("phrase", "")).strip()]
    about_self = [str(x) for x in b.get("never_about_self") or [] if str(x).strip()]
    return never, risky, about_self


def availability_line(facts, kind, fmt_date=None):
    """The line for this track kind, else "default". {earliest_start} and {end_of_studies} in the line are
    filled from the availability dates, printed by fmt_date (the posting country's date format), so one
    line works in every country."""
    a = facts.get("availability") or {}
    lines = a.get("lines") or {}
    line = str(lines.get(kind) or lines.get("default") or "").strip()
    for key in ("earliest_start", "end_of_studies"):
        tok = "{" + key + "}"
        if tok in line:
            if not a.get(key):
                raise ValueError(f"the availability line uses {tok} but availability.{key} is empty")
            line = line.replace(tok, fmt_date(a[key]) if fmt_date else str(a[key]))
    return line


def permit(facts, cc):
    cc = ledgecfg.CC_ALIASES.get(str(cc).upper(), str(cc).upper())
    for w in facts.get("work_authorisation") or []:
        if str(w.get("country", "")).upper() == cc:
            return w
    return None


def _number_in(num, text):
    flat = lambda s: re.sub(r"\s+", " ", str(s)).strip().lower()
    return flat(num) in flat(text)


def validate(facts):
    """Structural problems in facts.json. Content rules (banned words, AI tells) are source_check's job."""
    probs = []
    idx = Index(facts)
    for d in idx.duplicates:
        probs.append(f"id {d} is used twice; ids are stable and unique, never reused")
    for i in idx.ids():
        o = idx.get(i)
        k = idx.kind(i)
        if k == "bullet":
            for key in LINE_KEYS:
                if key not in o:
                    probs.append(f"{i}: line has no {key!r}")
            if o.get("verified") is True and not str(o.get("source") or "").strip():
                probs.append(f"{i}: verified true with an empty source; a line needs its proof")
            if not isinstance(o.get("verified"), bool):
                probs.append(f"{i}: verified must be true or false, not {o.get('verified')!r}")
            for n in o.get("numbers") or []:
                if not _number_in(n, o.get("text", "")):
                    probs.append(f"{i}: number {n!r} is listed but not in the text")
            for n in re.findall(r"\d[\d,.]*", o.get("text", "")):
                if not any(n in str(x) for x in o.get("numbers") or []):
                    probs.append(f"{i}: the text holds the number {n!r}, which is not in its numbers list")
                    break
        text = " ".join(str(o.get(x, "")) for x in ("text", "org", "role", "name", "degree", "field"))
        if any(c in text for c in LONG_DASHES):
            probs.append(f"{i}: holds a long dash; use a comma, a colon or a full stop")
    s = facts.get("summary") or {}
    words = len(str(s.get("text", "")).split())
    cap = int(s.get("max_words") or 75)
    if words > min(cap, 75):
        probs.append(f"summary is {words} words; the hard cap is {min(cap, 75)}")
    for e in facts.get("education") or []:
        for c in ((e.get("grade") or {}).get("conversions") or []):
            if str(c.get("value", "")).strip() and not str(c.get("issued_by", "")).strip():
                probs.append(f"{e.get('id')}: grade conversion for {c.get('country')} has no issued_by; it is never printed")
    for sk in facts.get("skills") or []:
        for ev in sk.get("evidence") or []:
            if idx.get(ev) is None:
                probs.append(f"{sk.get('id')}: evidence {ev} is not an id in facts")
    for r in facts.get("references") or []:
        if r.get("name") and r.get("consent_given") is not True:
            probs.append(f"reference {r.get('name')}: no consent recorded, never named on a CV")
    return probs


def _self_test():
    good = {"summary": {"text": "Short.", "max_words": 75},
            "experience": [{"id": "exp.a", "org": "Example GmbH", "source": "x.md", "verified": True,
                            "bullets": [{"id": "exp.a.1", "text": "Ran 14 interviews", "numbers": ["14"],
                                         "source": "x.md", "verified": True}]}],
            "skills": [{"id": "skill.x", "evidence": ["exp.a.1"]}]}
    cases = [("clean file", good, 0)]
    bad = json.loads(json.dumps(good))
    bad["experience"][0]["bullets"].append({"id": "exp.a.1", "text": "Cut 40 per cent", "numbers": [],
                                            "source": "", "verified": True})
    cases.append(("duplicate id, empty source, unlisted number", bad, 3))
    dash = json.loads(json.dumps(good))
    dash["experience"][0]["bullets"][0]["text"] = "Ran 14 interviews " + chr(0x2014) + " fast"
    cases.append(("long dash", dash, 1))
    long_sum = json.loads(json.dumps(good))
    long_sum["summary"]["text"] = "word " * 80
    cases.append(("summary over 75 words", long_sum, 1))
    bad_ev = json.loads(json.dumps(good))
    bad_ev["skills"][0]["evidence"] = ["exp.nothing"]
    cases.append(("skill evidence not in facts", bad_ev, 1))
    failed = 0
    for name, f, want in cases:
        got = len(validate(f))
        ok = got == want
        failed += not ok
        print(("PASS " if ok else "FAIL ") + f"{name}: {got} problem(s), expected {want}")
    i = Index(good)
    ok = i.kind("exp.a.1") == "bullet" and i.entry_of("exp.a.1") == "exp.a" and usable(i.get("exp.a.1"))
    failed += not ok
    print(("PASS " if ok else "FAIL ") + "index finds a bullet, its entry and its verified flag")
    ok = not usable({"verified": "true", "source": "x"}) and not usable({"verified": True, "source": " "})
    failed += not ok
    print(("PASS " if ok else "FAIL ") + "usable() refuses verified written as text and a blank source")
    print(f"{len(cases) + 2 - failed} of {len(cases) + 2} checks passed")
    return 1 if failed else 0


def main(argv):
    if "--self-test" in argv:
        return _self_test()
    try:
        f = load()
    except (FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    probs = validate(f)
    for p in probs:
        print("FAIL  " + p)
    print("PASS  facts.json is sound" if not probs else f"{len(probs)} problem(s) in facts.json")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
