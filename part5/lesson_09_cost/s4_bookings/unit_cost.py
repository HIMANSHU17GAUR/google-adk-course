"""What does one finished booking cost?

python unit_cost.py
"""

from day import make_day

# One line for each hotel. In "booked" are only the chats
# that ended with a booking.
QUESTION = """
WITH chats AS (
  SELECT chat, hotel, sum(cents) AS cents
  FROM usage GROUP BY chat)
SELECT c.hotel, count(*), count(b.id), sum(c.cents),
  sum(c.cents) FILTER (WHERE b.id IS NOT NULL)
FROM chats c LEFT JOIN bookings b ON b.chat = c.chat
GROUP BY c.hotel ORDER BY c.hotel DESC"""


def lines(db):
    """For each hotel: chats, bookings and three prices."""
    for hotel, chats, booked, all_, only in db.execute(QUESTION):
        yield (
            hotel,
            chats,
            booked,
            all_ / chats,  # one chat
            only / booked,  # one booking, too good to be true
            all_ / booked,  # one booking, the honest number
        )


def main():
    print("US cents for the model: real tokens, invented day")
    print("                        one    one booking:")
    print("hotel    chats  booked  chat   its chat  all chats")
    for line in lines(make_day()):
        print("{:<8}{:>6}{:>8}{:>6.2f}".format(*line), end="")
        print("{:>11.2f}{:>11.2f}".format(*line[4:]))


if __name__ == "__main__":
    main()
