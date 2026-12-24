"""Our own StayDesk, or a ready product?

python build_or_buy.py
"""

from month import GROUPS, bill

SESSION = 0.50  # CX Agent Studio, one chat, list price
# checked = 2026-12-24
# url = "https://cloud.google.com/products/gemini-enterprise-for-
#        customer-experience/cx-agent-studio/pricing"
HOUR = 50  # US dollars for one hour of our work: an example


def main():
    print("US dollars a month, list prices, chats with one message")
    print(f"One hour of our work: {HOUR} dollars (an example)")
    print("              chats  our bill    bought  the gap pays")
    for name, group in GROUPS.items():
        parts, chats = bill(group)
        own, bought = sum(parts.values()), chats * SESSION
        hours = (bought - own) / HOUR
        print(f"{name:<10}{chats:>9,}{own:>10,.0f}", end="")
        print(f"{bought:>10,.0f}{hours:>8,.0f} hours")


if __name__ == "__main__":
    main()
