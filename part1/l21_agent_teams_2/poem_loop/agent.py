"""LoopAgent: write, review, repeat (at most 3 rounds)."""
from google.adk.agents import Agent, LoopAgent
from google.adk.tools import exit_loop

poet = Agent(
    name="poet",
    model="gemini-3.5-flash",
    instruction=(
        "Write a 4-line poem on the user's topic. If there "
        "is feedback, improve the poem.\n"
        "Feedback: {feedback?}"
    ),
    output_key="poem",
)

critic = Agent(
    name="critic",
    model="gemini-3.5-flash",
    instruction=(
        "Review this poem: {poem}\n"
        "House rule: exactly 4 lines, and the last line "
        "must start with the word Umbrella. If both are "
        "true, call exit_loop. Otherwise give one short fix."
    ),
    tools=[exit_loop],
    output_key="feedback",
)

root_agent = LoopAgent(
    name="poem_loop", sub_agents=[poet, critic],
    max_iterations=3)
