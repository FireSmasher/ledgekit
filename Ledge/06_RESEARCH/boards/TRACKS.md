# TRACKS. Where your tracks come from and how their source files are kept.

## A track is defined in the config, never here

Your tracks live in `00_ME/ledge.config.json`, the `tracks` list. Onboarding writes them with you;
`00_ME/CONFIG.md` section `tracks` explains every field. A track is one kind of search with its own
rules: for example "full-time data roles in two countries" and "remote part-time work from anywhere".
Most people have one or two. Nothing in this folder may change a track's rules. If a source file and
the config disagree, **the config wins** and the source file is fixed.

## One source file per track

For every track in the config there is one file in this folder:

    TRACK-<id>-<short-name>.md        for example  TRACK-A-data-roles.md

- `<id>` is the track's `id` from the config, exactly. Records point to it, so it never changes.
- `<short-name>` is a few lowercase words joined by hyphens, from the track's `label`.
- The file is made by copying `TRACK-TEMPLATE.md` and filling it in. ATLAS does that the first time a
  track exists without a file, then keeps it current.

The track file answers one question: **where do postings for this track come from, and which of those
sources can actually be read?** It does not hold rules about whether to apply. Kill rules, language
bars, dates and daily limits are in the config; the screening order is `10_PLAYBOOKS/screening.md`.

## What fills a track file

1. **The binding constraint.** The one thing that kills most of what this track harvests (language,
   a calendar of intake dates, region-locked "remote", work authorisation). Measured, then written at
   the top. `SOURCES.md` section 0 lists the common ones.
2. **Boards, ranked on postings you could open**, with the exact URL that works and the date checked.
3. **Employers to check one by one**, picked on purpose for fit. Any that run Greenhouse, Lever or
   Ashby also go into `ATS-SLUGS.tsv`.
4. **A dead list**, so nobody re-tests a board that failed, with the reason and the date.
5. **Dates**, for tracks with intake windows: open and close dates read on the employer's own site.
6. **The sweep order** for this track.

## How they stay true

- Every row carries the date it was checked. A row not checked in the current pass is UNVERIFIED,
  never assumed.
- The Monday deep pass re-tests each board's sweep URL and writes a short dated test section at the
  end of the file.
- When a track is removed from the config, its file stays (records point to it). Write `RETIRED <date>`
  on its first line. Nothing is deleted.
- When a track's countries change, every new country needs a norms file in `02_ENGINE/country_norms/`
  before a CV can be built there. ATLAS researches it.

## Also in this folder

- `SOURCES.md`: the sourcing order for every track. Read it before the first sweep.
- `ATS-SLUGS.tsv`: your own public ATS boards for the daily hunt. The shared list of public boards is
  `../worldwide/ATS-SLUGS-WORLDWIDE.tsv`.
- `ENGLISH-EMPLOYERS.md`: employers that hire in your working language, for tracks with a language bar.
