"""A skill without files: our program builds it from a table. One page for each city, and always fresh."""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import Frontmatter, Resources, Skill
from google.adk.tools.skill_toolset import SkillDiscoveryMode, SkillToolset

from scripts.helper import ask, short

PARTNERS = {  # in real life, this comes from your database
    "vienna": [("Hotel Sonnenuhr", 165, "10 percent off with the word PAPER"), ("Pension Mira", 98, "no lift")],
    "zurich": [("Hotel Seeblick", 169, "quiet rooms to the garden")],
    "london": [("The Little Anchor", 159, "book before noon"), ("Inkwell House", 170, "breakfast from 6 in the morning")],
}

partner_hotels = Skill(
    frontmatter=Frontmatter(name="partner-hotels", description="Hotels with a special price for Paper Boat, city by "
                                                               "city. Use it when somebody needs a hotel."),
    instructions="Read the page of the city. Cities: " + ", ".join(PARTNERS) + ". Always say the price and the note.",
    resources=Resources(references={
        f"{city}.md": "\n".join(f"- {name}: {euros} euros a night, {note}" for name, euros, note in hotels)
        for city, hotels in PARTNERS.items()}),
)


async def main():
    for mode in (SkillDiscoveryMode.LAZY, SkillDiscoveryMode.EAGER):
        agent = Agent(name="desk", model="gemini-3.8-flash", instruction="Answer in one short sentence.",
                      tools=[SkillToolset(skills=[partner_hotels], discovery_mode=mode)])
        result = await ask(agent, "I need a cheap hotel in Vienna.")
        print(f"\n{mode.value}: {len(result.tokens)} requests, {sum(result.tokens):,} tokens")
        print("  ", ", ".join(short(call) for call in result.calls))
        print("  ", result.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
