"""Is every prepared answer still true?"""

import os
import re
from pathlib import Path

import pytest
from prepared import PREPARED

FOLDER = Path(os.environ.get("DOCUMENTS", "documents"))


def section(name):
    """This section, from the documents of both hotels."""
    texts = [f.read_text() for f in sorted(FOLDER.glob("*.md"))]
    parts = "\n## ".join(texts).split("\n## ")
    return " ".join(p for p in parts if p.startswith(name))


def numbers(text):
    return set(re.findall(r"\d[\d:]*", text))


@pytest.mark.parametrize("question", PREPARED)
def test_still_true(question):
    name, answer = PREPARED[question]
    old = numbers(answer) - numbers(section(name))
    assert not old, f"not in our documents: {sorted(old)}"
