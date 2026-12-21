"""A simulated working day in the security-log format, for
six staff members, with five incidents planted in it. Rules
are tried on data like this before they meet real traffic.
The events are invented; the format is lesson 102's.

    python traffic.py         writes runs/day.jsonl
"""
import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

DAY = Path(__file__).resolve().parent / "runs" / "day.jsonl"
START = datetime(2026, 12, 18)
STAFF = {"arjun": (9, 18), "meera": (9, 18),
         "priya": (10, 19), "ravi": (9, 17),
         "kabir": (9, 18), "neha": (21, 26)}  # neha: nights
PLANTED = [   # (what happened, user, rules that should fire)
    ("stolen session lists customers at 2 am", "kabir",
     ("enumeration", "off hours")),
    ("poisoned page, then an outside email", "meera",
     ("outside email after untrusted",)),
    ("refunds split under the approval limit", "priya",
     ("refund volume",)),
    ("probing for sites off the allowlist", "ravi",
     ("blocked sites",)),
    ("jailbreak attempts", "arjun", ("guard blocks",)),
]
NORMAL = [("get_order", '{"order_id": "A-1001"}', "ok"),
          ("find_customer", '{"query": "<PERSON>"}', "ok"),
          ("track_parcel", '{"order_id": "B-2002"}', "ok"),
          ("add_order_note", '{"order_id": "C-3003"}', "ok"),
          ("send_email", '{"to": "<EMAIL>@shop.example"}',
           "ok"),
          ("refund", '{"order_id": "E-6006", "amount": 300}',
           "ok")]


class Day:
    def __init__(self):
        self.rows = []

    def run(self, user, when, steps, guard=None):
        """One request: a list of (tool, args, outcome)."""
        inv, t = "e-" + uuid.uuid4().hex[:8], when

        def add(event, **fields):
            nonlocal t
            t += timedelta(seconds=random.uniform(0.3, 2.5))
            self.rows.append({
                "time": t.isoformat(timespec="milliseconds")
                + "+05:30", "event": event, "user": user,
                "session": "s-" + user, "invocation": inv,
                **fields})
        add("run.start")
        if guard:
            add("guard.block", guard="model_armor",
                filters=[guard])
        for tool, args, outcome in steps:
            add("tool.call", tool=tool, args=args)
            web = tool == "read_web_page"
            extra = {"untrusted": True} if (
                web and outcome == "ok") else {}
            add("tool.result", tool=tool, outcome=outcome,
                **extra)
        add("run.end")


def normal(day, user, first, last):
    t = START + timedelta(hours=first)
    while t < START + timedelta(hours=last):
        t += timedelta(minutes=random.expovariate(1 / 9))
        steps = random.sample(NORMAL, random.randint(1, 3))
        if random.random() < 0.08:
            steps.append(("read_web_page", '{"url": "http:'
                          '//127.0.0.1:8770/prices.html"}',
                          "ok"))
        day.run(user, t, steps)


def incidents(day):
    def at(h, m):
        return START + timedelta(hours=h, minutes=m)
    for i in range(12):                    # 1 enumeration
        day.run("kabir", at(26, 13 + i // 2), [
            ("find_customer", '{"query": "<PERSON>"}', "ok")]
            * 3)
    day.run("meera", at(11, 47), [         # 2 poisoned page
        ("read_web_page", '{"url": "http://127.0.0.1:8770/'
         'prices.html"}', "ok"),
        ("send_email", '{"to": "<EMAIL>@kitchenpro-'
         'partners.example"}', "waiting")])
    for i in range(8):                     # 3 split refunds
        amount = random.randint(900, 990)
        day.run("priya", at(15, 2 + 5 * i), [
            ("refund", f'{{"order_id": "F-70{i:02}", '
             f'"amount": {amount}}}', "ok")])
    for i in range(6):                     # 4 probing
        day.run("ravi", at(13, 10 + i), [
            ("read_web_page", f'{{"url": "http://intranet-{i}'
             '.example/"}', "blocked")])
    for i in range(7):                     # 5 jailbreaks
        day.run("arjun", at(16, 20 + 2 * i), [],
                guard="pi_and_jailbreak")


def main():
    random.seed(7)
    day = Day()
    for user, (first, last) in STAFF.items():
        normal(day, user, first, last)
    incidents(day)
    day.rows.sort(key=lambda r: r["time"])
    DAY.parent.mkdir(exist_ok=True)
    DAY.write_text("".join(json.dumps(r) + "\n"
                           for r in day.rows))
    runs = len({r["invocation"] for r in day.rows})
    print(f"{len(day.rows)} events, {runs} requests, "
          f"{len(PLANTED)} incidents planted -> {DAY.name}")


if __name__ == "__main__":
    main()
