"""Which ticket comes first, and which one is late?"""
from datetime import datetime, timedelta

FIRST = ["danger", "money", "complaint"]     # then all others
LIMIT = {"danger": 1}                        # minutes, others 15


def place(ticket):
    """Priority first. Then the oldest one."""
    number, reason, opened = ticket
    in_list = reason in FIRST
    return FIRST.index(reason) if in_list else len(FIRST), opened


def waited(ticket, now):
    """Minutes that count. Only danger counts at night, too."""
    number, reason, opened = ticket
    start = datetime.fromisoformat(opened)
    if reason != "danger":
        if start.hour >= 22:                 # then from tomorrow
            start += timedelta(days=1)
        if not 8 <= start.hour < 22:
            start = start.replace(hour=8, minute=0)
    return int((now - start).total_seconds() // 60)


def show(tickets, now):
    for ticket in sorted(tickets, key=place):
        number, reason, opened = ticket
        minutes = waited(ticket, now)
        late = minutes > LIMIT.get(reason, 15)
        print(f"{number}  {opened[11:16]}  {reason:<14}"
              f"{minutes:>3} min  {'LATE' if late else 'ok'}")


if __name__ == "__main__":
    day = "2027-01-05T{}+05:30"
    show([(1, "special_wish", day.format("02:10")),
          (2, "money", day.format("09:02")),
          (3, "complaint", day.format("09:12")),
          (4, "danger", day.format("09:18"))],
         datetime.fromisoformat(day.format("09:20")))
