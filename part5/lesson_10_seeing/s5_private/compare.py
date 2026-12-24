"""Two filters read the same lines. What gets past them?

The card numbers are the public test numbers of card companies.
All the names and addresses are invented.
"""

import hide
import naive

# the text, and the private words that must not stay in it
LINES = [
    ("mail asha@example.com", ["asha@"]),
    ("card 4242424242424242", ["4242"]),
    ("card 4242 4242 4242 4242", ["4242"]),
    ("card 378282246310005", ["3782"]),
    ("mail Asha.Rao7@Example.com", ["Asha", "Rao"]),
    ("GET /find?q=asha%40example.com", ["asha"]),
    ("booking 2027010800004711", []),
    ("trace 7f3a1234567890123456", []),
    ("asha at example dot com", ["asha"]),
    ("I am Asha Rao, room 12", ["Asha"]),
]


def judge(tool, text, private):
    """ok, or what went wrong."""
    after = tool.hide(text)
    if any(word in after for word in private):
        return "GOT PAST"
    if not private and after != text:
        return "destroyed"
    return "ok"


if __name__ == "__main__":
    print(f"{'the line':<34}{'naive':<12}better")
    for text, private in LINES:
        one = judge(naive, text, private)
        two = judge(hide, text, private)
        print(f"{text:<34}{one:<12}{two}")
