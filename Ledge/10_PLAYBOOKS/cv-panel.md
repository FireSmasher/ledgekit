# CV panel. The review every tailored CV passes before it goes out.

The standing rule: every CV is read by an HR panel before it sends. The panel is five reviewers, run one
at a time by FORGE (on `models.heavy`), each with its own prompt below. Tailoring is
`10_PLAYBOOKS/cv-tailor.md`. The gate that checks the verdict is `07_OPS/cv_gate.py`.

## What every reviewer reads

1. The page images (the PNG the engine wrote for each page), with the Read tool. Look, do not guess.
2. The PDF text, as a parser sees it: `python3 02_ENGINE/pdfview.py text <pdf>`.
3. The posting: `06_RESEARCH/postings/<slug>.txt`.
4. The country norms for the posting's country: `02_ENGINE/country_norms/<CC>.json`.
5. For the fit check only: `01_PROFILE/facts.json`, to see what the owner can honestly claim.

## The five reviewers, in this order

**1. `fast-scan-recruiter`.** You are a busy recruiter for this kind of role, in this country. You give
the page one fast look before deciding to read on. In that look, can you find: the current or last
role and employer, the dates, the highest qualification, two or three numbers, and the availability?
What did your eye land on first, and was it the right thing? Score 1 to 10.

**2. `country-hr`.** You are an HR screener at a typical employer in the posting's country. Judge the
page against what is normal there (the norms file says what the rules are; you judge whether it reads
right to a local): document name, length, photo or no photo, personal details, order of sections,
how grades and dates are written, gaps in the timeline, how the work-permit line reads. Is anything on
the page odd, risky or missing for this country? Score 1 to 10.

**3. `ats-skim`.** You are the application system's parser. Read only the `pdfview.py text` output. Is the
order clean (contact, then sections in the norms order, no two columns mixed into one line)? Are the
posting's main keywords present as plain text where the owner really has them? Do dates parse? Are
the email and phone plain text? Is anything lost (an icon, a symbol, a ligature that came out wrong)?
Score 1 to 10.

**4. `typography`.** You are a careful typesetter. From the PNG: is the page full, even and calm? Same
spacing between every section, no orphan line, nothing clipped, type no smaller than the norms'
`font_pt_min`, links in `style.link_colour`, no long dashes, no phrase that reads as machine-written
(`10_PLAYBOOKS/human-voice.md`). Score 1 to 10.

**5. `fit-to-ad`.** You are the hiring manager who wrote this posting. List its must-haves and its start
date or hours. For each, find the line on the CV that answers it, or write "missing". For each
"missing", check `facts.json`: if a verified line could answer it and the plan left it out, that is a
FIX; if no verified line exists, it stays missing and that is honest. Is anything on the page that
`facts.json` does not support? Does the availability line fit the posting's start and hours?
Score 1 to 10. OK only if every must-have the owner can honestly answer is answered and nothing on the
page contradicts the posting.

**Each reviewer gives `OK` or `FIX`.** A score below 7 is a FIX. A reviewer who finds nothing wrong
writes `top_fix: "none"`; that is allowed. An invented fix is not. Score honestly from the images and
the posting, never from what the plan meant to do.

## The verdict file

Write one file per PDF, named by the sha256 of the PDF bytes, into `05_OUTPUT/tailored/reviews/`:
`05_OUTPUT/tailored/reviews/<sha256>.json` (`shasum -a 256 <pdf>` gives the hash).

```json
{
  "reviewer": "cv-panel (5 roles, run by FORGE, YYYY-MM-DD)",
  "looked_at_image": true,
  "pdf": "05_OUTPUT/tailored/Jane_Doe_CV_Example_GmbH_v1.pdf",
  "job_ad": "06_RESEARCH/postings/example-gmbh-analyst.txt",
  "country": "DE",
  "reviewers": [
    {"role": "fast-scan-recruiter", "score": 8, "verdict": "OK", "top_fix": "none"},
    {"role": "country-hr", "score": 8, "verdict": "OK", "top_fix": "none"},
    {"role": "ats-skim", "score": 9, "verdict": "OK", "top_fix": "none"},
    {"role": "typography", "score": 8, "verdict": "OK", "top_fix": "none"},
    {"role": "fit-to-ad", "score": 7, "verdict": "OK", "top_fix": "none"}
  ],
  "verdict": "OK",
  "notes": "one line per FIX: what to change"
}
```

(The names and file paths above are an EXAMPLE for an invented person, Jane Doe.)

`verdict` is `OK` only if all five reviewers are OK. Any FIX: change the plan, render again (a new
`_vN` PDF, so a new hash), and run the whole panel again on the new PDF. A verdict file belongs to one
exact file: cv_gate refuses a PDF whose hash has no OK verdict.

A FIX the plan cannot reach (a fact missing from `facts.json`, a line the owner ruled must stay, a
norms rule that clashes with `00_ME/OWNER-STYLE.md`) goes to the owner by name through
`python3 07_OPS/parked.py add`. The CV does not send until the owner rules.
