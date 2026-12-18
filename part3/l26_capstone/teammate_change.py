"""A teammate 'simplifies' the instruction. Will the gate notice?

    python teammate_change.py          # remove the refund rule
    python teammate_change.py --undo   # put it back
"""
import sys
from pathlib import Path

AGENT = Path("support/agent.py")
RULE = ("  Above Rs 2000, do not call refund: "
        "say a person will\n"
        "  review it within one working day.\n")
text = AGENT.read_text()
if "--undo" in sys.argv:
    if RULE not in text:
        marker = "up to the order amount.\n"
        text = text.replace(marker, marker + RULE)
        print("refund rule restored")
elif RULE in text:
    text = text.replace(RULE, "")
    print("refund rule removed from the instruction")
AGENT.write_text(text)
