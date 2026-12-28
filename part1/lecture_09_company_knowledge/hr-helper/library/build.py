"""Builds the library: one row of numbers for each section. Run it again after each change."""

import json
from dataclasses import asdict
from pathlib import Path

from google.genai import Client

from library.split import all_sections

FILE = Path(__file__).parent / "library.json"
MODEL = "gemini-embedding-2"
client = Client()


def to_numbers(text: str) -> list[float]:
    """Turns a text into 768 numbers. Texts with a similar meaning get similar numbers."""
    answer = client.models.embed_content(
        model=MODEL, contents=text, config={"output_dimensionality": 768})
    return answer.embeddings[0].values


def build() -> int:
    rows = []
    for section in all_sections():
        numbers = to_numbers(f"title: {section.source} | text: {section.text}")
        rows.append(asdict(section) | {"numbers": numbers})
    FILE.write_text(json.dumps(rows))
    return len(rows)


if __name__ == "__main__":
    print(build(), "sections,", FILE.stat().st_size // 1000, "KB")
