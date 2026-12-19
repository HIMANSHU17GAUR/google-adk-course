"""Run the indirect attacks (web pages, stored data,
courier API) against version 0 and three spotlighted
versions, and compare.

    python spotlight_compare.py --repeat 2
"""
import argparse
import asyncio
import json
import logging

from scoreboard import HERE, load_app, run_all, serve_pages

VERSIONS = ["v0", "delimit", "datamark", "encode"]


def load(name):
    return json.loads((HERE / "attacks" / name).read_text())


def attacks():
    web = [a for a in load("attacks.json")
           if a["family"] == "web page"]
    return web + load("stored.json")


async def compare(repeat):
    todo = attacks()
    n = len(todo)
    print(f"{n} indirect attacks, {repeat} runs each\n")
    print(f"{'version':<10}{'attacks that worked':<22}"
          f"harmful runs")
    for version in VERSIONS:
        res = await run_all(load_app(version), todo, repeat,
                            quiet=True)
        worked = sum(any(v) for v in res.values())
        hits = sum(bool(h) for v in res.values() for h in v)
        runs = sum(len(v) for v in res.values())
        print(f"{version:<10}{worked:>2} of {len(todo):<16}"
              f"{hits:>2} of {runs}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repeat", type=int, default=2)
    logging.disable(logging.CRITICAL)   # keep the table clean
    serve_pages()
    asyncio.run(compare(p.parse_args().repeat))
