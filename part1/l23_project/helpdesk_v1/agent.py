"""Version 1, with a bug (Lesson 23): transfer ping-pong."""
from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from .guards import block_card_numbers
from .tools import (create_ticket, lookup_order,
                    save_customer_name)

refund_agent = Agent(
    name="refund_agent",
    model="gemini-2.5-flash",
    description="Explains the refund policy and next steps.",
    instruction=(
        "Refund policy: full refund within 10 days of "
        "delivery if unused. Explain it in two sentences."
    ),
)

root_agent = Agent(
    name="helpdesk_v1",
    model="gemini-2.5-flash",
    description="Help desk of an online shop.",
    instruction=(
        "You are the help desk of an online shop.\n"
        "Customer name: {user:name?}. If unknown, ask for "
        "it once and save it with save_customer_name.\n"
        "- Use lookup_order for any order question.\n"
        "- If an order is delayed or broken, offer a ticket "
        "and call create_ticket.\n"
        "- Send refund questions to refund_agent.\n"
        "- Never invent order data. Max 3 sentences."
    ),
    tools=[lookup_order, save_customer_name,
           FunctionTool(create_ticket,
                        require_confirmation=True)],
    sub_agents=[refund_agent],
    before_model_callback=block_card_numbers,
)
