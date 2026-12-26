from google.adk.agents import Agent

PRICES = {"backpack": 49, "bottle": 12}


def get_price(product: str) -> dict:
    """Returns the price of one product, for example "backpack"."""
    return {"status": "success", "price_eur": PRICES[product]}


root_agent = Agent(
    name="wrong_tool",
    model="gemini-3.8-flash",
    description="An agent with a tool that breaks for unknown products.",
    instruction="You sell products. Look up every price with get_price. Answer in one short sentence.",
    tools=[get_price],
)
