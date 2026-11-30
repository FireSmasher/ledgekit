#!/usr/bin/env python3
"""SOURCE CHECK. Runs the voice and fact rules over the SOURCE, not the output.

Why it exists: every other checker points at a rendered PDF. A banned phrase in facts.json reaches
every CV; a banned phrase in one plan reaches one. Lesson kept from real use: a self-deprecating line
sat in the base summary that every CV inherited, and no check found it, because nothing read the
source the output is generated from. The cheapest place to catch it is the most expensive place
to miss it.

What it reads (all inside the Ledge folder)
  01_PROFILE/facts.json and any facts.<lang>.json
      structure (facts.py validate: ids, verified flags, numbers listed, summary cap, grade rule),
      every printable string through voice_check (hard fails only: rhythm needs a whole document),
      every number on a verified line checked against the line's source file (a .md, .txt, .json or
      .csv, or a .txt sidecar beside a PDF: 03_SOURCES/payslip.pdf.txt or payslip.txt),
      stale availability dates.
  02_ENGINE/entries/*.json
      every id exists, is verified, has a source, sits under its entry (tailoring.check_plan);
      a target_title is voice checked, since it is printed.
  02_ENGINE/letter_entries/*.json
      every string through voice_check, and stale availability dates.

It re-implements no rule: it calls voice_check.check() and tailoring.check_plan(), so a rule added
there is enforced here in the same edit.

Run it (from the Ledge folder)
  python3 -B 02_ENGINE/source_check.py              check everything
  python3 -B 02_ENGINE/source_check.py --self-test  prove it can fail

Exit codes: 0 clean (warnings allowed), 1 a finding, 2 cannot run (a setup fault, never a finding).
"""
import calendar
import datetime
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "07_OPS"))
import ledgecfg  # noqa: E402
import facts as F  # noqa: E402
import tailoring as T  # noqa: E402
import voice_check as V  # noqa: E402

PRINTED_KEYS = {"text", "org", "org_descriptor", "role", "degree", "field", "thesis", "as_written", "name",
                "issuer", "cv_line", "form_answer", "label", "place", "target_title"}
TEXT_SUFFIXES = {".md", ".txt", ".json", ".csv", ".tsv"}
AVAIL_WORDS = (r"\b(start|starting|starts|available|availability|begin|beginning|commence|commencing|"
               r"join|joining|notice period|full[- ]time|part[- ]time)\b")
MONTHS = "january february march april may june july august september october november december".split()


def printable(obj, where=""):
    """(where, text) for every string a CV, letter or form may print."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("banned", "note", "_about", "source", "url", "id", "evidence", "tags", "numbers"):
                continue
            if k == "lines" and isinstance(v, dict):
                for kk, vv in v.items():
                    yield f"{where}.lines.{kk}", str(vv)
            elif isinstance(v, str) and k in PRINTED_KEYS and v.strip():
                yield f"{where}.{k}", v
            elif isinstance(v, (dict, list)):
                yield from printable(v, f"{where}.{obj.get('id', k)}" if "id" in obj else f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from printable(v, f"{where}[{i}]")


def all_strings(obj, where=""):
    if isinstance(obj, str):
        if obj.strip():
            yield where, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from all_strings(v, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from all_strings(v, f"{where}[{i}]")


def _dates_in(text):
    mo = "|".join(MONTHS + [m[:3] for m in MONTHS])
    out = []
    for m in re.finditer(r"\b(\d{1,2}\s+)?(%s)\.?\s+(\d{4})\b" % mo, text, re.I):
        name = m.group(2).lower()
        month = next(i for i, x in enumerate(MONTHS, 1) if x.startswith(name[:3]))
        out.append((m.group(0), int(m.group(3)), month, int(m.group(1)) if m.group(1) else None))
    for m in re.finditer(r"\b(\d{4})-(\d{2})(?:-(\d{2}))?\b", text):
        if 1 <= int(m.group(2)) <= 12:
            out.append((m.group(0), int(m.group(1)), int(m.group(2)), int(m.group(3)) if m.group(3) else None))
    return out


def stale_dates(where, text, today=None):
    """An availability sentence that promises a date already past. A dated day is stale the day after;
    a bare month is stale once the month is over."""
    today = today or datetime.date.today()
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if not re.search(AVAIL_WORDS, sentence, re.I):
            continue
        for span, y, m, d in _dates_in(sentence):
            try:
                when = datetime.date(y, m, d or calendar.monthrange(y, m)[1])
            except ValueError:
                continue
            if when < today:
                out.append(f"{where}: STALE AVAILABILITY DATE {span!r} is before today ({today.isoformat()})")
    return out


def source_text(src):
    """(text or None, why). src is 'path' or 'path#section', inside the Ledge folder."""
    rel = src.split("#", 1)[0].strip()
    try:
        p = ledgecfg.path(rel)
    except ValueError as e:
        return None, f"source {rel} is outside the Ledge folder: {e}"
    if not p.is_file():
        return None, f"source {rel} does not exist"
    if p.suffix.lower() in TEXT_SUFFIXES:
        return p.read_text(encoding="utf-8", errors="replace"), ""
    for side in (p.with_name(p.name + ".txt"), p.with_suffix(".txt")):
        if side.is_file():
            return side.read_text(encoding="utf-8", errors="replace"), ""
    return "", f"no text copy of {rel} (add {rel}.txt beside it), so its numbers were not machine-checked"


def _flat(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def check_numbers(facts):
    fails, warns = [], []
    idx = F.Index(facts)
    for i in idx.ids():
        o = idx.get(i)
        if not F.usable(o):
            continue
        txt, why = source_text(str(o["source"]))
        if txt is None:
            fails.append(f"{i}: {why}")
            continue
        if why:
            if o.get("numbers"):
                warns.append(f"{i}: {why}")
            continue
        for n in o.get("numbers") or []:
            if _flat(n) not in _flat(txt):
                fails.append(f"{i}: the number {n!r} is not in its source {o['source']}")
        sec = str(o["source"]).partition("#")[2]
        if sec and not re.search(r"^#+.*" + re.escape(sec.replace("-", " ")).replace(r"\ ", "[ -]"), txt, re.I | re.M):
            warns.append(f"{i}: {o['source']} has no heading matching #{sec}")
    return fails, warns


def run():
    """(fails, warns, checked counts). Raises FileNotFoundError or ValueError when it cannot run."""
    fails, warns, counts = [], [], {"strings": 0, "plans": 0, "letters": 0, "facts_files": 0}
    files = [ledgecfg.path(*ledgecfg.FACTS_REL)]
    files += sorted(p for p in ledgecfg.path("01_PROFILE").glob("facts.*.json") if p.name != "facts.example.json")
    main_facts = ledgecfg.facts()
    bans = F.banned(main_facts)
    for fp in files:
        facts = json.loads(fp.read_text(encoding="utf-8"))
        counts["facts_files"] += 1
        tag = fp.name
        fails += [f"{tag}: {p}" for p in F.validate(facts)]
        for where, text in printable(facts):
            counts["strings"] += 1
            ok, fl, _ = V.check(text, kind="source", bans=bans)
            fails += [f"{tag}{where}: {f}  [{text.strip()[:80]}]" for f in fl]
        for k, line in ((facts.get("availability") or {}).get("lines") or {}).items():
            fails += [f"{tag}: {x}" for x in stale_dates(f"availability.lines.{k}", str(line))]
        es = str((facts.get("availability") or {}).get("earliest_start") or "")
        if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", es) and es < datetime.date.today().isoformat()[:len(es)]:
            warns.append(f"{tag}: availability.earliest_start {es} is in the past; update it")
        f_fail, f_warn = check_numbers(facts)
        fails += [f"{tag}: {x}" for x in f_fail]
        warns += [f"{tag}: {x}" for x in f_warn]
    edir = ledgecfg.path(*T.ENTRIES_REL)
    for p in sorted(edir.glob("*.json")) if edir.is_dir() else []:
        counts["plans"] += 1
        try:
            plan = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            fails.append(f"entries/{p.name}: not valid JSON: {e}")
            continue
        lang = str(plan.get("cv_language") or "en").lower()
        facts = main_facts
        alt = ledgecfg.path("01_PROFILE", f"facts.{lang}.json")
        if alt.is_file():
            facts = json.loads(alt.read_text(encoding="utf-8"))
        fails += [f"entries/{p.name}: {x}" for x in T.check_plan(plan, facts)]
        if plan.get("target_title"):
            ok, fl, _ = V.check(str(plan["target_title"]), kind="source", bans=bans)
            fails += [f"entries/{p.name}.target_title: {f}" for f in fl]
    ldir = ledgecfg.path("02_ENGINE", "letter_entries")
    for p in sorted(ldir.glob("*.json")) if ldir.is_dir() else []:
        counts["letters"] += 1
        try:
            letter = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            fails.append(f"letter_entries/{p.name}: not valid JSON: {e}")
            continue
        for where, text in all_strings(letter):
            if where.endswith((".company", ".slug", ".note")) or re.match(r"^https?://", text):
                continue
            counts["strings"] += 1
            ok, fl, _ = V.check(text, kind="source", bans=bans)
            fails += [f"letter_entries/{p.name}{where}: {f}  [{text.strip()[:80]}]" for f in fl]
            fails += [f"letter_entries/{p.name}: {x}" for x in stale_dates(where, text)]
    return fails, warns, counts


def self_test():
    """A check that has never failed has not earned trust. Each planted fault must fire, by its marker."""
    old = os.environ.get("LEDGE_HOME")
    h = Path(tempfile.mkdtemp(prefix="source-check-test-")) / "Ledge"
    for d in ("00_ME", "01_PROFILE", "02_ENGINE/entries", "02_ENGINE/letter_entries", "03_SOURCES"):
        (h / d).mkdir(parents=True)
    (h / "03_SOURCES/cert.txt").write_text("Ran 14 customer interviews.\n")
    facts = {"banned": {"never_appears": ["Tableau"]},
             "availability": {"lines": {"default": "Available to start 1 March 2020"}},
             "summary": {"text": "Analyst.", "source": "03_SOURCES/cert.txt", "verified": True},
             "experience": [{"id": "exp.a", "org": "Example GmbH", "role": "Analyst", "source": "03_SOURCES/cert.txt",
                             "verified": True, "bullets": [
                 {"id": "exp.a.1", "text": "Ran 14 customer interviews", "numbers": ["14"],
                  "source": "03_SOURCES/cert.txt", "verified": True},
                 {"id": "exp.a.2", "text": "Ran 15 reviews", "numbers": ["15"], "source": "03_SOURCES/cert.txt", "verified": True},
                 {"id": "exp.a.3", "text": "Built Tableau dashboards", "numbers": [], "source": "03_SOURCES/cert.txt", "verified": True},
                 {"id": "exp.a.4", "text": "Spearheaded a review", "numbers": [], "source": "03_SOURCES/gone.pdf", "verified": True},
                 {"id": "exp.a.5", "text": "Draft line", "numbers": [], "source": "", "verified": False}]}]}
    (h / "01_PROFILE/facts.json").write_text(json.dumps(facts))
    (h / "02_ENGINE/entries/x.json").write_text(json.dumps({"company": "X", "experience": [{"id": "exp.a", "bullets": ["exp.a.5"]}]}))
    (h / "02_ENGINE/letter_entries/x.json").write_text(json.dumps({"body": "I am thrilled to apply."}))
    cases = [("number not in its source", "number '15' is not in its source"),
             ("factual ban in a fact line", "FACTUAL BAN"),
             ("AI tell in a fact line", "AI TELL"),
             ("source file missing", "gone.pdf does not exist"),
             ("plan names an unverified line", "exp.a.5 is not verified"),
             ("AI tell in a letter entry", "letter_entries/x.json"),
             ("stale availability date", "STALE AVAILABILITY DATE")]
    os.environ["LEDGE_HOME"] = str(h)
    try:
        fails, warns, counts = run()
    finally:
        if old is None:
            os.environ.pop("LEDGE_HOME", None)
        else:
            os.environ["LEDGE_HOME"] = old
    bad = 0
    for name, marker in cases:
        hit = any(marker in f for f in fails)
        bad += not hit
        print(f"  [{'ok ' if hit else 'BAD'}] {name}")
    clean = not any("exp.a.1" in f for f in fails)
    bad += not clean
    print(f"  [{'ok ' if clean else 'BAD'}] a clean, sourced line raises nothing")
    print(f"\n{len(cases) + 1 - bad} of {len(cases) + 1} self-test cases correct")
    return 1 if bad else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    try:
        fails, warns, counts = run()
    except (FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN: {e}. Setup fault, not a finding.")
        return 2
    print(f"SOURCE CHECK: {counts['facts_files']} facts file(s), {counts['plans']} plan(s), "
          f"{counts['letters']} letter(s), {counts['strings']} printable strings")
    for f in fails:
        print("  FAIL  " + f)
    for w in warns:
        print("  WARN  " + w)
    print("  PASS  clean" if not fails else f"\n{len(fails)} finding(s). Fix the source, not the output.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
