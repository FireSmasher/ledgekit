#!/usr/bin/env python3
"""
HANDS. The two questions HANDS asks before it touches a form: may I press Submit, and may I upload this file.

FILES
  HANDS attaches files with the Claude in Chrome `file_upload` tool, straight into the form's file field.
  No other app is needed. Chrome refuses a file that has more than one hard link (it cannot prove the
  other links are not outside the folders it may read), so every upload is a fresh copy made with
  `cat <built file> > <send copy>`, never `cp -p`, `cp -al` or `ln`. `check-upload` proves a file is fit
  to upload before HANDS tries: it is inside 05_OUTPUT/ or the profile photo folder, it has one hard
  link, and a CV passes 07_OPS/cv_gate.py. A form whose file picker `file_upload` cannot reach (a custom
  widget with no file field) is parked for the owner, who attaches that one file by hand.

SUBMIT
  `may-submit` asks Ledge's own rule (07_OPS/ledgecfg.py submit_allowed) whether HANDS may press Submit
  itself right now. It may only when ALL of these hold: submit_mode is exactly "submit" (only the owner
  sets it), the supervised ramp is done, and there is no STOP file. Otherwise HANDS fills the form,
  stops before Submit and parks the application for the owner. The submit guard
  (guards/ledge_submit_guard.py) enforces the same rule on the browser click; this lets HANDS know first.

USAGE
  python3 07_OPS/hands.py may-submit
  python3 07_OPS/hands.py check-upload "05_OUTPUT/tailored/send_Example_GmbH/Jane_Doe_CV.pdf"
  python3 07_OPS/hands.py --self-test

EXIT CODES
  0  yes: may submit, or the file may be uploaded
  1  no: park (may-submit), or the file must not be uploaded (the reason is printed). A FINDING.
  2  cannot run: bad arguments, STOP file present, a check that did not import. A SETUP FAULT.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ledgecfg  # noqa: E402

UPLOAD_ROOTS = (("05_OUTPUT",), ("01_PROFILE", "photo"))
UPLOAD_EXT = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".txt"}


def die(msg, code=2):
    print("CANNOT RUN: %s" % msg if code == 2 else msg)
    sys.exit(code)


def submit_verdict():
    """(allowed, reason). The decision is ledgecfg.submit_allowed() alone; the reason only explains it."""
    if ledgecfg.submit_allowed():
        return True, "submit_mode is \"submit\", the supervised ramp is done and there is no STOP file"
    if ledgecfg.stopped():
        return False, "the STOP file exists"
    try:
        cfg = ledgecfg.config()
    except (OSError, ValueError) as e:
        return False, "the config cannot be read (%s)" % e
    if not ledgecfg.path(*ledgecfg.CONFIG_REL).is_file():
        return False, "running on the example config; onboarding has not written your own"
    if cfg.get("submit_mode") != "submit":
        return False, "submit_mode is %r, not \"submit\" (only the owner changes it)" % cfg.get("submit_mode")
    ramp = cfg.get("supervised_ramp") or {}
    return False, "the supervised ramp is not done (%s of %s)" % (ramp.get("done"), ramp.get("required_supervised_submits"))


def upload_verdict(path, run_cv_gate=True, root=None):
    """(ok, reason) for one file HANDS wants to upload."""
    root = os.path.realpath(str(root or ledgecfg.home()))
    p = os.path.realpath(os.path.join(root, path) if not os.path.isabs(path) else path)
    if not os.path.isfile(p):
        return False, "no file at %s. Build it first" % p
    allowed = [os.path.join(root, *r) for r in UPLOAD_ROOTS]
    if not any(p == a or p.startswith(a + os.sep) for a in allowed):
        return False, "%s is outside 05_OUTPUT/ and 01_PROFILE/photo/. Only built documents and the photo go out" % p
    if os.path.splitext(p)[1].lower() not in UPLOAD_EXT:
        return False, "%s is not a document type Ledge uploads (%s)" % (os.path.basename(p), ", ".join(sorted(UPLOAD_EXT)))
    links = os.stat(p).st_nlink
    if links > 1:
        return False, ("%s has %d hard links, so Chrome will refuse it. Make the copy again with "
                       "cat <built file> > <send copy>" % (os.path.basename(p), links))
    if run_cv_gate:
        try:
            import cv_gate  # noqa: PLC0415
        except ImportError:
            die("07_OPS/cv_gate.py did not import, so the file cannot be checked. Do not upload it.")
        code, why = cv_gate.judge(p)
        if code == 2:
            die("the CV gate could not run: %s" % "; ".join(why))
        if code != 0:
            return False, "the CV gate refused it: %s" % "; ".join(why)
    return True, "%s may be uploaded with file_upload (one hard link, inside the send folders, gates pass)" % p


def self_test():
    """A checker that has never failed has not earned trust."""
    print("SELF TEST.\n")
    bad = 0
    allowed, why = submit_verdict()
    good = allowed == ledgecfg.submit_allowed()
    bad += not good
    print("  [%s] may-submit agrees with ledgecfg.submit_allowed(): %s (%s)" % ("ok " if good else "BAD", allowed, why))
    root = os.path.realpath(tempfile.mkdtemp(prefix="hands-selftest-"))
    out = os.path.join(root, "05_OUTPUT")
    os.makedirs(os.path.join(root, "00_ME"))
    if True:
        work = os.path.join(out, "send_Example")
        os.makedirs(work)
        one = os.path.join(work, "letter.txt")
        with open(one, "w", encoding="utf-8") as f:
            f.write("test")
        ok1, _ = upload_verdict(one, run_cv_gate=False, root=root)
        bad += not ok1
        print("  [%s] a single-link file in 05_OUTPUT may be uploaded" % ("ok " if ok1 else "BAD"))
        twin = os.path.join(work, "letter-link.txt")
        os.link(one, twin)
        ok2, why2 = upload_verdict(one, run_cv_gate=False, root=root)
        bad += ok2
        print("  [%s] a hard-linked file is refused: %s" % ("ok " if not ok2 else "BAD", why2[:70]))
        ok3, _ = upload_verdict("/etc/hosts", run_cv_gate=False, root=root)
        bad += ok3
        print("  [%s] a file outside the send folders is refused" % ("ok " if not ok3 else "BAD"))
        ok4, _ = upload_verdict(os.path.join(out, "..", "00_ME", "RULES.md"), run_cv_gate=False, root=root)
        bad += ok4
        print("  [%s] a climb out of 05_OUTPUT is refused" % ("ok " if not ok4 else "BAD"))
        print("  (test files are in the system temp folder: %s)" % root)
    print()
    if bad:
        print("%d CASE(S) WRONG." % bad)
        return 1
    print("All cases right.")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if not argv:
        die("usage: hands.py may-submit | check-upload <path> | --self-test")
    verb = argv[0]
    if verb == "may-submit":
        allowed, why = submit_verdict()
        if allowed:
            print("YES: HANDS may press Submit: %s." % why)
            return 0
        print("NO: %s. Fill the form, stop before Submit, park it: "
              "python3 07_OPS/parked.py add \"<company>\" \"<role>\" \"<url>\" \"Submit: the owner presses it\"" % why)
        return 1
    if ledgecfg.stopped():
        die("STOPPED: %s exists. Do nothing." % ledgecfg.path("STOP"))
    if verb == "check-upload":
        if len(argv) < 2:
            die("check-upload needs a path")
        ok, why = upload_verdict(argv[1])
        print(("OK: " if ok else "DO NOT UPLOAD: ") + why)
        return 0 if ok else 1
    die("unknown verb %r. This script answers may-submit and check-upload." % verb)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
