"""input_schema: the form for the question, when an agent is used as a tool."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Transfer(BaseModel):
    supplier: str
    amount: float = Field(gt=0, description="In EUR, with VAT")
    text: str = Field(max_length=40, description="What the supplier reads")


writer = Agent(
    name="transfer_writer",
    model=MODEL,
    description="Writes the order for a bank transfer.",
    instruction="Write the transfer in one line: supplier | amount EUR | text",
    input_schema=Transfer,
)
desk = Agent(
    name="payment_desk",
    model=MODEL,
    instruction="Use transfer_writer for each payment, and show its line.",
    tools=[AgentTool(agent=writer)],
)


async def main():
    answer, session = await ask(desk, "Pay Blue Paper 327 euros 25 for invoice BP-3310.")
    for event in session.events:
        for call in event.get_function_calls():
            print("question to the tool:", call.args)
    print("answer:", answer.strip())


asyncio.run(main())
