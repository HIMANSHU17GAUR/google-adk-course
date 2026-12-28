"""Turns a PDF into a page of the handbook. A human reads the page before it goes into the folder."""

import sys
from pathlib import Path

from google.genai import Client, types

RULES = """Write this document as Markdown.
- Start each part with a line like this: ## 1. The title of the part
- Write each row of a table as one full sentence, with all titles of the columns in it.
- Do not add anything, and do not leave anything out. Copy all numbers exactly."""

client = Client()


def read_pdf(path: Path) -> str:
    answer = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[types.Part.from_bytes(data=path.read_bytes(), mime_type="application/pdf"), RULES])
    return answer.text


if __name__ == "__main__":
    print(read_pdf(Path(sys.argv[1])))
