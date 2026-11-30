#!/usr/bin/env python3
"""
TIDY. Finds what should not exist, and moves it. Never decides, never deletes.

The rule is "protect the context window" in 00_ME/RULES.md; the procedure is
10_PLAYBOOKS/context-hygiene.md. This script is the mechanical half. It costs nothing to read
because it is run, not read.

WHAT IT FINDS
  BACKUP      .bak, .bak-*, .old, .orig, .backup, ~ files. Superseded by definition.
  JUNK        .DS_Store, Thumbs.db, .pyc, editor swap and lock files.
  NOTE        Progress notes and scan reports ("session notes", "status update", "start here").
  DUPLICATE   Byte-identical files, and "Copy of X" beside X. Moved only outside the protected
              folders; inside them a twin is REPORTED and left for a human.
  LEDGER      Append-only logs. Size reported only, NEVER moved. They rotate (07_OPS/rotate.py).
  KEEP        The record, the config, the facts, the STOP file. Never moved, never rotated.

WHAT IT WILL NOT DO
  It will not delete. It moves to _to_delete/<date>-tidy/ with a MANIFEST.md, and the owner
  empties that folder.
  It will not touch an INSTALL PAIR: a source and the copy installed from it are MEANT to be
  identical. Once a twin finder binned every source file of a pair because they matched their
  installed copies, and which twin died was decided by folder walk order and nothing else.
  It will not move a twin inside 00_ME, 01_PROFILE, 02_ENGINE, 04_RECORD, 07_OPS, 08_AGENTS,
  09_LEARNING, 10_PLAYBOOKS or .claude: two equal files there are usually a template and the
  owner's first copy of it (facts.json copied from facts.example.json is the common case).
  It will not walk 03_SOURCES, 05_OUTPUT, _archive, _to_delete or .git.
  It will not leave LEDGE_HOME: every move is inside the one folder, so it is a rename, never a
  copy across disks that could report success while duplicating.

USAGE
  python3 07_OPS/tidy.py --dry-run     <- always run this first
  python3 07_OPS/tidy.py               <- moves, writes the manifest
  python3 07_OPS/tidy.py --self-test   <- proves the guards fire

EXIT CODES
  0  clean, or moved successfully
  1  found clutter (in --dry-run, this is the "there is work to do" signal)
  2  cannot run. A setup fault, NEVER a finding.
"""
import datetime
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LEDGE = str(ledgecfg.home())

# Append-only logs. Rotated by rotate.py past SOFT_CAP_KB, never moved.
LEDGERS = {
    "09_LEARNING/LESSONS.jsonl",
    "07_OPS/claims.jsonl",
    "04_RECORD/Application Log.md",
    "02_ENGINE/build_log.tsv",
}
# Never moved and never rotated: every check reads them whole.
KEEP = {
    "04_RECORD/LEDGER.tsv", "04_RECORD/PARKED.tsv", "04_RECORD/COMPANY-BANS.tsv",
    "04_RECORD/submit_log.jsonl", "04_RECORD/FUNNEL.md", "04_RECORD/FUNNEL.json",
    "00_ME/ledge.config.json", "01_PROFILE/facts.json", "STOP",
}
SKIP_DIRS = {"_to_delete", ".git", "03_SOURCES", "05_OUTPUT", "_archive"}
PROTECTED_ROOTS = ("00_ME/", "01_PROFILE/", "02_ENGINE/", "04_RECORD/", "07_OPS/", "08_AGENTS/",
                   "09_LEARNING/", "10_PLAYBOOKS/", ".claude/")

BACKUP_RE = re.compile(r"(\.bak($|[-.])|\.old$|~$|\.orig$|\.backup$)", re.I)
JUNK_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
JUNK_RE = re.compile(r"(\.pyc$|^\.~lock\.|\.swp$)", re.I)
NOTE_RE = re.compile(r"(scan report|session (brief|log|starter|notes?)|continuation prompt|"
                     r"status update|start here)", re.I)
COPY_RE = re.compile(r"^Copy of (.+)$")
INSTALL_PAIRS = (("08_AGENTS/_subagents/", ".claude/agents/", ".md"),)

SOFT_CAP_KB = 100   # a ledger past this is due for rotation


def rel(p):
    return os.path.relpath(p, LEDGE).replace(os.sep, "/")


def walk():
    for root, dirs, files in os.walk(LEDGE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield os.path.join(root, f)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def in_install_pair(path):
    r = rel(path)
    return any(r.endswith(ext) and (r.startswith(src) or r.startswith(dst)) for src, dst, ext in INSTALL_PAIRS)


def classify(path):
    """Return (kind, why) or (None, None)."""
    r, name = rel(path), os.path.basename(path)
    if r in KEEP:
        return "KEEP", "the record or the owner's own settings, never moved"
    if r in LEDGERS:
        return "LEDGER", "rotates, never moved"
    if name in JUNK_NAMES or JUNK_RE.search(name):
        return "JUNK", "generated, no information"
    if BACKUP_RE.search(name):
        return "BACKUP", "superseded by the file it shadows"
    if NOTE_RE.search(name):
        return "NOTE", "progress note, disposable"
    return None, None


def find_duplicates(paths):
    """Returns (movable, report_only). The keeper is chosen by sorted path, never walk order."""
    movable, report_only, by_hash = [], [], {}
    for p in sorted(paths, key=lambda x: (0 if rel(x).startswith(PROTECTED_ROOTS) else 1, rel(x))):
        if in_install_pair(p):
            continue
        try:
            if os.path.getsize(p) == 0:
                continue
            m = COPY_RE.match(os.path.basename(p))
            if m and os.path.exists(os.path.join(os.path.dirname(p), m.group(1))):
                why, twin = "'Copy of' beside the original", True
            else:
                h = sha(p)
                if h not in by_hash:
                    by_hash[h] = p
                    continue
                why, twin = f"byte-identical to {rel(by_hash[h])}", True
        except OSError:
            continue
        if twin:
            (report_only if rel(p).startswith(PROTECTED_ROOTS) else movable).append((p, why))
    return movable, report_only


def scan():
    findings, ledgers, candidates = [], [], []
    for p in walk():
        kind, why = classify(p)
        if kind == "LEDGER":
            ledgers.append(p)
        elif kind == "KEEP":
            continue
        elif kind:
            findings.append((kind, p, why))
        else:
            candidates.append(p)
    movable, report_only = find_duplicates(candidates)
    findings += [("DUPLICATE", p, why) for p, why in movable]
    return findings, ledgers, report_only


def report(findings, ledgers, report_only):
    if findings:
        total = sum(os.path.getsize(p) for _, p, _ in findings)
        print(f"CLUTTER FOUND, {len(findings)} files, {total / 1024:.1f} KB\n")
        for kind, p, why in sorted(findings, key=lambda x: -os.path.getsize(x[1])):
            print(f"  {kind:<10} {rel(p):<52} {os.path.getsize(p) / 1024:8.1f} KB   {why}")
    else:
        print("CLUTTER FOUND, none. Nothing to move.")
    if report_only:
        print("\nTWINS IN PROTECTED FOLDERS, reported only. A human decides which one is meant.")
        for p, why in report_only:
            print(f"  {rel(p):<52} {why}")
    print("\nLEDGER SIZES. These are NEVER moved; 07_OPS/rotate.py rotates them.")
    for p in sorted(ledgers, key=lambda x: -os.path.getsize(x)):
        kb = os.path.getsize(p) / 1024
        print(f"  {rel(p):<52} {kb:8.1f} KB" + (f"  ROTATE, over {SOFT_CAP_KB} KB" if kb > SOFT_CAP_KB else ""))


def move(findings):
    stamp = datetime.date.today().isoformat()
    dest = os.path.join(LEDGE, "_to_delete", f"{stamp}-tidy")
    os.makedirs(dest, exist_ok=True)
    manifest = os.path.join(dest, "MANIFEST.md")
    lines = [] if os.path.exists(manifest) else [
        f"# TIDY, {stamp}", "", "Moved by `07_OPS/tidy.py`. **Nothing here was deleted.**",
        "Emptying this folder is the owner's step. To undo a move, move the file back to the path in",
        "the Was column.", "", "| File | Was | Size | Why it was moved |", "|---|---|---|---|"]
    moved = 0
    for kind, p, why in findings:
        base, ext = os.path.splitext(os.path.basename(p))
        target, n = os.path.join(dest, os.path.basename(p)), 1
        while os.path.exists(target):
            target, n = os.path.join(dest, f"{base}({n}){ext}"), n + 1
        size = os.path.getsize(p)
        try:
            os.rename(p, target)
        except OSError as exc:
            print(f"  COULD NOT MOVE {rel(p)}: {exc}")
            continue
        lines.append(f"| `{os.path.basename(target)}` | `{rel(p)}` | {size / 1024:.1f} KB | {kind}, {why} |")
        moved += 1
    with open(manifest, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"\nMoved {moved} files to _to_delete/{stamp}-tidy/ with a MANIFEST.")
    print("NOTHING WAS DELETED. Emptying that folder is the owner's step.")
    return moved


SELF_TEST = [
    ("09_LEARNING/LESSONS.jsonl", "LEDGER"), ("07_OPS/claims.jsonl", "LEDGER"),
    ("04_RECORD/Application Log.md", "LEDGER"), ("02_ENGINE/build_log.tsv", "LEDGER"),
    ("04_RECORD/LEDGER.tsv", "KEEP"), ("04_RECORD/PARKED.tsv", "KEEP"), ("00_ME/ledge.config.json", "KEEP"),
    ("01_PROFILE/facts.json", "KEEP"), ("STOP", "KEEP"),
    ("00_ME/HANDOFF.md.bak", "BACKUP"), ("04_RECORD/LEDGER.tsv.bak-20270101", "BACKUP"),
    ("_x/.DS_Store", "JUNK"), ("07_OPS/__pycache__/x.pyc", "JUNK"),
    ("06_RESEARCH/Scan Report 17 January.md", "NOTE"), ("00_ME/START HERE.md", "NOTE"),
    ("00_ME/HANDOFF.md", None), ("01_PROFILE/14-banned.md", None), ("07_OPS/funnel.py", None),
]


def self_test():
    print("SELF TEST. Every case must land on its expected side. The LEDGER and KEEP cases matter")
    print("most: one of those classified as movable would destroy the record.\n")
    bad = 0
    for r, expect in SELF_TEST:
        got, _ = classify(os.path.join(LEDGE, r))
        bad += got != expect
        print(f"  [{'ok ' if got == expect else 'BAD'}] {r:<46} expected {str(expect):<7} got {got}")
    for r, expect in [("08_AGENTS/_subagents/x.md", True), (".claude/agents/x.md", True),
                      ("06_RESEARCH/notes.md", False)]:
        got = in_install_pair(os.path.join(LEDGE, r))
        bad += got != expect
        print(f"  [{'ok ' if got == expect else 'BAD'}] {r:<46} install pair={got}")
    try:
        movable, _ = find_duplicates([p for p in walk() if classify(p)[0] is None])
        hits = [rel(p) for p, _ in movable if rel(p).startswith(PROTECTED_ROOTS) or in_install_pair(p)]
    except OSError as exc:
        print(f"  could not sweep: {exc}")
        hits = ["sweep failed"]
    bad += bool(hits)
    print(f"  [{'ok ' if not hits else 'BAD'}] live sweep: no protected file is marked movable {hits[:5]}")
    print()
    if bad:
        print(f"{bad} CASE(S) WRONG. Do not run this script until it is fixed.")
        return 1
    print("All cases correct. The guards have fired.")
    return 0


def main():
    if not os.path.isdir(os.path.join(LEDGE, "00_ME")):
        print(f"CANNOT RUN: {LEDGE} does not look like the Ledge folder. Setup fault, not a finding.")
        return 2
    if "--self-test" in sys.argv:
        return self_test()
    try:
        findings, ledgers, report_only = scan()
    except OSError as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        return 2
    report(findings, ledgers, report_only)
    if "--dry-run" in sys.argv:
        print("\nNothing moved. Run without --dry-run to move to _to_delete/.")
        return 1 if findings else 0
    if findings:
        move(findings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
