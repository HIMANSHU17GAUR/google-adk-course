from google.adk.agents import Agent


def find_trains(start: str, goal: str) -> dict:
    """Returns the train connections between two cities."""
    return {"status": "success", "trains": [{"leaves": "08:10", "arrives": "12:05", "price_eur": 79}, {"leaves": "10:40", "arrives": "14:52", "price_eur": 49}]}


def find_hotels(city: str, max_price_eur: int) -> dict:
    """Returns the hotels in one city, up to a price per night."""
    hotels = [{"name": "Hotel Sample", "price_eur": 98}, {"name": "City Rooms", "price_eur": 72}]
    return {"status": "success", "hotels": [h for h in hotels if h["price_eur"] <= max_price_eur]}


train_agent = Agent(
    name="train_agent",
    model="gemini-3.8-flash",
    description="Finds train connections.",
    instruction="""Find trains with find_trains. Name the time and the price.
Use only the values of the tool.
If the user also needs a hotel, transfer to hotel_agent.
""",
    tools=[find_trains],
)
hotel_agent = Agent(
    name="hotel_agent",
    model="gemini-3.8-flash",
    description="Finds hotels.",
    instruction="""Find hotels with find_hotels. Use only the values of the tool.
If the user gives no price limit, use 120 euros.
If the user also needs a train and has none yet, transfer to train_agent.
""",
    tools=[find_hotels],
)
root_agent = Agent(
    name="travel_team",
    model="gemini-3.8-flash",
    description="Plans business trips.",
    instruction="""You plan business trips. You only pass the work on.

Trains always go to train_agent. Hotels always go to hotel_agent.
Never name a train, a hotel or a price from your own knowledge.
""",
    sub_agents=[train_agent, hotel_agent],
)
