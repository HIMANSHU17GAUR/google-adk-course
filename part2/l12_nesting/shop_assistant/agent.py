"""A chat agent that calls a whole workflow as a tool."""
from google.adk import Agent, Workflow
from pydantic import BaseModel, Field

ORDERS = {"A-1001": ("delivered", 0),
          "A-1002": ("packed", 3)}


class TrackArgs(BaseModel):
    order_id: str = Field(description="Like A-1002")


def find(node_input: TrackArgs):
    oid = node_input.order_id
    status, days = ORDERS.get(oid, ("unknown", -1))
    return {"order_id": oid, "status": status, "days": days}


def promise(node_input: dict):
    if node_input["status"] == "unknown":
        return {"answer": "No such order."}
    days = node_input["days"]
    when = "delivered" if days == 0 else f"in {days} days"
    return {"answer": f"{node_input['order_id']}: "
                      f"{node_input['status']}, {when}."}


track_order = Workflow(
    name="track_order",
    description="Finds an order and says when it arrives.",
    input_schema=TrackArgs,
    edges=[("START", find, promise)],
)

root_agent = Agent(
    name="shop_assistant",
    model="gemini-3.5-flash",
    instruction="You help shop customers. For order "
                "questions, call track_order. Be brief.",
    tools=[track_order],
)
