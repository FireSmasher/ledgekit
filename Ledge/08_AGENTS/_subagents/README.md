# `08_AGENTS/_subagents/`. The eleven delegate contracts and their tool lists.

A delegate is a small helper agent that a parent agent (SCOUT, LENS, FORGE, TRACE, POST, COACH,
ATLAS, WARDEN) starts for one narrow job. It works in its own context window and hands back only its
answer, so the parent never has to load a whole job board, a whole posting or a whole inbox.

## Why this folder exists

A read-only helper started as `general-purpose` has every tool, `Edit` and `Write` included. A prompt
that says "you only read" is a request, not a lock. The worst case is the inbox helper: with the full
Gmail tool set it holds `send_message`, `reply`, `forward` and `create_draft`. Ledge's rule is that
nothing is ever sent to anyone but the owner (`owner.own_email` in `00_ME/ledge.config.json`). A
paragraph asking nicely is not a guard.

**Only give a delegate the tools it actually needs.** Each file here has a `tools:` line. That line
is the mechanism. The fixed guards in `guards/` still run on every call, but they do not replace the tool list.

## The two tiers, and why `Explore` is not always enough

`Explore` is the built-in read-only type: every tool except `Edit`, `Write` and `NotebookEdit`. It is
right for anything that only reads files or the web.

**It does not restrict MCP tools.** An `Explore` helper still holds every Gmail tool, send included.
So the two delegates that touch Gmail need a named allowlist, which only exists once the contracts are
installed (see below).

| Delegate | Parent | Type | Why |
|---|---|---|---|
| evidence-picker | FORGE | `Explore` | reads `01_PROFILE/06-project-evidence.md`, returns ranked quotes |
| jd-extractor | LENS | allowlist | reads the posting, returns the brief, writes one copy of the posting |
| company-researcher | LENS | `Explore` | web research, returns the research card body |
| board-harvester | SCOUT | `Explore` | **harvests, never kills.** The kill belongs to the parent |
| national-boards-harvester | SCOUT | `Explore` | the national boards of the countries named in the prompt; same rules as board-harvester |
| person-finder | TRACE | **allowlist** | **Gmail search and read. No send, no draft.** |
| interview-person | COACH | `Explore` | who the interviewer is |
| evidence-researcher | ATLAS | `Explore` | one contract, started once per evidence base named in the prompt. The researchers are blind to each other |
| inbox-sweeper | POST | **allowlist** | **Gmail search, read and one label. No send, no draft, no trash.** Writes one file |
| reconciler | POST | `Explore` | compares the sweep with the record, returns only the differences |
| contradiction-reader | WARDEN | `Explore` | one contract, started once per area named in the prompt |

One contract that takes its scope from the prompt is one thing, not four. If one delegate can do the
job, use one. Do not delegate work the parent can finish in a handful of tool calls: a helper that
reads one small file costs more than reading it, and it can quietly flatten a range ("1 to 2 pages")
into a single number ("1").

## Installing them is the owner's step

The contracts live here so they can be versioned and checked. To make "start the reconciler by name"
work, copy every file in this folder except this README into `Ledge/.claude/agents/`:

    mkdir -p Ledge/.claude/agents
    cd Ledge/08_AGENTS/_subagents && for f in *.md; do [ "$f" = README.md ] || cp "$f" ../../.claude/agents/; done; cd -

That copies all eleven. Check with `ls Ledge/.claude/agents | wc -l` (it should print 11).

Claude Code loads `Ledge/.claude/agents/` only when the Ledge folder is the session's project root.
Copying them to `~/.claude/agents/` instead makes them resolve from any project, but it installs these
delegates into every project you open. **That choice is yours; no agent makes it.** After any edit
here, copy again, or the installed copy drifts from this one.

## When the name does not resolve

A scheduled task may start with a different project root, and then `subagent_type: "reconciler"`
returns "Agent type not found". A `cd` inside the task does not move the project root.

| Option | What it costs |
|---|---|
| Fall back to `Explore` | It inherits the parent's model and skips every tool allowlist. For the two Gmail delegates it hands back the full send-capable set. **Never for those two.** |
| Read the area yourself | Same model, same cost, and the separate context window is gone |
| **`general-purpose` with `model:` set from `08_AGENTS/MODELS.md` and the contract pasted in word for word** | **Use this.** The prompt must say in writing that the delegate is read-only (or names its one allowed write) and must not run the writing scripts in `07_OPS/` |

For the two Gmail delegates, if neither the installed type nor a Gmail tool with no send is
available, the parent sweeps directly with read tools only and says so in its report.

## Every contract carries these six things

1. **A specific description**, because the description decides when it launches and what it hears.
2. **A tool list**, the real boundary.
3. **A structured output format**, which is how the delegate knows it is finished. Without one,
   delegates run far longer than they need to.
4. **An evidence bar**: the one or two fields (a URL, a quote, a line number, a thread id) that let
   the parent check any line in one call.
5. **An `OBSTACLES ENCOUNTERED` section.** Setup problems, workarounds, a flag a command needed, an
   import that failed, a page that would not load. Without it, the same problems get rediscovered
   session after session.
6. **A required terminator line.** A delegate that dies early (a rate limit, an API error) can look
   exactly like one that finished, because the error is not delivered as its result. Every contract
   ends with a line the parent checks for. **If the terminator is missing, the delegate died. Do not
   use a partial answer.**

## Evidence instead of "verify the delegate"

Do not make the parent redo the delegate's work, and do not start a second delegate to double-check
the first. Demand evidence in the output that makes an error visible for free.

EXAMPLE of why: a reconciler once answered "Example GmbH, three roles confirmed" with no requisition
ids. Three roles were confirmed, but not the three that were staged. Catching it took a deliberate
cross-check. Had the contract demanded the ids, the mismatch would have been plain at a glance.

The parent still decides. It just should not have to re-investigate to do it. The one thing a parent
always checks at the source is a knockout: a language requirement, a right-to-work line, a kill call.

## Models

The `model:` and `effort:` lines in each file are starting values. `08_AGENTS/MODELS.md` and the
`models` block in `00_ME/ledge.config.json` own the tiers; when they disagree with a file here, they
win and this file is fixed.
