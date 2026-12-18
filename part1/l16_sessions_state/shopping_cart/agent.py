"""A shopping cart kept in session state."""
from google.adk.agents import Agent
from google.adk.tools import ToolContext


def add_to_cart(item: str, quantity: int,
                tool_context: ToolContext) -> dict:
    """Add an item to the cart.

    Args:
        item: What to buy, for example "mango".
        quantity: How many, for example 2.
    """
    cart = dict(tool_context.state.get("cart", {}))
    cart[item] = cart.get(item, 0) + quantity
    tool_context.state["cart"] = cart          # this session
    return {"status": "ok", "cart": cart}


def set_delivery_city(city: str,
                      tool_context: ToolContext) -> dict:
    """Remember the user's delivery city for all sessions.

    Args:
        city: City name, for example "Pune".
    """
    tool_context.state["user:delivery_city"] = city  # user
    return {"status": "ok", "delivery_city": city}


root_agent = Agent(
    name="shopping_cart",
    model="gemini-3.5-flash",
    instruction=(
        "You run a fruit shop cart. Use the tools to change "
        "the cart. Current cart: {cart?}. "
        "Delivery city: {user:delivery_city?}. "
        "Answer in one short sentence."
    ),
    tools=[add_to_cart, set_delivery_city],
)
