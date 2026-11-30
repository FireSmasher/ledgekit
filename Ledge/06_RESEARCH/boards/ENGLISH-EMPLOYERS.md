# ENGLISH-EMPLOYERS. Who hires for your kind of role in your working language.

The file is named for the most common case: an owner who works in English, searching in a country
whose everyday language is something else. If your working language is another one, the same file
tracks employers who run hiring in that language. Write the language at the top and keep going.

**This is a SOURCING filter, not a screening one.** Its whole purpose is to stop the system finding a
language requirement one posting at a time, after the screening work is already spent.

**WHY IT EXISTS.** On the measured runs, a language requirement was the largest single killer: about
a third of everything harvested, more than work authorisation and more than fit. On one morning, five
screened leads lost three to language. Nothing attacked this at sourcing time until a list like this.

**WHEN YOU NEED IT.** Only for a track whose `language_bars` in `00_ME/ledge.config.json` is not
empty, that is a track in a place where you do not speak the local language at work level. A track
where you speak every language that matters can skip this file.

**HOW TO USE IT.** Start a sweep of that track from TIER 1. Treat TIER 2 as unproven. Skip the
deprioritise list unless a posting is in your language from end to end.

**THE EVIDENCE STANDARD.** A company earns TIER 1 only on a real posting found in your working
language for your kind of role, or a past application in `04_RECORD/` that ran in it. Reputation is
not evidence. Anything weaker is TIER 2 and says so.

**WHO KEEPS IT.** ATLAS builds it from your record and the research cards in `06_RESEARCH/companies/`,
then refreshes it in the Monday deep pass. Every row carries the date it was checked.

---

## THE PATTERN, and it is the most useful line in this file

**What predicts a process in your language is not company size or reputation. It is whether the
product or the team sells across borders, or sells only to local consumers.**

- Likely in your language: scale-ups whose product is sold in many countries, local offices of foreign
  companies, teams that report to a head office abroad, software and developer tools, research labs.
- Likely in the local language: companies that sell to local consumers, local retail and media,
  public sector, small family firms, roles that talk to local customers all day (sales, support,
  legal, payroll), even inside an international company.
- The same company can be both. Judge the TEAM the role sits in, from the posting, not the brand.

Language of the posting is not the test. A posting written in the local language can still be a job
done in English, and one written in English can still require the local language. Read the
requirements line. `10_PLAYBOOKS/screening.md` step 1 owns that rule.

---

## TIER 1. Proven by a real posting in your working language, or a past application that ran in it.

| Company | Careers page or ATS board | Evidence (posting URL or record row) | Checked |
|---|---|---|---|
| EXAMPLE: Example GmbH | job-boards.greenhouse.io/examplegmbh | EXAMPLE: posting says "our working language is English" | 2026-01-15 |

## TIER 2. Likely, evidence weaker. Verify the posting before building.

| Company | Careers page or ATS board | Why it is likely | Checked |
|---|---|---|---|
| EXAMPLE: Example Labs | jobs.lever.co/example-labs | EXAMPLE: product sold in 30 countries, team page all in English | 2026-01-15 |

## DEPRIORITISE AT SOURCING. Reliably the local language.

| Company | Why | Checked |
|---|---|---|
| EXAMPLE: Example Retail AG | EXAMPLE: three postings in a row required the local language at C1 | 2026-01-15 |

---

When a company in TIER 1 or TIER 2 runs Greenhouse, Lever or Ashby, also add it to `ATS-SLUGS.tsv`, so
the daily hunt checks its board for you every day.
