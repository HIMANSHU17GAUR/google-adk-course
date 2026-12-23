"""What does a home for StayDesk cost in one month?

List prices in dollars, December 2026, us-central1, without the
free part. Check the price pages before you decide.
"""

SECONDS = 5  # one message, measured in lesson 13
TOKENS = 2_262  # one short chat, measured in lesson 13
CPU, MEMORY = 1, 1  # one small machine: 1 vCPU and 1 GiB
MONTH = 30 * 24 * 3600

# dollars for one vCPU and one GiB, for one second
CLOUD_RUN = CPU * 0.000024 + MEMORY * 0.0000025
ALWAYS_ON = CPU * 0.000018 + MEMORY * 0.000002
AGENT_RUNTIME = (CPU * 0.085 + MEMORY * 0.009) / 3600
MODEL = 1.50 / 1_000_000  # one token, if all were input

DAYS = {
    "a quiet hotel": 200,
    "a busy group": 5_000,
    "a big company": 50_000,
}


def month(messages):
    """As if no two guests ever write at the same time."""
    busy = messages * 30 * SECONDS
    return {
        "Cloud Run": busy * CLOUD_RUN,
        "Agent Runtime": busy * AGENT_RUNTIME,
        "always on": max(busy, MONTH) * ALWAYS_ON,
        "the model": messages * 30 * TOKENS * MODEL,
    }


if __name__ == "__main__":
    names = list(month(1))
    print(" " * 26 + "".join(f"{n:>15}" for n in names))
    for name, messages in DAYS.items():
        row = "".join(
            f"{v:15,.2f}" for v in month(messages).values()
        )
        print(f"{name:<15}{messages:>7,}/day{row}")
