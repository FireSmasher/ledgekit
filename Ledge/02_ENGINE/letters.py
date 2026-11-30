#!/usr/bin/env python3
"""letters.py: cover letter entries, one file per application, loaded one at a time.

Entries live in 02_ENGINE/letter_entries/<slug>.json, the same slug as the CV plan in 02_ENGINE/entries/.
FORGE writes exactly ONE file per letter. A file whose name starts with "_" is a template and is never loaded.
The shape is in letter_entries/_template.json and the writing rules in letter_prompt.md.

FIELDS  company | role | country | track | channel | form_field | greeting | paras | close
        paras is a list of {"kind": ..., "text": ...}; letter.py enforces the order of the kinds:
        found, then duty (one or more), then project (none or more), then why, then goal, then availability.

TOKENS, resolved at load from the owner's own files, so a change there moves every letter at once.
Never paste the literal text in their place.
  @NAME       facts.identity.cv_name
  @PREFERRED  facts.identity.preferred_name
  @AVAIL      the availability line for this entry's track kind (facts.availability.lines, else default)
  @GOAL       the owner's 5-year goal: config goals.five_year, a string or {"<track id>": "...", "default": "..."}

Read the form first (00_ME/RULES.md): a cover letter field, even an optional one, means build the letter;
no field means do not build one; applying by email means the letter is the email body.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "07_OPS"))
sys.path.insert(0, HERE)
import ledgecfg  # noqa: E402
import pick_fair_variant as P  # noqa: E402

TOKEN = re.compile(r"@(NAME|PREFERRED|AVAIL|GOAL)\b")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")


def entry_dir():
    return ledgecfg.path("02_ENGINE", "letter_entries")


def slugs():
    d = entry_dir()
    return sorted(p.stem for p in d.glob("*.json") if not p.name.startswith("_")) if d.is_dir() else []


def track_of(cfg, track_id):
    t = next((x for x in cfg.get("tracks") or [] if x.get("id") == track_id), None)
    if t is None:
        raise ValueError(f"track {track_id!r} is not in the config")
    return t


def goal_for(cfg, track_id):
    g = (cfg.get("goals") or {}).get("five_year")
    if isinstance(g, dict):
        g = g.get(track_id) or g.get("default")
    g = str(g or "").strip()
    if not g:
        raise ValueError("config goals.five_year is empty. Ask the owner once for the 5-year goal for this kind of role, "
                         "write it there, then build the letter.")
    return g


def tokens(facts, cfg, track_id):
    ident = facts.get("identity") or {}
    return {"NAME": ident.get("cv_name") or ident.get("full_legal_name", ""),
            "PREFERRED": ident.get("preferred_name") or ident.get("first_name", ""),
            "AVAIL": P.avail_for(facts, track_of(cfg, track_id).get("kind"))[1],
            "GOAL": goal_for(cfg, track_id)}


def resolve(v, tok):
    if isinstance(v, list):
        return [resolve(x, tok) for x in v]
    if isinstance(v, dict):
        return {k: resolve(x, tok) for k, x in v.items()}
    if isinstance(v, str):
        return TOKEN.sub(lambda m: tok[m.group(1)], v)
    return v


def load(slug, facts=None, cfg=None):
    """The entry for one slug with every token resolved. Raises a plain error for a bad slug or entry."""
    if not SLUG.match(slug or ""):
        raise ValueError(f"{slug!r} is not a slug (lower case letters, digits and hyphens)")
    p = entry_dir() / f"{slug}.json"
    if not p.is_file():
        raise FileNotFoundError(f"{p} does not exist. Write it from letter_entries/_template.json.")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    for k in ("company", "role", "country", "track", "greeting", "paras", "close"):
        if not d.get(k):
            raise ValueError(f"{p.name} has no {k!r}")
    facts = facts if facts is not None else ledgecfg.facts()
    cfg = cfg if cfg is not None else ledgecfg.config()
    return resolve(d, tokens(facts, cfg, d["track"]))


if __name__ == "__main__":
    for s in slugs():
        print(s)
