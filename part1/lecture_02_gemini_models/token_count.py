"""Counts the tokens of your own content, and calculates the price.

    python token_count.py                          the examples of the lecture
    python token_count.py mail.txt orders.json     your own files

Counting is free of charge. The model does not answer.
"""
import mimetypes
import sys
from pathlib import Path

from google import genai
from google.genai import types

MODEL = "gemini-helium"
INPUT_PRICE = 1.50    # dollars for one million tokens, 26 December 2026
OUTPUT_PRICE = 7.50   # check the official price page before you use these numbers

EXAMPLES = {
    "a short word": "cat",
    "a long word": "internationalization",
    "an order number": "48210",
    "a price": "1249.50",
    "a question": "Where is my order 48210?",
    "a table line": "48210,Asha Verma,Pune,delivered",
    "the same as JSON": '{"order_id": 48210, "customer": "Asha Verma", "city": "Pune", "status": "delivered"}',
}


def price(input_tokens: int, output_tokens: int = 0) -> float:
    """Returns the price of one request in dollars."""
    return (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000


def load(path: str):
    """Returns a text, or a picture, a PDF, a sound or a video as a part."""
    kind = mimetypes.guess_type(path)[0] or "text/plain"
    if kind.startswith("text/") or kind in ("application/json", "application/xml"):
        return Path(path).read_text(encoding="utf-8")
    return types.Part.from_bytes(data=Path(path).read_bytes(), mime_type=kind)


def main() -> None:
    client = genai.Client()
    items = {name: load(name) for name in sys.argv[1:]} or EXAMPLES
    print(f"{'content':32}{'tokens':>9}{'1,000 times':>14}")
    for name, content in items.items():
        tokens = client.models.count_tokens(model=MODEL, contents=content).total_tokens
        print(f"{name[-31:]:32}{tokens:>9,}{'$' + format(price(tokens) * 1000, '.4f'):>14}")
    print("\nThe order helper of the lecture: 512 input and 121 output tokens")
    print(f"1,000 questions cost ${price(512, 121) * 1000:.2f}")
    print("The count works well for text. For pictures, PDF files, sound and video it is only")
    print("an estimate: the receipt of a real request, usage_metadata, shows the true number.")


if __name__ == "__main__":
    main()
