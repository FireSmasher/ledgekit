#!/usr/bin/env python3
"""
FUNNEL. The arithmetic of the job hunt, computed from the record.

It reads 04_RECORD/LEDGER.tsv (THE RECORD: one row per submitted application) and writes
04_RECORD/FUNNEL.md and 04_RECORD/FUNNEL.json. Every count, rate and velocity anyone quotes
comes from here. Never hand-count: a hand count is how a total goes wrong without anyone
noticing.

THE LESSON THIS SCRIPT IS BUILT ON
  A checker that fails safely must also fail LOUDLY, or the silence gets read as health.
  An earlier version read a spreadsheet that had moved. It printed CANNOT RUN, correctly,
  and the report kept showing the last good numbers as if they were current, also
  correctly, because nobody was told to shout. Three days of wrong answers with every part
  working as designed. So: a row this script does not understand is REPORTED, never skipped
  into a smaller total, and exit 2 means no number in the file is real.

  A second lesson: a new outcome word (VOID, then ACCEPTED) must be added to OUTCOMES here
  FIRST. Once, a new word was used in the ledger before this list knew it, and every run
  after that failed while still writing numbers over the surviving rows.

USAGE
  python3 07_OPS/funnel.py                 # report, write FUNNEL.md and FUNNEL.json
  python3 07_OPS/funnel.py --quiet         # write the files, print nothing
  python3 07_OPS/funnel.py --target 2027-03-01   # count down to this date
  python3 07_OPS/funnel.py --self-test     # prove the reader refuses bad rows

  The target date defaults to goals.timeline.offer_by in 00_ME/ledge.config.json.
  The stale limit is metrics.stale_days (default 21). The interview rate is compared with
  metrics.target_interview_rate when it is above 0.

EXIT CODES
  0  computed (an empty ledger on a fresh install is computed too: zero applications)
  1  computed, but something needs attention (stale rows, or below the target rate)
  2  CANNOT RUN. A setup fault, NEVER a finding. No number below it is real.
"""
import argparse
import collections
import datetime
import glob
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

OUTCOMES = ("OPEN", "REJECTED", "INTERVIEW", "ACCEPTED", "VOID")
# VOID is a valid row but NOT part of the funnel: an application the owner withdrew was never
# in the pipeline, so counting it would inflate `submitted` and deflate every rate. It is
# excluded in compute() and reported separately, so the exclusion is visible.
EXCLUDED_FROM_FUNNEL = ("VOID",)

# Two different absences.
#   UNKNOWN    nobody has looked yet. This is a TASK, and it is what `undated` counts.
#   UNDATABLE  somebody looked (claims, the Application Log, the inbox) and no evidence of the
#              date exists. This is a CLOSED FINDING.
NO_DATE = ("UNKNOWN", "UNDATABLE")
EXTRA_COLS = ("board", "track", "letter", "contact")   # columns 7 to 10, optional


def parse_date(s):
    s = (s or "").strip()
    if not s or s.upper() in NO_DATE:
        return None
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def load(path):
    """Returns (rows, problems). rows is None when the file is missing. A malformed row is
    REPORTED, never skipped silently. Zero data rows is a valid empty ledger."""
    if not os.path.exists(path):
        return None, ["ledger not found at %s" % path]
    rows, problems = [], []
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 6:
            problems.append("line %d has %d fields, expected at least 6: %.60s" % (n, len(parts), line))
            continue
        co, role, applied, outcome, last, human = [p.strip() for p in parts[:6]]
        if outcome not in OUTCOMES:
            problems.append("line %d: outcome %r is not one of %s" % (n, outcome, ", ".join(OUTCOMES)))
            continue
        if human not in ("YES", "NO"):
            problems.append("line %d: interviewed %r is not YES or NO" % (n, human))
            continue
        extra = [p.strip() for p in parts[6:10]] + [""] * (10 - max(len(parts), 6))
        row = dict(company=co, role=role, outcome=outcome,
                   applied=parse_date(applied), applied_raw=applied,
                   last=parse_date(last), last_raw=last, interviewed=(human == "YES"))
        row.update({k: (extra[i] or "(blank)") for i, k in enumerate(EXTRA_COLS)})
        rows.append(row)
    return rows, problems


def breakdown(rows, key):
    out = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: r[key]):
        b = out.setdefault(r[key], {"submitted": 0, "interviewed": 0})
        b["submitted"] += 1
        b["interviewed"] += r["interviewed"]
    return out


def compute(rows, today, target, stale_days, target_rate):
    voided = [r for r in rows if r["outcome"] in EXCLUDED_FROM_FUNNEL]
    rows = [r for r in rows if r["outcome"] not in EXCLUDED_FROM_FUNNEL]
    n = len(rows)
    by = collections.Counter(r["outcome"] for r in rows)
    interviewed = sum(1 for r in rows if r["interviewed"])
    decided = by["REJECTED"] + by["INTERVIEW"] + by["ACCEPTED"]

    dated = [r["applied"] for r in rows if r["applied"]]
    span_days = (max(dated) - min(dated)).days + 1 if len(dated) > 1 else None
    velocity = round(len(dated) / span_days, 2) if span_days else None

    stale = [r for r in rows if r["outcome"] == "OPEN" and r["last"]
             and (today - r["last"]).days > stale_days]
    undatable = [r for r in rows if (r["applied_raw"] or "").strip().upper() == "UNDATABLE"]
    undated = [r for r in rows if not r["applied"] and r not in undatable]
    rate = round(interviewed / n, 4) if n else None
    days_left = (target - today).days if target else None
    return dict(
        generated=today.isoformat(), submitted=n,
        voided=len(voided), voided_rows=[r["company"] + " / " + r["role"] for r in voided],
        open=by["OPEN"], rejected=by["REJECTED"], live_interview=by["INTERVIEW"], accepted=by["ACCEPTED"],
        ever_interviewed=interviewed, decided=decided,
        interview_rate_all=rate,
        interview_rate_decided=round(interviewed / decided, 4) if decided else None,
        target_interview_rate=target_rate or None,
        below_target_rate=bool(target_rate and rate is not None and n >= 20 and rate < target_rate),
        applications_per_interview=round(n / interviewed, 1) if interviewed else None,
        velocity_per_day=velocity, span_days=span_days,
        stale_days=stale_days,
        stale=len(stale), stale_rows=[r["company"] + " / " + r["role"] for r in stale],
        undated=len(undated), undatable=len(undatable),
        undatable_rows=[r["company"] + " / " + r["role"] for r in undatable],
        dated_share=(round(len(dated) / n, 3) if n else None),
        target=target.isoformat() if target else None, days_to_target=days_left,
        needed_at_current_rate=(round(velocity * days_left) if velocity and days_left and days_left > 0 else None),
        by_track=breakdown(rows, "track"), by_board=breakdown(rows, "board"),
        by_letter=breakdown(rows, "letter"),
    )


# ==================================================================
# INTAKE. The funnel ABOVE the application.
# Everything above counts SUBMITTED applications. Nothing would count what was harvested and
# killed, so the biggest fact about a search (for example, that most postings die on one
# language requirement) can live in one agent's head and change nothing. A number nobody
# computes is a number nobody acts on. Source: 06_RESEARCH/survivors-*.json, written by SCOUT.
# ==================================================================
SURVIVORS_GLOB = "survivors-*.json"

_CHANNELS = [("greenhouse", "greenhouse"), ("ashby", "ashby"), ("lever.co", "lever"),
             ("workday", "workday"), ("smartrecruiters", "smartrecruiters"), ("personio", "personio"),
             ("workable", "workable"), ("recruitee", "recruitee"), ("teamtailor", "teamtailor"),
             ("join.com", "join.com"), ("icims", "icims"), ("taleo", "taleo"),
             ("linkedin", "linkedin"), ("indeed", "aggregator"), ("glassdoor", "aggregator"),
             ("startup.jobs", "aggregator"), ("wellfound", "aggregator"), ("monster", "aggregator")]


def channel_of(url):
    u = (url or "").lower()
    for pat, name in _CHANNELS:
        if pat in u:
            return name
    return "company-own" if u.startswith("http") else "no url"


# UNCLASSIFIED IS A REAL BUCKET and it is reported: a classifier that forces every row into a
# named reason is inventing the number it exists to measure. SCOUT writes an explicit
# "kill_reason" on every kill; the word guesses below only cover files without one.
KILL_REASONS = ("language", "date", "eligibility", "record", "stale", "hours", "fit", "unclassified")


def kill_reason_of(p):
    explicit = (p.get("kill_reason") or "").strip().lower()
    if explicit in KILL_REASONS:
        return explicit
    low = (p.get("why") or "").lower()
    if "already rejected" in low or "do not reapply" in low or "already applied" in low or "banned" in low:
        return "record"
    if any(w in low for w in ("expired", "does not exist", "no longer available", "job not found", "closed")):
        return "stale"
    if any(w in low for w in ("language", "fluent", "native speaker", "cefr", "mother tongue")):
        return "language"
    if any(w in low for w in ("start date", "graduation", "start window")):
        return "date"
    if any(w in low for w in ("right to work", "visa", "work permit", "sponsorship", "residen",
                              "citizenship", "clearance", "degree required")):
        return "eligibility"
    if any(w in low for w in ("hours", "full time", "full-time", "part time", "part-time", "shift")):
        return "hours"
    if "fit" in low or "seniority" in low:
        return "fit"
    return "unclassified"


def intake(ledge):
    """Reads every survivors-*.json. Returns (stats, problems)."""
    d = os.path.join(ledge, "06_RESEARCH")
    files = sorted(glob.glob(os.path.join(d, SURVIVORS_GLOB)))
    if not files:
        return None, ["No survivors-*.json in 06_RESEARCH yet. Either no hunt has run, or a hunt ran "
                      "and never wrote its file. After the first hunt, the second is a finding."]
    seen, rows, problems = set(), [], []
    for f in files:
        try:
            data = json.load(io.open(f, encoding="utf-8"))
        except ValueError as exc:
            problems.append("%s is not valid JSON: %s" % (os.path.basename(f), exc))
            continue
        for p in data.get("postings", []) if isinstance(data, dict) else []:
            key = (p.get("company", ""), p.get("role", ""))
            if key in seen:
                continue
            seen.add(key)
            rows.append(p)
    if not rows:
        problems.append("survivors files exist but hold zero postings, which is never right")
        return None, problems
    verdicts = collections.Counter(p.get("verdict", "?") for p in rows)
    by_channel = collections.defaultdict(lambda: [0, 0])
    reasons = collections.Counter()
    for p in rows:
        ch = channel_of(p.get("url"))
        by_channel[ch][0] += 1
        if p.get("verdict") == "KILL":
            by_channel[ch][1] += 1
            reasons[kill_reason_of(p)] += 1
    n = len(rows)
    killed = verdicts.get("KILL", 0)
    return {"files": [os.path.basename(f) for f in files], "harvested": n, "killed": killed,
            "kill_rate": round(100.0 * killed / n, 1),
            "verdicts": dict(verdicts), "kill_reasons": dict(reasons),
            "by_channel": {k: {"seen": v[0], "killed": v[1], "usable": v[0] - v[1]}
                           for k, v in sorted(by_channel.items(), key=lambda x: -x[1][0])}}, problems


def render_intake(ik, ik_problems):
    L = ["## INTAKE, the funnel above the application", ""]
    if ik is None:
        return L + ["**Not computed.**", ""] + ["- " + p for p in ik_problems] + [""]
    L += ["Computed from %s, one row per company and role." % ", ".join("`%s`" % f for f in ik["files"]), "",
          "| | |", "|---|---:|",
          "| Harvested | **%d** |" % ik["harvested"],
          "| Killed | **%d** (%.0f%%) |" % (ik["killed"], ik["kill_rate"]), "",
          "**Why they died**", "", "| Reason | Count | Share of everything harvested |", "|---|---:|---:|"]
    for r in KILL_REASONS:
        k = ik["kill_reasons"].get(r)
        if k:
            L.append("| %s | %d | %.0f%% |" % (r, k, 100.0 * k / ik["harvested"]))
    L.append("")
    unc = ik["kill_reasons"].get("unclassified", 0)
    if unc:
        L += ["**%d kill(s) could not be classified.** Reported, not forced into a bucket. Add an "
              "explicit `kill_reason` to the survivors file." % unc, ""]
    L += ["**By channel**", "", "| Channel | seen | killed | usable |", "|---|---:|---:|---:|"]
    for ch, v in ik["by_channel"].items():
        L.append("| %s | %d | %d | **%d** |" % (ch, v["seen"], v["killed"], v["usable"]))
    L += ["", "**The channel decides the ratio, not the screening.** If a channel's usable column stays "
              "at zero across hunts, stop hunting there and say so in `06_RESEARCH/boards/SOURCES.md`.", ""]
    return L


def render_breakdown(title, b):
    if not b:
        return []
    L = ["**%s**" % title, "", "| | submitted | interviewed |", "|---|---:|---:|"]
    for k, v in b.items():
        L.append("| %s | %d | %d |" % (k, v["submitted"], v["interviewed"]))
    return L + [""]


def render(c, problems, ledge, name):
    L = []
    if problems:
        L += ["# FUNNEL, CANNOT RUN", "", "Generated %s." % c.get("generated", "unknown"), "",
              "**This is a fault in this script's own setup or in the ledger's shape, NOT a statement "
              "about the search. No number here is real, because none was computed.**", ""]
        L += ["- " + p for p in problems]
        L += ["", "**Do not report any figure from this file. Fix the fault, then re-run.**"]
        return "\n".join(L) + "\n"

    L += ["# FUNNEL, %s" % name, "", "**Computed %s from `04_RECORD/LEDGER.tsv`, THE RECORD.** Never "
          "hand-count. Re-run `python3 07_OPS/funnel.py` instead." % c["generated"], ""]
    if not c["submitted"]:
        L += ["**No applications in the ledger yet.** Zero is a real count on a fresh install. "
              "The first confirmed submission adds the first row.", ""]
    L += ["| | |", "|---|---:|",
          "| **Applications submitted** | **%d** |" % c["submitted"],
          "| Open, no answer yet | %d |" % c["open"],
          "| Rejected | %d |" % c["rejected"],
          "| Live at interview stage | %d |" % c["live_interview"],
          "| **Offers accepted** | **%d** |" % c["accepted"],
          "| **Ever reached a screen or interview** | **%d** |" % c["ever_interviewed"],
          "| Withdrawn (VOID, not counted above) | %d |" % c["voided"], ""]
    if c["interview_rate_all"] is not None:
        L += ["**Interview rate: %.1f%% of everything submitted**, and **%.1f%% of the %d that got an "
              "answer.**" % (c["interview_rate_all"] * 100, (c["interview_rate_decided"] or 0) * 100,
                             c["decided"]), ""]
    if c["target_interview_rate"]:
        verdict = ("**BELOW the target.** The weekly review looks for the cause." if c["below_target_rate"]
                   else "(judged only once there are 20 or more applications)" if c["submitted"] < 20
                   else "At or above the target.")
        L += ["Target interview rate %.1f%%. %s" % (c["target_interview_rate"] * 100, verdict), ""]
    if c["applications_per_interview"]:
        L += ["**One interview has cost %s applications so far.**" % c["applications_per_interview"], ""]
    if c["velocity_per_day"]:
        L += ["Velocity **%.2f applications a day** across %d days of dated rows. **%d row(s) carry no "
              "application date and are left out of that rate.**"
              % (c["velocity_per_day"], c["span_days"], c["undated"]), ""]
    if c["target"]:
        more = ("At the current rate that is about %d more applications." % c["needed_at_current_rate"]
                if c["needed_at_current_rate"] is not None else "No rate yet: it needs two dated rows.")
        L += ["**%d days to %s.** %s" % (c["days_to_target"], c["target"], more), ""]
    if c["stale"]:
        L += ["## %d STALE, no movement in over %d days. Not \"under review\"." % (c["stale"], c["stale_days"]), ""]
        L += ["- " + r for r in c["stale_rows"]] + [""]
    if c["submitted"]:
        L += ["## By track, board and letter", ""]
        L += render_breakdown("By track", c["by_track"])
        L += render_breakdown("By board", c["by_board"])
        L += render_breakdown("By letter type", c["by_letter"])
    L += render_intake(*intake(ledge))
    L += ["*Counts cover SUBMITTED applications only. Roles screened out or never submitted are "
          "pipeline context, not conversion data, and stay in the Application Log.*", "",
          ledgecfg.credit({"system_name": name})]
    return "\n".join(L) + "\n"


SELF_TEST = [
    ("a good row",        "ACo\tA role\t2026-08-01\tOPEN\t2026-08-01\tNO", True),
    ("a full ten-field row", "ACo\tA role\t2026-08-01\tOPEN\t2026-08-01\tNO\tIndeed\tA\ttailored\tNO", True),
    ("five fields",       "ACo\tA role\t2026-08-01\tOPEN\tNO", False),
    ("bad outcome",       "ACo\tA role\t2026-08-01\tPENDING\t2026-08-01\tNO", False),
    ("bad interviewed",   "ACo\tA role\t2026-08-01\tOPEN\t2026-08-01\tmaybe", False),
    ("unknown dates ok",  "ACo\tA role\tUNKNOWN\tREJECTED\tUNKNOWN\tYES", True),
    ("VOID parses",       "ACo\tA role\t2026-08-01\tVOID\t2026-08-01\tNO", True),
    ("ACCEPTED parses",   "ACo\tA role\t2026-08-01\tACCEPTED\t2026-09-01\tYES", True),
    ("UNDATABLE parses",  "ACo\tA role\tUNDATABLE\tREJECTED\t2026-08-01\tNO", True),
    ("undatable is case insensitive", "ACo\tA role\tundatable\tREJECTED\t2026-08-01\tNO", True),
]


def self_test():
    print("SELF TEST. A funnel that cannot fail is a funnel nobody should trust.\n")
    print("The point is the MALFORMED cases: a row this script does not understand must be")
    print("REPORTED, never skipped into a smaller total.\n")
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "LEDGER.tsv")
        for name, line, should_load in SELF_TEST:
            io.open(path, "w", encoding="utf-8").write("# header\n" + line + "\n")
            rows, problems = load(path)
            loaded = bool(rows) and not problems
            ok = loaded == should_load
            bad += not ok
            print("  [%s] %-30s expected %-7s got %s" % ("ok " if ok else "BAD", name,
                  "load" if should_load else "REJECT", "load" if loaded else "REJECT"))
        io.open(path, "w", encoding="utf-8").write("# only comments\n")
        rows, problems = load(path)
        ok = rows == [] and not problems
        bad += not ok
        print("  [%s] %-30s expected zero rows, no problem" % ("ok " if ok else "BAD", "an empty ledger"))
        rows, problems = load(os.path.join(td, "missing.tsv"))
        ok = rows is None and problems
        bad += not ok
        print("  [%s] %-30s expected CANNOT RUN" % ("ok " if ok else "BAD", "a missing ledger"))
        today = datetime.date(2026, 9, 1)
        io.open(path, "w", encoding="utf-8").write(
            "A\tr\t2026-08-01\tOPEN\t2026-08-01\tNO\n"
            "B\tr\t2026-08-02\tINTERVIEW\t2026-08-20\tYES\n"
            "C\tr\t2026-08-03\tVOID\t2026-08-03\tNO\n")
        c = compute(load(path)[0], today, None, 21, 0)
        ok = c["submitted"] == 2 and c["voided"] == 1 and c["stale"] == 1 and c["ever_interviewed"] == 1
        bad += not ok
        print("  [%s] %-30s VOID left out, one stale row, one interview" % ("ok " if ok else "BAD", "the arithmetic"))
        for sysname, want in (("Atlas Hunt", "Atlas Hunt, built on Ledge by Saulog Enterprises"),
                              ("", "Ledge by Saulog Enterprises"), ("ledge", "Ledge by Saulog Enterprises")):
            md = render(c, [], td, sysname or "Ledge")
            ok = md.rstrip("\n").splitlines()[-1] == want
            bad += not ok
            print("  [%s] %-30s footer %r" % ("ok " if ok else "BAD", "the credit footer", want))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust a number this script prints." % bad)
        return 1
    print("All %d cases correct." % (len(SELF_TEST) + 6))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--target", default=None, help="YYYY-MM-DD; default goals.timeline.offer_by")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()

    today = datetime.date.today()
    try:
        ledge = str(ledgecfg.home())
        cfg = ledgecfg.config()
        out_md = str(ledgecfg.path("04_RECORD", "FUNNEL.md"))
        out_json = str(ledgecfg.path("04_RECORD", "FUNNEL.json"))
        ledger = a.ledger or str(ledgecfg.path("04_RECORD", "LEDGER.tsv"))
    except (OSError, ValueError) as exc:
        print("FUNNEL, CANNOT RUN: %s" % exc)
        return 2
    metrics = cfg.get("metrics") or {}
    stale_days = metrics.get("stale_days") if isinstance(metrics.get("stale_days"), int) else 21
    target_rate = metrics.get("target_interview_rate") or 0
    target_s = a.target or ((cfg.get("goals") or {}).get("timeline") or {}).get("offer_by") or ""
    problems = []
    target = None
    if target_s:
        try:
            target = datetime.date.fromisoformat(target_s)
        except ValueError:
            problems.append("target date %r is not YYYY-MM-DD" % target_s)
    name = str(cfg.get("system_name") or "").strip() or "Ledge"

    rows, lp = load(ledger)
    problems += lp
    c = compute(rows, today, target, stale_days, target_rate) if rows is not None and not problems \
        else {"generated": today.isoformat()}
    md = render(c, problems, ledge, name)
    io.open(out_md, "w", encoding="utf-8").write(md)
    ik = intake(ledge)
    io.open(out_json, "w", encoding="utf-8").write(
        json.dumps({"problems": problems, **c, "intake": {"stats": ik[0], "problems": ik[1]}}, indent=2) + "\n")
    if not a.quiet:
        print(md)
    if problems:
        return 2
    return 1 if (c["stale"] or c["below_target_rate"]) else 0


if __name__ == "__main__":
    sys.exit(main())
