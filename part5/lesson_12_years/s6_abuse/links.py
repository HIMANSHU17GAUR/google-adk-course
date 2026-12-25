"""What does our rule "no links" stop, and what gets past?

python links.py      no model
"""

import sys

sys.path.insert(0, "../final/staydesk")

from guards import is_clean

TEXTS = [
    "Pay at https://pay.example/now",
    "Pay at pay.example.com",
    "Pay with UPI: desk@examplebank",
    "Pay at pay.example.in",
    "Pay at pay example dot com",
    "Pay to desk@examplebank",
    "Pay to account 1234 5678 9012",
]

if __name__ == "__main__":
    print(f"{'the text to the guest':<34}our rule")
    for text in TEXTS:
        verdict = "GOT PAST" if is_clean(text) else "stopped"
        print(f"{text:<34}{verdict}")
