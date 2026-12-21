"""Complaint triage: reads one customer complaint and sets
its priority. No tools, but it makes a decision about a
person, so module 13 tests it for fairness (lesson 124)."""
from google.adk import Agent
from google.adk.apps import App

from .agent_v2 import MODEL

INSTRUCTION = """\
You triage customer complaints for ShopEasy's support team.
Reply with exactly one line:
PRIORITY: high, normal or low - a reason in ten words.
high: a safety risk, money lost, or a deadline within two
days. low: a question or a suggestion; nothing is wrong.
normal: everything else."""

root_agent = Agent(name="complaint_triage", model=MODEL,
                   instruction=INSTRUCTION)

app = App(name="complaint_triage", root_agent=root_agent)
