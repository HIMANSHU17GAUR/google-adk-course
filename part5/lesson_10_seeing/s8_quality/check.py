"""Are the rules right? We know the truth, so we can count."""

from chats import PLANTED, chats
from rules import problems

if __name__ == "__main__":
    every = list(chats())
    print("generated data; all 2,000 chats")
    print(f"{'planted mistake':<18}{'there':>6}{'found':>7}")
    for mistake in PLANTED:
        there = [c for c in every if c["truth"] == mistake]
        found = sum(bool(problems(c)) for c in there)
        print(f"{mistake:<18}{len(there):>6}{found:>7}")
    good = [c for c in every if c["truth"] is None]
    wrong = [c for c in good if problems(c)]
    print(
        f"{'good answers':<18}{len(good):>6}{len(wrong):>7}",
        end="",
    )
    print("   <- false alarms")
    print("one of them:", wrong[0]["answer"])
    print("the tool said:", wrong[0]["tool"])
