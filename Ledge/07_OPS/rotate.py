#!/usr/bin/env python3
"""
ROTATE. Shrinks an oversized append-only log into a dated archive, live file kept small.

WHY THIS EXISTS
  `tidy.py` reports logs over its SOFT_CAP_KB (100 KB) and never moves them, because a log is
  evidence. But a 400 KB claims.jsonl costs hundreds of thousands of characters every time an
  agent reads it, and reading is most of what a session pays for. This script is the rotate
  step: it never deletes a line. Old entries move sideways into `<dir>/_archive/<name>-archive.<ext>`
  and the live file keeps the recent tail.

THE ORDER THAT MAKES IT SAFE
  1. append the old entries to the archive
  2. check the archive grew by exactly those bytes
  3. only then rewrite the live file (to a temp file, swapped in at once)
  If the process dies between 1 and 3, the worst case is a duplicate, never a loss.

WHAT IT ROTATES
  The LEDGERS listed in `tidy.py` (one list, one place to change it), when over tidy.SOFT_CAP_KB.
  LEDGER.tsv, PARKED.tsv and the other KEEP files never rotate: the checks read them whole.

HOW MUCH IS KEPT
  Line files (.jsonl, .tsv): the leading block of `#` comment lines is always kept, then the
  last N lines. Markdown: the preamble before the first entry is always kept, then the last N
  entries, never cut in half. Application Log entries start with `### `; other markdown splits
  on `## `. Headings inside ``` code blocks are not entries.
    07_OPS/claims.jsonl            200 lines   verify.py reads --since 1, and a weekly pass --since 7
    09_LEARNING/LESSONS.jsonl       60 lines
    04_RECORD/Application Log.md    40 entries (ledger_check.py and verify.py read the archive too)
    02_ENGINE/build_log.tsv        500 lines
  Anything else: 200 lines, printed so it is never silent.

USAGE
  python3 07_OPS/rotate.py --dry-run          <- always run this first
  python3 07_OPS/rotate.py                    <- rotates every log over the cap
  python3 07_OPS/rotate.py --file 07_OPS/claims.jsonl
  python3 07_OPS/rotate.py --self-test

EXIT CODES
  0  clean, or rotated   1  dry run found work to do   2  cannot run, a setup fault
"""
import argparse
import datetime
import io
import os
import re
import sys
import tempfile

OPS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OPS)
import tidy  # noqa: E402  (LEDGERS, KEEP and SOFT_CAP_KB live there, once)

TAIL = {
    "07_OPS/claims.jsonl": ("lines", 200),
    "09_LEARNING/LESSONS.jsonl": ("lines", 60),
    "04_RECORD/Application Log.md": ("entries", 40),
    "02_ENGINE/build_log.tsv": ("lines", 500),
}
DEFAULT_TAIL = ("lines", 200)
ENTRY_HEADING = {"04_RECORD/Application Log.md": "### "}


def archive_path(rel_path):
    d, name = os.path.split(rel_path)
    stem, ext = os.path.splitext(name)
    return os.path.join(d, "_archive", f"{stem}-archive{ext}")


def split_lines(text):
    """(header, rows). header is the leading block of '#' comment lines, kept forever."""
    lines = text.splitlines(keepends=True)
    i = 0
    while i < len(lines) and lines[i].lstrip().startswith("#"):
        i += 1
    return "".join(lines[:i]), lines[i:]


def split_entries(text, heading="## "):
    """(preamble, entries), or (None, None) when there is no entry heading outside a code block."""
    starts, pos, fenced = [], 0, False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith(heading):
            starts.append(pos)
        pos += len(line)
    if not starts:
        return None, None
    bounds = starts + [len(text)]
    return text[:starts[0]], [text[bounds[i]:bounds[i + 1]] for i in range(len(starts))]


def plan(path, rel_path):
    """(kind, kept_head, archived, kept_tail), or None when nothing would move."""
    text = io.open(path, encoding="utf-8").read()
    unit, keep_n = TAIL.get(rel_path, DEFAULT_TAIL)
    if rel_path.endswith(".md"):
        preamble, entries = split_entries(text, ENTRY_HEADING.get(rel_path, "## "))
        if entries is not None:
            if len(entries) <= keep_n:
                return None
            return "entries", preamble, entries[:-keep_n], entries[-keep_n:]
        keep_n = DEFAULT_TAIL[1]
    header, rows = split_lines(text)
    if len(rows) <= keep_n:
        return None
    return "lines", header, rows[:-keep_n], rows[-keep_n:]


def rotate_one(rel_path, dry_run):
    rel_path = rel_path.replace(os.sep, "/")
    if rel_path in tidy.KEEP:
        return "error", f"{rel_path} is a KEEP file. It is read whole by the checks and never rotates."
    path = os.path.join(tidy.LEDGE, rel_path)
    if not os.path.abspath(path).startswith(os.path.abspath(tidy.LEDGE) + os.sep):
        return "error", f"{rel_path} is outside LEDGE_HOME"
    if not os.path.isfile(path):
        return None, f"not found, skipped: {rel_path}"
    before = os.path.getsize(path)
    if before <= tidy.SOFT_CAP_KB * 1024:
        return "clean", f"{rel_path}: {before / 1024:.1f} KB, under {tidy.SOFT_CAP_KB} KB, nothing to do"
    got = plan(path, rel_path)
    if got is None:
        return "clean", f"{rel_path}: {before / 1024:.1f} KB, but the whole file is inside the kept tail"
    kind, kept_head, archived, kept_tail = got
    arch_rel = archive_path(rel_path)
    n, noun = len(archived), kind
    if dry_run:
        return "found", f"{rel_path}: {before / 1024:.1f} KB, {n} {noun} would move to {arch_rel}, {len(kept_tail)} stay"

    arch = os.path.join(tidy.LEDGE, arch_rel)
    os.makedirs(os.path.dirname(arch), exist_ok=True)
    stamp = datetime.date.today().isoformat()
    marker = f"# ROTATED {stamp}, {n} {noun} moved here from {rel_path}. Nothing dropped.\n"
    data = (marker + "".join(archived)).encode("utf-8")
    old_size = os.path.getsize(arch) if os.path.exists(arch) else 0
    with open(arch, "ab") as f:
        f.write(data)
    if os.path.getsize(arch) - old_size != len(data):
        return "error", (f"{rel_path}: the archive write did not land as written. LIVE FILE NOT TOUCHED. "
                         "Re-run once this is understood.")
    note = (f"<!-- ROTATED {stamp}: {n} {noun} moved to `{arch_rel}`. Nothing deleted, only moved. -->\n"
            if rel_path.endswith(".md") else f"# ROTATED {stamp}: {n} {noun} moved to {arch_rel}. Nothing deleted.\n")
    new_live = kept_head + note + "".join(kept_tail)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".rotate-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(new_live)
    os.replace(tmp, path)
    return "rotated", (f"{rel_path}: {before / 1024:.1f} KB to {os.path.getsize(path) / 1024:.1f} KB, "
                       f"{n} {noun} archived to {arch_rel}")


def targets():
    return sorted(r for r in tidy.LEDGERS if os.path.exists(os.path.join(tidy.LEDGE, r)))


def self_test():
    print("SELF TEST. Rotation must move old entries and lose nothing.\n")
    bad = 0
    old_home, old_cap = tidy.LEDGE, tidy.SOFT_CAP_KB
    with tempfile.TemporaryDirectory() as h:
        tidy.LEDGE, tidy.SOFT_CAP_KB = h, 1
        try:
            os.makedirs(os.path.join(h, "07_OPS"))
            os.makedirs(os.path.join(h, "04_RECORD"))
            claims = "# a header line\n# a second header line\n" + "".join(
                '{"n": %d, "pad": "%s"}\n' % (i, "x" * 20) for i in range(300))
            io.open(os.path.join(h, "07_OPS/claims.jsonl"), "w", encoding="utf-8").write(claims)
            log = ("# Application Log\n\n## Entry shape\n\n```\n### YYYY-MM-DD  <COMPANY>  <EVENT>\n```\n\n## Journal\n\n"
                   + "".join("### 2027-01-%02d 09:00  Example %d, Analyst  SUBMITTED\n- what happened: %s\n\n"
                             % (i % 28 + 1, i, "y" * 40) for i in range(60)))
            io.open(os.path.join(h, "04_RECORD/Application Log.md"), "w", encoding="utf-8").write(log)

            def ok(name, cond):
                nonlocal bad
                bad += not cond
                print(f"  [{'ok ' if cond else 'BAD'}] {name}")

            st, _ = rotate_one("07_OPS/claims.jsonl", True)
            ok("dry run reports work and changes nothing",
               st == "found" and io.open(os.path.join(h, "07_OPS/claims.jsonl"), encoding="utf-8").read() == claims)
            st, msg = rotate_one("07_OPS/claims.jsonl", False)
            live = io.open(os.path.join(h, "07_OPS/claims.jsonl"), encoding="utf-8").read()
            arch = io.open(os.path.join(h, "07_OPS/_archive/claims-archive.jsonl"), encoding="utf-8").read()
            body = lambda t: [x for x in t.splitlines() if x.startswith("{")]
            ok("claims rotated", st == "rotated")
            ok("both header lines kept on the live file", live.startswith("# a header line\n# a second header line\n"))
            ok("200 lines stay live", len(body(live)) == 200)
            ok("no line lost, none doubled", sorted(body(live) + body(arch)) == sorted(body(claims)))
            st, _ = rotate_one("04_RECORD/Application Log.md", False)
            live = io.open(os.path.join(h, "04_RECORD/Application Log.md"), encoding="utf-8").read()
            arch = io.open(os.path.join(h, "04_RECORD/_archive/Application Log-archive.md"), encoding="utf-8").read()
            ok("log rotated by ### entry", st == "rotated" and live.count("SUBMITTED") == 40)
            ok("preamble and the code block example kept", "## Entry shape" in live and "<COMPANY>" in live
               and "<COMPANY>" not in arch)
            ok("no entry lost", live.count("SUBMITTED") + arch.count("SUBMITTED") == 60)
            st, _ = rotate_one("04_RECORD/LEDGER.tsv", False)
            ok("LEDGER.tsv is refused, it never rotates", st == "error")
            st, _ = rotate_one("../outside.jsonl", False)
            ok("a path outside LEDGE_HOME is refused", st == "error")
        finally:
            tidy.LEDGE, tidy.SOFT_CAP_KB = old_home, old_cap
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not rotate with this script.")
        return 1
    print("All cases correct.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="one Ledge-relative path, instead of every known log")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not os.path.isdir(os.path.join(tidy.LEDGE, "00_ME")):
        print(f"CANNOT RUN: {tidy.LEDGE} does not look like the Ledge folder. Setup fault, not a finding.")
        return 2
    files = [a.file] if a.file else targets()
    if not files:
        print("No known log exists on disk yet. Nothing to do.")
        return 0
    found = False
    for f in files:
        try:
            status, msg = rotate_one(f, a.dry_run)
        except OSError as exc:
            print(f"CANNOT RUN on {f}: {exc}")
            return 2
        if status is None:
            print(msg)
            continue
        if status == "error":
            print(f"ERROR   {msg}")
            return 2
        found |= status == "found"
        print({"clean": "CLEAN  ", "found": "FOUND  ", "rotated": "ROTATED"}[status], msg)
    if a.dry_run:
        print("\nNothing rotated. Run without --dry-run to rotate.")
        return 1 if found else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
