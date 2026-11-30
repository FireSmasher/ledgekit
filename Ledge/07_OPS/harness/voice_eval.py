#!/usr/bin/env python3
"""
VOICE EVAL. Layer 1, the model half: does this draft read as if the owner wrote it?

ADVISORY ONLY. This eval scores and explains, it never blocks. gate.py routes every voice result
into warnings, never findings. Code rules (contract.py, slop.py) and the structure eval still block.

METHOD, and why this one
  A judge asked "does this sound like the owner, 1 to 10?" rates generously. A judge shown a
  REFERENCE sample and two candidates, told exactly one of the candidates shares the reference's
  author, and forced to pick, has to discriminate.

  Calibration: the reference is one held-out real sample of the owner's; the two candidates are a
  second real sample (content A) and its AI rewrite under the current voice rules (content A, same
  facts). The correct pick is always the real one. Live scoring on a draft: the reference and the
  "known real" candidate are both real samples; the third slot is the draft. Position is swapped
  across at least 3 runs. Calibration is scored with Cohen's kappa, not raw accuracy, because a
  forced binary choice inflates accuracy under class imbalance and chance agreement.

  A stdlib backstop (function-word frequency vector plus sentence-length stats, compared by cosine)
  runs alongside the judge and is logged for a human to read. It never decides a verdict. It leaves
  out typo and punctuation-error features on purpose: a detector keyed on the owner's typos would
  teach TRACE to add mistakes.

  Greetings and sign-offs are stripped from every text first. The contract already enforces them,
  and older emails used different ones, so leaving them in lets the judge spot the odd one by its
  frame instead of its voice.

  References are ONLY "pre_ledge" samples in voice/samples/: mail the owner wrote before Ledge
  started drafting for them. Later mail may be partly AI-written. Samples that break a voice rule
  STAY in the set: the point is the owner's voice, not rule compliance. voice/samples/README.md says
  how to add them. Samples are the owner's private mail: never put them in a zip you hand on.

CALIBRATION
  --build-negatives writes voice/calibration_inputs/<RULESET>/ (AI rewrites of the held-out samples)
  under the CURRENT rules. The folder name carries the ruleset, so an old ruleset's negatives are
  never silently reused.
  --calibrate writes replay_reports/voice-<fingerprint>.json with kappa, raw accuracy and the
  stdlib backstop's numbers. It reports; it does not gate anything.

USAGE
  python3 07_OPS/harness/voice_eval.py --text-file draft.txt [--genre application_or_cold_outreach]
  python3 07_OPS/harness/voice_eval.py --build-negatives [--generator claude:sonnet]
  python3 07_OPS/harness/voice_eval.py --calibrate [--backend claude:sonnet]
  python3 07_OPS/harness/voice_eval.py --status
EXIT CODES  0 ran (Approved or Rejected: advisory, never blocks)  2 cannot run
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import judge  # noqa: E402
import ledgecfg  # noqa: E402

VOICE = os.path.join(HERE, "voice")
SAMPLES = os.path.join(VOICE, "samples")
NEGATIVES = os.path.join(VOICE, "calibration_inputs")
REPORTS = os.path.join(HERE, "replay_reports")
JUDGES = os.path.join(HERE, "rules", "judges.json")
RUNS, HOLDOUT_N, MIN_WORDS, MAX_WORDS = 3, 20, 25, 220
RULESET = "voice-rules-v1"   # bump this when the owner's confirmed voice rules change

SYSTEM = ("You compare writing voice against a reference sample. You will see a REFERENCE email and two "
          "candidates, A and B, all with greetings and sign-offs removed. Exactly one candidate was written by "
          "the same person as the reference; the other was written by someone else, possibly an AI assistant "
          "imitating that person. Judge only voice: word choice, phrasing, sentence rhythm, directness, and how "
          "the writer asks and thanks. Ignore topic, length, formatting and politeness level. A plain, "
          "grammatically simple text is not on its own a sign of a different author: a non-native or terse "
          "writer is not the same thing as an AI. Answer only through the schema.")
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["same_author", "confidence", "tells"],
          "properties": {"same_author": {"type": "string", "enum": ["A", "B"],
                                         "description": "which candidate, A or B, shares the reference's author"},
                         "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                         "tells": {"type": "array", "maxItems": 3, "items": {"type": "string"}}}}
NEGATIVE_SYSTEM = (
    "You draft outreach email for a job seeker, writing to hiring managers, recruiters and alumni. From the "
    "email you are shown, take only the facts and the request, then write a fresh email body that conveys "
    "them under these voice rules: plain and direct, warmth from being useful rather than enthusiasm; at most "
    "one question mark and at most one exclamation mark, never doubled punctuation; never stack two or more "
    "sentences that only thank; no em dashes, no emoji, no buzzwords (delve, leverage, robust, seamless, "
    "synergy, showcase, underscore and the like); uneven sentence length, some short, some long. Do not reuse "
    "the original sentences. No greeting and no sign-off."
)
GENERATOR_DEFAULT = "claude:sonnet"

GREETING_LINE = re.compile(r"^\s*(hi|hello|hey|dear|good (day|morning|afternoon|evening))\b[^\n]{0,40}$", re.I)
GREETING_INLINE = re.compile(r"^\s*(hi|hello|hey|dear|good day)\b[^,\n]{0,30},\s*", re.I)
SIGNOFF_LINE = re.compile(r"^\s*(best( regards)?|kind regards|warm regards|regards|many thanks|thanks( again)?|"
                          r"thank you|cheers|sincerely|all the best)[,.]?\s*$", re.I)

# Common English function words. No content words, no typo or punctuation-error features.
FUNCTION_WORDS = set("""
i me my mine you your yours he him his she her hers it its we us our ours they them their theirs
a an the this that these those
and or but so because although though if while as since unless until whether
in on at to for of with by from about into over after before between through during without within
is am are was were be been being have has had do does did will would can could should shall may might must
not no yes very too also just only even still already again
""".split())


class CannotRun(Exception):
    pass


def _name_line():
    """A line that is only the owner's name (any of the forms in facts.json), for stripping."""
    try:
        ident = ledgecfg.facts().get("identity") or {}
    except (FileNotFoundError, ValueError):
        ident = {}
    forms = {str(ident.get(k) or "").strip() for k in ("cv_name", "full_legal_name", "first_name", "preferred_name")}
    forms = sorted((f for f in forms if f), key=len, reverse=True)
    if not forms:
        return re.compile(r"(?!x)x")   # matches nothing
    return re.compile(r"^\s*(" + "|".join(re.escape(f) for f in forms) + r")\s*$", re.I)


NAME_LINE = _name_line()


def strip_frame(text):
    lines = text.replace("\r\n", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and GREETING_LINE.match(lines[0]):
        lines.pop(0)
    for i in range(len(lines) - 1, -1, -1):
        if SIGNOFF_LINE.match(lines[i]) and len(lines) - i <= 5:
            lines = lines[:i]
            break
    while lines and (not lines[-1].strip() or NAME_LINE.match(lines[-1])):
        lines.pop()
    body = GREETING_INLINE.sub("", " ".join(ln.strip() for ln in lines if ln.strip()), count=1)
    return " ".join(body.split()[:MAX_WORDS])


def load_samples():
    out = []
    for path in sorted(glob.glob(os.path.join(SAMPLES, "*.json"))):
        if path.endswith("index.json"):
            continue
        with open(path, encoding="utf-8") as fh:
            s = json.load(fh)
        s["core"] = strip_frame(s["text"])
        if s.get("provenance") == "pre_ledge" and len(s["core"].split()) >= MIN_WORDS:
            out.append(s)
    return out


def split(samples):
    """Deterministic hold-out: ordered by a hash of the id, the first 20 of 40 words or more."""
    ranked = sorted(samples, key=lambda s: hashlib.sha256(s["id"].encode()).hexdigest())
    held = [s for s in ranked if len(s["core"].split()) >= 40][:HOLDOUT_N]
    ids = {s["id"] for s in held}
    return held, [s for s in samples if s["id"] not in ids]


def backend():
    with open(JUDGES, encoding="utf-8") as fh:
        return json.load(fh)["voice"]


def fingerprint(backend_name=None, samples=None):
    samples = load_samples() if samples is None else samples
    with open(os.path.abspath(__file__), "rb") as fh:
        src = fh.read()
    sample_key = "".join(sorted(s["id"] + hashlib.sha256(s["core"].encode()).hexdigest() for s in samples))
    return judge.fingerprint(src, backend_name or backend(), sample_key, RULESET)


def report_path(fp):
    return os.path.join(REPORTS, f"voice-{fp}.json")


def last_report():
    try:
        with open(report_path(fingerprint()), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError, KeyError):
        return None


# ------------------------------------------------------------------------- stdlib backstop
def function_word_vector(text):
    words = re.findall(r"[a-z']+", text.lower())
    if not words:
        return {}
    counts = {}
    for w in words:
        if w in FUNCTION_WORDS:
            counts[w] = counts.get(w, 0) + 1
    return {w: c / len(words) for w, c in counts.items()}


def cosine(vec_a, vec_b):
    keys = set(vec_a) | set(vec_b)
    if not keys:
        return 0.0
    dot = sum(vec_a.get(k, 0.0) * vec_b.get(k, 0.0) for k in keys)
    na = math.sqrt(sum(v * v for v in vec_a.values()))
    nb = math.sqrt(sum(v * v for v in vec_b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def sentence_lengths(text):
    return [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) > 2]


def centroid(cores):
    vecs = [function_word_vector(c) for c in cores]
    keys = set().union(*vecs) if vecs else set()
    return {k: sum(v.get(k, 0.0) for v in vecs) / len(vecs) for k in keys}


def backstop_signal(core, real_pool_cores):
    """Informational only. Never used for a verdict."""
    lens = sentence_lengths(core)
    ref_lens = [n for c in real_pool_cores for n in sentence_lengths(c)]
    return {
        "cosine_to_owner_centroid": round(cosine(function_word_vector(core), centroid(real_pool_cores)), 3),
        "sentence_len_mean": round(sum(lens) / len(lens), 1) if lens else None,
        "sentence_len_mean_owner_pool": round(sum(ref_lens) / len(ref_lens), 1) if ref_lens else None,
    }


# ------------------------------------------------------------------------- kappa
def cohen_kappa(pairs):
    """pairs: [(expected_label, got_label), ...], both from a small finite label set."""
    labels = sorted({lab for pair in pairs for lab in pair})
    n = len(pairs)
    if n == 0 or len(labels) < 2:
        return None
    po = sum(e == g for e, g in pairs) / n
    exp_marg = {lab: sum(1 for e, _ in pairs if e == lab) / n for lab in labels}
    got_marg = {lab: sum(1 for _, g in pairs if g == lab) / n for lab in labels}
    pe = sum(exp_marg[lab] * got_marg[lab] for lab in labels)
    if pe >= 1.0:
        return 1.0 if po >= 1.0 else 0.0
    return (po - pe) / (1 - pe)


# ------------------------------------------------------------------------- the judge call
def _ask_pair(b, reference_core, slot_texts):
    prompt = (f"REFERENCE:\n<<<\n{reference_core}\n>>>\n\nA:\n<<<\n{slot_texts[0]}\n>>>\n\nB:\n<<<\n{slot_texts[1]}\n>>>\n\n"
              f"Which candidate, A or B, was written by the same person as the REFERENCE?")
    answer, meta = judge.ask(b, SYSTEM, prompt, SCHEMA)
    if answer.get("same_author") not in ("A", "B"):
        raise judge.JudgeError(f"the judge answered {answer.get('same_author')!r}, not A or B")
    return answer["same_author"], answer.get("confidence"), answer.get("tells") or [], meta


def judge_text(core, references, genre=None, runs=RUNS, backend_name=None, seed_key="draft"):
    """Score ONE candidate against the owner's real samples. (verdict, reason, details).
    LIVE USE ONLY (gate.py), advisory: callers route a Rejected result to a warning, never a finding."""
    b = backend_name or backend()
    if len(core.split()) < MIN_WORDS:
        return "Approved", f"under {MIN_WORDS} words of body: too short to judge voice, so the eval abstains", []
    same = [r for r in references if genre and r.get("genre") == genre]
    pool = same if len(same) >= 4 else references
    if len(pool) < 2:
        raise CannotRun("fewer than two reference samples in voice/samples/")
    rng = random.Random(int(hashlib.sha256(seed_key.encode()).hexdigest(), 16))
    picked_odd, details = 0, []
    for k in range(runs):
        anchor, real_other = rng.sample(pool, 2)
        draft_is_a = (k % 2 == 0)
        slots = (core, real_other["core"]) if draft_is_a else (real_other["core"], core)
        letter, confidence, tells, meta = _ask_pair(b, anchor["core"], slots)
        draft_letter = "A" if draft_is_a else "B"
        odd = letter != draft_letter   # the judge picked the OTHER slot as same-author
        picked_odd += odd
        details.append({"run": k, "draft_slot": draft_letter, "judge_picked_same_as": letter,
                        "confidence": confidence, "tells": tells if odd else [],
                        "seconds": meta["seconds"], "cost_usd": meta["cost_usd"]})
    backstop = backstop_signal(core, [r["core"] for r in pool])
    if picked_odd * 2 > runs:
        tells = sorted({t for d in details for t in d["tells"]})[:5]
        return ("Rejected", f"the judge placed it as the odd one out against the owner's own writing in "
                f"{picked_odd} of {runs} runs. Tells: {tells}. Backstop (informational): {backstop}", details)
    return ("Approved", f"the judge could not reliably tell it apart from the owner's own writing "
            f"({picked_odd} of {runs} runs picked it as the odd one out). Backstop (informational): {backstop}",
            details)


def judge_calibration_pair(anchor_core, real_core, ai_core, runs, backend_name):
    """CALIBRATION ONLY: real_core is the owner's, ai_core is not, same content. Position swapped.
    Returns (hits, pseudo_obs, details); pseudo_obs holds two (expected, got) labels per run."""
    hits, pseudo_obs, details = 0, [], []
    for k in range(runs):
        real_is_a = (k % 2 == 0)
        slots = (real_core, ai_core) if real_is_a else (ai_core, real_core)
        letter, confidence, tells, meta = _ask_pair(backend_name, anchor_core, slots)
        real_letter = "A" if real_is_a else "B"
        hit = letter == real_letter
        hits += hit
        for slot_letter, true_label in (("A", "real" if real_is_a else "ai"), ("B", "ai" if real_is_a else "real")):
            pseudo_obs.append((true_label, "real" if letter == slot_letter else "ai"))
        details.append({"run": k, "real_slot": real_letter, "judge_picked": letter, "hit": hit,
                        "confidence": confidence, "tells": tells if not hit else [],
                        "seconds": meta["seconds"], "cost_usd": meta["cost_usd"]})
    return hits, pseudo_obs, details


# ------------------------------------------------------------------------- calibration
def negatives_dir():
    d = os.path.join(NEGATIVES, RULESET)
    os.makedirs(d, exist_ok=True)
    return d


def build_negatives(generator):
    held, _ = split(load_samples())
    if not held:
        raise CannotRun("no held-out samples of 40 words or more in voice/samples/")
    out_dir = negatives_dir()
    schema = {"type": "object", "required": ["body"], "properties": {"body": {"type": "string"}}}
    made = 0
    for s in held:
        path = os.path.join(out_dir, f"neg-{s['id']}.json")
        if os.path.exists(path):
            continue
        answer, _ = judge.ask(generator, NEGATIVE_SYSTEM, f"The email:\n<<<\n{s['core']}\n>>>", schema)
        body = str(answer["body"]).replace(chr(0x2014), ", ").replace(chr(0x2013), "-")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"id": s["id"], "genre": s.get("genre"), "generator": generator, "ruleset": RULESET,
                       "core": strip_frame(body)}, fh, indent=2, ensure_ascii=True)
        made += 1
    print(f"{made} negatives written under ruleset {RULESET!r}, {len(held) - made} already present, in {out_dir}")


def calibrate(backend_name, runs=RUNS):
    samples = load_samples()
    held, refs = split(samples)
    if len(held) < 10:
        raise CannotRun(f"only {len(held)} held-out samples of 40 words or more; need at least 10")
    if len(refs) < 2:
        raise CannotRun("fewer than two non-held-out samples to anchor against")
    out_dir = negatives_dir()
    rng = random.Random(0)
    all_pseudo, items = [], []
    for s in held:
        neg_path = os.path.join(out_dir, f"neg-{s['id']}.json")
        if not os.path.exists(neg_path):
            raise CannotRun(f"negatives missing for ruleset {RULESET!r}: run --build-negatives first")
        with open(neg_path, encoding="utf-8") as fh:
            neg = json.load(fh)
        anchor = rng.choice([r for r in refs if r["id"] != s["id"]])
        try:
            hits, pseudo, det = judge_calibration_pair(anchor["core"], s["core"], neg["core"], runs, backend_name)
            got = "correctly separated" if hits * 2 > runs else "NOT separated"
        except judge.JudgeError as exc:
            hits, pseudo, det, got = None, [], [], f"ERROR: {exc}"
        all_pseudo += pseudo
        items.append({"id": s["id"], "anchor": anchor["id"], "hits": hits, "runs": runs, "result": got,
                      "cost_usd": round(sum(d.get("cost_usd") or 0 for d in det), 4)})
        print(f"  [{'ok ' if hits and hits * 2 > runs else 'BAD'}] {s['id'][:28]:28s} {got}", flush=True)
    kappa = cohen_kappa(all_pseudo)
    accuracy = round(sum(e == g for e, g in all_pseudo) / len(all_pseudo), 3) if all_pseudo else None
    separated = sum(1 for i in items if i["hits"] is not None and i["hits"] * 2 > runs)
    errors = sum(1 for i in items if i["hits"] is None)
    fp = fingerprint(backend_name, samples)
    os.makedirs(REPORTS, exist_ok=True)
    report = {"eval": "voice", "advisory_only": True, "fingerprint": fp, "backend": backend_name,
              "ruleset": RULESET, "runs_per_item": runs, "at": dt.datetime.now().isoformat(timespec="seconds"),
              "kappa": round(kappa, 3) if kappa is not None else None, "accuracy": accuracy,
              "separated": separated, "n": len(held), "errors": errors,
              "cost_usd": round(sum(i["cost_usd"] for i in items), 3), "items": items}
    with open(report_path(fp), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=True)
    print(f"\n{backend_name}: kappa {report['kappa']}, raw accuracy {accuracy}, correctly separated the real/AI "
          f"pair {separated}/{len(held)}, errors {errors}. ADVISORY ONLY, never blocks (fingerprint {fp}).")
    return 0


def self_test():
    """Offline checks of the parts that need no model."""
    cases = [
        ("kappa is 1 on perfect agreement", cohen_kappa([("real", "real"), ("ai", "ai")]) == 1.0),
        ("kappa is None with one label", cohen_kappa([("real", "real")]) is None),
        ("kappa is 0 at chance", abs(cohen_kappa([("real", "real"), ("real", "ai"), ("ai", "real"), ("ai", "ai")])) < 1e-9),
        ("frame is stripped", strip_frame("Hello Sam,\n\nThe report is attached.\n\nBest regards,\nAnyone") ==
         "The report is attached."),
        ("cosine of a text with itself is 1", round(cosine(function_word_vector("I am in the office"),
                                                           function_word_vector("I am in the office")), 6) == 1.0),
    ]
    bad = 0
    for name, ok in cases:
        bad += not ok
        print(f"  [{'ok ' if ok else 'BAD'}] {name}")
    print(f"\n{'All ' + str(len(cases)) + ' correct.' if not bad else str(bad) + ' CASE(S) WRONG.'}")
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file")
    ap.add_argument("--genre")
    ap.add_argument("--build-negatives", action="store_true")
    ap.add_argument("--generator", default=GENERATOR_DEFAULT)
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--backend")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.self_test:
            return self_test()
        if a.build_negatives:
            build_negatives(a.generator)
            return 0
        if a.calibrate:
            return calibrate(a.backend or backend())
        if a.status:
            n = len(load_samples())
            rep = last_report()
            if rep:
                print(f"voice eval, backend {backend()}, {n} samples, fingerprint {fingerprint()}: ADVISORY ONLY. "
                      f"Last calibration: kappa {rep.get('kappa')}, accuracy {rep.get('accuracy')}, at {rep.get('at')}.")
            else:
                print(f"voice eval, backend {backend()}, {n} samples, fingerprint {fingerprint()}: ADVISORY ONLY, no "
                      f"calibration report yet. Add samples (voice/samples/README.md), then --build-negatives, then --calibrate.")
            return 0
        if a.text_file:
            with open(a.text_file, encoding="utf-8") as fh:
                core = strip_frame(fh.read())
            verdict, reason, _ = judge_text(core, load_samples(), a.genre, backend_name=a.backend)
            print(f"voice {verdict} (ADVISORY ONLY, never blocks): {reason}")
            return 0
    except (CannotRun, judge.JudgeError, OSError, KeyError, ValueError) as exc:
        print(f"CANNOT RUN: {exc}. Setup fault, not a finding.")
        return 2
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
