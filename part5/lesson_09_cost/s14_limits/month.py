"""One month for a hotel group: the whole bill, calculated.

python month.py          chats with one message, 0.73 US cents
python month.py 9.6      another price: a chat of 10 turns
"""

import sys

from prices import PRICES

RUN, SQL = PRICES["cloud_run"], PRICES["cloud_sql"]
LOGS = PRICES["logging"]
CHAT = 0.73  # US cents: one message, average, see s1_prices
SECONDS = 5  # for one chat, measured with the gate
LOG_KB = 1.45  # for one chat, measured in Part 3
HOURS, DAYS = 730, 30  # one month

# hotels, chats a day in each hotel, waiting copies,
# database: CPUs, GiB memory, GiB disk, machines
GROUPS = {
    "2 hotels": (2, 20, 1, 1, 3.75, 10, 1),
    "10 hotels": (10, 50, 2, 2, 8, 20, 2),
    "50 hotels": (50, 100, 2, 4, 16, 50, 2),
}


def bill(group, chat=CHAT):
    """US dollars for one month, and the number of chats."""
    hotels, a_day, copies, cpus, memory, disk, machines = group
    chats = hotels * a_day * DAYS
    # One copy: 1 CPU and 1 GiB. It waits the whole month.
    waits = RUN["idle_cpu_second"] + RUN["idle_memory_second"]
    works = RUN["cpu_second"] + RUN["memory_second"]
    machine = cpus * SQL["cpu_hour"] + memory * SQL["memory_hour"]
    machine += disk * SQL["ssd_hour"]
    parts = {
        "model": chats * chat / 100,
        "Cloud Run": copies * HOURS * 3600 * waits
        + chats * SECONDS * works
        + chats / 1_000_000 * RUN["million_requests"],
        "database": machines * HOURS * machine,
        "logs": chats * LOG_KB / 1024**2 * LOGS["gib"],
    }
    return parts, chats


def main():
    chat = float(sys.argv[1]) if sys.argv[1:] else CHAT
    bills = [bill(group, chat) for group in GROUPS.values()]
    print(f"US dollars a month, one chat = {chat} cents", end="")
    print(" for the model")
    print(f"{'':<12}", *(f"{name:>12}" for name in GROUPS))
    rows = {"chats": [f"{chats:,}" for _, chats in bills]}
    for part in bills[0][0]:
        rows[part] = [f"{b[part]:,.2f}" for b, _ in bills]
    sums = [sum(parts.values()) for parts, _ in bills]
    rows["together"] = [f"{total:,.2f}" for total in sums]
    rows["model share"] = [
        f"{b['model'] / total:.0%}"
        for (b, _), total in zip(bills, sums)
    ]
    rows["cents a chat"] = [
        f"{total * 100 / chats:.2f}"
        for (_, chats), total in zip(bills, sums)
    ]
    for name, row in rows.items():
        print(f"{name:<12}", *(f"{cell:>12}" for cell in row))


if __name__ == "__main__":
    main()
