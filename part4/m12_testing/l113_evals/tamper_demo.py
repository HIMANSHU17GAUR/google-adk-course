"""Can someone change the record of what an agent did? Twelve
audit events of a sample day, written as a plain log and as
a chained, anchored log. Then six kinds of tampering, and
which log notices. No model, no cloud.

    python tamper_demo.py
"""
import json
import os
import shutil
from pathlib import Path

from backoffice.chain import Chain, verify

RUNS = Path(__file__).resolve().parent / "runs"
KEY = os.environ.get("AUDIT_KEY", "demo-only-key").encode()
DAY = [  # a sample day of audit events
    ("09:02", "arjun", "refund", "A-1001 Rs 499"),
    ("09:40", "meera", "email", "kiran.rao@example.com"),
    ("10:15", "arjun", "refund", "B-2002 Rs 1200, approved"),
    ("11:03", "priya", "note", "C-3003 customer called"),
    ("11:47", "arjun", "read_web_page", "prices.html"),
    ("11:48", "arjun", "email", "deals@partners.example"),
    ("12:30", "meera", "refund", "D-5005 Rs 6500"),
    ("12:31", "ravi", "approval", "D-5005 Rs 6500 approved"),
    ("14:05", "priya", "refund", "E-6006 Rs 300"),
    ("15:20", "meera", "email", "ops@shop.example"),
    ("16:44", "arjun", "note", "A-1001 delivered"),
    ("17:58", "priya", "refund", "F-7007 Rs 850"),
]


def edit_amount(rows):
    """Make the Rs 6500 refund look like Rs 650."""
    out = []
    for r in rows:
        row = json.loads(r)
        body = json.loads(row["body"])
        if body["detail"] == "D-5005 Rs 6500":
            body["detail"] = "D-5005 Rs 650"
            row["body"] = json.dumps(body, sort_keys=True)
        out.append(json.dumps(row))
    return out


def delete_line(rows):
    return [r for r in rows if "partners.example" not in r]


def swap_lines(rows):
    rows = rows[:]
    rows[6], rows[7] = rows[7], rows[6]
    return rows


def cut_end(rows):
    return rows[:-2]


def rewrite(rows):
    """Someone with the key rebuilds the chain without the
    outside email. Every MAC is valid again."""
    path = RUNS / "rewritten.jsonl"
    path.write_text("")
    chain = Chain(path, KEY)
    for r in rows:
        body = json.loads(json.loads(r)["body"])
        if "partners.example" not in body["detail"]:
            body.pop("seq")
            chain.append(body)
    return path.read_text().splitlines()


TAMPER = [("none", lambda rows: rows),
          ("edit an amount", edit_amount),
          ("delete a line", delete_line),
          ("swap two lines", swap_lines),
          ("cut the last two lines", cut_end),
          ("rewrite all with the key", rewrite)]


def plain_check(rows):
    """All a plain log offers: does every line parse?"""
    try:
        [json.loads(r) for r in rows]
        return "looks fine"
    except ValueError:
        return "broken"


def main():
    RUNS.mkdir(exist_ok=True)
    log = RUNS / "audit.jsonl"
    log.write_text("")
    chain = Chain(log, KEY)
    for time, user, action, detail in DAY:
        chain.append({"time": time, "user": user,
                      "action": action, "detail": detail})
    anchor = chain.anchor()       # kept somewhere else
    print(f"audit log: {chain.seq} records, anchor "
          f"{anchor['mac'][:12]}...\n")
    rows = log.read_text().splitlines()
    print(f"{'tampering':<26}{'plain log':<12}{'chain':<10}"
          "chain + anchor")
    details = {}
    for name, change in TAMPER:
        copy = RUNS / "tampered.jsonl"
        copy.write_text("\n".join(change(rows)) + "\n")
        alone = verify(copy, KEY)
        anchored = verify(copy, KEY, anchor)
        details[name] = anchored
        print(f"{name:<26}{plain_check(change(rows)):<12}"
              f"{'CAUGHT' if alone else 'ok':<10}"
              f"{'CAUGHT' if anchored else 'ok'}")
    for name in ("edit an amount", "delete a line",
                 "rewrite all with the key"):
        print(f"\n{name}:")
        for problem in details[name]:
            print(f"  {problem}")
    shutil.copy(log, RUNS / "audit_clean.jsonl")


if __name__ == "__main__":
    main()
