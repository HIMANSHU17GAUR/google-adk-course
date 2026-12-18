"""Part 1 project: a small but complete help desk agent."""
from google.adk.agents import Agent
from google.adk.tools import AgentTool, FunctionTool

from .guards import block_card_numbers
from .tools import (create_ticket, lookup_order,
                    save_customer_name)

refund_agent = Agent(
    name="refund_agent",
    model="gemini-3.5-flash",
    description="Explains the refund policy and next steps.",
    instruction=(
        "Refund policy: full refund within 10 days of "
        "delivery if unused. Explain it in two sentences."
    ),
    before_model_callback=block_card_numbers,
)

root_agent = Agent(
    name="helpdesk",
    model="gemini-3.5-flash",
    description="Help desk of an online shop.",
    instruction=(
        "You are the help desk of an online shop.\n"
        "Customer name: {user:name?}. If unknown, ask for "
        "it once and save it with save_customer_name.\n"
        "- Use lookup_order for any order question.\n"
        "- If an order is delayed or broken, offer a ticket "
        "and call create_ticket.\n"
        "- For refund questions, ask refund_agent.\n"
        "- Never invent order data. Max 3 sentences."
    ),
    tools=[lookup_order, save_customer_name,
           AgentTool(refund_agent),
           FunctionTool(create_ticket,
                        require_confirmation=True)],
    before_model_callback=block_card_numbers,
)
