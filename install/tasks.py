#!/usr/bin/env python3
"""tasks.py: the scheduled tasks of Ledge, in one place. Standard library only.

  python3 install/tasks.py list                 every task, its cron line from the config, on or off
  python3 install/tasks.py prompt <task>        print the task's model on line 1, then its prompt
                                                with {{SYSTEM_NAME}}, {{OWNER}}, {{OWNER_EMAIL}} and
                                                {{LEDGE_HOME}} filled in from the config
  python3 install/tasks.py plists --out <dir> --runtask <path>
                                                write one launchd plist per task that is on into <dir>
                                                (never over a file that is already there) and print
                                                the names of the tasks that are off
  python3 install/tasks.py on <task>            switch one task on (adds it to schedule.enabled)
  python3 install/tasks.py off <task>           switch one task off
  python3 install/tasks.py guards-live <app> <ledge>
                                                exit 0 only when every guard is a live PreToolUse hook
  python3 install/tasks.py --self-test          offline checks of the cron and time zone maths

EVERY TASK STARTS OFF. A task runs only when its name is in the list schedule.enabled. The easy way
to switch one on and load it in one go:  bash install/install.sh --task-on daily-hunt

The schedule is the "schedule" block of 00_ME/ledge.config.json: cron lines (minute hour day month
weekday) read in schedule.timezone. launchd always runs in the Mac's own time zone, so each time is
moved by the gap between the two zones as it is today. After a clock change (summer time), run
install.sh again so the times follow. An empty cron line, or "off", turns that task off.

Where Ledge lives: LEDGE_HOME, else the Ledge folder next to this kit (see 07_OPS/ledgecfg.py).
"""
import os
import re
import sys

sys.dont_write_bytecode = True   # never leave a __pycache__ in the kit folder
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _find_ledgecfg():
    cands = []
    env = os.environ.get("LEDGE_HOME", "").strip()
    if env:
        cands.append(Path(env).expanduser() / "07_OPS")
    cands.append(Path.home() / "Documents" / "Agents" / "Ledge" / "07_OPS")   # the installed Ledge
    cands.append(HERE.parent / "Ledge" / "07_OPS")
    for c in cands:
        if (c / "ledgecfg.py").is_file():
            sys.path.append(str(c))     # the standard library first: a json.py in 07_OPS is never imported
            return
    raise SystemExit("CANNOT RUN: ledgecfg.py not found in $LEDGE_HOME/07_OPS or ../Ledge/07_OPS")


_find_ledgecfg()
import ledgecfg  # noqa: E402

# task folder name, schedule key in the config, cron line used when the config has none
TASKS = [
    ("apply-batch", "apply_batch", "15 5-8 * * 1-5"),
    ("daily-hunt", "daily_hunt", "0 9 * * 1-5"),
    ("evening-inbox-brief", "evening_inbox", "0 21 * * *"),
    ("nightly-checks", "nightly_checks", "0 23 * * *"),
    ("monday-deep-pass", "monday_deep", "0 8 * * 1"),
    ("monthly-contradiction-pass", "monthly_contradiction", "0 8 1 * *"),
    ("posting-watch", "posting_watch", "30 7 * * *"),
    ("atlas-weekly-norms", "atlas_weekly_norms", "0 7 * * 0"),
]
LABEL_PREFIX = "ai.ledgekit.ledge."
MAX_SLOTS = 500
FIELDS = (("Minute", 0, 59), ("Hour", 0, 23), ("Day", 1, 31), ("Month", 1, 12), ("Weekday", 0, 7))


# ------------------------------------------------------------------ cron
def parse_field(text, lo, hi):
    """One cron field to a sorted list of numbers, or None for '*' (every value)."""
    if text == "*":
        return None
    out = set()
    for part in text.split(","):
        m = re.fullmatch(r"(\*|\d+(?:-\d+)?)(?:/(\d+))?", part)
        if not m:
            raise ValueError(f'cron field "{text}" is not understood (use numbers, a-b, a,b, */n)')
        rng, step = m.group(1), int(m.group(2) or 1)
        if step < 1:
            raise ValueError(f'cron step in "{text}" must be 1 or more')
        if rng == "*":
            a, b = lo, hi
        elif "-" in rng:
            a, b = (int(x) for x in rng.split("-"))
        else:
            a = b = int(rng)
        if not (lo <= a <= b <= hi):
            raise ValueError(f'cron field "{text}" is outside {lo} to {hi}')
        out.update(range(a, b + 1, step))
    return sorted(out)


def parse_cron(line):
    parts = str(line).split()
    if len(parts) != 5:
        raise ValueError(f'cron line "{line}" needs five fields: minute hour day month weekday')
    vals = [parse_field(p, lo, hi) for p, (_, lo, hi) in zip(parts, FIELDS)]
    if vals[4] is not None:
        vals[4] = sorted({0 if d == 7 else d for d in vals[4]})
    return vals


def zone_shift_minutes(tz_name, now=None):
    """Minutes to add to a time read in tz_name to get the Mac's local time, as of now."""
    if not tz_name:
        return 0
    from zoneinfo import ZoneInfo  # Python 3.9 or newer
    now = now or datetime.now().astimezone()
    cfg = now.astimezone(ZoneInfo(tz_name)).utcoffset()
    local = now.utcoffset()
    return int((local - cfg).total_seconds() // 60)


def slots(line, shift=0):
    """launchd StartCalendarInterval dicts for one cron line, moved by shift minutes, plus warnings.

    Cron runs when the day OR the weekday matches if both are set; launchd needs every key to match,
    so that case becomes two sets of dicts."""
    minute, hour, day, month, wday = parse_cron(line)
    warnings = []
    if minute is None:
        raise ValueError(f'cron line "{line}" runs every minute; give the minute as a number')
    if day is not None and wday is not None:
        groups = [(day, None), (None, wday)]
    else:
        groups = [(day, wday)]
    out = []
    for d_list, w_list in groups:
        for mo in (month or [None]):
            for d in (d_list or [None]):
                for w in (w_list or [None]):
                    for h in (hour or [None]):
                        for mi in (minute or [None]):
                            if h is None:  # every hour: only the minute moves
                                s = {"Minute": (mi + shift) % 60, "Day": d, "Month": mo, "Weekday": w}
                            else:
                                total = h * 60 + mi + shift
                                day_move, rest = divmod(total, 1440)
                                s = {"Minute": rest % 60, "Hour": rest // 60, "Day": d, "Month": mo, "Weekday": w}
                                if day_move and w is not None:
                                    s["Weekday"] = (w + day_move) % 7
                                if day_move and d is not None:
                                    nd = d + day_move
                                    if 1 <= nd <= 28:
                                        s["Day"] = nd
                                    else:
                                        warnings.append(f"day {d} moves past a month edge in your time zone; it keeps day {d}")
                            out.append({k: v for k, v in s.items() if v is not None})
                            if len(out) > MAX_SLOTS:
                                raise ValueError(f'cron line "{line}" gives more than {MAX_SLOTS} start times')
    uniq = []
    for s in out:
        if s not in uniq:
            uniq.append(s)
    return uniq, sorted(set(warnings))


# ------------------------------------------------------------------ config
def _cfg():
    return ledgecfg.config()


def schedule_of(cfg):
    sched = cfg.get("schedule") or {}
    posting_on = (cfg.get("metrics") or {}).get("posting_watch", True) is not False
    enabled = sched.get("enabled") or []
    if not isinstance(enabled, list):
        enabled = []
    rows = []
    for task, key, default in TASKS:
        line = sched.get(key, default)
        line = "" if line is None else str(line).strip()
        on = (task in enabled and bool(line) and line.lower() != "off"
              and (key != "posting_watch" or posting_on))
        rows.append((task, key, line, on))
    return rows, str(sched.get("timezone") or "").strip()


def task_dir(task):
    p = HERE / "scheduled-tasks" / task
    if not (p / "SKILL.md").is_file():
        raise SystemExit(f"CANNOT RUN: {p / 'SKILL.md'} does not exist")
    return p


def split_skill(text):
    m = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        raise SystemExit("CANNOT RUN: SKILL.md has no front matter between two --- lines")
    meta = {}
    for ln in m.group(1).splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2)


def _one_line(v):
    """A name for the task prompt: letters, digits, spaces, dots and hyphens only, at most 60 of them, so a
    planted sentence in the config cannot become an order in every unattended run."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w .\-]", " ", str(v or ""))).strip()[:60].strip()


def guards_live(app, ledge):
    """None when the guards are really switched on for an unattended run, else why not.
    settings.json must be valid JSON, no settings file may switch hooks off, and every guard the snippet
    names must be a PreToolUse command under <app>/guards."""
    import json
    names = sorted(set(re.findall(r"/(\w+\.py)\\?\"", (Path(app) / "guards" / "settings.snippet.json").read_text(encoding="utf-8"))))
    if not names:
        return "the guard list in settings.snippet.json cannot be read"
    user = Path.home() / ".claude" / "settings.json"
    seen = {}
    for f in (user, Path(ledge) / ".claude" / "settings.json", Path(ledge) / ".claude" / "settings.local.json"):
        try:
            seen[f] = json.loads(f.read_text(encoding="utf-8"))
        except FileNotFoundError:
            if f == user:
                return f"{f} does not exist"
            continue
        except (OSError, ValueError) as e:
            return f"{f} cannot be read as JSON ({type(e).__name__})"
        if not isinstance(seen[f], dict):
            return f"{f} is not a JSON object"
        if seen[f].get("disableAllHooks"):
            return f"disableAllHooks is on in {f}"
    pre = (seen[user].get("hooks") or {}).get("PreToolUse") if isinstance(seen[user].get("hooks"), dict) else None
    pre = [g for g in (pre if isinstance(pre, list) else []) if isinstance(g, dict)]
    # Every group the installer writes must be there as written: same matcher, same hooks, same command
    # (only the python3 path may be any path). Then one guard is run for real and must refuse the canary.
    import subprocess
    snippet = (Path(app) / "guards" / "settings.snippet.json").read_text(encoding="utf-8")
    want = None
    for a in {str(Path(app)), os.path.realpath(str(app))}:
        for lh in {str(ledge), os.path.realpath(str(ledge))}:
            text = snippet.replace("{{GUARDS_DIR}}", a + "/guards").replace("{{LEDGE_HOME}}", lh)
            groups = json.loads(text.replace("{{PYTHON}}", "@@PYTHON@@")).get("hooks", {}).get("PreToolUse", [])
            if all(any(_same_group(w, g) for g in pre) for w in groups):
                want = groups
    if not want:
        return f"the guard hooks in {user} are not the ones the installer writes (matcher or command changed)"
    canary = [h for g in pre for w in want if _same_group(w, g) and "write_boundary_guard.py" in json.dumps(w)
              for h in g["hooks"] if "write_boundary_guard.py" in str(h.get("command"))]
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "touch /nonexistent-ledgekit-canary/x"},
                          "cwd": str(ledge), "hook_event_name": "PreToolUse", "session_id": "guards-live"})
    try:
        r = subprocess.run(["/bin/sh", "-c", str(canary[0]["command"])], input=payload, capture_output=True,
                           text=True, timeout=30)
        refused = '"deny"' in r.stdout or r.returncode == 2
    except (IndexError, OSError, subprocess.SubprocessError):
        refused = False
    return None if refused else "the write boundary guard did not refuse the canary when run from settings.json"


def _same_group(w, g):
    """True when settings group g is the snippet group w, with any python3 path in place of @@PYTHON@@."""
    hw, hg = w.get("hooks") or [], g.get("hooks")
    if g.get("matcher") != w.get("matcher") or not isinstance(hg, list) or len(hg) != len(hw):
        return False
    for a, b in zip(hw, hg):
        if not isinstance(b, dict) or {k: v for k, v in a.items() if k != "command"} != \
                {k: v for k, v in b.items() if k != "command"}:
            return False
        rx = re.escape(str(a.get("command"))).replace(re.escape("@@PYTHON@@"), r'([^"\s]+)')
        if not re.fullmatch(rx, str(b.get("command") or "")):
            return False
    return True


def cmd_guards_live(app, ledge):
    why = guards_live(app, ledge)
    print(f"NOT LIVE: {why}" if why else "LIVE: every guard is a PreToolUse hook and no settings file turns hooks off")
    return 1 if why else 0


def cmd_prompt(task):
    meta, body = split_skill((task_dir(task) / "SKILL.md").read_text(encoding="utf-8"))
    cfg = _cfg()
    owner = cfg.get("owner") or {}
    models = cfg.get("models") or {}
    want = meta.get("model", "medium")
    model = models.get(want) or {"heavy": "opus", "medium": "sonnet", "mechanical": "haiku"}.get(want, want)
    fill = {
        "{{SYSTEM_NAME}}": _one_line(cfg.get("system_name")) or "Ledge",
        "{{OWNER}}": _one_line(owner.get("preferred_name") or owner.get("name")) or "the owner",
        "{{OWNER_EMAIL}}": ledgecfg.owner_email() or "(no address yet: run onboarding)",
        "{{LEDGE_HOME}}": str(ledgecfg.home()),
    }
    for k, v in fill.items():
        body = body.replace(k, v)
    print(f"model={model} chrome={meta.get('chrome', 'false')} verify_path={meta.get('verify_path', '')}")
    sys.stdout.write(body)
    return 0


def _xml(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(task, intervals, runtask, template, home, ledge_home, logdir):
    items = []
    for s in intervals:
        inner = "".join(f"\n\t\t\t<key>{k}</key>\n\t\t\t<integer>{v}</integer>" for k, v in s.items())
        items.append(f"\t\t<dict>{inner}\n\t\t</dict>")
    rep = {
        "__LABEL__": LABEL_PREFIX + task, "__TASK__": task, "__RUNTASK__": runtask, "__HOME__": home,
        "__LEDGE_HOME__": ledge_home, "__LOGDIR__": logdir, "__INTERVALS__": "\n".join(items),
        "__PYTHON__": sys.executable,     # the installer's python3, the one the guards are pinned to
    }
    out = template
    for k, v in rep.items():
        out = out.replace(k, v if k == "__INTERVALS__" else _xml(v))
    left = re.findall(r"__[A-Z_]+__", out)
    if left:
        raise SystemExit(f"CANNOT RUN: template placeholders not filled: {', '.join(sorted(set(left)))}")
    return out


def cmd_plists(out_dir, runtask):
    cfg = _cfg()
    rows, tz = schedule_of(cfg)
    shift = zone_shift_minutes(tz)
    template = (HERE / "launchd" / "ai.ledgekit.ledge.task.plist.template").read_text(encoding="utf-8")
    home = os.path.expanduser("~")
    logdir = os.path.join(home, "Library", "Logs", "ledgekit")
    out = Path(out_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    print(f"time zone in config: {tz or '(none, the Mac time zone)'}; minutes added for this Mac: {shift}")
    for task, key, line, on in rows:
        if not on:
            print(f"OFF {task}")
            continue
        task_dir(task)
        intervals, warns = slots(line, shift)
        p = out / f"{LABEL_PREFIX}{task}.plist"
        if p.exists():
            raise SystemExit(f"CANNOT RUN: {p} already exists; this script never writes over a file")
        p.write_text(render(task, intervals, runtask, template, home, str(ledgecfg.home()), logdir), encoding="utf-8")
        print(f"ON  {task}  [{line}]  {len(intervals)} start times  {p}")
        for w in warns:
            print(f"    note: {w}")
    return 0


def cmd_switch(task, on):
    import json
    names = [t for t, _, _ in TASKS]
    if task not in names:
        print(f"CANNOT RUN: no task named {task!r}. The tasks are: " + ", ".join(names))
        return 2
    path = ledgecfg.path(*ledgecfg.CONFIG_REL)
    if not Path(path).is_file():
        print(f"CANNOT RUN: {path} does not exist yet. Finish onboarding first.")
        return 2
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    sched = cfg.setdefault("schedule", {})
    enabled = [x for x in (sched.get("enabled") or []) if x in names]
    if on and task not in enabled:
        enabled.append(task)
    if not on:
        enabled = [x for x in enabled if x != task]
    sched["enabled"] = enabled
    tmp = str(path) + ".tmp-tasks"
    Path(tmp).write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    json.loads(Path(tmp).read_text(encoding="utf-8"))
    os.replace(tmp, path)
    print(f"{task} is now {'ON' if on else 'OFF'} in the config (run by hand? load it with: bash install/install.sh)")
    return 0


def cmd_list():
    rows, tz = schedule_of(_cfg())
    print(f"time zone: {tz or '(the Mac time zone)'}")
    for task, key, line, on in rows:
        print(f"{'ON ' if on else 'OFF'} {task:28} {key:24} {line}")
    return 0


# ------------------------------------------------------------------ self test
def _self_test():
    checks = []

    def ok(name, cond):
        checks.append((name, bool(cond)))

    s, _ = slots("15 5-8 * * 1-5")
    ok("apply batch gives 20 start times", len(s) == 20)
    ok("apply batch first slot is Monday 05:15", s[0] == {"Minute": 15, "Hour": 5, "Weekday": 1})
    s, _ = slots("0 23 * * *", 120)
    ok("23:00 plus two hours is 01:00", s == [{"Minute": 0, "Hour": 1}])
    s, _ = slots("0 8 * * 1", -600)
    ok("Monday 08:00 minus ten hours is Sunday 22:00", s == [{"Minute": 0, "Hour": 22, "Weekday": 0}])
    s, _ = slots("0 9 * * 0", -600)
    ok("Sunday back across the week edge is Saturday", s == [{"Minute": 0, "Hour": 23, "Weekday": 6}])
    s, _ = slots("30 7 * * 7")
    ok("weekday 7 is Sunday", s == [{"Minute": 30, "Hour": 7, "Weekday": 0}])
    s, w = slots("0 8 1 * *", -600)
    ok("day 1 pushed back keeps day 1 and warns", s == [{"Minute": 0, "Hour": 22, "Day": 1}] and w)
    s, _ = slots("0 8 2 * *", -600)
    ok("day 2 pushed back is day 1", s == [{"Minute": 0, "Hour": 22, "Day": 1}])
    s, _ = slots("0 8 1 * 1")
    ok("day and weekday both set run on either (two dicts)", s == [{"Minute": 0, "Hour": 8, "Day": 1},
                                                                  {"Minute": 0, "Hour": 8, "Weekday": 1}])
    s, _ = slots("*/30 9 * * *")
    ok("*/30 gives two minutes", s == [{"Minute": 0, "Hour": 9}, {"Minute": 30, "Hour": 9}])
    s, _ = slots("5 * * * *")
    ok("every hour stays every hour", s == [{"Minute": 5}])
    s, _ = slots("0 9 * * 1-5", 90)
    ok("half-hour zone gap moves the minutes", s[0] == {"Minute": 30, "Hour": 10, "Weekday": 1})
    for bad in ("", "0 9 * *", "60 9 * * *", "0 24 * * *", "0 9 0 * *", "0 9 * 13 *", "0 9 * * 8",
                "x 9 * * *", "0 9-5 * * *", "0 9/0 * * *", "* * * * *"):
        try:
            slots(bad)
            ok(f"cron line {bad!r} is refused", False)
        except ValueError:
            ok(f"cron line {bad!r} is refused", True)
    ok("no zone means no shift", zone_shift_minutes("") == 0)
    try:
        zone_shift_minutes("Not/AZone")
        ok("an unknown zone is refused", False)
    except Exception:  # noqa: BLE001, zoneinfo raises its own error type
        ok("an unknown zone is refused", True)
    try:
        from zoneinfo import ZoneInfo
        t = datetime(2026, 1, 15, 12, 0, tzinfo=ZoneInfo("UTC"))
        ok("UTC to a UTC Mac is 0", zone_shift_minutes("UTC", t) == 0)
        ok("Asia/Tokyo to a UTC Mac is minus 540", zone_shift_minutes("Asia/Tokyo", t) == -540)
        ok("America/New_York in January to a UTC Mac is plus 300", zone_shift_minutes("America/New_York", t) == 300)
        t2 = t.astimezone(ZoneInfo("Asia/Kolkata"))
        ok("UTC to an India Mac is plus 330", zone_shift_minutes("UTC", t2) == 330)
        ok("eight tasks known", len(TASKS) == 8 and len({t for t, _, _ in TASKS}) == 8)
        ok("every default cron line parses", all(slots(d)[0] for _, _, d in TASKS))
        ok("every task has its SKILL.md", all((HERE / "scheduled-tasks" / t / "SKILL.md").is_file() for t, _, _ in TASKS))
    except ImportError:
        ok("zoneinfo is available (Python 3.9 or newer)", False)
    rows, _ = schedule_of({"schedule": {"daily_hunt": "", "apply_batch": "off"}, "metrics": {"posting_watch": False}})
    state = {t: on for t, _, _, on in rows}
    ok("empty cron line turns a task off", state["daily-hunt"] is False)
    ok('"off" turns a task off', state["apply-batch"] is False)
    ok("metrics.posting_watch false turns posting-watch off", state["posting-watch"] is False)
    ok("a task not in schedule.enabled is off", state["nightly-checks"] is False)
    rows, _ = schedule_of({"schedule": {"enabled": ["nightly-checks", "apply-batch"], "apply_batch": "off"}})
    state = {t: on for t, _, _, on in rows}
    ok("an enabled task with no cron line uses the start time", state["nightly-checks"] is True)
    ok('"off" beats enabled', state["apply-batch"] is False)
    ok("no enabled list means every task is off", not any(on for _, _, _, on in schedule_of({})[0]))

    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
    failed = sum(1 for _, p in checks if not p)
    print(f"{len(checks) - failed} of {len(checks)} checks passed")
    return 1 if failed else 0


def main(argv):
    if argv[:1] == ["--self-test"]:
        return _self_test()
    if argv[:1] == ["list"]:
        return cmd_list()
    if len(argv) == 3 and argv[0] == "guards-live":
        return cmd_guards_live(argv[1], argv[2])
    if len(argv) == 2 and argv[0] == "prompt":
        return cmd_prompt(argv[1])
    if len(argv) == 2 and argv[0] in ("on", "off"):
        return cmd_switch(argv[1], argv[0] == "on")
    if argv[:1] == ["plists"] and "--out" in argv and "--runtask" in argv:
        return cmd_plists(argv[argv.index("--out") + 1], argv[argv.index("--runtask") + 1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
