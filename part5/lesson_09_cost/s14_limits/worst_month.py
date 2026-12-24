"""Two hotels. What can one month cost, if every limit is reached?

python worst_month.py
"""

from month import GROUPS, HOURS, RUN, bill

HOTELS, DAYS = 2, 30
A_DAY = 1.00  # US dollars for the model: one hotel, one day
COPIES = 8  # our maximum in Cloud Run
BOOKED = 28 / 200  # chats with a booking, see s4_bookings

# One copy with 1 CPU and 1 GiB that works the whole month.
COPY = (RUN["cpu_second"] + RUN["memory_second"]) * HOURS * 3600


def main():
    normal, chats = bill(GROUPS["2 hotels"])
    worst = {
        "model": HOTELS * DAYS * A_DAY,
        "Cloud Run": COPIES * COPY,
        "database": normal["database"],
    }
    why = {
        "model": f"{A_DAY:.0f} dollar a day for each hotel",
        "Cloud Run": f"{COPIES} copies, busy all month",
        "database": "one machine, always the same",
    }
    print("Two hotels, one month, US dollars, list prices")
    print("             normal   worst   our limit")
    for part, most in worst.items():
        print(f"{part:<12}{normal[part]:>7.2f}{most:>8.0f}", end="")
        print(f"   {why[part]}")
    usual, most = sum(normal.values()), sum(worst.values())
    print(f"{'together':<12}{usual:>7.2f}{most:>8.0f}")
    print(f"One copy, busy all month: {COPY:.0f}.", end=" ")
    print(f"The normal maximum, 100 copies: {100 * COPY:,.0f}")
    bookings = chats * BOOKED
    print(f"One booking: {usual / bookings:.2f}", end=" ")
    print(f"(everything, for {bookings:.0f} bookings)")
    # The same two hotels and machines, but 200 chats a day in each.
    hotels, a_day, *machines = GROUPS["2 hotels"]
    more, _ = bill((hotels, 10 * a_day, *machines))
    print(f"Ten times more guests: {sum(more.values()):.0f} a month")


if __name__ == "__main__":
    main()
