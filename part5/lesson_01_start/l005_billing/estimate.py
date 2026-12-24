"""What will it cost? A guess before the bill."""
IN_PRICE = 1.50      # dollars per million tokens we send
OUT_PRICE = 9.00     # dollars per million tokens it writes
TOKENS = 680         # one StayDesk message, from lesson 1

SITUATIONS = [
    ("Testing: 100 messages", 100),
    ("One day: 2,000 messages", 2_000),
    ("One month: 60,000 messages", 60_000),
    ("Forgotten loop: 2 a second, 10 hours", 2 * 3600 * 10),
]


def dollars(messages, price):
    return messages * TOKENS * price / 1_000_000


if __name__ == "__main__":
    print(f"{TOKENS} tokens per message")
    print(f"{'':38}{'at least':>10}{'at most':>10}")
    for name, count in SITUATIONS:
        low = dollars(count, IN_PRICE)    # if all were input
        high = dollars(count, OUT_PRICE)  # if all were output
        print(f"{name:38}{low:10.2f}{high:10.2f}")
