"""Is today strange? Compare it with the seven days before.

python odd_day.py
"""

from statistics import mean, median

# An invented group of 10 hotels: day, chats, US dollars.
DAYS = [
    ("Mon", 490, 3.55), ("Tue", 505, 3.71), ("Wed", 498, 3.62),
    ("Thu", 510, 3.70), ("Fri", 530, 3.90), ("Sat", 560, 4.05),
    ("Sun", 480, 3.49), ("Mon", 495, 3.60), ("Tue", 502, 3.66),
    ("Wed", 1_510, 11.05), ("Thu", 507, 11.30), ("Fri", 525, 8.90),
]  # fmt: skip


def look(days, usual=median):
    """The last day against the seven before it."""
    week, (_, chats, dollars) = days[-8:-1], days[-1]
    normal = usual(day[2] for day in week)
    one_chat = usual(day[2] / day[1] for day in week)
    if dollars < 2 * normal:
        return "normal"
    if dollars / chats > 1.5 * one_chat:
        return "each chat costs more"
    return "more guests"


def main():
    print("An invented group of 10 hotels, US dollars")
    print("day   chats  dollars  cents a chat  ", end="")
    print("with the middle        with the average")
    for n in range(8, len(DAYS) + 1):
        day, chats, dollars = DAYS[n - 1]
        print(f"{day}  {chats:>6,}{dollars:>9.2f}", end="")
        print(f"{dollars * 100 / chats:>14.2f}  ", end="")
        print(f"{look(DAYS[:n]):<23}{look(DAYS[:n], mean)}")


if __name__ == "__main__":
    main()
