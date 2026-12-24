"""Two hotels, two p95 values. May we take their average?"""

from percentiles import average, percentile

# Made-up seconds: Seaview is busy, Garden had a quiet, bad day.
seaview = [2.5] * 990 + [8.0] * 10
garden = [2.5] * 6 + [8.0] * 4
together = seaview + garden

two = [percentile(seaview, 95), percentile(garden, 95)]
print("p95 of each hotel:     ", *two)
print("the average of the two:", average(two))
print("p95 of all answers:    ", percentile(together, 95))

fast = sum(time <= 3 for time in together)
print(f"within 3 seconds:       {fast} of {len(together)}")
