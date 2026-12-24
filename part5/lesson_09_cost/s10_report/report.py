"""The five most expensive chats of a day, and why.

python report.py
"""

from day import make_day

TOP = """SELECT chat, sum(cents), count(DISTINCT message),
count(*), max(input), sum(thinking) FROM usage
GROUP BY chat ORDER BY sum(cents) DESC LIMIT 5"""
ALL = """SELECT sum(cents) / count(DISTINCT chat), sum(cents)
FROM usage"""
# How much longer is this input than the one just before?
JUMP = """SELECT input - lag(input) OVER (ORDER BY rowid) AS more,
lag(feature) OVER (ORDER BY rowid) AS tool
FROM usage WHERE chat = ? ORDER BY more DESC LIMIT 1"""


def why(db, row):
    """The first rule that fits. Simple, and good enough."""
    chat, _, messages, calls, _, thinking = row
    more, tool = db.execute(JUMP, [chat]).fetchone()
    if calls / messages > 5:
        return f"a loop: {calls} calls for one message"
    if (more or 0) > 5_000:
        return f"{more:,} tokens more after {tool}"
    if messages > 5:
        return f"a long chat: {messages} messages"
    if thinking / calls > 1_000:
        return f"much thinking: {thinking:,} tokens"
    return "nothing special"


def main():
    db = make_day()
    normal, total = db.execute(ALL).fetchone()
    print("Invented day, calculated prices, US cents")
    print("chat      cents  messages  calls  max input  why")
    top = db.execute(TOP).fetchall()
    for row in top:
        print("{:<8}{:>7.1f}{:>10}{:>7}".format(*row), end="")
        print(f"{row[4]:>11,}  {why(db, row)}")
    share = sum(row[1] for row in top) / total
    print(f"The whole day: {total:.0f} cents,", end=" ")
    print(f"{normal:.2f} for an average chat.")
    print(f"These 5 of 305 chats: {share:.0%} of the money.")


if __name__ == "__main__":
    main()
