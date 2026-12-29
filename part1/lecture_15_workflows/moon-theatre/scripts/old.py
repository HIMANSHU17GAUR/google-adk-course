"""The three old classes. What does ADK 2 say about them?"""

import warnings

from google.adk.agents import Agent, LoopAgent, ParallelAgent, SequentialAgent


def helper(name: str) -> Agent:
    return Agent(name=name, model="gemini-3.5-flash-lite", output_key=f"{name}_result")     # each one has its own key


for old in (SequentialAgent, ParallelAgent, LoopAgent):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        old(name="old", sub_agents=[helper("light"), helper("coats")])
    print(f"\n{old.__name__}")
    for warning in seen:
        if "deprecated" in str(warning.message):
            print("  ", warning.message)
