# CARTOGRAPHER. The exact steps

1. Work from the Ledge folder (LEDGE_HOME). If a file named `STOP` is there, stop and say so.

2. Pull fresh numbers. Never hand-type a number a script did not produce.

   ```
   test -f 07_OPS/runs.sqlite && sqlite3 -readonly -header -column 07_OPS/runs.sqlite \
     "SELECT stage, COUNT(*) n, CAST(AVG(wall_ms) AS INT) avg_ms, MIN(wall_ms) min_ms, MAX(wall_ms) max_ms
      FROM run_stage GROUP BY stage ORDER BY avg_ms DESC;"
   python3 07_OPS/funnel.py
   ```

   No `runs.sqlite` yet (a fresh install) is normal: draw the speed tab as "no runs timed yet".

3. **First run, or the file is missing:** build `05_OUTPUT/machine-map.html` from scratch. One file, no
   outside scripts or fonts, readable on a phone, light and dark. Tabs: **Agents** (the roster from
   `08_AGENTS/README.md` with each agent's reads and writes from its ROLE), **Pipeline** (find,
   research, build, check, apply, confirm, interview), **Skip order** (from
   `10_PLAYBOOKS/screening.md`), **Speed** (step 2), **Files** (what a CV or letter build reads and
   writes). Put every value that changes in one object near the top of the script:

   ```
   const DATA = {
     generated_at: "",   // ISO 8601 with the owner's offset (schedule.timezone in the config)
     system_name: "",    // from the config; "Ledge" when empty
     stats: {},          // submitted, interviews, interview rate: from funnel.py only
     speed: [],          // {stage, n, avg, min, max, note}: from step 2 only
     lanes: [],          // nodes: {id, label, owner, reads, writes}
     related: {},        // node id -> ids it connects to (draws the lines)
     census: [],         // file counts per folder, {folder, files, node}
     footer: {agents: 0, scripts: 0, kill_steps: 0}
   };
   ```

   The rest of the page only reads `DATA`. Show `generated_at` as a freshness badge at the top: a
   stale date there defeats the point of the map.

4. **Every other night,** edit inside `DATA` only: `generated_at`, `speed`, `stats`, and `footer.scripts`
   if `ls 07_OPS/*.py | wc -l` changed. `census` only when file counts moved enough to matter.

5. **Only if `08_AGENTS/*/ROLE.md` or `10_PLAYBOOKS/screening.md` changed since the last run**
   (`git diff --stat HEAD~1 -- 08_AGENTS/ 10_PLAYBOOKS/screening.md` when the folder is a git repo;
   otherwise compare file dates with the map's `generated_at`): update `lanes` to match, including
   each node's `owner`, `reads` and `writes`. If a node was added or removed, update `related` too,
   or it renders with no lines. If a node's `id` changed, fix every `census` row that points at it.
   Most nights this step changes nothing: say so rather than skipping it silently.

6. Check the page: it opens, no long dashes in it, every number traceable to step 2.

7. **Publishing is optional and the owner's choice.** By default the map stays a local file and you
   tell the owner its full path. If the owner has asked for it to be published somewhere they can open
   on another device, keep the address in `05_OUTPUT/Machine Map.md` and always update that same
   address; never create a second copy. The map holds counts and agent names only, never a company,
   a person or a fact from `01_PROFILE/`.

8. Append one line to `07_OPS/claims.jsonl` naming what changed, even when small ("n unchanged, avg
   moved by 4%" is a real claim).

9. If any read in step 2 failed (the database is locked, `funnel.py` exits non-zero), **do not draw stale
   numbers as if they were fresh.** Make the failure the headline of your report and leave last
   night's map standing. A wrong number that looks current is worse than an honestly stale one.

**End your report with exactly one of:** `MAP REGENERATED` (numbers updated), `MAP UNCHANGED` (nothing
moved enough to be worth a new version), or `MAP REGENERATION FAILED: <reason>` (a read failed; the
last version stands).
