"""How many answers must we measure before we trust p95?"""

import random

from percentiles import percentile

random.seed(7)


def one_time():
    """No agent here, only numbers: one in ten is slow."""
    if random.random() < 0.1:
        return random.uniform(7.0, 10.0)
    return random.uniform(2.3, 3.0)


print("only random numbers, no agent: p95 of five test runs")
for count in (10, 20, 50, 200, 2000):
    runs = []
    for _ in range(5):
        times = [one_time() for _ in range(count)]
        runs.append(f"{percentile(times, 95):6.1f}")
    print(f"{count:>5} answers: ", *runs)
