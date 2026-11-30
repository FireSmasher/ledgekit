#!/usr/bin/env python3
"""timing.py: one run_stage row per agent stage per application.

WHY THIS EXISTS
  Every speed claim about Ledge ("FORGE is the slow agent", "the new index made LENS cheaper") is an
  assertion until something measures it. This produces the baseline that makes such claims
  checkable: no claim of a speed-up without a before number, and this is the before number.

  ZERO BEHAVIOUR CHANGE TO ANY AGENT. Nothing here reads or writes an application file. An agent
  that never calls this runs exactly as before.

USE `mark`, NOT A START AND END PAIR. THE REASON MATTERS.
  A start/end pair loses data silently: if an agent calls start and the run then ends, errors, or
  the agent forgets, there is no row, and the stage looks like it never happened. `mark` closes the
  previous stage as a side effect of opening the next one. N stages cost N calls plus one `finish`,
  and a forgotten call costs at most one stage boundary. An abandoned stage is still recorded by
  the staleness rule below, with a NULL duration.

WHERE THE DATA LIVES
  07_OPS/runs.sqlite, inside the Ledge folder, like everything Ledge owns.

ON THE TOKEN COLUMNS, HONESTLY
  An agent cannot reliably report its own token usage, so tokens_in and tokens_out stay NULL.
  Wall clock, model and effort are the columns that get filled, and they are enough to rank stages
  by cost. A guessed token count would be worse than none: it would look like data.

ON THE MODEL COLUMN
  Pass the model that actually ran, not the one 08_AGENTS/MODELS.md asks for. A scheduled task may
  run on a different model than planned; record what is true.

USAGE
  python3 07_OPS/timing.py mark   --app 2026-01-15-example --stage FORGE --model opus --effort high
  python3 07_OPS/timing.py mark   --app 2026-01-15-example --stage HANDS
  python3 07_OPS/timing.py finish --app 2026-01-15-example
  python3 07_OPS/timing.py report
  python3 07_OPS/timing.py report --json
  python3 07_OPS/timing.py --self-test        # proves a row lands, on a temp database
"""
import argparse
import json
import os
import sqlite3
import sys
import tempfile
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

DB = str(ledgecfg.path("07_OPS", "runs.sqlite"))
MARKS = str(ledgecfg.path("07_OPS", ".timing-marks.json"))

# An open stage older than this was abandoned: the run died, or the agent never closed it. It is
# still recorded, but wall_ms is written NULL so it can never be mistaken for a real duration.
STALE_STAGE_SECONDS = 6 * 3600

SCHEMA = """
CREATE TABLE IF NOT EXISTS run_stage (
  id         INTEGER PRIMARY KEY,
  app_id     TEXT NOT NULL,
  stage      TEXT NOT NULL,
  model      TEXT,
  effort     TEXT,
  wall_ms    INTEGER,
  tokens_in  INTEGER,
  tokens_out INTEGER,
  at         TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_run_stage_app   ON run_stage(app_id);
CREATE INDEX IF NOT EXISTS idx_run_stage_stage ON run_stage(stage);
CREATE INDEX IF NOT EXISTS idx_run_stage_at    ON run_stage(at);
"""


def db(path=None):
    c = sqlite3.connect(path or DB)
    c.executescript(SCHEMA)
    return c


def load_marks(path=None):
    try:
        with open(path or MARKS, encoding="utf-8") as fh:
            m = json.load(fh)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def save_marks(m, path=None):
    p = path or MARKS
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(m, fh)
    os.replace(tmp, p)          # atomic


def close_open(app, marks, conn, note=""):
    """Write the row for whatever stage `app` had open. Returns a message or None."""
    cur = marks.pop(app, None)
    if not isinstance(cur, dict) or not cur.get("stage"):
        return None
    try:
        t0 = float(cur.get("t0") or 0)
    except (TypeError, ValueError):
        t0 = 0
    elapsed = time.time() - t0
    stale = elapsed > STALE_STAGE_SECONDS or not t0
    wall = None if stale else int(elapsed * 1000)
    conn.execute(
        "INSERT INTO run_stage (app_id,stage,model,effort,wall_ms,tokens_in,tokens_out,at)"
        " VALUES (?,?,?,?,?,?,?,?)",
        (app, cur["stage"], cur.get("model"), cur.get("effort"), wall, None, None,
         datetime.now().isoformat(timespec="seconds")))
    conn.commit()
    if wall is None:
        return "closed %s / %s (abandoned or stale, wall_ms null)%s" % (app, cur["stage"], note)
    return "closed %s / %s  %d ms%s" % (app, cur["stage"], wall, note)


def do_mark(app, stage, model=None, effort=None, db_path=None, marks_path=None):
    marks = load_marks(marks_path)
    conn = db(db_path)
    try:
        msg = close_open(app, marks, conn)
        marks[app] = {"stage": stage, "t0": time.time(), "model": model, "effort": effort}
        save_marks(marks, marks_path)
    finally:
        conn.close()
    return msg


def do_finish(app, db_path=None, marks_path=None):
    marks = load_marks(marks_path)
    conn = db(db_path)
    try:
        msg = close_open(app, marks, conn)
        save_marks(marks, marks_path)
    finally:
        conn.close()
    return msg


def cmd_mark(a):
    msg = do_mark(a.app, a.stage, a.model, a.effort)
    if msg:
        print(msg)
    print("open   %s / %s" % (a.app, a.stage))


def cmd_finish(a):
    print(do_finish(a.app) or "nothing open for %s" % a.app)


def cmd_report(a):
    c = db()
    rows = c.execute("""
        SELECT stage,
               COUNT(*)                          AS n,
               CAST(AVG(wall_ms) AS INTEGER)     AS avg_ms,
               MAX(wall_ms)                      AS max_ms,
               SUM(COALESCE(tokens_in,0)+COALESCE(tokens_out,0)) AS tok,
               GROUP_CONCAT(DISTINCT model)      AS models
        FROM run_stage
        WHERE at >= datetime('now','localtime','-30 days')
        GROUP BY stage
        ORDER BY avg_ms DESC
    """).fetchall()
    total = c.execute("SELECT COUNT(*) FROM run_stage").fetchone()[0]
    c.close()
    if a.json:
        cols = ["stage", "n", "avg_ms", "max_ms", "tokens", "models"]
        print(json.dumps([dict(zip(cols, r)) for r in rows], indent=1))
        return
    if not rows:
        print("no run_stage rows in the last 30 days (%d rows all time)" % total)
        print("If this stays at 0, NOTHING IS CALLING THIS FILE. Check that the scheduled task")
        print("prompts still carry their timing.py mark lines.")
        return
    print("%-14s %4s %10s %10s %9s  %s" % ("stage", "n", "avg_ms", "max_ms", "tokens", "models"))
    for stage, n, avg, mx, tok, models in rows:
        print("%-14s %4d %10s %10s %9s  %s" % (
            stage, n, avg if avg is not None else "-", mx if mx is not None else "-",
            tok or "-", models or "-"))
    print("\n%d rows all time." % total)


def self_test():
    """Prove a row actually lands. Asserts the SIDE EFFECT, never the exit code."""
    d = tempfile.mkdtemp(prefix="timing-selftest-")
    dbp = os.path.join(d, "t.sqlite")
    mkp = os.path.join(d, "marks.json")
    ok = True

    do_mark("app1", "SCOUT", "opus", db_path=dbp, marks_path=mkp)
    do_mark("app1", "FORGE", "opus", db_path=dbp, marks_path=mkp)     # must close SCOUT as a side effect
    do_finish("app1", db_path=dbp, marks_path=mkp)                    # must close FORGE

    c = db(dbp)
    rows = c.execute("SELECT stage,model,wall_ms FROM run_stage ORDER BY id").fetchall()
    c.close()
    print("SELF-TEST: rows written = %d" % len(rows))
    if len(rows) != 2:
        print("  FAILED: expected 2 rows, got %d. A mark did not close the previous stage." % len(rows))
        ok = False
    else:
        checks = [([r[0] for r in rows] == ["SCOUT", "FORGE"], "mark closed the previous stage, finish closed the last"),
                  (all(r[2] is not None for r in rows), "both rows carry a real wall_ms"),
                  (rows[0][1] == "opus", "model recorded on the row")]
        for good, name in checks:
            print("  %s: %s" % ("passed" if good else "FAILED", name))
            ok = ok and good

    marks = load_marks(mkp)
    marks["app2"] = {"stage": "GHOST", "t0": time.time() - (STALE_STAGE_SECONDS + 60), "model": None, "effort": None}
    save_marks(marks, mkp)
    do_finish("app2", db_path=dbp, marks_path=mkp)
    c = db(dbp)
    ghost = c.execute("SELECT stage,wall_ms FROM run_stage WHERE app_id='app2'").fetchone()
    c.close()
    good = bool(ghost) and ghost[1] is None
    print("  %s: abandoned stage recorded with a null wall_ms" % ("passed" if good else "FAILED"))
    ok = ok and good

    good = do_finish("app3", db_path=dbp, marks_path=mkp) is None
    print("  %s: finishing an app with nothing open did nothing" % ("passed" if good else "FAILED"))
    ok = ok and good

    with open(mkp, "w") as fh:
        fh.write("{broken")
    good = do_mark("app4", "LENS", db_path=dbp, marks_path=mkp) is None and load_marks(mkp).get("app4", {}).get("stage") == "LENS"
    print("  %s: a broken marks file does not stop the next mark" % ("passed" if good else "FAILED"))
    ok = ok and good

    print("  TIMING %s" % ("PASSED" if ok else "FAILED, DO NOT TRUST IT"))
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--self-test", action="store_true")
    sub = p.add_subparsers(dest="cmd")

    m = sub.add_parser("mark", help="close the open stage and open a new one")
    m.add_argument("--app", required=True); m.add_argument("--stage", required=True)
    m.add_argument("--model"); m.add_argument("--effort"); m.set_defaults(fn=cmd_mark)

    f = sub.add_parser("finish", help="close the last open stage for an app")
    f.add_argument("--app", required=True); f.set_defaults(fn=cmd_finish)

    r = sub.add_parser("report"); r.add_argument("--json", action="store_true")
    r.set_defaults(fn=cmd_report)

    a = p.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if not a.cmd:
        p.error("a subcommand is required, or --self-test")
    a.fn(a)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("[timing] %s\n" % exc)
        sys.exit(1)
