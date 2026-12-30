"""Logs, three ways: python -m scripts.logs quiet|info|debug|plugin|json "..." """

import asyncio
import json
import logging
import sys

from google.adk.plugins import LoggingPlugin

from scripts.ask import ask, runner

way, question = sys.argv[1], sys.argv[2]


class OneLine(logging.Formatter):
    """A computer reads our logs, too. So each line is a small piece of JSON."""

    def format(self, record):
        line = {
            "severity": record.levelname,
            "time": self.formatTime(record),
            "logger": record.name,
            "message": record.getMessage()[:150],
        }
        return json.dumps(line)


logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", force=True)
adk = logging.getLogger("google_adk")
adk.setLevel({"info": logging.INFO, "json": logging.INFO, "debug": logging.DEBUG}.get(way, logging.WARNING))
if way == "json":
    logging.getLogger().handlers[0].setFormatter(OneLine())
print(asyncio.run(ask(question, run=runner(*([LoggingPlugin()] if way == "plugin" else [])))))
