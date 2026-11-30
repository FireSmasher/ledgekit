# 09_LEARNING. How Ledge gets better

Ledge learns from what happens, not from what it believes. This folder holds the record of that.

| File | What it is | Who writes it |
|---|---|---|
| `LESSONS.jsonl` | One JSON line per thing learned and the change it caused. Append only. | Any agent, at the end of a run |
| `OUTCOMES.md` | What actually gets replies and interviews, computed from the ledger | WARDEN, every Monday |
| `README.md` | This file | Nobody at run time |

## The loop

```
  a run happens  ->  nightly checks catch what broke  ->  WARDEN report
        ^                                                    |
        |                                                    v
  the fix lands in a gate  <-  the gate fails on purpose  <-  a lesson is written
```

### 1. Nightly checks (23:00, `schedule.nightly_checks` in the config)

WARDEN runs the scripts and reads their exit codes. It does not read the files; the scripts do.

```
python3 07_OPS/verify.py                 # claims against the files they point at
python3 07_OPS/contradiction_check.py    # a rule changed in one file and not the others
python3 02_ENGINE/source_check.py        # banned or unverified claims in the facts and entries
python3 07_OPS/funnel.py                 # the arithmetic. Never hand-count.
python3 07_OPS/duplicate_guard.py        # one live application per company in the window
python3 07_OPS/ledger_check.py           # LEDGER.tsv against the Application Log
python3 07_OPS/injection_check.py        # posting text that carries instructions
python3 07_OPS/no_dashes.py              # no em dashes anywhere
```

Exit codes mean one thing each: **0** pass, **1** a real FAIL, **2** CANNOT RUN. Exit 2 is a setup
fault in the checker, never a finding about an agent, and never a pass. A check that silently
cannot run IS the finding: report it first.

### 2. The WARDEN report

One short report after the nightly run: what failed, what could not run, what changed since
yesterday. `FAIL` is the only accusation WARDEN may make; everything else is PASS, UNKNOWN (cannot
be proved from the files, like a draft in the inbox), MALFORMED, SUPERSEDED or NOTE.
A failure is never fixed by deleting the claim. Fix the file, or append a `void` that says why the
claim no longer holds.

### 3. Lessons

When a run finds a better way, or a failure that cost something, the agent appends one line to
`LESSONS.jsonl`:

```
{"ts": "YYYY-MM-DDTHH:MM:SSZ", "agent": "FORGE", "lesson": "what was learned, in plain words", "changed": "the file and the rule or code that changed", "evidence": "the file, command or result that proves it"}
```

- One schema only: `ts`, `agent`, `lesson`, `changed`, `evidence`, and `replaces` for a retraction.
  Two spellings of one key make every grep return half an answer.
- A lesson with no `changed` is a note, not a lesson. Either something changed or it waits.
- Retract by appending a line with `replaces` (see `OUTCOMES.md`). Never edit a line.
- No private data about other people in a lesson (no recruiter names, no contact details).

### 4. Monday deep pass (`schedule.monday_deep`)

WARDEN recomputes the funnel, rebuilds `OUTCOMES.md`, and runs every script's `--self-test`,
reading what each one printed, not only its exit code. A self-test that passes for the wrong reason
is a broken test. It separates a **regression** (used to work, now broken) from the known failures
carried forward. It also runs the engine regression over every built entry.

### 5. Monthly contradiction pass (`schedule.monthly_contradiction`)

First `07_OPS/contradiction_check.py`, which catches every stale phrasing anyone has added to it.
Then reader subagents, one per area (`00_ME` and `01_PROFILE`; `08_AGENTS`; `10_PLAYBOOKS`;
`02_ENGINE` and `07_OPS`), each reading its area in full, looking for what a script cannot see:
two files that are both current and still say incompatible things. Each finding names both files
and lines. The owner decides which one wins.

## The rule that protects the loop

**A fix lands in a gate only after the gate fails on purpose first.**

A checker that cannot fail loudly is worse than no checker: a green run is then equally consistent
with the gate working and with the gate being gone. So, for every new check or fix to a check:

1. Plant the fault on purpose (a banned phrase in a test entry, a CV breaking its country's norms,
   a duplicate company, an em dash).
2. Run the gate and watch it FAIL, naming the planted fault. `07_OPS/mutation_test.py` does this
   for the engine's banned-terms gate.
3. Remove the planted fault and watch it pass.
4. Only then does the fix count. Write the lesson with the command and its output as evidence.

A permissive fallback is not a fix. A check that turns everything green has the same effect as no
check at all.
