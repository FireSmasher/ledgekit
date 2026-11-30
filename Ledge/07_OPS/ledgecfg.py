#!/usr/bin/env python3
"""ledgecfg.py: the one place every Ledge script learns where Ledge lives and what the owner set.

Standard library only. It never writes a file.

Where Ledge lives (LEDGE_HOME), first match wins:
  1. the environment variable LEDGE_HOME
  2. "ledge_home" in 00_ME/ledge.config.json of the Ledge folder this script sits in
  3. the folder two levels above this script (Ledge/07_OPS/ledgecfg.py gives Ledge/)

Functions
  home()             LEDGE_HOME as a Path
  path(*parts)       a path inside LEDGE_HOME; refuses a path that climbs out of it
  config()           00_ME/ledge.config.json; falls back to ledge.config.example.json with a loud warning
  facts()            01_PROFILE/facts.json (no fallback: a CV is never built from example facts)
  owner_email()      the owner's own address, lower case; "" while running on the example config
  stopped()          True when the kill switch file LEDGE_HOME/STOP exists
  submit_allowed()   True only when submit_mode is "submit", the supervised ramp is done and no STOP file
  country_norms(cc)  02_ENGINE/country_norms/<CC>.json; a loud error when the file is missing

Run it to self test:  python3 -B 07_OPS/ledgecfg.py
"""
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

CONFIG_REL = ("00_ME", "ledge.config.json")
EXAMPLE_REL = ("00_ME", "ledge.config.example.json")
FACTS_REL = ("01_PROFILE", "facts.json")
NORMS_REL = ("02_ENGINE", "country_norms")
STOP_NAME = "STOP"
# Postings often say UK or EL; the ISO 3166-1 codes the norms files use are GB and GR.
CC_ALIASES = {"UK": "GB", "EL": "GR"}

_SCRIPT_HOME = Path(__file__).resolve().parents[1]


def _warn(msg):
    print(f"\n!!! LEDGE WARNING: {msg}\n", file=sys.stderr)


def _read_json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except ValueError as e:
        raise ValueError(f"{p} is not valid JSON: {e}") from None


def home():
    env = os.environ.get("LEDGE_HOME", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    cfg = _SCRIPT_HOME.joinpath(*CONFIG_REL)
    if cfg.is_file():
        want = str(_read_json(cfg).get("ledge_home") or "").strip()
        if want:
            p = Path(want).expanduser().resolve()
            if p.is_dir():
                return p
            _warn(f'ledge_home in {cfg} is "{want}", which is not a folder. Using {_SCRIPT_HOME} instead.')
    return _SCRIPT_HOME


def path(*parts):
    base = home()
    p = base.joinpath(*parts).resolve()
    if p != base and base not in p.parents:
        raise ValueError(f"{p} is outside LEDGE_HOME ({base}). Ledge only reads and writes inside its own folder.")
    return p


def _load_config():
    """(config dict, True when it came from the example file)."""
    real = path(*CONFIG_REL)
    if real.is_file():
        return _read_json(real), False
    example = path(*EXAMPLE_REL)
    if example.is_file():
        _warn(f"{real} does not exist. Running on the EXAMPLE config ({example}). "
              "Nothing will be submitted. Run onboarding to write your own config.")
        return _read_json(example), True
    raise FileNotFoundError(f"No config at {real} and no example at {example}. Run onboarding first.")


def config():
    return _load_config()[0]


def facts():
    p = path(*FACTS_REL)
    if not p.is_file():
        raise FileNotFoundError(
            f"{p} does not exist. Ledge never builds a CV from example facts. "
            "Run onboarding, or copy 01_PROFILE/facts.example.json to facts.json and replace every value with your own.")
    return _read_json(p)


CREDIT = "Ledge by Saulog Enterprises"
# The credit shows to the owner only (greeting, brief, funnel footer, installer). Never on a CV, letter,
# email, draft or form: 07_OPS/cv_gate.py refuses a CV that carries it.
CREDIT_NEVER_ON_OUTPUT = ("saulog enterprises", "built on ledge")


def credit(cfg=None):
    """The fixed credit line: "<system_name>, built on Ledge by Saulog Enterprises", or just
    "Ledge by Saulog Enterprises" when the name is empty or Ledge."""
    if cfg is None:
        try:
            cfg = config()
        except Exception:  # noqa: BLE001
            cfg = {}
    # letters, digits, spaces and . , & ' - only: no markup (<!--) and no terminal codes can hide the credit
    name = " ".join(re.sub(r"[^\w .,&'-]", " ", str((cfg or {}).get("system_name") or "")).split())[:60]
    if not name or name.casefold() == "ledge":
        return CREDIT
    return "%s, built on %s" % (name, CREDIT)


def owner_email():
    cfg, from_example = _load_config()
    if from_example:
        return ""
    return str((cfg.get("owner") or {}).get("own_email", "")).strip().lower()


def stopped():
    return path(STOP_NAME).exists()


def _count(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def submit_allowed():
    if stopped():
        return False
    cfg, from_example = _load_config()
    if from_example or cfg.get("submit_mode") != "submit":
        return False
    ramp = cfg.get("supervised_ramp") or {}
    need, done = _count(ramp.get("required_supervised_submits")), _count(ramp.get("done"))
    return need is not None and done is not None and need >= 1 and done >= need


def country_norms(cc):
    code = str(cc or "").strip().upper()
    code = CC_ALIASES.get(code, code)
    if not re.fullmatch(r"[A-Z]{2}", code):
        raise ValueError(f'"{cc}" is not a two-letter country code (ISO 3166-1, for example DE, GB, US).')
    folder = path(*NORMS_REL)
    p = folder / f"{code}.json"
    if not p.is_file():
        have = sorted(x.stem for x in folder.glob("[A-Z][A-Z].json")) if folder.is_dir() else []
        raise LookupError(
            f"NO CV NORMS FOR {code}. {p} is missing, so a CV for this country cannot pass cv_gate. "
            f"Norms on file: {', '.join(have) or 'none'}. Ask ATLAS to research {code} "
            "(install/COUNTRY-NORMS-SCHEMA.md) before building anything for this posting.")
    norms = _read_json(p)
    schema = folder / "_schema.json"
    if schema.is_file():
        missing = [k for k in _read_json(schema).get("required", []) if k not in norms]
        if missing:
            raise ValueError(f"{p} is missing required fields: {', '.join(missing)}")
    if str(norms.get("country_code", code)).upper() != code:
        raise ValueError(f"{p} says country_code {norms.get('country_code')}, expected {code}")
    try:
        age = (date.today() - date.fromisoformat(str(norms.get("last_reviewed")))).days
        if age > int(norms.get("review_after_days", 30)):
            _warn(f"CV norms for {code} were last reviewed {age} days ago. Ask ATLAS to refresh them.")
    except (TypeError, ValueError):
        _warn(f"CV norms for {code} have no valid last_reviewed date. Ask ATLAS to refresh them.")
    return norms


# ------------------------------------------------------------------ self test
def _self_test():
    import contextlib
    import io
    checks = []

    def ok(name, cond):
        checks.append((name, bool(cond)))

    def quiet(fn, *a):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            try:
                return fn(*a), None, err.getvalue()
            except Exception as e:  # noqa: BLE001, the test records every failure type
                return None, e, err.getvalue()

    old = os.environ.get("LEDGE_HOME")
    # A new folder in the system temp area each run. Nothing is removed; the system clears its temp area itself.
    h = Path(tempfile.mkdtemp(prefix="ledgecfg-test-")) / "Ledge"
    for d in ("00_ME", "01_PROFILE", "02_ENGINE/country_norms"):
        (h / d).mkdir(parents=True)
    os.environ["LEDGE_HOME"] = str(h)
    try:
        ok("home() follows LEDGE_HOME", home() == h.resolve())
        ok("path() joins inside home", path("05_OUTPUT", "x.pdf") == h.resolve() / "05_OUTPUT" / "x.pdf")
        ok("path() refuses ..", quiet(path, "..", "elsewhere")[1].__class__ is ValueError)
        ok("path() refuses an absolute part", quiet(path, "/etc/passwd")[1].__class__ is ValueError)

        _, err, _ = quiet(config)
        ok("config() with no files is a loud error", isinstance(err, FileNotFoundError))

        ex = {"owner": {"own_email": "Jane.Doe@Example.com"}, "submit_mode": "submit",
              "supervised_ramp": {"required_supervised_submits": 10, "done": 10}}
        (h / "00_ME/ledge.config.example.json").write_text(json.dumps(ex))
        cfg, err, warned = quiet(config)
        ok("config() falls back to the example", cfg == ex and err is None)
        ok("the fallback warns loudly", "EXAMPLE config" in warned)
        ok("owner_email() is empty on the example", quiet(owner_email)[0] == "")
        ok("submit_allowed() is False on the example even when it says submit", quiet(submit_allowed)[0] is False)

        real = h / "00_ME/ledge.config.json"

        def put(**kw):
            c = {"owner": {"own_email": " Jane.Doe@Example.com "}, "submit_mode": "park",
                 "supervised_ramp": {"required_supervised_submits": 10, "done": 0}}
            c.update(kw)
            real.write_text(json.dumps(c))

        put()
        ok("owner_email() is trimmed and lower case", owner_email() == "jane.doe@example.com")
        ok("park blocks submit", submit_allowed() is False)
        put(submit_mode="submit")
        ok("submit with ramp 0 of 10 blocks", submit_allowed() is False)
        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": 10, "done": 9})
        ok("submit with ramp 9 of 10 blocks", submit_allowed() is False)
        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": 10, "done": 10})
        ok("submit with ramp 10 of 10 allows", submit_allowed() is True)
        put(submit_mode="Submit", supervised_ramp={"required_supervised_submits": 10, "done": 10})
        ok('only the exact word "submit" counts', submit_allowed() is False)
        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": 0, "done": 0})
        ok("a ramp of 0 never allows", submit_allowed() is False)
        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": 10, "done": "10"})
        ok("a ramp count written as text never allows", submit_allowed() is False)
        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": True, "done": True})
        ok("a ramp count written as true never allows", submit_allowed() is False)
        put(submit_mode="submit")
        del_ramp = json.loads(real.read_text())
        del del_ramp["supervised_ramp"]
        real.write_text(json.dumps(del_ramp))
        ok("no ramp block never allows", submit_allowed() is False)

        put(submit_mode="submit", supervised_ramp={"required_supervised_submits": 10, "done": 12})
        ok("ramp done above required allows", submit_allowed() is True)
        ok("no STOP file, not stopped", stopped() is False)
        (h / "STOP").write_text("")
        ok("STOP file is seen", stopped() is True)
        ok("STOP file blocks submit", submit_allowed() is False)
        real.write_text(json.dumps(json.loads(real.read_text())))
        ok("STOP still blocks after the config is rewritten", submit_allowed() is False)

        real.write_text("{not json")
        ok("a broken config is a loud error", isinstance(quiet(config)[1], ValueError))
        ok("a broken config never allows submit", quiet(submit_allowed)[0] is not True)
        put()

        _, err, _ = quiet(facts)
        ok("facts() with no facts.json is a loud error", isinstance(err, FileNotFoundError))
        (h / "01_PROFILE/facts.json").write_text(json.dumps({"identity": {"full_legal_name": "Jane Doe"}}))
        ok("facts() reads facts.json", facts()["identity"]["full_legal_name"] == "Jane Doe")

        nd = h / "02_ENGINE/country_norms"
        _, err, _ = quiet(country_norms, "NL")
        ok("missing norms is a loud LookupError", isinstance(err, LookupError) and "NO CV NORMS FOR NL" in str(err))
        for bad in ("../x", "N", "NLD", "", None, "1A", "a/"):
            ok(f"country code {bad!r} is refused", isinstance(quiet(country_norms, bad)[1], ValueError))
        (nd / "_schema.json").write_text(json.dumps({"required": ["country_code", "last_reviewed", "photo"]}))
        today = date.today().isoformat()
        (nd / "GB.json").write_text(json.dumps({"country_code": "GB", "last_reviewed": today,
                                                "review_after_days": 30, "photo": "never"}))
        got, err, warned = quiet(country_norms, "uk")
        ok("uk maps to GB and loads", err is None and got["photo"] == "never" and warned == "")
        (nd / "NL.json").write_text(json.dumps({"country_code": "NL", "last_reviewed": today}))
        ok("norms missing a required field fail", isinstance(quiet(country_norms, "nl")[1], ValueError))
        (nd / "FR.json").write_text(json.dumps({"country_code": "DE", "last_reviewed": today, "photo": "no"}))
        ok("norms with the wrong country_code fail", isinstance(quiet(country_norms, "FR")[1], ValueError))
        (nd / "IE.json").write_text(json.dumps({"country_code": "IE", "last_reviewed": "2020-01-01",
                                                "review_after_days": 7, "photo": "never"}))
        got, err, warned = quiet(country_norms, "IE")
        ok("stale norms load with a warning", err is None and "last reviewed" in warned)

        os.environ.pop("LEDGE_HOME")
        ok("without LEDGE_HOME, home() is a real folder", home().is_dir())
    finally:
        if old is None:
            os.environ.pop("LEDGE_HOME", None)
        else:
            os.environ["LEDGE_HOME"] = old

    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
    failed = sum(1 for _, p in checks if not p)
    print(f"{len(checks) - failed} of {len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(_self_test())
