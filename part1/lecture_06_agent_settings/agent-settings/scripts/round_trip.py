"""One question, one tool, six small functions: who works when?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask


def get_stock(product: str) -> dict:
    """Says how many pieces of a product are in the warehouse."""
    print("       ... the tool works")
    return {"product": product, "pieces": 14}


def before_agent(callback_context):
    print("1  before the agent: load facts, check the user")


def before_model(callback_context, llm_request):
    print(f"2  before the model: {len(llm_request.contents)} messages go out")


def after_model(callback_context, llm_response):
    parts = llm_response.content.parts if llm_response.content else []
    wish = [part.function_call.name for part in parts if part.function_call]
    print(f"3  after the model: {'it wants ' + wish[0] if wish else 'it has the answer'}")


def before_tool(tool, args, tool_context):
    print(f"4  before the tool: {tool.name} {args}")


def after_tool(tool, args, tool_context, tool_response):
    print(f"5  after the tool: {tool_response}")


def after_agent(callback_context):
    print("6  after the agent: clean up, count, write a log")


agent = Agent(
    name="stock_desk",
    model=MODEL,
    instruction="Answer in one short sentence. Use the tool for the stock.",
    tools=[get_stock],
    before_agent_callback=before_agent,
    before_model_callback=before_model,
    after_model_callback=after_model,
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
    after_agent_callback=after_agent,
)


async def main():
    answer, _ = await ask(agent, "How many desk lamps do we have?")
    print("Answer:", answer.strip())


asyncio.run(main())
