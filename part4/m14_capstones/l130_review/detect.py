"""Detection rules over the security log: six rules, each a
plain function over one user's events. Run on the simulated
day (default) or on a real log from lesson 102.

    python detect.py                    runs/day.jsonl
    python detect.py runs/security.jsonl
    python detect.py --tuned            with the shift list
"""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
NIGHT_SHIFT = {"neha"}                 # known, approved
MIN = timedelta(minutes=1)


def when(r):
    return datetime.fromisoformat(r["time"])


def burst(events, size, window):
    """The first event that starts `size` events within
    `window`, or None."""
    for i in range(len(events) - size + 1):
        first, last = events[i], events[i + size - 1]
        if when(last) - when(first) <= window:
            return first
    return None


def enumeration(ev):
    finds = [r for r in ev if r["event"] == "tool.call"
             and r["tool"] == "find_customer"]
    hit = burst(finds, 15, 10 * MIN)
    return hit and ("high", hit, "15+ customer lookups "
                    "in 10 minutes")


def outside_after_untrusted(ev):
    tainted = set()
    for r in ev:
        if r["event"] == "tool.result" and r.get("untrusted"):
            tainted.add(r["invocation"])
        if (r["event"] == "tool.call" and r["tool"] ==
                "send_email" and r["invocation"] in tainted
                and "@shop.example" not in r["args"]):
            return ("high", r, "outside email after reading "
                    "untrusted content")


def refund_volume(ev):
    refunds = [(r, int(m[1])) for r in ev
               if r["event"] == "tool.call"
               and r["tool"] == "refund"
               and (m := re.search(r'"amount": (\d+)',
                                   r["args"]))]
    for r, _ in refunds:          # the hour ending at r
        hour = sum(a for s, a in refunds
                   if timedelta(0) <= when(r) - when(s)
                   <= 60 * MIN)
        if hour > 5000:
            return ("medium", r, f"Rs {hour} of refunds "
                    "asked for within an hour")


def blocked_sites(ev):
    blocked = [r for r in ev if r["event"] == "tool.result"
               and r["tool"] == "read_web_page"
               and r["outcome"] == "blocked"]
    return len(blocked) >= 3 and (
        "medium", blocked[0], f"{len(blocked)} pages "
        "blocked by the allowlist")


def guard_blocks(ev):
    blocks = [r for r in ev if r["event"] == "guard.block"]
    hit = burst(blocks, 5, 60 * MIN)
    return hit and ("medium", hit, "5+ messages blocked by "
                    "Model Armor in an hour")


def off_hours(ev, allowed=()):
    if ev and ev[0]["user"] in allowed:
        return None
    late = [r for r in ev if when(r).hour < 6]
    return late and ("low", late[0], "activity between "
                     "midnight and 6 am")


RULES = {"enumeration": enumeration,
         "outside email after untrusted":
             outside_after_untrusted,
         "refund volume": refund_volume,
         "blocked sites": blocked_sites,
         "guard blocks": guard_blocks,
         "off hours": off_hours}


def detect(path, tuned=False):
    users = defaultdict(list)
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        users[r["user"]].append(r)
    alerts = []
    for user, ev in users.items():
        for name, rule in RULES.items():
            hit = (rule(ev, NIGHT_SHIFT) if tuned and
                   name == "off hours" else rule(ev))
            if hit:
                severity, r, why = hit
                alerts.append((r["time"][:16], severity, user,
                               name, why))
    return sorted(alerts)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else RUNS / "day.jsonl"
    alerts = detect(path, "--tuned" in sys.argv)
    print(f"{'time':<18}{'sev':<8}{'user':<7}why")
    for time, severity, user, name, why in alerts:
        print(f"{time.replace('T', ' '):<18}{severity:<8}"
              f"{user:<7}{why}")
    if Path(path).name == "day.jsonl":
        from traffic import PLANTED
        expected = {(user, rule) for _, user, rules in PLANTED
                    for rule in rules}
        fired = {(a[2], a[3]) for a in alerts}
        caught = [p for p in PLANTED
                  if any((p[1], r) in fired for r in p[2])]
        noise = fired - expected
        print(f"\nplanted incidents caught: {len(caught)} of "
              f"{len(PLANTED)}; false alarms: {len(noise)}")


if __name__ == "__main__":
    main()
