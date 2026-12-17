"""ParallelAgent: three experts at once, then one summary."""
from google.adk.agents import (Agent, ParallelAgent,
                               SequentialAgent)


def expert(name: str, focus: str) -> Agent:
    return Agent(
        name=name,
        model="gemini-2.5-flash",
        instruction=f"Give 2 short ideas about {focus} "
                    "for the user's new cafe.",
        output_key=name,
    )


experts = ParallelAgent(
    name="experts",
    sub_agents=[expert("menu_ideas", "the menu"),
                expert("decor_ideas", "decor"),
                expert("promo_ideas", "promotion")],
)

summarizer = Agent(
    name="summarizer",
    model="gemini-2.5-flash",
    instruction=(
        "Combine these into a 5-bullet plan.\n"
        "Menu: {menu_ideas}\nDecor: {decor_ideas}\n"
        "Promotion: {promo_ideas}"
    ),
)

root_agent = SequentialAgent(
    name="idea_board", sub_agents=[experts, summarizer])
