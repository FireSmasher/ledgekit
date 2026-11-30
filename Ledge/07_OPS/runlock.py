#!/usr/bin/env python3
"""
RUNLOCK. One Ledge pipeline run at a time.

WHY THIS EXISTS
  A scheduled daily hunt and an unrelated interactive session once both read the same day's
  survivors file, both built documents for the same company, and both SUBMITTED the same
  application about 7 minutes apart. Neither could see the other. Nothing checked for a live run
  before building. A duplicate application to one company is the kind of mistake a recruiter
  remembers.

  A session must ACQUIRE this lock before starting any of SCOUT, SCREEN, LENS, FORGE or HANDS, and
  RELEASE it when the run ends, whether it finished, parked, or found nothing.

  The kill switch: while the file STOP exists in the Ledge folder, acquire refuses (exit 1), so no
  scheduled run starts. Release and status still work.

WHO ACTUALLY HOLDS THE LOCK
  Nothing here is one continuous OS process for a whole run. A session calls `acquire` as a
  one-shot subprocess that exits the moment it returns, so recording ITS OWN pid would make the
  lock look abandoned within milliseconds. Two real shapes exist:
    1. WRAPPER shape (scheduled tasks): install/run-task.sh calls `acquire` BEFORE it starts
       `claude -p ...`, and `release` AFTER that process exits. No `claude` process exists yet, so
       this script records its immediate parent: the wrapper shell, which stays alive for the
       whole run.
    2. IN-CONVERSATION shape (an interactive session): the live `claude` process is already
       running several levels above this script. This script climbs the parent chain looking for a
       process whose command name contains "claude" and records THAT pid.
  `acquire` tries shape 2 first and falls back to shape 1. `pid_source` in the lock file records
  which one fired. A pid can in principle be reused by the OS after the real holder exits, which is
  why the TTL below is a SECOND, independent backstop.

STALENESS: TWO CHECKS, EITHER ONE CONDEMNS THE LOCK
  1. The holder pid is gone. Catches a closed terminal, a crashed run, a killed wrapper.
  2. The lock is older than TTL_SECONDS (60 minutes), whatever the pid says. Catches a hang.
  60 minutes covers a slow run with margin without letting a crashed holder block the next
  scheduled task. --ttl SECONDS is for testing only.

ATOMICITY
  Acquisition is os.open(path, O_CREAT | O_EXCL | O_WRONLY): the filesystem itself refuses a second
  creation, so two processes racing cannot both win. A stale lock is reclaimed by removing it and
  racing the same O_EXCL create again, so the only moment that decides a winner is that one create.
  A corrupt lock older than two minutes is moved aside as evidence (RUNNING.lock.corrupt-<time>),
  never deleted, and the run goes on; a young one may be a writer mid-write and counts as held.

USAGE
  python3 07_OPS/runlock.py acquire --session "daily-hunt"
  python3 07_OPS/runlock.py release --session "daily-hunt"
  python3 07_OPS/runlock.py status
  python3 07_OPS/runlock.py release --force          <- owner override, says so loudly
  python3 07_OPS/runlock.py --self-test

EXIT CODES
  acquire   0 lock acquired, proceed.
            1 lock held by a live, non-stale session, or STOP exists. DO NOT proceed. Wait or stop.
            2 cannot run. A setup fault (cannot write), NEVER a finding.
  release   0 released, or nothing was held.
            1 held by a live, non-stale pid that is not this caller's: refused without --force.
            2 cannot run.
  status    0 free (no lock, or a stale one that the next acquire reclaims).
            1 held by a live, non-stale session.
            2 cannot run.
"""
import sys, os, io, json, time, socket, subprocess, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledgecfg  # noqa: E402

LOCK_PATH = str(ledgecfg.path("07_OPS", "RUNNING.lock"))
TTL_SECONDS = 3600          # 60 minutes. See STALENESS above.
MAX_HOPS = 25                # ancestor-chain search depth before giving up
MAX_RECLAIM_ATTEMPTS = 5     # retries against a live race before treating it as genuinely held
CORRUPT_GRACE_SECONDS = 120  # an unreadable lock younger than this may be a writer mid-write


def now_epoch():
    return time.time()


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_alive(pid):
    """True unless the OS is sure the pid is gone. Unsure means alive."""
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 1:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True   # exists, just not signalable by us
    except OSError:
        return False
    return True


def _ps_info(pid):
    """(ppid, comm) for pid via ps, or (None, None) if it cannot be read."""
    try:
        r = subprocess.run(["ps", "-o", "ppid=,comm=", "-p", str(pid)], capture_output=True, text=True, timeout=2)
    except Exception:  # noqa: BLE001
        return None, None
    parts = r.stdout.strip().split(None, 1)
    if len(parts) != 2:
        return None, None
    try:
        return int(parts[0]), parts[1].strip()
    except ValueError:
        return None, None


def find_claude_ancestor_pid(start_ppid=None, max_hops=MAX_HOPS):
    """Climb the parent chain looking for a process named claude. None if not found."""
    pid = start_ppid if start_ppid is not None else os.getppid()
    for _ in range(max_hops):
        if pid is None or pid <= 1:
            return None
        ppid, comm = _ps_info(pid)
        if comm and "claude" in os.path.basename(comm).lower():
            return pid
        pid = ppid
    return None


def holder_identity():
    """(pid, pid_source) for whoever is calling acquire right now."""
    found = find_claude_ancestor_pid()
    if found:
        return found, "claude_ancestor"
    return os.getppid(), "immediate_parent_fallback"


def read_lock(path=None):
    """The lock dict; None when a corrupt old lock was moved aside. Exits 1 on a young corrupt lock."""
    path = path or LOCK_PATH
    with io.open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    try:
        lock = json.loads(raw)
        if isinstance(lock, dict):
            return lock
    except ValueError:
        pass
    # An empty lock left by a crash between create and write once stopped every scheduled task for
    # days, silently. A young bad file may be a writer mid-write: treat as held. An old one is
    # debris: move it aside, keep it as evidence, go on.
    try:
        age = now_epoch() - os.path.getmtime(path)
    except OSError:
        age = 0
    if age < CORRUPT_GRACE_SECONDS:
        print("LOCK HELD: %s is unreadable but only %.0fs old, so a writer may be mid-write. "
              "Treating it as held." % (path, age))
        sys.exit(1)
    aside = "%s.corrupt-%d" % (path, now_epoch())
    try:
        os.rename(path, aside)
    except OSError as e:
        print("CANNOT RUN: %s is not valid JSON and could not be moved aside: %s" % (path, e))
        sys.exit(2)
    print("CORRUPT LOCK MOVED ASIDE: %s -> %s (%.0fs old, %d bytes). Continuing as if free. "
          "Tell the owner: the file is kept as evidence." % (path, aside, age, len(raw)))
    return None


def is_stale(lock, ttl_seconds):
    if not is_alive(lock.get("pid")):
        return True, "holder pid %s is gone" % lock.get("pid")
    try:
        age = now_epoch() - float(lock.get("started_epoch", 0))
    except (TypeError, ValueError):
        return True, "started_epoch is not a number"
    if age > ttl_seconds:
        return True, "held %.0fs against a %ds TTL" % (age, ttl_seconds)
    return False, None


def _ttl(lock, default):
    v = lock.get("ttl_seconds", default)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else default


def describe(lock):
    return ("pid %s (%s), session %r, started %s" %
            (lock.get("pid"), lock.get("pid_source"), lock.get("session"), lock.get("started_utc")))


def cmd_acquire(session, ttl_seconds, path=None, check_stop=True):
    path = path or LOCK_PATH
    if check_stop and ledgecfg.stopped():
        print("STOPPED: %s exists. No run starts while it is there. Move it away to start again."
              % ledgecfg.path("STOP"))
        return 1
    pid, pid_source = holder_identity()
    payload = {"pid": pid, "pid_source": pid_source, "started_utc": now_iso(), "started_epoch": now_epoch(),
               "ttl_seconds": ttl_seconds, "session": session or "unspecified-session", "host": socket.gethostname()}
    attempts = 0
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            try:
                existing = read_lock(path)
            except FileNotFoundError:
                continue   # released between our create and our read; race the create again
            if existing is None:
                continue   # corrupt lock was moved aside; race the create again
            stale, reason = is_stale(existing, _ttl(existing, ttl_seconds))
            if not stale:
                print("LOCK HELD: %s. Not stale. Do not start SCOUT/SCREEN/LENS/FORGE/HANDS." % describe(existing))
                return 1
            attempts += 1
            if attempts > MAX_RECLAIM_ATTEMPTS:
                print("LOCK CONTESTED: lost the reclaim race %d times in a row. Treating it as held; "
                      "try again shortly." % attempts)
                return 1
            print("STALE LOCK RECLAIMED: %s (%s). Removing and retrying." % (describe(existing), reason))
            try:
                os.unlink(path)
            except FileNotFoundError:
                pass
            except OSError as e:
                print("CANNOT RUN: could not remove stale lock %s: %s" % (path, e))
                return 2
            continue
        except OSError as e:
            print("CANNOT RUN: could not create %s: %s" % (path, e))
            return 2
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(payload) + "\n")
        print("LOCK ACQUIRED: %s" % describe(payload))
        return 0


def cmd_release(session, force, path=None):
    path = path or LOCK_PATH
    if not os.path.exists(path):
        print("Nothing held. Already clear.")
        return 0
    lock = read_lock(path)
    if lock is None:
        print("Nothing held. Corrupt lock was moved aside.")
        return 0
    my_pid, _ = holder_identity()
    if lock.get("pid") == my_pid:
        os.unlink(path)
        print("LOCK RELEASED: %s" % describe(lock))
        return 0
    stale, reason = is_stale(lock, _ttl(lock, TTL_SECONDS))
    if force:
        os.unlink(path)
        print("LOCK FORCE-RELEASED (was not this caller's): %s. Owner override." % describe(lock))
        return 0
    if stale:
        os.unlink(path)
        print("LOCK RELEASED (stale, not this caller's): %s (%s)" % (describe(lock), reason))
        return 0
    print("REFUSING TO RELEASE: held by a live, non-stale session: %s. "
          "Use --force only if you are certain it is safe." % describe(lock))
    return 1


def cmd_status(path=None):
    path = path or LOCK_PATH
    if ledgecfg.stopped():
        print("NOTE: the STOP file exists, so acquire refuses until it is moved away.")
    if not os.path.exists(path):
        print("FREE: no lock held.")
        return 0
    lock = read_lock(path)
    if lock is None:
        print("FREE: a corrupt lock was moved aside.")
        return 0
    stale, reason = is_stale(lock, _ttl(lock, TTL_SECONDS))
    if stale:
        print("FREE IN PRACTICE: %s is stale (%s) and will be reclaimed on the next acquire." % (describe(lock), reason))
        return 0
    print("HELD: %s" % describe(lock))
    return 1


# ---------------------------------------------------------------- SELF TEST
def self_test():
    print("SELF TEST. A lock that never contests anything is not a lock.\n")
    import tempfile
    bad = 0
    tmp = tempfile.mkdtemp(prefix="runlock-selftest-")
    path = os.path.join(tmp, "TEST.lock")

    def case(name, good):
        nonlocal bad
        bad += not good
        print("  [%s] %s" % ("ok " if good else "BAD", name))

    def put(lock, age=0):
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(lock if isinstance(lock, str) else json.dumps(lock) + "\n")
        if age:
            t = now_epoch() - age
            os.utime(path, (t, t))

    base = {"pid_source": "immediate_parent_fallback", "started_utc": now_iso(), "host": "test",
            "ttl_seconds": TTL_SECONDS}
    rc = cmd_acquire("self-test-a", TTL_SECONDS, path=path, check_stop=False)
    case("a clean acquire succeeds and writes a lock file", rc == 0 and os.path.exists(path))
    case("a second acquire against a live lock is refused (exit 1)",
         cmd_acquire("self-test-b", TTL_SECONDS, path=path, check_stop=False) == 1)
    rc = cmd_release(None, False, path=path)
    case("the real holder can release its own lock", rc == 0 and not os.path.exists(path))

    dead = subprocess.Popen(["true"])
    dead.wait()
    put(dict(base, pid=dead.pid, started_epoch=now_epoch(), session="dead-session"))
    case("a lock whose pid is gone is reclaimed, not honoured",
         cmd_acquire("self-test-c", TTL_SECONDS, path=path, check_stop=False) == 0)
    cmd_release(None, False, path=path)

    put(dict(base, pid=os.getpid(), started_epoch=now_epoch() - 999999, ttl_seconds=60, session="ttl-expired"))
    case("a TTL-expired lock is reclaimed even though its pid is alive",
         cmd_acquire("self-test-d", TTL_SECONDS, path=path, check_stop=False) == 0)
    cmd_release(None, False, path=path)

    # os.getpid() is alive and never what holder_identity() reports (always an ancestor), so it is a
    # reliable stand-in for a live foreign holder.
    put(dict(base, pid=os.getpid(), started_epoch=now_epoch(), session="other-session"))
    rc6, rc6f = cmd_release(None, False, path=path), cmd_release(None, True, path=path)
    case("a live foreign lock refuses release without --force, honours it with --force",
         rc6 == 1 and rc6f == 0 and not os.path.exists(path))

    put("", age=CORRUPT_GRACE_SECONDS + 60)
    rc = cmd_acquire("self-test-e", TTL_SECONDS, path=path, check_stop=False)
    asides = [f for f in os.listdir(tmp) if f.startswith("TEST.lock.corrupt-")]
    case("an old empty lock is moved aside as evidence, never deleted, and the run goes on",
         rc == 0 and len(asides) == 1)
    cmd_release(None, False, path=path)

    put("")
    try:
        cmd_acquire("self-test-f", TTL_SECONDS, path=path, check_stop=False)
        young = None
    except SystemExit as e:
        young = e.code
    case("a young empty lock counts as held (a writer may be mid-write)", young == 1)
    os.unlink(path)

    put(dict(base, pid=True, started_epoch="soon", session="odd"))
    case("a lock with a nonsense pid and start time counts as stale",
         cmd_acquire("self-test-g", TTL_SECONDS, path=path, check_stop=False) == 0)
    cmd_release(None, False, path=path)

    stop_tmp = tempfile.mkdtemp(prefix="runlock-stop-")
    old_env = os.environ.get("LEDGE_HOME")
    os.environ["LEDGE_HOME"] = stop_tmp
    try:
        with open(os.path.join(stop_tmp, "STOP"), "w"):
            pass
        rc = cmd_acquire("self-test-h", TTL_SECONDS, path=path)
        case("acquire refuses while the STOP file exists", rc == 1 and not os.path.exists(path))
    finally:
        if old_env is None:
            os.environ.pop("LEDGE_HOME", None)
        else:
            os.environ["LEDGE_HOME"] = old_env

    print()
    if bad:
        print("%d CASE(S) WRONG. Do not trust this lock." % bad)
        return 1
    print("All correct. A crashed holder and a hung one both get reclaimed, by two independent checks.")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if not argv:
        print("CANNOT RUN: need a command. Use acquire, release, status or --self-test.")
        return 2
    cmd, rest = argv[0], argv[1:]

    def flag(name, default=None):
        if name in rest:
            i = rest.index(name)
            if i + 1 < len(rest):
                return rest[i + 1]
        return default

    session = flag("--session")
    try:
        ttl = int(flag("--ttl", TTL_SECONDS))
    except ValueError:
        print("CANNOT RUN: --ttl needs a whole number of seconds.")
        return 2
    if ttl <= 0:
        print("CANNOT RUN: --ttl must be above 0.")
        return 2
    if cmd == "acquire":
        return cmd_acquire(session, ttl)
    if cmd == "release":
        return cmd_release(session, "--force" in rest)
    if cmd == "status":
        return cmd_status()
    print("CANNOT RUN: unknown command %r. Use acquire, release, status or --self-test." % cmd)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
