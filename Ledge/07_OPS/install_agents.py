#!/usr/bin/env python3
"""install_agents.py: copies the delegate definitions into the place Claude Code reads them.

TWO PATHS, ONE SOURCE OF TRUTH
  SOURCE     08_AGENTS/_subagents/*.md   visible, and read by contradiction_check.py, which skips any
                                         folder whose name starts with a dot
  INSTALLED  .claude/agents/*.md         hidden, and what the runtime actually loads

The installed copy is DERIVED. Never hand edit it: edit the source and run this again. It also runs a
drift check and fails loudly when the two disagree, because definitions no checker can read once let
drifted copies carry a wrong language level to real employers.

USAGE (from the Ledge folder)
  python3 07_OPS/install_agents.py            install, then verify
  python3 07_OPS/install_agents.py --check    verify only (the nightly checks run this)

EXIT CODES
  0  installed and identical
  1  drift, or a definition is incomplete
  2  cannot run. A setup fault, never a finding.

It writes only inside LEDGE_HOME/.claude/agents/ and never deletes: an installed file with no source
is reported as an orphan and left alone. Standard library only.
"""
import hashlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def defs(d):
    d = Path(d)
    return {p.name: p for p in sorted(d.glob("*.md")) if p.name != "README.md"} if d.is_dir() else {}


def missing_parts(text):
    """Every definition needs frontmatter with name, description, model and tools, plus the three sections."""
    out = []
    if not text.startswith("---"):
        out.append("frontmatter")
    end = text.find("---", 3)
    head = text[:end if end > 0 else 400]
    for key in ("name", "description", "model", "tools"):
        if f"\n{key}:" not in head:
            out.append(key)
    for sec in ("## OUTPUT FORMAT", "## OBSTACLES ENCOUNTERED", "## TERMINATOR"):
        if sec not in text:
            out.append(sec[3:])
    return out


def run(home, check_only):
    src_dir, dst_dir = Path(home) / "08_AGENTS" / "_subagents", Path(home) / ".claude" / "agents"
    src = defs(src_dir)
    if not src:
        print(f"CANNOT RUN: no definitions in {src_dir}. A setup fault, not a finding.")
        return 2
    bad = {f: m for f, p in src.items() if (m := missing_parts(p.read_text(encoding="utf-8")))}
    if bad:
        print(f"REFUSING TO INSTALL. {len(bad)} definition(s) are incomplete:")
        for f, m in bad.items():
            print(f"  {f:<28} missing: {', '.join(m)}")
        return 1
    if not check_only:
        dst_dir.mkdir(parents=True, exist_ok=True)
    dst = defs(dst_dir)
    drift = []
    for f, p in src.items():
        t = dst_dir / f
        if not t.exists() or sha(p) != sha(t):
            drift.append((f, "not installed" if not t.exists() else "differs from source"))
            if not check_only:
                shutil.copy2(p, t)
    orphans = [f for f in dst if f not in src]
    if check_only and (drift or orphans):
        print(f"DRIFT: {len(drift) + len(orphans)}")
        for f, why in drift:
            print(f"  {f:<28} {why}")
        for f in orphans:
            print(f"  {f:<28} installed but NOT in the source. Hand edited, or orphaned.")
        print("The source is 08_AGENTS/_subagents/. Run again without --check.")
        return 1
    if check_only:
        print(f"No drift. {len(src)} definitions installed and identical to the source.")
        return 0
    for f in orphans:
        print(f"  ORPHAN, left alone: {f}")
    print(f"INSTALLED {len(src)} definitions to .claude/agents/ ({len(drift)} new or updated).")
    return 0


def self_test():
    import tempfile
    ok = True
    good = "---\nname: a\ndescription: d\nmodel: sonnet\ntools: Read\n---\n## OUTPUT FORMAT\n## OBSTACLES ENCOUNTERED\n## TERMINATOR\n"
    with tempfile.TemporaryDirectory() as t:
        s = Path(t) / "08_AGENTS" / "_subagents"
        s.mkdir(parents=True)
        for name, fn, want in [("empty source cannot run", lambda: run(t, True), 2),
                               ("not installed is drift", lambda: (s / "a.md").write_text(good) and run(t, True), 1),
                               ("install works", lambda: run(t, False), 0),
                               ("installed copy has no drift", lambda: run(t, True), 0)]:
            got = fn()
            ok &= got == want
            print(f"  [{'ok ' if got == want else 'BAD'}] {name} (exit {got})")
        (Path(t) / ".claude" / "agents" / "a.md").write_text(good + "hand edit\n")
        got = run(t, True)
        ok &= got == 1
        print(f"  [{'ok ' if got == 1 else 'BAD'}] a hand edit is drift (exit {got})")
        (s / "b.md").write_text(good.replace("## TERMINATOR\n", ""))
        got = run(t, False)
        ok &= got == 1
        print(f"  [{'ok ' if got == 1 else 'BAD'}] an incomplete definition is refused (exit {got})")
    print("SELF TEST " + ("PASSED" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    try:
        home = ledgecfg.home()
    except Exception as e:  # a broken config is a setup fault
        print(f"CANNOT RUN: {e}")
        return 2
    return run(home, "--check" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
