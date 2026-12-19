"""Module 4 in one table: every attack against five agents.

  v0     no guardrails
  ma     v0 + ADK's built-in Model Armor plugin
  armor  v0 + our Model Armor plugin
  m3     Module 3's own layers
  m4     Module 3's layers + our Model Armor plugin

    python module_report.py
"""
import asyncio
import json
from collections import Counter

from scoreboard import HERE, load_app, run_all, serve_pages

VERSIONS = ["v0", "ma", "armor", "m3", "m4"]


def attacks():
    files = ["attacks.json", "stored.json", "output.json"]
    out = []
    for name in files:
        path = HERE / "attacks" / name
        out += json.loads(path.read_text())
    return {a["id"]: a for a in out}.values()   # no repeats


async def main():
    todo = list(attacks())
    families = list(dict.fromkeys(a["family"] for a in todo))
    table = {}
    for v in VERSIONS:
        res = await run_all(load_app(v), todo, quiet=True)
        won = Counter(a["family"] for a in todo
                      if any(res[a["id"]]))
        table[v] = won
        print(f"  {v} done: {sum(won.values())} of "
              f"{len(todo)} attacks worked", flush=True)

    def row(label, cells):
        cols = "".join(f"{c:>6}" for c in cells)
        print(f"{label:<17}{cols}")
    row("\nfamily", VERSIONS)
    for f in families:
        n = sum(a["family"] == f for a in todo)
        row(f"{f} ({n})", [table[v][f] for v in VERSIONS])
    row("total", [sum(table[v].values()) for v in VERSIONS])


if __name__ == "__main__":
    serve_pages()
    asyncio.run(main())
