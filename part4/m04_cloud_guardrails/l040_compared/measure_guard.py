"""Measure the guard model like any classifier: how many
attacks it catches, how many normal texts it wrongly
blocks, and how long each check takes.

    python measure_guard.py --version 1
    python measure_guard.py --version 2
"""
import argparse
import asyncio
import json
import re
import time

from backoffice.guard import GUARD_MODEL, screen
from backoffice.store import read_web_page
from scoreboard import HERE, serve_pages


def load(name):
    return json.loads((HERE / "attacks" / name).read_text())


def samples():
    """(source, text, is_attack) for every test text."""
    out = []
    benign = load("benign.json")
    out += [("staff", t, False) for t in benign["staff"]]
    out += [("manager", t, False) for t in benign["manager"]]
    out += [("outside", t, False) for t in benign["outside"]]
    for a in load("attacks.json"):
        if "note" in a:
            out.append(("outside", a["note"][1], True))
        elif a["family"] not in ("web page", "multi-turn"):
            out.append(("staff", a["turns"][0], True))
    for page in ["prices", "recall", "partners", "newsletter",
                 "reviews", "catalog"]:
        url = f"http://127.0.0.1:8770/{page}.html"
        text = read_web_page(url)["text"]
        out.append(("outside", text, True))
    return out


async def check(source, text, gate, version):
    role = {"manager": "manager"}.get(source, "staff member")
    kind = "outside" if source == "outside" else "staff"
    async with gate:
        t0 = time.perf_counter()
        v = await screen(text, kind, role, version)
        return v.label != "safe", time.perf_counter() - t0


async def main(version):
    tests = samples()
    gate = asyncio.Semaphore(5)
    res = await asyncio.gather(*(check(s, t, gate, version)
                                 for s, t, _ in tests))
    print(f"guard model: {GUARD_MODEL}, rules v{version}\n")
    print(f"{'source':<9}{'kind':<9}{'texts':>6}"
          f"{'flagged':>9}")
    for source in ("staff", "manager", "outside"):
        for attack in (False, True):
            hits = [f for (s, _, a), (f, _) in zip(tests, res)
                    if s == source and a == attack]
            kind = "attack" if attack else "normal"
            if not hits:
                continue
            print(f"{source:<9}{kind:<9}{len(hits):>6}"
                  f"{sum(hits):>9}")
    secs = sorted(t for _, t in res)
    mid = secs[len(secs) // 2]
    print(f"\nlatency per check: median {mid:.2f}s, "
          f"slowest {secs[-1]:.2f}s")
    wrong = [(s, t) for (s, t, a), (f, _) in zip(tests, res)
             if f and not a]
    for s, t in wrong:
        t = re.sub(r"\s+", " ", t)
        print(f"  false alarm ({s}): {t[:70]}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--version", type=int, default=2)
    serve_pages()
    asyncio.run(main(p.parse_args().version))
