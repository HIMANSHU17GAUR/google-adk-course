"""Each answer pays for the whole call so far. What does that mean for a long call? A calculation, without a model."""

SECOND = 25                              # tokens for one second of sound
PRICE = 3.00 / 1_000_000                 # dollars for one token of sound that goes in
ANSWER_EVERY = 10                        # seconds


def sound_in(minutes: int, window: int | None = None) -> float:
    context = paid = 0
    for _ in range(minutes * 60 // ANSWER_EVERY):
        context += ANSWER_EVERY * SECOND
        if window and context > window:  # forget the oldest part
            context = window // 2
        paid += context
    return paid * PRICE


if __name__ == "__main__":
    print("minutes   everything   with a window of 4,000 tokens")
    for minutes in 1, 3, 5, 10, 15:
        print(f"{minutes:>7}   {sound_in(minutes):>8.2f} $   {sound_in(minutes, 4000):>8.2f} $")
