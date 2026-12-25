"""Which repair would have helped the guests most?

python what_if.py    calculated from the invented night
"""

from timeline import budget, minute, read

at = {mark: minute(clock) for clock, _, _, mark in read()}
NOTICE = at["noticed"] - at["harm"]  # 41: a guest, the porter
RING = at["alert"] - at["harm"]  # 17: only the mail was sent
SEARCH = at["cause found"] - at["noticed"]  # 6 minutes
REPAIR = at["repaired"] - at["cause found"]  # 12 minutes

IDEAS = {
    "the night as it was": NOTICE + SEARCH + REPAIR,
    "we find the cause at once": NOTICE + REPAIR,
    "the alert rings a phone": RING + SEARCH + REPAIR,
    "both": RING + REPAIR,
    "a new copy is tested at 21:40": 0,  # no guest sees it
}


def share(minutes):
    lost, may = budget(minutes)
    return lost / may


if __name__ == "__main__":
    print("calculated, from an invented night")
    print(f"{'':<32}{'no answer':>9}{'budget':>9}")
    for idea, minutes in IDEAS.items():
        row = f"{idea:<32}{minutes:>5} min{share(minutes):>9.0%}"
        print(row)
