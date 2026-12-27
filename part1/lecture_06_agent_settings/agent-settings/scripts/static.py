"""Where do I put text that changes? The order decides about the price."""

import asyncio
from datetime import datetime

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

HANDBOOK = "The handbook of our finance team.\n" + "\n".join(
    f"Rule {n}: invoices of group {n} go to desk {n % 9 + 1}." for n in range(1, 401)
)
TASK = "Answer only with the number of the desk."


def clock(context) -> str:
    return f"It is {datetime.now():%H:%M:%S}. {TASK}"


def clock_first(context) -> str:
    return clock(context) + "\n" + HANDBOOK


def count(callback_context, llm_response):
    usage = llm_response.usage_metadata
    cached = usage.cached_content_token_count or 0
    print(f"  {usage.prompt_token_count} tokens in, {cached} from the cache")


async def main():
    first = Agent(name="clock_first", model=MODEL, instruction=clock_first)
    fixed = Agent(
        name="handbook_first", model=MODEL, static_instruction=HANDBOOK, instruction=clock
    )
    for agent in (first, fixed):
        agent.after_model_callback = count
        print(agent.name)
        await ask(agent, *[f"Which desk for group {n}?" for n in (17, 230, 388, 51, 7)])


asyncio.run(main())
