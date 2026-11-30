# CV FORMAT. The universal mechanics every CV is held to.

**What this file is.** The rules that are the same in every country: how a PDF is parsed, which
glyphs survive, how small type may go, what breaks an application system. **What it is not:** the
rules that change by country (photo, date of birth, length, paper, section order, summary block,
language). Those live in `02_ENGINE/country_norms/<CC>.json` (machine rules, enforced by `cv_gate`)
and `06_RESEARCH/worldwide/<CC>.md` (the readable guide). How to tailor: `10_PLAYBOOKS/cv-tailor.md`.
How the panel reviews: `10_PLAYBOOKS/cv-panel.md`.

**Where they clash, the stricter rule wins:** the norms file, `style` in `00_ME/ledge.config.json`,
and this file are all applied; a CV must pass all three.

**Research base.** Three separate research passes, then a stress test against a real rendered PDF
rather than against the reports, in August 2026. **Re-check by February 2027.** Application systems
and their parsers change; a claim here older than six months is a claim nobody has looked at. ATLAS
owns the re-check (see the end of this file).

**Every rule below carries a source grade. A rule with no grade is not a rule.**
**A: primary or official.** **B: reputable secondary.** **C: unverified, never carries a claim alone.**

---

## THE RULES

1. **Single column. No tables, no text boxes, no images of text, nothing in the header or footer
   band.** An image of text is the most-confirmed parse failure, named by Taleo, Greenhouse, Personio
   and Workday independently. Textkernel publishes its own miss rate: even after a machine-learning
   rewrite, **about 10 per cent of column CVs still parse wrongly.** Single column is the highest
   value decision in the document. (A, four vendors.)
2. **Never go below 8.5pt anywhere, and never below the norms file's `font_pt_min`.** Personio fails
   at 8pt or smaller and its page is undated, so the margin is thin. (A.)
3. **Prose should be 9.4pt or above. Small sizes are for dates, labels and places**, which are
   scanned, not read. Legge and Bigelow 2011, *Journal of Vision* 11(5):8, put fluent reading from
   0.2 degrees of visual angle; at a typical x-height, 8.5pt only just clears it at 40 cm and falls
   below it further away. (A.)
4. **Keep the email address plain ASCII.** Non-ASCII in the part before the @ was a live Textkernel
   bug until November 2025. (A.)
5. **Leave text shaping OFF in the PDF library** (fpdf2 has it off by default). Turning it on places
   one glyph at a time, the classic cause of `s p a c e d  o u t` extraction, and **both Greenhouse
   and Personio flag letter-spacing by name.** (A, direct experiment.)
6. **Prefer an explicit end date over "Present" where it is true.** Textkernel resolves "Present"
   against a revision date set by the employer's integration, which the candidate cannot control. A
   wrong one distorts every duration on the page. (A.)
7. **Use only glyphs the embedded font holds.** Check marks (U+2713) and the non-breaking hyphen
   (U+2011) are missing from many fonts and fall back to another font or render as an empty box.
   (A, font file inspection.)
8. **Embed and subset every font**, and use fonts whose licence allows embedding. (A.)
9. **Keep the file small.** Greenhouse accepts 100 MB but **parses nothing above 2.5 MB**, stated on a
   different page from the upload limit. A CV that uploads cleanly can parse to nothing. Also obey the
   norms file's `max_file_mb`. (A.)
10. **No long dashes, ever** (`style.no_em_dashes`). Readers take them as a sign of machine writing.
11. **No hidden text, no white keywords, nothing stuffed into the PDF title, author, subject or
    keyword fields.** Parsers read them, and recruiters who find them bin the CV.
12. **Accents are safe.** É, è, é, ñ, ü round-trip exactly through pypdf and pdfminer.six. Write the
    owner's name and places exactly as they are spelled. (A, direct experiment.)

## WHAT A STRESS TEST OF A REAL CV TAUGHT

Measured on a real one-page CV from the original engine, August 2026, not assumed.

**The line was too long.** 150 characters at the longest, 25 lines over 100. Every published
threshold is below this: Bringhurst 45 to 75 ("widely regarded", so consensus rather than data, B);
Butterick 45 to 90 (B); Nanavati and Bias 2005, peer-reviewed, 70 or fewer (A); Dyson 2004, screen
specific and the most generous, finds reading speed still rising to about 100 (A). The cost is the
return sweep, the eye's trip from the end of one line to the start of the next, worst on a zoomed
phone screen.

**The fix is horizontal, not a bigger font.** Raising the point size scales the whole page and barely
moves the characters per line. Wider margins, indented bullet bodies, or shorter lines do.

**And the page would not give.** A sweep of margins against type size across 74 CV builds showed every
gain in line length or type size cost builds to page overflow, and even the boldest setting still
ran 138 characters a line. **Every one of those numbers is downstream of the page limit.** So when a
CV is cramped, the lever is content: the lines carrying the most text are the ones to trim, and
trimming them buys better type for everything. That is plan work in `cv-tailor.md`, not a layout
change.

**The page limit itself is a habit, not evidence.** One page is the US and UK habit for early career.
Germany's federal employment agency and EURES both allow two. The norms file for the country decides
`max_pages`; `style.cv_pages` can only make it stricter.

## A RULE THAT FLIPS WITH THE CV LANGUAGE

Some countries have one habit for a CV in the local language and another for an English CV.
EXAMPLE: a German-language Lebenslauf has traditionally listed date of birth; an English CV for the
same employer usually leaves it off. A session that applies one country's rule to another country,
or the local-language rule to an English CV, gets it wrong in both directions. **The norms file
decides, by `cv_language`. Never carry a personal-details rule from memory.**

## THE SUMMARY BLOCK

Whether a CV opens with a short profile is a country split with no experimental evidence either way.
Some careers services advise against one on a local CV; Workindenmark, a government source,
recommends one at 4 to 8 lines (A); Prospects, the UK graduate careers body, recommends one (B). The
Risavy 2017 review of the résumé literature lists no finding on summary sections (A). So the norms
file's `summary` field decides per country, and `facts.summary.text` is capped at 75 words.

---

## FOLKLORE. Do not act on any of this, and do not let a later session bring it back.

| Claim | Status |
|---|---|
| **"Font choice affects ATS parsing"** | **No primary source exists.** Every result was a vendor selling the remedy. Extraction depends on the font's character map, not the shape of the letters |
| **"Always use .docx, PDFs do not parse"** | **Out of date.** Greenhouse, Personio, Taleo and DaXtra all accept PDF in current documentation. The one vendor caution blames **corrupt** PDFs. Follow the posting or the norms file's `file_format` if it says otherwise |
| **"10pt or 11pt minimum for ATS"** | **No source.** The only documented threshold is Personio's 8pt. A direct experiment extracted 4pt vector text perfectly. (Readability is a separate reason to stay larger, rule 3) |
| **"Ligatures break extraction"** | **Refuted by experiment**, with shaping on and off, in two extractors |
| **"Accents and dashes break parsing"** | **Refuted by experiment.** (Long dashes are still banned, for a different reason: rule 10) |
| **"75 per cent of CVs are rejected by ATS before a human sees them"** | **Made up.** It traces to a 2012 sales pitch by a company that closed in 2013. **In Greenhouse, auto-reject attaches to form questions and cannot be triggered by a CV at all** (A) |
| **"Recruiters spend 6, or 7.4, seconds"** | **Traceable but worthless.** Ladders 2012, 30 people, unpublished; Ladders 2018 never gives its sample size. Sold by a company selling CV rewrites. Never repeated by anyone else |
| **"Garamond is best, it saves space"** | **Measurably false.** Its small x-height needs about 11.2pt to read like 9.4pt in a typical sans, so at a readable size it takes MORE room. Traces to one 2015 news piece quoting two designers |
| **"Never use Times New Roman"** | Same 2015 piece. One designer's taste, repeated by blogs for a decade |
| **"A harder font makes people concentrate"** | **Failed to replicate.** Rummer et al. 2016, three experiments, no effect (A) |
| **"The one-page rule"** | **A habit, not evidence.** The peer-reviewed literature is silent. Country norms decide |
| **"Section order matters to the ATS"** | **Weak.** No vendor prescribes an order. (It matters to human readers in some countries, which is why the norms file has `section_order`) |
| **"A specific date format is required"** | **No vendor documents one.** The norms file's `date_format` is about what looks normal to a local reader |

**The most useful sentence in this file: formatting effort protects against DATA LOSS WHEN THE FILE IS
READ IN, not against automatic rejection.** In Greenhouse at least, the knockout is the structured
form questions, not the CV. **HANDS filling the form carefully matters more than any of this**
(`10_PLAYBOOKS/ats-mechanics.md`).

---

## HOW TO RE-RUN THIS

`07_OPS/cv_gate.py` checks the mechanical rules above on every built PDF (single column, smallest type,
fonts embedded, file size, glyphs, dashes, metadata fields), so a re-check of a CV costs no context.

**The research itself is ATLAS's, every six months**, given to a research subagent on `models.heavy`
(`08_AGENTS/MODELS.md`). **Grade every source, date every claim, and hunt folklore as hard as
findings.** The most valuable output of the first run was not a rule. It was the folklore table above:
things everybody repeats and nobody can source. Never cite an encyclopedia page.
