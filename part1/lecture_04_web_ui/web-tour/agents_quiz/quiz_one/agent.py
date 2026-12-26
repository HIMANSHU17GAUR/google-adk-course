from google.adk.agents import Agent

STOCK = [
    {"product": "blue backpack", "stock": 0},
    {"product": "black backpack", "stock": 14},
]


def get_stock(product: str) -> dict:
    """Returns how many pieces of a product are in the shop, for example "blue backpack"."""
    words = product.lower().split()
    found = [row for row in STOCK if words[-1] in row["product"]]
    return {"status": "success", "stock": found[-1]["stock"]}


root_agent = Agent(
    name="quiz_one",
    model="gemini-3.8-flash",
    description="Knows how many products are in the shop.",
    instruction="You help the team of a shop. Use get_stock. Answer in one short sentence.",
    tools=[get_stock],
)
