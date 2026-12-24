"""Who pays for the database? Three fair ways, three results.

python share.py
"""

# One month of the small group, calculated in s9_month:
SHARED = 13.30 + 51.01  # dollars: Cloud Run and the database
# An example: how the 1,200 chats are split. The price of the
# model for one chat of each hotel comes from s4_bookings.
CHATS = {"seaview": 900, "garden": 300}
CENTS = {"seaview": 0.70, "garden": 0.76}

model = {h: CHATS[h] * CENTS[h] / 100 for h in CHATS}
WAYS = {
    "the same for all": {h: 1 for h in CHATS},
    "by chats": CHATS,
    "by model money": model,
}


def shares(way):
    """The model is measured. The rest is split by a rule."""
    parts = WAYS[way]
    whole = sum(parts.values())
    return {
        h: model[h] + SHARED * parts[h] / whole for h in CHATS
    }


if __name__ == "__main__":
    print("Dollars a month, calculated, 900 and 300 chats")
    print(f"{'':<20}{'seaview':>8}{'garden':>8}")
    row = "{:<20}{seaview:>8.2f}{garden:>8.2f}".format
    print(row("only the model", **model))
    for way in WAYS:
        print(row(way, **shares(way)))
