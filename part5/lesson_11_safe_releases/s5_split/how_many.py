"""How many bookings do we need to see a hidden error?

python how_many.py      calculated, no server
"""

from math import ceil, log

SURE = 0.95  # we want to see it in 95 of 100 releases
A_DAY = 40  # an example: bookings a day in both hotels
SHARE = 0.05


def to_see_one(error):
    """n bookings are all fine: the chance is (1 - error) ** n."""
    return ceil(log(1 - SURE) / log(1 - error))


def missed(error, bookings):
    return (1 - error) ** bookings


def main():
    print(
        "error in the      bookings to     guests, if new   days"
    )
    print("new version       see it once     gets 5 %")
    for error in (0.20, 0.08, 0.02, 0.01):
        bookings = to_see_one(error)
        guests = ceil(bookings / SHARE)
        days = ceil(guests / A_DAY)
        print(
            f"{error:>10.0%}{bookings:>18}{guests:>17,}{days:>12}"
        )
    print(
        "\nThe error has 8 %. The chance to see nothing at all:"
    )
    for bookings in (3, 10, 30, 60):
        chance = missed(0.08, bookings)
        print(f"  after {bookings:>2} bookings {chance:>6.1%}")


if __name__ == "__main__":
    main()
