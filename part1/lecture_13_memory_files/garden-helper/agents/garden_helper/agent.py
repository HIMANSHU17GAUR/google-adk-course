"""The garden helper of Green Corner. It gives advice, and it knows its customers."""

from google.adk.agents import Agent

from .plants import find_plants

INSTRUCTION = """You are the garden helper of Green Corner, a small garden shop. Answer in one or two short sentences.
Only recommend plants that you find with the tool, one or two for each question, with the price in euros."""

root_agent = Agent(name="garden_helper", model="gemini-3.8-flash", instruction=INSTRUCTION, tools=[find_plants])
