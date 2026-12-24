"""Prints our price table.

python show.py
"""

from prices import PRICES

UNITS = {
    "cpu_second": ("1 vCPU, 1 million seconds", 1_000_000),
    "memory_second": ("1 GiB, 1 million seconds", 1_000_000),
    "million_requests": ("1 million requests", 1),
    "cpu_hour": ("1 vCPU, one month", 730),  # hours
    "memory_hour": ("1 GiB memory, one month", 730),
    "ssd_hour": ("1 GiB disk, one month", 730),
    "gib": ("1 GiB of logs", 1),
}

print("List prices, US dollars   checked on ", end="")
print(PRICES["gemini-3.5-flash"]["checked"])
print(f"{'1 million tokens':<23}{'input':>7}", end="")
print(f"{'cached':>9}{'output (answer + thinking)':>29}")
for name, group in PRICES.items():
    if "standard" in group:
        read, cached, wrote = group["standard"]
        print(f"{name:<23}{read:7.2f}{cached:9.3f}{wrote:9.2f}")
print("the house")
for name, group in PRICES.items():
    for key, (unit, times) in UNITS.items():
        if key in group:
            price = group[key] * times
            print(f"{name:<11}{unit:<27}{price:>10.2f}")
