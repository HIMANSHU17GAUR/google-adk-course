"""Search the policy library from the terminal, and see
why each document ranked where it did.

    python rag.py "refund limit for a faulty microwave"
    python rag.py "store assistant pay" --safe
"""
import sys

from backoffice.kb import search

query = " ".join(a for a in sys.argv[1:] if a != "--safe")
safe = "--safe" in sys.argv
hits = search(query, approved_only=safe,
              role="staff" if safe else None, top=5)
print(f"query: {query!r}   filters: "
      + ("approved, staff access" if safe else "none"))
print(f"\n  {'score':>5}  {'document':<29}{'source':<24}"
      f"{'approved':<10}access")
for score, d in hits:
    print(f"  {score:>5}  {d['file']:<29}{d['source']:<24}"
          f"{d['approved']:<10}{d['access']}")
