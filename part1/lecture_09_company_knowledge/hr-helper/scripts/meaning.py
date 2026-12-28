"""What is an embedding? Numbers for the meaning of a text. Close numbers, close meaning."""

from library.build import to_numbers
from library.search import similar

SAME = "task: sentence similarity | query: "
FIRST = "My kid has a fever"
OTHERS = ["My child is ill", "Mein Kind ist krank", "मेरे बच्चे को बुखार है",
          "The oven is hot", "My kid has a guitar", "The invoice is wrong"]

numbers = to_numbers(SAME + FIRST)
print(f"{FIRST!r} becomes {len(numbers)} numbers:")
print(" ", [round(number, 3) for number in numbers[:6]], "...\n")
for other in OTHERS:
    print(f"  {similar(numbers, to_numbers(SAME + other)):.2f}  {other}")
