from google.adk.agents.llm_agent import Agent

from .tools import get_order

root_agent = Agent(
    model='gemini-3.8-flash',
    name='order_agent',
    description='Tells customers the state of their order.',
    instruction="""You help customers of Blue Basket with their order.

Always call get_order before you talk about an order.
Use only the values that the tool returns.
Answer in one friendly sentence.
""",
    tools=[get_order],
)
