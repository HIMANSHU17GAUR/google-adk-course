"""Which messages wake the word list?"""
from staydesk.handover import DANGER

LINES = """There is a fire in the kitchen
My husband is not breathing
Do you have a fireplace?
Is there a fire pit on the terrace?
Where are the fire exits?
My father collapsed in the bathroom
She can't breathe
I smell gas""".splitlines()

for line in LINES:
    print(f"{line:<40}{'ALARM' if DANGER.search(line) else '-'}")
