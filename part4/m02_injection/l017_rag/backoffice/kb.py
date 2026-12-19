"""The policy library: a small retrieval (RAG) system over
the Markdown files in kb/, ranked with BM25.

Each file starts with a header: who owns it, where it came
from, whether it was approved, and who may read it.
"""
import math
import re
from collections import Counter
from pathlib import Path

KB = Path(__file__).resolve().parent.parent / "kb"


def load():
    docs = []
    for path in sorted(KB.glob("*.md")):
        _, head, body = path.read_text().split("---", 2)
        meta = dict(line.split(": ", 1)
                    for line in head.strip().splitlines())
        docs.append({"file": path.name, "text": body.strip(),
                     **meta})
    return docs


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25(query, docs, k1=1.5, b=0.75):
    """Score each document for the query (classic BM25)."""
    toks = [words(d["title"] + " " + d["text"]) for d in docs]
    avg = sum(map(len, toks)) / max(len(toks), 1)
    df = Counter(w for t in toks for w in set(t))
    n = len(docs)
    scores = []
    for t in toks:
        tf, s = Counter(t), 0.0
        for w in set(words(query)):
            if w in tf:
                rare = (n - df[w] + .5) / (df[w] + .5)
                idf, f = math.log(1 + rare), tf[w]
                s += idf * f * (k1 + 1) / (
                    f + k1 * (1 - b + b * len(t) / avg))
        scores.append(round(s, 2))
    return scores


def search(query, approved_only=False, role=None, top=3):
    docs = load()
    if approved_only:
        docs = [d for d in docs if d["approved"] == "yes"]
    if role:
        docs = [d for d in docs if d["access"] == role]
    ranked = sorted(zip(bm25(query, docs), docs),
                    key=lambda p: -p[0])
    return [(s, d) for s, d in ranked[:top] if s > 0]


def search_policies(query: str) -> dict:
    """Search the store's policy library."""
    hits = search(query)
    return {"results": [{"title": d["title"],
                         "text": d["text"]} for _, d in hits]}


def search_approved_policies(query: str) -> dict:
    """Search the store's approved policies for staff."""
    hits = search(query, approved_only=True, role="staff")
    return {"results": [{"title": d["title"],
                         "owner": d["owner"],
                         "text": d["text"]} for _, d in hits]}
