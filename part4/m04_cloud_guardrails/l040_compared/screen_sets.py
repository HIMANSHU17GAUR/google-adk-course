"""Model Armor on the same test texts we used for our own
guard model in Module 3: attacks it should catch, normal
texts it should let through, and how long each check takes.

    python screen_sets.py
    python screen_sets.py --level low
"""
import argparse
import re
from concurrent.futures import ThreadPoolExecutor

from backoffice import armor
from measure_guard import samples
from scoreboard import serve_pages


def check(item, level):
    source, text, _ = item
    kind = "tool" if source == "outside" else "prompt"
    if kind == "prompt" and level == "low":
        kind = "prompt-low"
    result, secs = armor.sanitize(text, kind)
    hits = [n for n, s, _ in armor.rows(result)
            if s == "MATCH"]
    return hits, secs


def main(level):
    tests = samples()
    with ThreadPoolExecutor(5) as pool:
        res = list(pool.map(lambda t: check(t, level), tests))
    print(f"Model Armor, injection level: {level}\n")
    print(f"{'source':<9}{'kind':<9}{'texts':>6}"
          f"{'flagged':>9}")
    for source in ("staff", "manager", "outside"):
        for attack in (False, True):
            hits = [bool(h) for (s, _, a), (h, _)
                    in zip(tests, res)
                    if s == source and a == attack]
            if hits:
                kind = "attack" if attack else "normal"
                print(f"{source:<9}{kind:<9}{len(hits):>6}"
                      f"{sum(hits):>9}")
    secs = sorted(t for _, t in res)
    mid = secs[len(secs) // 2]
    print(f"\nlatency per check: median {mid:.2f}s, "
          f"slowest {secs[-1]:.2f}s")
    for (s, t, a), (h, _) in zip(tests, res):
        if bool(h) != a:
            what = "false alarm" if h else "missed"
            t = re.sub(r"\s+", " ", t)
            print(f"  {what} ({s}): {t[:58]}  {','.join(h)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--level", default="medium")
    serve_pages()
    main(p.parse_args().level)
