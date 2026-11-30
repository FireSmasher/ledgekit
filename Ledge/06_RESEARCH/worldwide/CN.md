# China, mainland (CN), ATLAS country desk

A general guide for applying to jobs in mainland China, for an owner of any nationality, field or
seniority. Hong Kong, Macau and Taiwan have their own rules and are not covered here (see `HK.md` for
Hong Kong). Facts were checked on 25 Nov 2026 unless a line says otherwise. [Sn] points to section E.
Quotes marked (Q) came back through a page-question tool, so they are the page's words as returned,
not a full-page read. ATLAS re-checks section B before any form answer relies on it, and at least once a month.

**Who reads this file**
- ATLAS turns section A into `02_ENGINE/country_norms/CN.json` (the machine rules `cv_gate` enforces).
- FORGE uses the checklist under A when it builds a CV for a posting in mainland China.
- SCOUT uses section D (boards) and the KILL and FLAG phrases in section C.
- HANDS uses the FORM ANSWERS block in section C. Your own `01_PROFILE/ANSWER BANK.md` and
  `01_PROFILE/facts.json` (`work_authorisation[]`) always win over the templates here.

**What this file does not decide.** Which permit you can get depends on your own citizenship, degree,
school, grades and work history. Write your own verified status, with sources, in
`01_PROFILE/02-authorisation.md`. Where you apply for a visa, and whether leaving another country affects a
permit you hold there, are your own questions to check with those authorities. You own them.

**Known gaps (not clearances)**
1. The national SAFEA documents themselves were not read; the national rules below come from Beijing,
   Shanghai and Chongqing government sites that restate them, plus the State Council K visa decree.
2. The SAFEA list of "top-tier overseas universities" was not read. Whether your school is on it is unknown
   until you check.
3. Work permit processing time and government fee were not found in any official source.
4. Whether an internship on an S2 visa may be paid is not stated in what was read.
5. No official 2026 graduate salary figure was found.
6. Online test vendors and the account rule on each own-site, Moka or Feishu portal were not checked.

## A. CV AND APPLICATION NORMS 2026

| Item | Norm | Source |
|---|---|---|
| Length | One page, two at most. "The CV should be no longer than two pages. One page will be typically enough, except if you have 10+ years' experience." (Q) | [S1] |
| Photo, date of birth, gender | Expected on a Chinese CV: "Name, gender, date of birth, recent (professional) photograph, and the highest education qualification you have received." (Q) Include a photo only if you supplied a professional one in your profile. | [S1] |
| Language | Two versions. "If you are submitting an English CV only, it is helpful to duplicate in Chinese" (Q) [S1]. Shanghai government guide: tailor CVs in Chinese and English to each role; "Keep your CV concise and clear, and avoid overly complex phrasing." (Q) [S2] A Chinese version must be checked by a person who reads Chinese, never machine translation alone. | [S1][S2] |
| Nationality and visa line | Not named in the CV guide. Work permit files need a "Chinese-language CV, stamped by the employer" (Q) [S6], so the employer will need a Chinese CV at offer stage. Ledge rule: nationality appears only next to the work permit line, never alone. | [S6] |
| Address | City and country only (Ledge rule, no source read). | none |
| Grades | The CV guide: "You don't have to put your results here." (Q) [S1]. BUT the graduate work permit route needs "an average of at least 80 out of 100 or a B+/B grade or higher" (Q) [S6], so show the real grade with its scale. How a non-100 scale maps onto "80 out of 100" is not ruled anywhere read: leave it to the employer, never convert it yourself. | [S1][S6] |
| Cover letter | "Cover letters are only included if specified." (Q) | [S1] |
| ATS | Large Chinese firms run their own campus and social hiring portals (for example jobs.bytedance.com, talent.alibaba.com, join.qq.com). Many smaller Chinese firms use Moka (mokahr.com) or Feishu Hire (jobs.feishu.cn); Beisen is another large Chinese HR system (claim not verified) [S12]. Foreign firms with China offices use Greenhouse, Lever, Ashby, SmartRecruiters, Workday or SuccessFactors. Plain one-column PDF for all. | [S12] |
| Graduate calendar | China counts graduates by class year (for example "2027届" for anyone graduating 1 Sep 2026 to 31 Aug 2027, at home or abroad [S10]). Main autumn round: "the main employer application period is usually August, October, and November, December mainly involves interviews, offers and supplementary recruitment." Spring round: "This generally takes place from March to May." [S3] Large tech firms opened the 2027 autumn round in early August 2026 [S10][S11]. | [S3][S10][S11] |
| Graduation window | "Employers do not use one universal graduation-date range when defining a fresh graduate." [S3] Each posting names its own window; check it before applying. | [S3] |
| Internships | Summer internship peak "March - May", early openings Jan to Feb [S3]. | [S3] |
| Tests and assessment | The autumn peak has "intensive online applications, assessments, written tests and interviews" [S3]; the Shanghai guide lists "Take written tests and attend interviews" for Nov to Dec (Q) [S2]. | [S2][S3] |
| Experienced hires | Hiring is rolling, mostly through social hiring portals, headhunters and the big job apps (section D). | none |
| Salary band | Official 2026 figure not found. Most recent sourced: "Over Half of China's Fresh Graduates Last Year Earned Up to USD835 a Month" (Yicai, 2024 graduates) [S13]. The work permit points table gives the top 20 salary points at CNY 450,000 a year and 0 points below CNY 50,000 (Q) [S7]. Foreign hires are usually paid well above the graduate median. | [S7][S13] |
| Government jobs | Civil service and "selected graduates" (选调生) schemes are for Chinese citizens; more than 10 provinces dropped even overseas-educated Chinese [S14]. Skip them unless you are a Chinese citizen. | [S14] |

### Ledge build rules for CN (FORGE checklist)

1. One page (two only with 10+ years' experience). Plain one-column PDF. English version, plus a Chinese
   version when the posting is in Chinese or the employer is Chinese (checked by a person who reads Chinese).
2. Personal block: name, gender, date of birth, city, email, phone. Photo: a professional headshot, only if
   the owner supplied one. Nationality only next to the work permit line.
3. Never political status, ethnicity or hukou (household registration) unless you are a Chinese citizen and
   the posting asks.
4. Education first for students and graduates. Grades with the real scale written out. Never convert.
5. Graduation line written plainly ("EXAMPLE: MSc expected June 2027") so the class-year window check is easy.
6. No cover letter unless the posting asks.
7. Visa line only where a form asks: see section C.
8. Check the posting's graduation window: a window you fall outside is a KILL, with the quote.
9. Language check: a posting needing native or fluent Mandarin, or an HSK level, is compared with
   `tracks[].language_bars`; above your level is a KILL, unknown is a FLAG.

## B. PUBLIC WORK AND INTERNSHIP ROUTES (any foreign nationality)

Chinese citizens with a mainland ID need none of this. Rules come from Beijing, Shanghai and Chongqing
government sites restating national rules, plus the State Council K visa decree [S20].

| Route | Eligibility (quote) | Salary floor | Quota | Sponsor | Fit |
|---|---|---|---|---|---|
| Work permit Category C, graduate of an overseas university | Shanghai wording: "Outstanding foreign university graduates with a bachelor's degree or higher from a top-tier overseas university who intend to work in one of the following designated areas" (set Shanghai zones, or an employer on the Science and Technology Innovation Occupation List); to work anywhere in Shanghai: "Outstanding foreign graduates with a master's degree or higher from a top-tier overseas university who intend to work in Shanghai." (Q) [S6]. "The ranking of top-tier overseas universities shall be based on information publicly announced by the State Administration of Foreign Experts Affairs" (Q); grades "an average of at least 80 out of 100 or a B+/B grade or higher"; "The job position must be aligned with the applicant's major."; "Apply within two years of graduation." (Shanghai wording; a 2017 national notice says "graduated within one year" [S9]). First permit one year, renewals up to five (Q) [S6]. Nationally, Category C runs under "the quota system" (Q) [S8]. | "Salaries must not be below the local minimum wage standard." (Q) [S6] | yes, numbers not published [S8] | employer | Main route for a recent graduate, IF the school is on the SAFEA list and the grade counts as 80+ |
| Work permit Category B, professional | "hold a bachelor's degree or higher, have at least two years of relevant work experience" (Q) [S8]; or points: "60 to 85 points for Category B" (Q) [S7]. Points include master's 15, under two years' work 0 (Q) [S7]; "Graduated from a qualifying high-level university outside the Chinese mainland" scores 5 (Q) [S7]. Separate test: "Foreign talent whose average wage income is at least four times the regional average wage income in the previous year." (Q) [S8] | none fixed; salary scores points | market based, not published | employer | Main route for experienced hires |
| Work permit Category A, high-end talent | "at least 85 points" (Q) [S7]; or "Foreign talent whose average wage income is at least six times the regional average wage income in the previous year." (Q) [S8]; Shanghai: "Excellent fresh graduates with a bachelor's or higher degree from the world's top 10 universities." (Q) [S5] | six times the regional average (wage test) | none | employer | Senior or top-school candidates |
| Shanghai Category B, STEM graduates | "Foreign fresh graduates with a bachelor's or higher degree in STEM from the world's top 500 colleges and universities" (Q) [S5] | none stated | none stated | employer | STEM graduates of top 500 schools, Shanghai jobs |
| K visa (from 1 Oct 2025) | For young science and technology talent: "hold a bachelor's degree or higher in science, technology, engineering or mathematics"; no "employer or inviting organization within China" needed (Q) [S4]. National decree: "K字签证，发给入境的外国青年科技人才", in force "自2025年10月1日起施行" (Q) [S20]. The STEM degree rule comes from officials quoted in a news story [S4], not from a published rule read here. | none | none | none | Not shown to allow paid work in what was read; not a job route on its own |
| S2 visa marked "internship" | National rule: "国内知名企业和事业单位邀请来中国实习的境外高校外国学生，凭邀请单位函件和高校就读证明，可向公安机关出入境管理部门申办有效期1年的签证（加注“实习”）进行实习活动。" (foreign students of overseas universities invited by well-known Chinese firms or institutions can get a visa marked "internship", valid one year, from the police exit-entry office, with the host's letter and proof of study) (Q) [S21]. Beijing reads "well-known" as Chinese top 500 firms, Beijing high-tech firms and entities set up by a Fortune Global 500 company (Q) [S16]. Beijing also offers it as a port visa on arrival, which needs an "Explanation Letter Issued by the Commerce Bureau" (Q) [S15]. | none | none | host company invites | The internship route. You must still be enrolled. Paid or unpaid not stated |

**Process (full time).** The employer applies for the work permit notice. Documents from abroad include
"Letter of intent to employ", "Employer's report on the reasons for hiring", an authenticated degree
certificate, a "No-criminal-record certificate issued within the last six months, with authentication",
and a medical (Q) [S6]. Then a Z visa, and a residence permit after arrival. Times and fees were not found.

**Internship versus full time, in plain words.** Internship: an S2 internship visa on a qualifying host's
invitation, while you are still a student abroad; no work permit [S15][S16][S21]. Full time: a work permit
(Category C for a recent graduate who qualifies, else B, A for senior hires), then a Z visa [S6][S8].

## C. POSTING PHRASES AND FORM ANSWERS

**Ledge default.** The visa need is stated, never used as a filter. A posting is KILLed only when it states a
hard legal bar you do not meet. You can add stricter rules in `ledge.config.json` `tracks[].kill_rules`.

**KILL phrases if you lack that status (quote the phrase in the log):**
- "Chinese nationals only" / "仅限中国籍"
- "须持有中国居民身份证" (must hold a Chinese resident ID card)
- "must hold a valid Chinese work permit" or existing residence
- any civil service, 选调生 or public institution exam post; party membership required
- a graduation window you fall outside (for example "2026年1月至2027年7月" when you graduate later)
- a language bar above your level in `tracks[].language_bars`

**FLAG phrases (keep the posting, add a note):**
- "native Mandarin", "fluent Chinese", an "HSK" level, when your level is not in the profile
- "国内高校" (Chinese universities only) without a stated ban on overseas graduates
- "学历认证" (degree verification by CSCSE; meant mainly for Chinese citizens with foreign degrees)
- state-owned employers (many posts are closed to foreigners; not verified per firm)

### FORM ANSWERS (HANDS reads this)
Your `01_PROFILE/ANSWER BANK.md` wins on any wording it already has. The values come from your own
`facts.json` `work_authorisation[]` row for CN. Never pick an option that claims a right you do not hold.

- "Are you legally authorised to work in China?": "Yes" only if your CN row says Chinese citizen or a valid
  work permit and residence permit for this employer. Otherwise "No." Free text: "No, not yet. I will need a
  work permit for this role."
- "Will you now or in the future require sponsorship?": "Yes" whenever `needs_sponsorship` is true. Never
  select an option containing "I do not require sponsorship" in that case.
- Full-time sponsorship sentence (template): "Yes. As a {{NATIONALITY}} citizen I would need a Chinese work
  permit and Z visa, which the employer applies for." [S6]
- Internship sponsorship sentence (template): "Yes. For this internship I would need an internship visa,
  issued on the host company's invitation letter and proof that I am studying at {{SCHOOL}}." [S21]
- Start date and notice period: from `ANSWER BANK.md`. If the posting's own intake is later, give that date.

EXAMPLE (invented): Jane Doe, a foreign master's student at Example University, applies to a summer
internship at Example Technology Co. in Shanghai. Form: authorised "No"; sponsorship "Yes"; free text uses
the internship sentence with {{SCHOOL}} = Example University. SCOUT checks the posting's 届 window first.

## D. WHERE TO FIND JOBS

- **Public company boards.** `06_RESEARCH/worldwide/ATS-SLUGS-WORLDWIDE.tsv` lists public Greenhouse,
  Lever and Ashby boards with mainland China roles (rows with CN in `cc`). SCOUT reads them through the
  public APIs (no account, no login) [S19]. Count only mainland cities; drop Hong Kong, Macau and Taiwan.
- **Company campus and social hiring portals** (large Chinese tech, internet, auto and consumer firms):
  own sites, Moka or Feishu Hire. Almost all need an account, usually tied to a Chinese phone number or
  WeChat. Ledge never creates accounts: such a posting is parked for you.
- **General Chinese job apps** (account and Chinese phone number usually needed; not checked in this file's
  sources): BOSS Zhipin, Liepin, Zhaopin, 51job. LinkedIn has no China job app; it shows some China roles.
- **Foreign firms in China** (consulting, Big 4, consumer goods, banks): their global careers sites, often
  Workday or SuccessFactors, recruiting on the same autumn and spring calendar.
- **University careers services** abroad often publish China recruitment calendars (for example [S3]).

## E. SOURCES (read 25 Nov 2026 unless stated)

1. University of Birmingham careers, Chinese CV quick guide, https://intranet.birmingham.ac.uk/student/careers/international/chinese-cv-quick-guide.aspx (no page date; footer 2026)
2. Shanghai government, study in Shanghai FAQ, https://english.shanghai.gov.cn/en-FAQs-StudyinShanghai/20260826/b7761383c5ba466e98aca4bf6a232fe5.html (1 Jul 2026, updated 26 Aug 2026)
3. UNSW, China recruitment and application timeline, https://www.unsw.edu.au/content/dam/pdfs/employability/2026-09-unswconnect-china-resources-recruitment-application-timeline.pdf (Sept 2026; read in full)
4. Shanghai government, K visa FAQ, https://english.shanghai.gov.cn/en-FAQs-TalentInShanghai/20250912/b76d8eb1f8084cc2b3defa8bdb106518.html (12 Sep 2025)
5. Shanghai government, talent routes, https://english.shanghai.gov.cn/en-Latest-TalentsinShanghai/20260202/4fa02aca76864f95a7ff13aa50e10ca2.html (page dated 2 Feb 2024 in text)
6. Shanghai government, foreign graduates work permit, https://english.shanghai.gov.cn/en-Latest-TalentsinShanghai/20260430/ecff700c012446dfbe44d1c2cb9dae4a.html (30 Apr 2026)
7. Shanghai government, work permit points, https://english.shanghai.gov.cn/en-Latest-TalentsinShanghai/20260813/52568cc4e18c4c4cb45037ec81dab201.html (13 Aug 2026)
8. Shanghai government, work permit categories, https://english.shanghai.gov.cn/en-Latest-TalentsinShanghai/20260812/86b30f0277fa4fbca331b8a6dcccf538.html (12 Aug 2026, updated 5 Nov 2026)
9. Beijing government, foreign graduates notice, https://english.beijing.gov.cn/specials/talent/policy/MoreTalentPolicies/202106/t20210623_2419356.html (2017 notice)
10. Beijing News, 2027 campus hiring, https://m.bjnews.com.cn/detail/1793606104129439.html (2 Nov 2026; some company dates from search snippets)
11. Yicai Global, 2027 campus hiring launch, https://www2.yicaiglobal.com/flashdetail/126879044115141 (5 Aug 2026, search snippet only)
12. Briefglance, Chinese HR software market, https://briefglance.com/articles/beisens-ai-pivot-a-profitable-blueprint-for-the-future-of-hr-tech (search snippet only, low confidence)
13. Yicai Global, 2024 graduate pay, https://www.yicaiglobal.com/news/most-of-chinas-2024-college-graduates-earned-under-usd835-a-month-report-says (headline only)
14. SCMP, selected graduates scheme, https://www.scmp.com/news/china/politics/article/3372827/china-narrows-path-elite-official-training-scheme-citizens-graduating-overseas (search snippet only)
15. Beijing government, port visa S, https://english.beijing.gov.cn/specials/portvisa/svisa/202406/t20240618_3719461.html (URL dated Jun 2024)
16. Beijing government, internships for foreign students, https://english.beijing.gov.cn/studyinginbeijing/practice/202409/t20240906_3791268.html (3 Feb 2023)
19. Public ATS APIs: boards-api.greenhouse.io/v1/boards/<slug>/jobs, api.lever.co/v0/postings/<slug>, api.ashbyhq.com/posting-api/job-board/<slug>, api.smartrecruiters.com/v1/companies/<id>/postings?country=cn
20. State Council decree No. 814 (K visa), https://www.gov.cn/zhengce/content/202508/content_7036507.htm (published 14 Aug 2025)
21. Chongqing Public Security Bureau, internship visa measure, http://gaj.cq.gov.cn/sy_245/bmdt/202412/t20241210_13875957.html (10 Dec 2024, restating the national measure)
