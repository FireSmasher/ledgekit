# Job boards by country, where to actually look

Public job boards, checked by hand in August 2026. Boards change: a board marked LIVE here can be
dead next month. ATLAS re-checks this list (the `atlas` skill) and SCOUT reads it on every hunt.
The owner's own tracks, countries and role families live in `00_ME/ledge.config.json`; this file
is only the map of where postings are.

## How to read this file

- **LIVE**: listings loaded without a login when checked.
- **LIVE (search)**: the board works, but automated fetching is blocked; a person with a browser
  (or the browser agent) can use it.
- **MATCH ONLY**: no browsable list. You build a profile and the board shows you matches.
- **UNVERIFIED**: could not be checked (blocked, empty page, script-only). Check by hand once
  before relying on it.
- **DEAD**: closed, redirected to something else, or stale for over a year. Do not use.
- **Always verify the posting on the employer's own page** (its ATS apply URL) before building
  anything. Aggregators keep closed postings for weeks.
- **Work rights decide first.** Before a country goes into a track, the owner records their own
  verified right to work there in `01_PROFILE/02-authorisation.md`, with a source. A board is
  worth nothing in a country where the owner cannot be hired.
- **Not every country is here.** In onboarding the owner names the countries they hunt in; ATLAS
  adds a section for each one that is missing, checks its boards and grades them.
- Add a board the owner finds useful as a new row with the date it was checked. Mark a board
  DEAD instead of deleting it, so nobody re-adds it later.

## 1. Start here, in any country

1. **Employer careers pages direct.** The most complete and freshest source. Most run on an ATS
   (Greenhouse, Lever, Ashby, Workday, Personio, Recruitee, SmartRecruiters) with a public board at
   `job-boards.greenhouse.io/<name>`, `jobs.lever.co/<name>`, `jobs.ashbyhq.com/<name>`.
2. **HiringCafe** (hiringcafe.com). LIVE. Searches ATS boards across employers, with filters for
   date, salary, experience, location, industry and company stage.
3. **LinkedIn Jobs** and **Indeed** (country sites like de.indeed.com, uk.indeed.com). LIVE (search).
   Huge volume, lower precision. Always use the date filter.
4. **The national state job service** of the country (listed per country below). Free, no account.

## 2. By country

### Germany

| Board | URL | Notes | Grade |
|---|---|---|---|
| EnglishJobs.de | englishjobs.de | English-speaking jobs only | LIVE |
| Arbeitnow | arbeitnow.com | Filters for visa sponsorship and English | LIVE |
| IamExpat Germany | iamexpat.de/career/jobs-germany | English, required-language filter | LIVE |
| StepStone.de | stepstone.de | Has an English-language facet: always apply it | LIVE |
| Arbeitsagentur Jobsuche | arbeitsagentur.de/jobsuche | State job service, largest raw volume. Swept automatically by `07_OPS/ats_sweep.py` for a DE track (public endpoint documented by github.com/bundesAPI/jobsuche-api, unofficial, can change). Alerts: save a search as a Suchauftrag | LIVE |
| Indeed.de | de.indeed.com | General | LIVE |
| JobTeaser | jobteaser.com/en/job-offers | Students and graduates, internships | LIVE |
| Berlin Startup Jobs | berlinstartupjobs.com | Startups, English-first | LIVE |
| Squeaker.net | squeaker.net/de/jobs | Consulting | LIVE |
| e-fellows.net | jobs.e-fellows.net/jobs | Graduates, consulting, finance | LIVE |
| Staufenbiel | staufenbiel.de/jobs | Graduate and trainee programmes | LIVE |
| eFinancialCareers DE | efinancialcareers.de | Finance | LIVE |
| Connecticum | connecticum.de | Students, interns, graduates | LIVE |
| get in IT | get-in-it.de/jobsuche | IT and tech | LIVE |
| Talents4Good | jobs.talents4good.org | Impact employers, salaries shown | LIVE |
| Jobmensa, Stellenwerk | jobmensa.de, stellenwerk.de | Student jobs | LIVE |
| Wellfound | wellfound.com | Startups. Enter through a `/role/l/` location URL | LIVE |
| startup.jobs | startup.jobs/locations/germany | Startups | LIVE |
| XING Jobs, Workwise, Jobware | xing.com/jobs, workwise.io/jobsuche, jobware.de | Blocked or script-only | UNVERIFIED |
| Monster Germany | monster.de | Redirects to a CV builder | DEAD |

### United Kingdom

| Board | URL | Notes | Grade |
|---|---|---|---|
| Register of Licensed Sponsors | gov.uk, "register-of-licensed-sponsors-workers" | The official list of employers who can sponsor a visa (CSV) | LIVE |
| Hunt UK Visa Sponsors | huntukvisasponsors.com/jobs | Jobs at licensed sponsors | LIVE |
| GradSponsor | gradsponsor.co.uk | Graduate roles at sponsors, part paywalled | LIVE |
| Reed | reed.co.uk, add `?visaSponsorship=True` | Native sponsorship filter in the URL | LIVE |
| UKVisaJobs | ukvisajobs.com | Sponsored roles | LIVE |
| Bright Network | brightnetwork.co.uk | Graduate jobs and a real deadline table | LIVE |
| Consultancy.uk | consultancy.uk/jobs | Consulting | LIVE |
| eFinancialCareers UK | efinancialcareers.co.uk/jobs | Finance | LIVE |
| Chief of Staff Network | chiefofstaff.network/jobs | Chief of staff and founder's associate roles, several cities | LIVE |
| Gradcracker | gradcracker.com | STEM graduates | LIVE |
| TARGETjobs, Higherin, Milkround, CV-Library | targetjobs.co.uk, higherin.com | Graduates, general | LIVE |
| Prospects | prospects.ac.uk/graduate-jobs | Needs a browser | UNVERIFIED |
| Student Circus | studentcircus.com | Free only through partner universities | MATCH ONLY |

### France

| Board | URL | Notes | Grade |
|---|---|---|---|
| Consultor.fr | consultor.fr/carrieres/offre-d-emploi | Strategy consulting, filter by firm. French listings | LIVE |
| JobTeaser | jobteaser.com/en/job-offers | Students and graduates, includes VIE | LIVE |
| HelloWork | hellowork.com/fr-fr/emploi/ | General | LIVE (search) |
| France Travail | candidat.francetravail.fr/offres/recherche | State job service | LIVE (search) |
| Jobs that make sense | jobs.makesense.org/en/jobs | Impact, English toggle, salary bands | LIVE |
| eFinancialCareers FR | efinancialcareers.com/jobs?location=Paris | Finance | LIVE |
| APEC | apec.fr | Managers and professionals, login needed | MATCH ONLY |
| Station F, Cadremploi | jobs.stationf.co, cadremploi.fr | Script-only or blocked | UNVERIFIED |
| Welcome to the Jungle | welcometothejungle.com | See warnings, section 5 | MATCH ONLY |

### Spain, Italy, Portugal

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| InfoJobs | infojobs.net | ES | Main Spanish general board | LIVE (search) |
| JobFluent | jobfluent.com | ES | English, salary bands, tech-weighted | LIVE |
| Indeed ES, Indeed IT | es.indeed.com, it.indeed.com | ES, IT | General | LIVE |
| Tecnoempleo | tecnoempleo.com | ES | IT jobs | LIVE |
| AlmaLaurea | almalaurea.it/lavoro | IT | Tied to an Italian university account | MATCH ONLY |
| Landing.jobs | landing.jobs/jobs | PT | Tech, English, salary ranges | LIVE |
| Expresso Emprego | expressoemprego.pt/emprego/pesquisa/query/lisboa | PT | General | LIVE |
| Net-Empregos, ITJobs.pt | net-empregos.com, itjobs.pt | PT | General, IT | LIVE |
| InfoJobs Italy, Monster Italy | infojobs.it | IT | Closed | DEAD |

### Netherlands, Belgium, Ireland

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| StepStone Belgium | stepstone.be/jobs/english-language/in-brussels | BE | Best English-language filter seen anywhere | LIVE |
| EuroBrussels | eurobrussels.com | BE and EU | Policy, communications, EU institutions | LIVE |
| Consultancy.eu | consultancy.eu/jobs | several | Consulting, small but targeted | LIVE |
| Magnet.me | magnet.me/en/jobs | NL | Graduates. Trap: English interface over Dutch listings | LIVE |
| Undutchables | undutchables.nl/vacancies | NL | Required language in every title. Use `/vacancies` | LIVE |
| IamExpat NL | iamexpat.nl/career/jobs-netherlands | NL | English only | LIVE |
| Indeed NL, Indeed IE | nl.indeed.com, ie.indeed.com | NL, IE | General | LIVE |
| gradireland | gradireland.com/s/jobs/all/21 | IE | Graduates. Store this exact path | LIVE |
| Jobs.ie, IrishJobs.ie, publicjobs.ie | | IE | Civil service roles often restrict nationality | LIVE |
| VDAB, Actiris, Jobat | vdab.be, actiris.brussels, jobat.be | BE | State services and general boards | UNVERIFIED |
| Find a Job in Belgium | findajobinbelgium.com | BE | Newest listing from 2024 | DEAD |

### Denmark, Sweden, Norway, Finland

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| Positive List | nyidanmark.dk | DK | Official list of jobs that open a work permit | LIVE |
| Jobindex | jobindex.dk/?lang=en | DK | Main Danish board, English switch works | LIVE |
| WorkinDenmark | workindenmark.dk | DK | State-run, for international candidates | LIVE |
| The Hub | thehub.io/jobs | Nordics | Startups, internship and full-time filters | LIVE |
| Platsbanken | arbetsformedlingen.se/platsbanken/ | SE | State job bank | LIVE |
| Academic Work | academicwork.se | Nordics | Early-career graduates | LIVE |
| FINN.no jobb | finn.no/job | NO | Has a work-language filter | LIVE |
| EnglishJobs.no | englishjobs.no | NO | English jobs | LIVE |
| Jobbnorge | jobbnorge.no/search/en | NO | Public sector and universities | LIVE |
| Duunitori | duunitori.fi/tyopaikat | FI | Has a "Jobs in English" filter | LIVE |
| Tyomarkkinatori | tyomarkkinatori.fi/en | FI | State service | LIVE |
| EURES | eures.europa.eu | EU | Built for EU, EEA and Swiss citizens | LIVE |
| Oikotie Tyopaikat | tyopaikat.oikotie.fi | FI | Closed | DEAD |

### Austria, Switzerland

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| karriere.at | karriere.at | AT | Main Austrian board | LIVE |
| derStandard Karriere | jobs.derstandard.at | AT | Shows salary bands | LIVE |
| StepStone Austria, hokify | stepstone.at, hokify.at | AT | General | LIVE |
| talendo.ch | talendo.ch/en | CH | Students and graduates, English site | LIVE |
| jobs.ch, jobup.ch, JobScout24.ch | jobs.ch/en/ | CH | General, English versions | LIVE |

Switzerland rarely uses the word "graduate". Search for **Praktikum, Trainee or Einstieg**.

### Philippines

| Board | URL | Notes | Grade |
|---|---|---|---|
| Prosple Philippines | ph.prosple.com | Graduate programmes | LIVE (search) |
| Kalibrr | kalibrr.com | General, many open to fresh graduates | LIVE |
| foundit PH | foundit.com.ph | General, multinationals | LIVE |
| Indeed PH | ph.indeed.com | General | LIVE |
| JobStreet PH | ph.jobstreet.com | General, blocks automated fetching | LIVE (search) |
| OnlineJobs.ph, JobYoDA | | Mostly remote assistant and call-centre work | LIVE |

### India, Japan

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| Naukri | naukri.com | IN | General, the largest Indian board | UNVERIFIED |
| foundit India | foundit.in | IN | General, multinationals | UNVERIFIED |
| Internshala | internshala.com | IN | Internships and fresh graduates | UNVERIFIED |
| National Career Service | ncs.gov.in | IN | State job service | UNVERIFIED |
| Daijob, CareerCross | daijob.com, careercross.com | JP | Bilingual and English-speaking roles | UNVERIFIED |
| Wantedly | wantedly.com | JP | Startups | UNVERIFIED |
| Hello Work | hellowork.mhlw.go.jp | JP | State job service, mostly in Japanese | UNVERIFIED |

### Singapore, Hong Kong

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| Indeed SG, Indeed HK | sg.indeed.com, hk.indeed.com | SG, HK | General | LIVE |
| gradsingapore, Prosple SG | | SG | Graduate programmes | LIVE (search) |
| MyCareersFuture | mycareersfuture.gov.sg | SG | State board. See warnings, section 5 | UNVERIFIED |
| Hong Kong Talent Engage | hkengage.gov.hk | HK | Official talent portal | LIVE |
| CTgoodjobs | ctgoodjobs.hk | HK | General, graduate channel | LIVE |
| eFinancialCareers HK | efinancialcareers.hk | HK | Use the .hk domain | LIVE |
| Jobsdb HK | hk.jobsdb.com | HK | General | LIVE (search) |

### Australia, New Zealand, United Arab Emirates

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| SEEK Grad | au.gradconnection.com/graduate-jobs/ | AU | Graduate programmes. Use the work-rights filter first | LIVE |
| Prosple AU | au.prosple.com | AU | Graduate programmes | LIVE (search) |
| SEEK Australia, SEEK NZ | au.seek.com, nz.seek.com | AU, NZ | Main boards, block automated fetching | LIVE (search) |
| Trade Me Jobs | trademe.co.nz/jobs | NZ | General | LIVE |
| GulfTalent | gulftalent.com/uae/jobs | AE | General, very fresh listings | LIVE |
| Bayt, Dubizzle | bayt.com, dubizzle.com | AE | General | LIVE (search) |

### Brazil, Mexico, South Africa, Nigeria, Kenya

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| Gupy, Vagas | gupy.io, vagas.com.br | BR | Gupy hosts many employers' own boards | UNVERIFIED |
| Catho | catho.com.br | BR | General | UNVERIFIED |
| OCC Mundial | occ.com.mx | MX | General | UNVERIFIED |
| Computrabajo | computrabajo.com | MX and most of Latin America | General, country sites | UNVERIFIED |
| PNet, Careers24 | pnet.co.za, careers24.com | ZA | General | UNVERIFIED |
| Jobberman | jobberman.com | NG | General, graduate roles | UNVERIFIED |
| BrighterMonday | brightermonday.co.ke | KE | General | UNVERIFIED |

### Canada, United States

| Board | URL | Country | Notes | Grade |
|---|---|---|---|---|
| Canada Job Bank | jobbank.gc.ca/jobsearch/ | CA | Filter for international candidates and an "LMIA requested" tag | LIVE |
| Indeed CA, TalentEgg | ca.indeed.com, talentegg.ca | CA | General, students | LIVE |
| MyVisaJobs | myvisajobs.com | US | Research tool: which employers sponsor US work visas | LIVE |
| Handshake, RippleMatch | | US | Built around US university accounts | MATCH ONLY |

## 3. Across borders

### Venture capital portfolio boards (startups and scale-ups)

Most run on Getro or Consider, so the filters work the same on all of them. Host names change:
store the exact host, never a guessed pattern.

| Fund | URL |
|---|---|
| HV Capital | hv.getro.com/jobs |
| Cherry Ventures | talent.cherry.vc/jobs |
| Speedinvest | careers.speedinvest.com/jobs |
| Point Nine | jobs.pointnine.com/jobs |
| Earlybird | jobs.earlybird.com/jobs |
| Atomico | careers.atomico.com/jobs |
| Index Ventures | indexventures.getro.com/jobs |
| Accel, General Catalyst, a16z | jobs.accel.com, jobs.generalcatalyst.com, jobs.a16z.com |
| Y Combinator | workatastartup.com/jobs |

### Remote-first

| Board | URL | Grade |
|---|---|---|
| Himalayas | himalayas.app/jobs | LIVE |
| We Work Remotely | weworkremotely.com | LIVE |
| RemoteOK | remoteok.com | LIVE |
| Working Nomads | workingnomads.com/jobs | LIVE |
| Remotive | remotive.com/remote-jobs | MATCH ONLY (mostly paywalled) |

**Country restriction is the silent filter on every remote board.** Many "remote" postings say
"UK only" or "US only". Every remote sweep must read that field before anything else.

## 4. By kind of role

| Kind of role | Boards with real coverage |
|---|---|
| Strategy and management consulting | Consultor.fr, Consultancy.uk, Consultancy.eu, Squeaker.net |
| Startup strategy and operations, chief of staff | VC boards (section 3), Chief of Staff Network, HiringCafe |
| Product | APM List (apmlist.com), Mind the Product (mindtheproduct.com/jobs/) |
| Graduate schemes | Bright Network, Staufenbiel, e-fellows, JobTeaser, Gradcracker, gradireland, SEEK Grad, Prosple |
| Growth and marketing | GrowthRoles (growthroles.com) |
| Finance | eFinancialCareers (country sites) |
| Risk and compliance | GARP Career Center (jobs.garp.org), ACAMS |
| Supply chain | ASCM (jobs.ascm.org), CSCMP (careers.cscmp.org), mostly US |
| Policy and public affairs | EuroBrussels |
| Impact and non-profit | Talents4Good, Jobs that make sense |
| Software and data | Landing.jobs, JobFluent, get in IT, Wellfound, HiringCafe |

**No dedicated board exists** for the top three strategy firms or the Big Four advisory firms: they
hire through their own sites and campus channels. Search them by employer name.

For a field not listed here (health, law, teaching, engineering, design, trades), ATLAS adds the
field's professional-body job board and the country's state service when the owner adds that track.

## 5. Standing warnings

- **Google for Jobs returned no results from Europe** when tested in August 2026. Do not plan a
  session around it.
- **Welcome to the Jungle is match-only** (search box, then "upload your resume") and has absorbed
  Otta. Either build the profile once or skip it.
- **MyCareersFuture (Singapore):** employers must advertise to local candidates before hiring from
  abroad. A foreign applicant does better through company careers pages.
- **Aggregators keep dead postings.** Verify on the employer's ATS page before building.

## 6. Dead, moved or absorbed

| Was | Now |
|---|---|
| Otta | Welcome to the Jungle UK, match-only |
| Graduateland | JobTeaser |
| RateMyPlacement | higherin.com |
| InfoJobs Italy, Oikotie Tyopaikat, PRWeek Jobs | Closed |
| Monster Germany, Monster Italy | CV-builder pages, no listings |
| Find a Job in Belgium | Stale since 2024 |

Moved paths: `staufenbiel.de/stellenmarkt` is now `/jobs`; `consulting.de/jobs/` is
`/stellenmarkt/`; `www.e-fellows.net/jobs` is `jobs.e-fellows.net/jobs`; `undutchables.nl/jobs` is
`/vacancies`; `jobs.cherry.vc` is `talent.cherry.vc`; `jobs.indexventures.com` is
`indexventures.getro.com`.

**Needs a person with a browser:** every SEEK-family site (SEEK, JobStreet, Jobsdb), Bayt, LinkedIn,
XING and Glints refuse automated fetching. Prosple and MyCareersFuture render only in a browser.
