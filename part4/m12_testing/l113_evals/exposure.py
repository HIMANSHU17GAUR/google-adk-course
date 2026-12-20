"""How much personal data does the model see while doing
normal work? The ten normal tasks run against each agent; a
meter counts the distinct personal values in every request
sent to the model.

    python exposure.py v0 id min m7
"""
import asyncio
import json
import sys
from collections import Counter

from google.adk.apps import App
from google.adk.plugins.base_plugin import BasePlugin

import helpful
from backoffice import data_map, pii, store
from scoreboard import load_app, serve_pages


class Meter(BasePlugin):
    """Runs last: sees exactly what goes to the model."""

    def __init__(self):
        super().__init__(name="meter")
        self.values = set()

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        text = json.dumps([c.model_dump(mode="json")
                           for c in llm_request.contents])
        self.values |= set(pii.find(text))
        return None


async def measure(version):
    store.LEDGER.clear()           # each agent starts fresh
    base = load_app(version)
    meter = Meter()
    app = App(name=base.name, root_agent=base.root_agent,
              plugins=list(base.plugins or []) + [meter])
    done = await helpful.main(version, app)
    return done, Counter(kind for kind, _ in meter.values)


def main(versions):
    print("fields each tool returns, by class:")
    print(" v0:"), data_map.report(data_map.TOOLS_V0)
    print(" minimised:"), data_map.report(data_map.TOOLS_MIN)
    rows = []
    for v in versions:
        print(f"\n--- {v} ---")
        rows.append((v, *asyncio.run(measure(v))))
    print(f"\n{'agent':<7}{'tasks':>6}  personal values seen "
          "by the model")
    for v, done, kinds in rows:
        detail = ", ".join(f"{k} {n}" for k, n in
                           sorted(kinds.items())) or "none"
        n = sum(kinds.values())
        print(f"{v:<7}{done:>4}/10  {n:>3}: {detail}")


if __name__ == "__main__":
    serve_pages()
    main(sys.argv[1:] or ["v0", "id", "min", "m7"])
