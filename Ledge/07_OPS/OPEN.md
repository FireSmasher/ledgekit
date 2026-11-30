# OPEN. Every open item, with an owner, a date, and a status that is not "recorded".

> **`07_OPS/open_items.py` READS THIS FILE AND FAILS WHEN SOMETHING GOES OVERDUE.** It runs in the
> nightly checks. Never hand-count this table; run the script.
>
> **A FINDING IS FIXED, RULED ON, OR EXPLICITLY KILLED. THERE IS NO FOURTH STATE, AND "RECORDED"
> IS NOT ONE.** Writing a finding down feels like handling it. It is not.
>
> **KILLED is a real answer and using it is not failure.** An item nobody will ever do is closed by
> saying so. A live item with no due date is an item nobody is doing, and the script says so.
>
> **This is NOT a second handoff.** `00_ME/HANDOFF.md` owns the current state and what is waiting on
> the owner. This file owns the backlog and its dates. HANDOFF points here.

## How to add a row

One row per item, in the table below. Columns:

| Column | What goes in it |
|---|---|
| ID | `O-` and the next number: O-1, O-2, ... Never reuse a number. |
| OWNER | One word in capitals: `OWNER` for you, or the agent that does it (for example `WARDEN`, `FORGE`). |
| DUE | The date it must be closed by, `YYYY-MM-DD`. A closed item may use `-`. |
| STATUS | Live: `OPEN`, `DOING`, `BLOCKED`. Closed: `DONE`, `RULED`, `KILLED`. |
| ITEM | One plain line. For BLOCKED, name what it waits on. For DONE, RULED or KILLED, the evidence, decision or reason. |

You may move a due date once. Write the reason in the ITEM text. A second move means KILL it or do it.

An example row, invented, written as text so the script does not read it:
`O-1 | OWNER | 2027-01-31 | OPEN | Add the norms file for the next country on the list.`
In the table it becomes a line that starts with `| O-1 |` and has five cells.

Closed rows may move to `07_OPS/OPEN-CLOSED.md` once there are many; this file keeps the live ones.

## Items

| ID | OWNER | DUE | STATUS | ITEM |
|---|---|---|---|---|
