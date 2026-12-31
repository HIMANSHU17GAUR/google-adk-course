"""What does one month cost? python -m scripts.bill 500 6   (500 questions a day, one copy always awake: 1)"""

import sys

# Prices of 29 December 2026 in dollars. Please look them up again before you use them.
TOKENS_IN, TOKENS_OUT = 0.30, 2.50  # Gemini 3.5 Flash-Lite, for one million
CPU, CPU_IDLE, MEMORY = 0.000024, 0.0000025, 0.0000025  # Cloud Run, for one second


def month(questions: int, awake: int, tokens_in=1800, tokens_out=90, seconds=4.0, together=1.0) -> dict:
    n = questions * 30
    model = n * (tokens_in * TOKENS_IN + tokens_out * TOKENS_OUT) / 1_000_000
    busy = n * seconds / together
    idle = max(awake * 30 * 86400 - busy, 0)
    return {"model": model, "copies at work": busy * (CPU + MEMORY), "copies that wait": idle * (CPU_IDLE + MEMORY)}


if __name__ == "__main__":
    rows = month(int(sys.argv[1]), int(sys.argv[2]))
    for name, dollars in rows.items():
        print(f"{name:<20}{dollars:>9.2f} dollars")
    print(f"{'together':<20}{sum(rows.values()):>9.2f} dollars a month")
