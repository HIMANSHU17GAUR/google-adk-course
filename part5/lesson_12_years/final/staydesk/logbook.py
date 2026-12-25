"""One line of JSON for each event. A machine can search it."""

import json
import logging

from google.adk.plugins import BasePlugin

log = logging.getLogger("staydesk")


class AsJson(logging.Formatter):
    def format(self, record):
        line = {
            "severity": record.levelname,
            "message": record.getMessage(),
        }
        line.update(getattr(record, "facts", {}))
        if record.exc_info:
            line["error"] = record.exc_info[0].__name__
        return json.dumps(line)


def start():
    """All loggers write JSON, the web server's, too."""
    screen = logging.StreamHandler()
    screen.setFormatter(AsJson())
    logging.root.handlers = [screen]
    logging.root.setLevel(logging.INFO)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(name).handlers = []
        logging.getLogger(name).propagate = True
    logging.getLogger("google_adk").setLevel(logging.ERROR)


class Logbook(BasePlugin):
    """Who used how many tokens? Never the words of the guest."""

    def __init__(self):
        super().__init__(name="logbook")

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        used = llm_response.usage_metadata
        if used and not llm_response.partial:
            facts = {
                "chat": callback_context.session.id[:8],
                "agent": callback_context.agent_name,
                "tokens": used.total_token_count,
            }
            log.info("model call", extra={"facts": facts})
