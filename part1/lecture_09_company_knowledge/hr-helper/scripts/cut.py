"""Two ways to cut a text: always after some letters, or at the headings. Is the answer inside?"""

from library.build import to_numbers
from library.search import similar
from library.split import FOLDER, all_sections

TEXT = (FOLDER / "leave_2026.md").read_text().split("---\n", 2)[2]
RULES = [f"{row.source}\n{row.text}" for row in all_sections() if row.source.startswith("Leave rules 2026")]

FACTS = [       # the question, and the words that must be in the piece
    ("My kid has a fever. How many days can I stay at home?", ("child", "8 days")),
    ("I feel sick. When do I have to call the bakery?", ("ill", "5 in the morning")),
    ("I am ill. When do I need a paper from the doctor?", ("ill", "third day")),
    ("Until when must I use my old holidays?", ("next year", "31 March")),
    ("I move to a new flat. Do I get a day off?", ("one day", "new home")),
    ("Can I take a week off in December?", ("December", "three days in a row")),
    ("How long can the father stay with the baby?", ("partners", "6 weeks")),
    ("Can I go away for two months without money?", ("three months without pay",)),
]


def test(name: str, pieces: list[str], show: bool = False) -> None:
    numbers = [to_numbers(f"title: Leave rules | text: {piece}") for piece in pieces]
    good = 0
    for question, needed in FACTS:
        query = to_numbers(f"task: question answering | query: {question}")
        first = pieces[max(range(len(pieces)), key=lambda i: similar(query, numbers[i]))]
        inside = all(word in first.replace("\n", " ") for word in needed)
        good += inside
        if show and not inside:
            print(f"  LOST  {question}\n        {first!r}")
    print(f"{name:12} {len(pieces):3} pieces   answer inside: {good} of {len(FACTS)}\n")


if __name__ == "__main__":
    test("100 letters", [TEXT[i:i + 100] for i in range(0, len(TEXT), 100)], show=True)
    test("200 letters", [TEXT[i:i + 200] for i in range(0, len(TEXT), 200)])
    test("400 letters", [TEXT[i:i + 400] for i in range(0, len(TEXT), 400)])
    test("by heading", RULES)
