"""Which model does an agent use, when nobody says it?"""

from google.adk.agents import Agent


def show(agent: Agent):
    print(f"{agent.name:10} written: {agent.model or '-':18} used: {agent.canonical_model.model}")


alone = Agent(name="alone")
helper = Agent(name="helper")
strong = Agent(name="strong", model="gemini-4-carbon")
boss = Agent(name="boss", model="gemini-3.8-flash", sub_agents=[helper, strong])

for agent in (alone, boss, helper, strong):
    show(agent)

print("--- one new default for all")
Agent.set_default_model("gemini-3.8-flash")
show(alone)
show(strong)
