#!/usr/bin/env python3
"""cv_gate.py: may this CV go out with an application?

Instructions are only advice, so this is the mechanism. It runs:
  - by HANDS before ANY CV reaches an upload control (08_AGENTS/HANDS/PROMPT.md, "CV GATE");
  - by FORGE at the end of every build (08_AGENTS/FORGE/PROMPT.md, step 6);
  - by WARDEN every night with --all.

A CV passes only when ALL of these hold (05_OUTPUT/README.md, 10_PLAYBOOKS/cv-panel.md):
  1. It is a PDF built into 05_OUTPUT/tailored/, either the record build
       05_OUTPUT/tailored/<Owner>_CV_<SLUG>_v<N>.pdf
     or the send copy HANDS uploads
       05_OUTPUT/tailored/send_<SLUG>/<Owner>_CV_<SLUG>.pdf
     <Owner> is owner.name from 00_ME/ledge.config.json (else identity.cv_name in facts.json) with
     spaces as underscores. A send copy must be byte-identical to the newest _v<N> of its SLUG.
  2. The HR panel said OK on these exact bytes: 05_OUTPUT/tailored/reviews/<sha256>.json holds
     "verdict": "OK", "looked_at_image": true and a non-empty "reviewers" list, every one OK.
     Any change to the PDF changes the hash, so it needs a new review.
  3. It passes the country norms of the POSTING's country (07_OPS/country_norms_check.py), every
     time, the owner's home country included. The country comes from --country, the review's
     "country" and the build JSON's "country_code" (<record>.build.json); every one given must
     agree, and none given is a refusal.
  4. The owner's email and LinkedIn are clickable (07_OPS/link_check.py).
  5. The mechanics in 10_PLAYBOOKS/cv-format.md pass (07_OPS/cv_stress_test.py).
  6. No word from facts.json banned.never_appears is on it.
A file whose name does not say CV (a cover letter, a transcript) is not judged: exit 0, "not a CV".
REFUSED is never worked around: no renaming, no copying the file elsewhere, no "just this once".

Usage
  python3 07_OPS/cv_gate.py "<path to the CV about to be attached>" [--country CC]
  python3 07_OPS/cv_gate.py --all      every send copy in 05_OUTPUT/tailored/send_*/
Exit:  0 may go out | 1 refused, with every reason | 2 cannot run (a setup fault, never a pass)
It never writes a file.
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402

IS_CV = re.compile(r"(^|[^a-z])(cvs?|resumes?|résumés?|lebenslauf|curriculum)([^a-z]|$)", re.I)
NOT_CV = re.compile(r"cover.?letter|anschreiben|lettre|letter|transcript|zeugnis|certificate|photo", re.I)
VERSION = re.compile(r"_v(\d+)\.pdf$", re.I)


class CannotRun(Exception):
    """A setup fault: the gate could not decide. Exit 2, never a pass."""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def _json(p):
    """The JSON at p, None when there is no file. A broken file is a setup fault."""
    if not p.is_file():
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise CannotRun(f"{p} cannot be read: {e}") from None


def _fold(s):
    return unicodedata.normalize("NFKC", str(s or "")).casefold()


def owner_stem():
    """'Jane_Doe' from the config owner.name, else facts identity.cv_name. Raises CannotRun."""
    if not ledgecfg.owner_email():
        raise CannotRun("no own 00_ME/ledge.config.json with owner.own_email. A CV is never judged on the "
                        "example config. Run onboarding.")
    name = str((ledgecfg.config().get("owner") or {}).get("name") or "").strip()
    if not name:
        try:
            name = str((ledgecfg.facts().get("identity") or {}).get("cv_name") or "").strip()
        except (FileNotFoundError, ValueError) as e:
            raise CannotRun(str(e)) from None
    if not name:
        raise CannotRun("no owner.name in the config and no identity.cv_name in facts.json")
    return re.sub(r"\s+", "_", name)


def doc_words():
    """'CV' plus every document name the norms files give (Resume, Lebenslauf), as build.py writes it in a file name."""
    words = {"CV"}
    for f in ledgecfg.path("02_ENGINE", "country_norms").glob("*.json"):
        n = _json(f) or {}
        names = [n.get("document_name")] + [(v.get("overrides") or {}).get("document_name")
                                            for v in (n.get("variants") or []) if isinstance(v, dict)]
        for d in names:
            w = re.sub(r"[^A-Za-z0-9]+", "_", str(d or "")).strip("_")
            if w:
                words.add("CV" if w.upper() == "CV" else w)
    return words


def locate(p, stem):
    """(record, slug, reasons) for a CV path. record is the _v<N> build these bytes must equal."""
    tailored = ledgecfg.path("05_OUTPUT", "tailored")
    name, d = p.name, p.parent
    pre = next((f"{stem}_{w}_" for w in sorted(doc_words(), key=len, reverse=True)
                if name.startswith(f"{stem}_{w}_")), f"{stem}_CV_")
    if d == tailored:
        m = VERSION.search(name)
        if not (name.startswith(pre) and m and len(name) > len(pre) + len(m.group(0))):
            return None, None, [f"{name} does not follow the record name {pre}<SLUG>_v<N>.pdf"]
        return p, name[len(pre):m.start()], []
    if d.parent == tailored and d.name.startswith("send_"):
        slug = d.name[len("send_"):]
        if name != f"{pre}{slug}.pdf":
            return None, None, [f"{name} in {d.name}/ must be named {pre}{slug}.pdf (no version number)"]
        builds = []
        for b in tailored.glob(f"{pre}{slug}_v*.pdf"):
            m = VERSION.search(b.name)
            if m and b.name == f"{pre}{slug}_v{m.group(1)}.pdf":
                builds.append((int(m.group(1)), b))
        if not builds:
            return None, slug, [f"no record build {pre}{slug}_v<N>.pdf in 05_OUTPUT/tailored/ for this send copy"]
        newest = max(builds)[1]
        if sha256(newest) != sha256(p):
            return None, slug, [f"the send copy is not byte-identical to the newest build {newest.name}. "
                                "Copy the newest build again (a plain copy), then gate it"]
        return newest, slug, []
    return None, None, [f"{p} is outside 05_OUTPUT/tailored/ and its send_<SLUG>/ folders; only those CVs may go out"]


def panel(record):
    """(review dict or None, reasons)."""
    s = sha256(record)
    rev = _json(ledgecfg.path("05_OUTPUT", "tailored", "reviews", s + ".json"))
    if rev is None:
        return None, [f"the HR panel has not reviewed these exact bytes (no reviews/{s[:12]}...json). "
                      "Run 10_PLAYBOOKS/cv-panel.md on this PDF"]
    if not isinstance(rev, dict):
        raise CannotRun(f"reviews/{s[:12]}...json is not a JSON object")
    why = []
    if rev.get("verdict") != "OK":
        why.append(f"the HR panel said {rev.get('verdict')!r}, not OK. Apply its fixes, rebuild, review again")
    if rev.get("looked_at_image") is not True:
        why.append("the panel review does not say looked_at_image: true. The panel must look at the page")
    people = rev.get("reviewers")
    if not isinstance(people, list) or not people:
        why.append("the panel review lists no reviewers")
    else:
        for r in people:
            if not isinstance(r, dict) or r.get("verdict") != "OK":
                role = r.get("role", "?") if isinstance(r, dict) else "?"
                why.append(f"panel reviewer {role} did not say OK")
    return rev, why


def country(record, rev, given):
    """(CC, reasons). Every source that names a country must agree."""
    seen = {}
    if given:
        seen["--country"] = given
    if rev and rev.get("country"):
        seen["the panel review"] = rev["country"]
    build = _json(record.with_name(record.stem + ".build.json"))
    if isinstance(build, dict) and build.get("country_code"):
        seen["the build JSON"] = build["country_code"]
    codes = {k: ledgecfg.CC_ALIASES.get(str(v).strip().upper(), str(v).strip().upper()) for k, v in seen.items()}
    if not codes:
        return None, ["no posting country is known. Give --country CC, or write country into the panel review"]
    if len(set(codes.values())) > 1:
        return None, ["the posting country disagrees: " + ", ".join(f"{k} says {v}" for k, v in codes.items())]
    return next(iter(codes.values())), []


def banned_hits(text, facts):
    words = [w for w in ((facts.get("banned") or {}).get("never_appears") or []) if str(w).strip()]
    words += list(ledgecfg.CREDIT_NEVER_ON_OUTPUT)   # the system credit is for the owner, never on a CV
    t = re.sub(r"\s+", " ", _fold(text))
    return [w for w in words if re.search(r"(?<!\w)" + re.escape(re.sub(r"\s+", " ", _fold(w).strip())) + r"(?!\w)", t)]


def judge(path, given_cc=None):
    """(code, [reasons]). 0 may go out, 1 refused, 2 cannot run."""
    p = Path(path).expanduser()
    if not p.is_file():
        return 2, [f"no file at {path}"]
    p = p.resolve()
    name = p.name
    if not IS_CV.search(name.replace("_", " ")):
        return 0, [f"not a CV ({name}); the CV gate does not judge it"]
    if NOT_CV.search(name) and not re.search(r"(^|_)CV(_|\.)", name):
        return 0, [f"not a CV ({name}); the CV gate does not judge it"]
    if p.suffix.lower() != ".pdf":
        return 1, [f"{name} is not a PDF. A CV goes out as a text PDF"]
    if p.parent.name.startswith("send_") and p.stat().st_nlink > 1:
        return 1, [f"{name} has {p.stat().st_nlink} hard links. Chrome's upload refuses such a file. Make the send "
                   "copy again with cat <built file> > <send copy> (never cp -p, cp -al or ln)"]
    try:
        stem = owner_stem()
        record, slug, why = locate(p, stem)
        if why:
            return 1, why
        rev, why = panel(record)
        cc, cwhy = country(record, rev, given_cc)
        why += cwhy
        problems = []
        import country_norms_check as cnc
        import cv_stress_test
        import link_check
        if cc:
            try:
                rep = cnc.check(cc, record)
                why += [f"country norms {cc}: {f}" for f in rep.fails]
            except cnc.CannotRun as e:
                problems.append(f"country norms check could not run: {e}")
        try:
            miss = link_check.missing(record)
            if miss:
                why.append("missing " + ", ".join(miss) + " (email and LinkedIn are always clickable)")
        except link_check.CannotRun as e:
            problems.append(f"link check could not run: {e}")
        try:
            out, fails, _ = cv_stress_test.analyse(str(record))
            if out is None:
                problems.append("stress test could not run: " + "; ".join(fails))
            else:
                why += [f"cv-format: {f}" for f in fails]
        except ImportError as e:
            problems.append(f"stress test could not run: {e}")
        try:
            facts = ledgecfg.facts()
            text = cnc.read_pdf(record)["text"]
            hits = banned_hits(text, facts)
            if hits:
                why.append("banned words from facts.json are on the CV: " + ", ".join(hits))
        except (FileNotFoundError, ValueError, cnc.CannotRun) as e:
            problems.append(f"banned word check could not run: {e}")
    except CannotRun as e:
        return 2, [str(e)]
    except (FileNotFoundError, ValueError) as e:
        return 2, [str(e)]
    if why:
        return 1, why + [f"also could not run: {x}" for x in problems]
    if problems:
        return 2, problems
    return 0, [f"{name}: panel OK, {cc} norms, links, cv-format and banned words all pass"]


def main(argv):
    args, cc = list(argv), None
    if "--country" in args:
        i = args.index("--country")
        if i + 1 >= len(args):
            print("CANNOT RUN  --country needs a two-letter code")
            return 2
        cc = args[i + 1]
        del args[i:i + 2]
    if args == ["--all"]:
        try:
            files = sorted(ledgecfg.path("05_OUTPUT", "tailored").glob("send_*/*.pdf"))
        except ValueError as e:
            print(f"CANNOT RUN  {e}")
            return 2
        if not files:
            print("PASS  no send copies in 05_OUTPUT/tailored/send_*/, nothing to gate")
            return 0
        codes = []
        for f in files:
            code, why = judge(f, cc)
            codes.append(code)
            print(("PASS  " if code == 0 else "REFUSED  " if code == 1 else "CANNOT RUN  ") + str(f))
            for w in why:
                print("    " + w)
        bad, broken = codes.count(1), codes.count(2)
        print(f"\n{len(files)} gated: {codes.count(0)} pass, {bad} refused, {broken} could not run")
        return 1 if bad else 2 if broken else 0
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__)
        return 2
    code, why = judge(args[0], cc)
    label = "PASS  " if code == 0 else "REFUSED  " if code == 1 else "CANNOT RUN  "
    print(label + why[0])
    for w in why[1:]:
        print(" " * len(label) + w)
    if code == 2:
        print("This is a setup fault, not a pass. Nothing may be attached until the gate runs.")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
