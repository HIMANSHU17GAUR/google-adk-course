"""A call of eleven minutes. Before the end of the tenth minute, the server closes the line. What happens then?"""

import asyncio
import logging
import sys

from google.adk.agents.run_config import RunConfig
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, meanwhile, say

LONG = RunConfig(
    session_resumption=types.SessionResumptionConfig(),
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=16000, sliding_window=types.SlidingWindow(target_tokens=8000)),
)


class Line(logging.Handler):
    """Prints what ADK writes into its log about the line."""

    def __init__(self, phone: Phone):
        super().__init__()
        self.phone = phone

    def emit(self, record: logging.LogRecord):
        text = record.getMessage()
        if "go away" in text or "Establishing" in text:
            print(f"{self.phone.now:6.1f}  line        {text}")


async def main(name: str):
    phone = Phone(root_agent, config=LONG if name == "long" else RunConfig())
    logging.disable(logging.NOTSET)      # phone.py has switched off the log, and here we need it
    log = logging.getLogger("google_adk")
    log.setLevel(logging.INFO)
    log.addHandler(Line(phone))
    await phone.call(say("think"), meanwhile("gone", after=640))
    phone.save(f"long_call_{name}")
    print(f"The call ended after {phone.now / 60:.1f} minutes.")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
