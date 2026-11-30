#!/usr/bin/env python3
"""
tracker.py, the only safe way to write 04_RECORD/LEDGER.tsv.

LEDGER.tsv is THE RECORD: one row per SUBMITTED application, append only. Pasting rows by hand
is how a record drifts, so every agent writes through this script, and it refuses what would
damage the record.

WHAT IT REFUSES (the whole batch, nothing is written)
  - an applied date that is missing, a placeholder (UNKNOWN, TBD, n/a), not YYYY-MM-DD, or in
    the future. The cheapest moment to have a date is the moment the row is written; after that
    it is archaeology. An undated row also shrinks the velocity the owner steers by, silently.
  - an outcome, interviewed, letter or contact value outside the header's list
  - a track id that is not in 00_ME/ledge.config.json (skipped while on the example config)
  - a company in 04_RECORD/COMPANY-BANS.tsv (the owner ruled it out)
  - a tab, line break, em dash or en dash inside a value

WHAT IT SKIPS (and says so): a company and role already in the ledger. Role text is compared
after removing gender tags like (m/f/d), punctuation, small words and a trailing ", <city>", so
"Junior Analyst, London" and "Junior Analyst (m/f/d)" are the same role. A re-run is a no-op.

WHAT IT WARNS ABOUT, never blocks: a company that already has rows (volume at one employer
reads as scattershot; a human decides).

HOW IT WRITES
  --add: appends, then re-reads the file and checks it grew by exactly the bytes written and
  that every new row is there. If not, it cuts the file back to its old size and exits 1.
  --update: changes only outcome, last_event and interviewed on rows that exist, writes a
  temporary file and swaps it in, then re-reads and checks nothing else moved. interviewed never
  goes from YES back to NO.

USAGE
  python3 07_OPS/tracker.py --add rows.json [--dry-run]
  python3 07_OPS/tracker.py --update changes.json [--dry-run]
  python3 07_OPS/tracker.py --self-test

  rows.json is a list of objects with the header's names:
    [{"company": "Example GmbH", "role": "Junior Analyst", "applied": "2027-01-15",
      "board": "Indeed", "track": "A", "letter": "tailored", "contact": "NO"}]
    outcome defaults to OPEN, last_event to the applied date, interviewed to NO.
  changes.json:
    [{"company": "Example GmbH", "role": "Junior Analyst", "outcome": "INTERVIEW",
      "last_event": "2027-01-29", "interviewed": "YES"}]

EXIT CODES
  0  written (or nothing to write)   1  refused, or the write did not check out   2  cannot run
"""
import argparse
import datetime
import io
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

FIELDS = ("company", "role", "applied", "outcome", "last_event", "interviewed",
          "board", "track", "letter", "contact")
OUTCOMES = ("OPEN", "REJECTED", "INTERVIEW", "ACCEPTED", "VOID")
LETTERS = ("none", "template", "tailored")
YES_NO = ("YES", "NO")
PLACEHOLDERS = {"", "UNKNOWN", "UNDATABLE", "TBD", "TBC", "N/A", "NA", "-", "--", "NONE",
                "NULL", "?", "PENDING", "NOT STATED"}
BAD_CHARS = {"\t": "a tab", "\n": "a line break", "\r": "a line break",
             chr(0x2014): "an em dash", chr(0x2013): "an en dash"}


def norm_company(s):
    return " ".join(re.sub(r"[^a-z0-9& ]", " ", (s or "").lower()).split())


def norm_role(s, cities=()):
    s = (s or "").strip().lower()
    parts = [p.strip() for p in s.split(",")]
    if len(parts) > 1 and (parts[-1] in cities or parts[-1] in ("remote", "hybrid", "onsite", "on-site")):
        s = ",".join(parts[:-1])
    s = re.sub(r"\((?:[mfwdx]\s*[/|,]\s*)+[mfwdx]\)", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\b(the|a|an|and|of|for|at|in|to)\b", " ", s)
    return " ".join(s.split())


def _iso(s):
    try:
        return datetime.date.fromisoformat(str(s).strip())
    except ValueError:
        return None


def read_rows(path):
    rows = []
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = [x.strip() for x in line.rstrip("\n").split("\t")]
        rows.append((n, dict(zip(FIELDS, p + [""] * (len(FIELDS) - len(p))))))
    return rows


def context():
    """Everything the gates need, read once. Raises on a setup fault."""
    ledger = str(ledgecfg.path("04_RECORD", "LEDGER.tsv"))
    if not os.path.isfile(ledger):
        raise FileNotFoundError(f"{ledger} does not exist")
    bans = set()
    bans_path = ledgecfg.path("04_RECORD", "COMPANY-BANS.tsv")
    if bans_path.is_file():
        for line in io.open(bans_path, encoding="utf-8"):
            if line.strip() and not line.lstrip().startswith("#"):
                bans.add(norm_company(line.split("\t")[0]))
    tracks, cities = None, set()
    if ledgecfg.path("00_ME", "ledge.config.json").is_file():
        cfg_tracks = [t for t in (ledgecfg.config().get("tracks") or []) if isinstance(t, dict)]
        tracks = {str(t.get("id")) for t in cfg_tracks}
        cities = {str(c).strip().lower() for t in cfg_tracks for c in (t.get("cities") or [])}
    return {"ledger": ledger, "bans": bans, "tracks": tracks, "cities": cities}


def full_row(r):
    if isinstance(r.get("values"), list):
        r = dict(zip(FIELDS, [str(v) for v in r["values"]]))
    out = {k: str(r.get(k, "") if r.get(k) is not None else "").strip() for k in FIELDS}
    out["outcome"] = out["outcome"] or "OPEN"
    out["last_event"] = out["last_event"] or out["applied"]
    out["interviewed"] = out["interviewed"] or "NO"
    out["letter"] = out["letter"] or "none"
    out["contact"] = out["contact"] or "NO"
    return out


def row_problems(i, r, ctx, today):
    who = "row %d, %s / %s" % (i + 1, r["company"] or "?", r["role"] or "?")
    bad = []
    for k, v in r.items():
        for ch, name in BAD_CHARS.items():
            if ch in v:
                bad.append(f"{who}: {k} holds {name}")
    if not r["company"] or not r["role"]:
        bad.append(f"{who}: company and role are both required")
    a = r["applied"]
    if a.upper() in PLACEHOLDERS:
        bad.append(f"{who}: applied date is a placeholder ({a or 'empty'}). A row written now has a real date.")
    elif not _iso(a):
        bad.append(f"{who}: applied date {a!r} is not YYYY-MM-DD")
    elif _iso(a) > today:
        bad.append(f"{who}: applied date {a} is in the future")
    le = _iso(r["last_event"])
    if not le or le > today or (_iso(a) and le < _iso(a)):
        bad.append(f"{who}: last_event {r['last_event']!r} must be a real date, not before applied, not in the future")
    if r["outcome"] not in OUTCOMES:
        bad.append(f"{who}: outcome {r['outcome']!r} is not one of {', '.join(OUTCOMES)}")
    for k in ("interviewed", "contact"):
        if r[k] not in YES_NO:
            bad.append(f"{who}: {k} {r[k]!r} is not YES or NO")
    if r["letter"] not in LETTERS:
        bad.append(f"{who}: letter {r['letter']!r} is not one of {', '.join(LETTERS)}")
    if ctx["tracks"] is not None and r["track"] not in ctx["tracks"]:
        bad.append(f"{who}: track {r['track']!r} is not a track id in the config ({', '.join(sorted(ctx['tracks']))})")
    if norm_company(r["company"]) in ctx["bans"]:
        bad.append(f"{who}: {r['company']} is in COMPANY-BANS.tsv. The owner ruled it out.")
    return bad


def add(rows, ctx, dry=False, today=None):
    today = today or datetime.date.today()
    rows = [full_row(r) for r in rows]
    bad = [p for i, r in enumerate(rows) for p in row_problems(i, r, ctx, today)]
    if bad:
        print("REFUSED. No row was written.")
        for b in bad:
            print("   ", b)
        return 1
    existing = read_rows(ctx["ledger"])
    have = {(norm_company(r["company"]), norm_role(r["role"], ctx["cities"])) for _, r in existing}
    new, skipped, warnings = [], [], []
    for r in rows:
        key = (norm_company(r["company"]), norm_role(r["role"], ctx["cities"]))
        if key in have:
            skipped.append(f"{r['company']} / {r['role']} is already in the ledger")
            continue
        prior = [x for _, x in existing if norm_company(x["company"]) == key[0]]
        if prior:
            warnings.append(f"{r['company']}: {len(prior)} earlier application(s) here: "
                            + "; ".join(f"{x['role'][:40]} ({x['outcome']})" for x in prior))
        have.add(key)
        new.append(r)
    for s in skipped:
        print("  SKIP ", s)
    for w in warnings:
        print("  !! REPEAT EMPLOYER:", w)
    if not new:
        print("Nothing new to write.")
        return 0
    text = "".join("\t".join(r[k] for k in FIELDS) + "\n" for r in new)
    if dry:
        print("DRY RUN. Would append %d row(s):" % len(new))
        print(text, end="")
        return 0
    with open(ctx["ledger"], "rb") as f:
        old = f.read()
    if old and not old.endswith(b"\n"):
        text = "\n" + text
    data = text.encode("utf-8")
    with open(ctx["ledger"], "ab") as f:
        f.write(data)
    after = read_rows(ctx["ledger"])
    got = {(norm_company(r["company"]), norm_role(r["role"], ctx["cities"])) for _, r in after}
    grew = os.path.getsize(ctx["ledger"]) - len(old)
    missing = [r for r in new if (norm_company(r["company"]), norm_role(r["role"], ctx["cities"])) not in got]
    if grew != len(data) or missing:
        with open(ctx["ledger"], "r+b") as f:
            f.truncate(len(old))
        print("FAILED. The write did not check out (grew %d bytes, expected %d; %d row(s) missing). "
              "The ledger was cut back to its old size." % (grew, len(data), len(missing)))
        return 1
    for r in new:
        print("  WROTE", r["company"], "/", r["role"], r["applied"])
    print("OK. %d row(s) appended to 04_RECORD/LEDGER.tsv." % len(new))
    return 0


def update(changes, ctx, dry=False, today=None):
    today = today or datetime.date.today()
    with open(ctx["ledger"], encoding="utf-8") as f:
        lines = f.read().splitlines(keepends=True)
    bad, plan = [], {}
    rows = read_rows(ctx["ledger"])
    for i, ch in enumerate(changes):
        who = "change %d, %s / %s" % (i + 1, ch.get("company", "?"), ch.get("role", "?"))
        key = (norm_company(ch.get("company")), norm_role(ch.get("role"), ctx["cities"]))
        hits = [(n, r) for n, r in rows if (norm_company(r["company"]), norm_role(r["role"], ctx["cities"])) == key]
        if len(hits) != 1:
            bad.append(f"{who}: matches {len(hits)} ledger rows, needs exactly 1")
            continue
        n, r = hits[0]
        new = dict(r)
        for k in ("outcome", "last_event", "interviewed"):
            if ch.get(k):
                new[k] = str(ch[k]).strip()
        extra = set(ch) - {"company", "role", "outcome", "last_event", "interviewed"}
        if extra:
            bad.append(f"{who}: only outcome, last_event and interviewed may change, not {', '.join(sorted(extra))}")
        if r["interviewed"] == "YES" and new["interviewed"] != "YES":
            bad.append(f"{who}: interviewed stays YES once it is YES")
        if new["last_event"] == r["last_event"] and new["outcome"] != r["outcome"]:
            bad.append(f"{who}: a new outcome needs the date it happened in last_event")
        bad += [who + ":" + p.split(":", 1)[1] for p in row_problems(0, new, dict(ctx, tracks=None, bans=set()), today)
                if ": applied date" not in p]
        plan[n] = new
    if bad:
        print("REFUSED. Nothing was changed.")
        for b in bad:
            print("   ", b)
        return 1
    if not plan:
        print("Nothing to change.")
        return 0
    out = list(lines)
    for n, new in plan.items():
        width = len(lines[n - 1].rstrip("\n").split("\t"))
        out[n - 1] = "\t".join([new[k] for k in FIELDS][:max(width, 6)]) + "\n"
    for n in sorted(plan):
        print("  %s line %d: %s" % ("WOULD SET" if dry else "SET", n, "\t".join(plan[n][k] for k in FIELDS[:6])))
    if dry:
        return 0
    d = os.path.dirname(ctx["ledger"])
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".ledger-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("".join(out))
    os.replace(tmp, ctx["ledger"])
    after = io.open(ctx["ledger"], encoding="utf-8").read().splitlines(keepends=True)
    moved = [i + 1 for i, (a, b) in enumerate(zip(lines, after)) if a != b and (i + 1) not in plan]
    if len(after) != len(lines) or moved:
        with open(ctx["ledger"], "w", encoding="utf-8") as f:
            f.write("".join(lines))
        print("FAILED. Other lines moved (%s); the old ledger was written back." % moved)
        return 1
    print("OK. %d row(s) updated." % len(plan))
    return 0


def self_test():
    print("SELF TEST. Each gate must refuse the input built to break it.\n")
    bad = 0
    today = datetime.date(2027, 2, 1)
    with tempfile.TemporaryDirectory() as h:
        led = os.path.join(h, "LEDGER.tsv")
        io.open(led, "w", encoding="utf-8").write("# header\n")
        ctx = {"ledger": led, "bans": {"banned co"}, "tracks": {"A"}, "cities": {"london"}}
        good = {"company": "Example GmbH", "role": "Junior Analyst", "applied": "2027-01-15",
                "board": "Indeed", "track": "A", "letter": "tailored", "contact": "NO"}

        def case(name, want, fn):
            nonlocal bad
            import contextlib
            with contextlib.redirect_stdout(io.StringIO()):
                got = fn()
            ok = got == want
            bad += not ok
            print("  [%s] %-52s expected exit %d, got %d" % ("ok " if ok else "BAD", name, want, got))

        for name, patch in [("a placeholder date", {"applied": "UNKNOWN"}), ("a date in the future", {"applied": "2027-03-01"}),
                            ("a loose date", {"applied": "15.01.2027"}), ("an invented outcome", {"outcome": "PENDING"}),
                            ("a track not in the config", {"track": "Z"}), ("a banned company", {"company": "Banned Co"}),
                            ("an em dash in a value", {"role": "Analyst " + chr(0x2014) + " data"}),
                            ("a tab in a value", {"board": "In\tdeed"}), ("a bad letter value", {"letter": "yes"})]:
            case("refuses " + name, 1, lambda p=patch: add([dict(good, **p)], ctx, today=today))
        size = os.path.getsize(led)
        ok = size == len("# header\n")
        bad += not ok
        print("  [%s] %-52s" % ("ok " if ok else "BAD", "nothing was written by a refused batch"))
        case("writes a good row", 0, lambda: add([good], ctx, today=today))
        case("same role with a city and a gender tag is skipped", 0,
             lambda: add([dict(good, role="Junior Analyst (m/f/d), London")], ctx, today=today))
        n = len(read_rows(led))
        bad += n != 1
        print("  [%s] %-52s rows now %d" % ("ok " if n == 1 else "BAD", "the duplicate did not land", n))
        case("an update with no date for the new outcome is refused", 1,
             lambda: update([{"company": "Example GmbH", "role": "Junior Analyst", "outcome": "REJECTED"}], ctx, today=today))
        case("an update to another field is refused", 1,
             lambda: update([{"company": "Example GmbH", "role": "Junior Analyst", "board": "x"}], ctx, today=today))
        case("a good update lands", 0, lambda: update([{"company": "Example GmbH", "role": "Junior Analyst",
              "outcome": "INTERVIEW", "last_event": "2027-01-29", "interviewed": "YES"}], ctx, today=today))
        case("interviewed cannot go back to NO", 1, lambda: update([{"company": "Example GmbH", "role": "Junior Analyst",
              "outcome": "REJECTED", "last_event": "2027-01-30", "interviewed": "NO"}], ctx, today=today))
        r = read_rows(led)[0][1]
        ok = r["outcome"] == "INTERVIEW" and r["interviewed"] == "YES" and r["board"] == "Indeed" \
            and io.open(led, encoding="utf-8").read().startswith("# header\n")
        bad += not ok
        print("  [%s] %-52s" % ("ok " if ok else "BAD", "the update changed only its fields, header kept"))
    print()
    if bad:
        print("%d CASE(S) WRONG. Do not write the ledger with this script." % bad)
        return 1
    print("All cases correct.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--add")
    g.add_argument("--update")
    g.add_argument("--self-test", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    try:
        ctx = context()
        items = json.load(io.open(a.add or a.update, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("CANNOT RUN: %s. Setup fault, not a finding." % exc)
        return 2
    if not isinstance(items, list) or not all(isinstance(x, dict) for x in items):
        print("CANNOT RUN: the JSON file must hold a list of objects.")
        return 2
    return add(items, ctx, a.dry_run) if a.add else update(items, ctx, a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
