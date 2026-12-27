"""One invoice, one form: uv run python -m scripts.one 03"""

import asyncio
import json
import sys
from pathlib import Path

from agents.invoice_agent.agent import root_agent
from scripts.helper import ask

text = next(Path("data/invoices").glob(f"{sys.argv[1]}*")).read_text()
answer, session = asyncio.run(ask(root_agent, text))
print("The answer is a", type(answer).__name__)
form = session.state["invoice"]
print("In the state, there is a", type(form).__name__)
print(json.dumps(form, indent=2, default=str, ensure_ascii=False))
