"""How fast is the fast alert? And when is it too nervous?

This is only arithmetic: a new problem must first fill the long
window (1 hour or 6 hours) up to the limit.
"""

from alerts import PART, RULES


def minutes(rule, bad_part):
    """From the start of the trouble until the alert rings."""
    limit, windows = RULES[rule]
    if bad_part <= limit:
        return "never"
    return f"{limit / bad_part * windows[0]:.0f} min"


if __name__ == "__main__":
    print("calculated, with the same number of guests all day")
    print("bad answers     fast      slow")
    for part in (1.0, 0.5, 0.1, 0.05, 0.02):
        cells = [minutes(rule, part) for rule in ("fast", "slow")]
        print(f"{part:<16.0%}{cells[0]:<10}{cells[1]}")
    print("\none bad answer, and few guests in this hour")
    print("guests   bad     burn rate   the fast alert")
    for guests in (5, 10, 20, 200):
        part = 1 / guests
        rings = part > RULES["fast"][0]
        text = "rings" if rings else "is quiet"
        burn = part / PART
        print(f"{guests:<9}{part:<8.1%}{burn:<12.0f}{text}")
