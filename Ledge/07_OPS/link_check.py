#!/usr/bin/env python3
"""link_check.py: does this PDF carry a clickable email AND a clickable LinkedIn link?

The rule (00_ME/RULES.md, CV and letter rules, item 2): the owner's email and LinkedIn are always
clickable on every CV and every cover letter. One copy of the rule lives here. It is imported by:
  - 07_OPS/cv_gate.py, which refuses any CV without both links;
  - the letter builder in 02_ENGINE, which fails any cover letter without both links.
Do not write the rule again in either caller.

Where the two addresses come from
  email     owner.own_email in 00_ME/ledge.config.json, else identity.contact.email in facts.json
  LinkedIn  owner.linkedin in the config, else identity.contact.linkedin in facts.json
  An owner with no LinkedIn on record gets the email check only, and the output says so.
  No email on record at all is a setup fault (exit 2): run onboarding.

Usage:  python3 07_OPS/link_check.py <pdf> [<pdf> ...]
Exit:   0 every file has both | 1 at least one is missing a link | 2 cannot run (never a pass)
Needs pdfplumber (02_ENGINE requirements). It never writes a file.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgecfg  # noqa: E402


class CannotRun(Exception):
    """The check could not run. Exit 2, never a pass."""


def targets():
    """(email, linkedin) the owner has on record, both lower case; linkedin may be ""."""
    email = ledgecfg.owner_email()
    cfg = ledgecfg.config()
    linkedin = str((cfg.get("owner") or {}).get("linkedin") or "").strip()
    contact = {}
    try:
        contact = (ledgecfg.facts().get("identity") or {}).get("contact") or {}
    except (FileNotFoundError, ValueError):
        pass
    email = email or str(contact.get("email") or "").strip().lower()
    linkedin = linkedin or str(contact.get("linkedin") or "").strip()
    if not email or "@" not in email:
        raise CannotRun("no owner email on record (owner.own_email in 00_ME/ledge.config.json). Run onboarding.")
    return email, linkedin


def _profile(url):
    """A LinkedIn profile URL reduced to its path, so http, www and a trailing slash do not matter."""
    m = re.match(r"^\s*(https?://)?([a-z]{2,3}\.)?(www\.)?linkedin\.com(/in/[^/?#\s]+)/?\s*$", url or "", re.I)
    return m.group(4).lower() if m else None


def uris(path):
    """Every link URI on every page, read from the PDF's link annotations."""
    try:
        import pdfplumber
    except ImportError:
        raise CannotRun("pdfplumber is not installed: pip install -r 02_ENGINE/requirements.txt") from None
    out = []
    try:
        with pdfplumber.open(path) as pdf:
            for pg in pdf.pages:
                out += [h.get("uri") or "" for h in (pg.hyperlinks or [])]
    except Exception as e:  # a file that cannot be read must stop the check, never pass it
        raise CannotRun(f"cannot read {path}: {e}") from None
    return out


def missing(path, want=None):
    """List of what is missing: [] when both links are clickable. Raises CannotRun."""
    email, linkedin = want or targets()
    u = [x.strip() for x in uris(path)]
    miss = []
    if not any(x.lower() == "mailto:" + email for x in u):
        miss.append(f"clickable email (mailto:{email})")
    if linkedin:
        goal = _profile(linkedin)
        if goal is None:
            raise CannotRun(f'the LinkedIn on record ("{linkedin}") is not a linkedin.com/in/ profile URL')
        if not any(_profile(x) == goal for x in u):
            miss.append(f"clickable LinkedIn ({linkedin})")
    return miss


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    try:
        email, linkedin = targets()
    except (CannotRun, FileNotFoundError, ValueError) as e:
        print(f"CANNOT RUN  {e}")
        return 2
    if not linkedin:
        print("NOTE  no LinkedIn on record, so only the email link is checked")
    code = 0
    for p in argv:
        try:
            m = missing(p, (email, linkedin))
        except CannotRun as e:
            print(f"CANNOT RUN  {p}: {e}")
            return 2
        if m:
            code = 1
            print(f"FAIL  {p}: missing {', '.join(m)}")
        else:
            print(f"PASS  {p}: the links on record are clickable")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
