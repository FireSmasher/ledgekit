#!/usr/bin/env python3
"""no_dashes.py: keep long dashes out of every channel Ledge writes, when the owner asks for it.

The setting is style.no_em_dashes in 00_ME/ledge.config.json (true by default; readers take the long
dash as a sign of machine writing). When it is false this check is switched off and says so loudly.
The CV checks (country_norms_check.py, cv_stress_test.py) refuse long dashes on a CV either way.

WHY A SEPARATE SCANNER
  A rule enforced in one channel and trusted in the others is not enforced. The rule once lived only
  in the PDF builder, so every CV was clean while the journal, the handoff and the instruction files
  held dozens. This walks every text channel inside LEDGE_HOME: markdown, python, json and jsonl,
  txt, html, csv, and every cell of any .xlsx (needs openpyxl).
  Channels it CANNOT reach, which stay a discipline: text typed into a form in the browser, mail
  drafts, and anything said to the owner in chat. A green run does not cover those.

SKIPPED ON PURPOSE
  _to_delete, __pycache__, .git, 03_SOURCES (the owner's source documents are evidence, never
  edited), postings and survivors-*.json (third-party text kept word for word), and the detectors
  that must hold the characters they hunt (voice_check.py, source_check.py). This file holds none:
  every dash in it is written as a code point.

Usage
  python3 07_OPS/no_dashes.py                     report the whole Ledge, exit 1 if anything is found
  python3 07_OPS/no_dashes.py --paths a.md b.md   report only these files
  python3 07_OPS/no_dashes.py --fix --paths a.md  repair these files in place, backup first
  python3 07_OPS/no_dashes.py --self-test
--fix needs --paths on purpose: never run it over the whole tree. Checker fixtures may quote what they
ban, and a blanket sweep once flattened a test fixture and turned a checker's own self-test red.
Every fixed file is first copied to <file>.bak-nodash-<timestamp> (never over an existing file), and
only files inside LEDGE_HOME are ever written.

Exit codes: 0 clean, fixed, or switched off by config | 1 dashes found | 2 cannot run (never a pass)
"""
import argparse
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402

EM, EN, FIG, BAR, TWO_EM, THREE_EM = (chr(c) for c in (0x2014, 0x2013, 0x2012, 0x2015, 0x2E3A, 0x2E3B))
DASHES = {EM: "em dash", EN: "en dash", FIG: "figure dash", BAR: "horizontal bar",
          TWO_EM: "two-em dash", THREE_EM: "three-em dash"}
SKIP_DIRS = {"_to_delete", "__pycache__", ".git", "03_SOURCES", "postings", "graphify-out"}
SKIP_FILES = {"voice_check.py", "source_check.py"}
TEXT_EXT = {".md", ".py", ".json", ".jsonl", ".txt", ".html", ".csv", ".tsv"}

# Never \s here: \s matches a newline, so "text\n<dash> item" would join two lines. Horizontal space only.
H = r"[^\S\n]"
LONGS = re.escape(EM + BAR + TWO_EM + THREE_EM + FIG)


def repair(t):
    """Replace a dash with punctuation that keeps the pause. Ranges become 'X to Y'. Lines never merge."""
    t = re.sub(r"(\d)" + H + "*[" + re.escape(EN + EM) + "]" + H + r"*(\d)", r"\1 to \2", t)
    t = re.sub(H + "*[" + LONGS + "]" + H + "*", ", ", t)
    t = re.sub(H + "*" + re.escape(EN) + H + "*", ", ", t)
    t = re.sub(r"," + H + r"*,", ",", t)
    t = re.sub(r":" + H + r"*,", ":", t)
    t = re.sub(r"\*\*," + H + r"+", "** ", t)
    t = re.sub(H + r"+," + H + r"*\*\*", " **", t)
    t = re.sub(r"^(#{1,6}) *, *", r"\1 ", t, flags=re.M)
    t = re.sub(r"^([-*>|]) *, *", r"\1 ", t, flags=re.M)
    t = re.sub(r"^ *, *", "", t, flags=re.M)
    return t


def hits_in(t):
    return {ch: t.count(ch) for ch in DASHES if ch in t}


def walk(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
        for f in sorted(fn):
            if f in SKIP_FILES or ".bak" in f or (f.startswith("survivors-") and f.endswith(".json")):
                continue
            ext = os.path.splitext(f)[1].lower()
            if ext in TEXT_EXT or (ext == ".xlsx" and not f.startswith("~$")):
                yield Path(dp) / f


def backup(p):
    """Copy p to a new .bak-nodash-<timestamp> beside it. Never writes over an existing file."""
    b = p.with_name(f"{p.name}.bak-nodash-{time.strftime('%Y%m%d-%H%M%S')}")
    with open(p, "rb") as src, open(b, "xb") as dst:
        dst.write(src.read())
    return b


def scan_xlsx(path, fix=False):
    try:
        import openpyxl
    except ImportError:
        return None, "openpyxl missing, xlsx not scanned"
    wb = openpyxl.load_workbook(path)
    found = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and hits_in(cell.value):
                    found += 1
                    if fix:
                        cell.value = repair(cell.value)
    if fix and found:
        backup(path)
        wb.save(path)
    return found, None


def self_test():
    probe = f"a sentence {EM} with an em dash and a 2020{EN}2024 range"
    multiline = f"first line\n{EM} second line starts with a dash\nthird line"
    clean = "no dashes here at all, just commas"
    fixed, rep = repair(probe), repair(multiline)
    checks = [("a planted em dash and en dash are found", len(hits_in(probe)) == 2),
              ("the repair leaves no dash", not hits_in(fixed)),
              ("a range becomes 'to'", "2020 to 2024" in fixed),
              ("clean text passes", not hits_in(clean)),
              ("the line count is kept", len(rep.splitlines()) == len(multiline.splitlines()) and not hits_in(rep)),
              ("six distinct dash characters are hunted", len(DASHES) == 6 and all(ord(k) > 127 for k in DASHES)),
              ("this file holds no literal dash", not hits_in(Path(__file__).read_text(encoding="utf-8")))]
    for name, good in checks:
        print(f"  [{'ok ' if good else 'BAD'}] {name}")
    ok = all(g for _, g in checks)
    print("\nSELF TEST PASSED." if ok else "\nSELF TEST FAILED. DO NOT TRUST THIS.")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="No long dashes in anything Ledge writes.")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--paths", nargs="+")
    ap.add_argument("--quiet", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    if a.self_test:
        return self_test()
    try:
        style = ledgecfg.config().get("style") or {}
        root = ledgecfg.home()
    except (FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN: {e}")
        return 2
    if style.get("no_em_dashes", True) is False:
        print("NO DASHES CHECK IS OFF: style.no_em_dashes is false in 00_ME/ledge.config.json. Nothing was checked.")
        print("CVs are still checked for long dashes by cv_gate.")
        return 0
    if a.fix and not a.paths:
        print("CANNOT RUN: --fix needs --paths. Never fix the whole tree; name the files.")
        return 2
    if a.paths:
        files = []
        for p in a.paths:
            q = Path(p).expanduser()
            if not q.is_file():
                print(f"CANNOT RUN: no file at {p}")
                return 2
            if a.fix:
                try:
                    q = ledgecfg.path(str(q.resolve()))
                except ValueError as e:
                    print(f"CANNOT RUN: {e}")
                    return 2
            files.append(q)
    else:
        files = list(walk(root))
    total, dirty = 0, []
    try:
        for p in files:
            rel = os.path.relpath(p, root)
            if p.suffix.lower() == ".xlsx":
                n, err = scan_xlsx(p, a.fix)
                if err:
                    print(f"  SKIP {rel}: {err}")
                elif n:
                    total += n
                    dirty.append((rel, f"{n} cells"))
                continue
            try:
                t = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            h = hits_in(t)
            if not h:
                continue
            total += sum(h.values())
            dirty.append((rel, ", ".join(f"{v}x {DASHES[k]}" for k, v in h.items())))
            if a.fix:
                backup(p)
                p.write_text(repair(t), encoding="utf-8")
    except OSError as e:
        print(f"CANNOT RUN: {e}. Files fixed before this one have their .bak-nodash copy beside them.")
        return 2
    if not a.quiet:
        print(f"# NO DASHES{' (FIX MODE)' if a.fix else ''}: scanned {len(files)} file(s) under {root.name}\n")
        for rel, what in dirty:
            print(f"  {'FIXED' if a.fix else 'DIRTY'}  {rel}: {what}")
        print(f"\n  {total} occurrence(s) across {len(dirty)} file(s).")
        print("\n  Not covered, discipline only: text typed into forms, mail drafts, and chat.")
    return 0 if (a.fix or total == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
