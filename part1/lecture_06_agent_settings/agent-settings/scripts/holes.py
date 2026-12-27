"""Lets the hole checker read an instruction: uv run python -m scripts.holes prompts/1_weak.md"""

import asyncio
import sys
from pathlib import Path

from agents.hole_checker.agent import Report, root_agent
from scripts.helper import ask

answer, _ = asyncio.run(ask(root_agent, Path(sys.argv[1]).read_text()))
report = Report.model_validate_json(answer)
print("GOOD  ", " | ".join(report.good) or "-")
print("FIGHTS", " | ".join(report.fights) or "-")
for hole in report.holes:
    print(f"HOLE   {hole.part}: {hole.problem}\n       -> {hole.question}")
