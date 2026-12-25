"""Cuts the hotel documents into sections, and finds the best."""

import json
import logging
import math
import os
import re
import sqlite3
from functools import cache
from pathlib import Path

from google import genai

from .guards import is_clean

HERE = Path(__file__).parent
FILE = Path(os.getenv("LIBRARY_DB", HERE / "library.db"))
MODEL = "gemini-embedding-001"
LIMIT = {"timeout": 5000}  # milliseconds
client = cache(genai.Client)  # one client, made at the first use
log = logging.getLogger("staydesk")
SMALL_WORDS = set("""a an and are at can do does for have i in is
    it my of on the there to we what when where you your me how
    if""".split())


def sections():
    """One section is one piece, and it keeps its title."""
    for path in sorted((HERE.parent / "documents").glob("*.md")):
        title, *parts = path.read_text().split("\n## ")
        for part in parts:
            name, text = part.split("\n", 1)
            key = f"{path.stem}/{name.lower().replace(' ', '-')}"
            if not is_clean(text):  # a person must read it first
                log.error("%s has a link: not used", key)
                continue
            hotel = title[2:].strip()
            body = " ".join(text.split())
            yield key, path.stem, f"{hotel}. {name}. {body}"


def embed(texts, task):
    """Turns each text into a list of numbers: its meaning."""
    answer = client().models.embed_content(
        model=MODEL,
        contents=texts,
        config={
            "task_type": task,
            "output_dimensionality": 768,
            "http_options": LIMIT,
        },
    )
    return [item.values for item in answer.embeddings]


def build():
    rows = list(sections())
    vectors = embed(
        [text for *_, text in rows], "RETRIEVAL_DOCUMENT"
    )
    FILE.unlink(missing_ok=True)
    with sqlite3.connect(FILE) as db:
        db.execute(
            "CREATE VIRTUAL TABLE words USING fts5(key, text)"
        )
        db.execute(
            "CREATE TABLE pieces (key PRIMARY KEY, hotel,"
            " text, vector)"
        )
        for (key, hotel, text), vector in zip(rows, vectors):
            db.execute(
                "INSERT INTO words VALUES (?,?)", (key, text)
            )
            db.execute(
                "INSERT INTO pieces VALUES (?,?,?,?)",
                (key, hotel, text, json.dumps(vector)),
            )
    return len(rows)


def by_words(db, question, hotel):
    words = [
        w
        for w in re.findall(r"\w+", question.lower())
        if w not in SMALL_WORDS
    ]
    if not words:
        return []
    query = " OR ".join(f'"{w}"' for w in words)
    return [
        key
        for key, in db.execute(
            "SELECT key FROM words WHERE text MATCH ?"
            " AND key LIKE ? ORDER BY rank",
            (query, f"{hotel}/%"),
        )
    ]


def by_meaning(db, question, hotel):
    [asked] = embed([question], "RETRIEVAL_QUERY")
    scores = []
    for key, vector in db.execute(
        "SELECT key, vector FROM pieces WHERE hotel = ?", (hotel,)
    ):
        scores.append((cosine(asked, json.loads(vector)), key))
    return [key for _, key in sorted(scores, reverse=True)]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / math.hypot(*a) / math.hypot(*b)


def together(*lists):
    """A section that is high in both lists wins."""
    points = {}
    for keys in lists:
        for place, key in enumerate(keys, start=1):
            points[key] = points.get(key, 0) + 1 / (60 + place)
    return sorted(points, key=points.get, reverse=True)


def find(question, hotel, best=3):
    """The best sections for a question: {key: text}."""
    if not FILE.exists():
        build()
    with sqlite3.connect(FILE) as db:
        try:
            keys = by_meaning(db, question, hotel)[:best]
        except Exception as error:  # then we search for words
            log.error("search: %s", type(error).__name__)
            keys = by_words(db, question, hotel)[:best]
        return {
            key: db.execute(
                "SELECT text FROM pieces WHERE key = ?", (key,)
            ).fetchone()[0]
            for key in keys
        }


def from_the_book(question):
    """Plan B without a model: one section, word for word.

    Only if the hotel and the title are in the question.
    """
    asked = set(re.findall(r"\w+", question.lower()))
    for key, hotel, text in sections():
        title = set(key.split("/")[1].split("-")) - SMALL_WORDS
        if hotel in asked and title & asked:
            return text.split(". ", 2)[2]  # only the rule
    return None
