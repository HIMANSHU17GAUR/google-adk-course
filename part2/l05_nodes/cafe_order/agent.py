"""Five kinds of node in one small cafe workflow."""
from google.adk import Agent, Event, Workflow
from google.adk.tools import FunctionTool
from google.adk.workflow import node
from pydantic import BaseModel

MENU = {"samosa": 20, "tea": 15, "vada pav": 25}


class Order(BaseModel):
    item: str
    qty: int


take_order = Agent(                  # 1. an agent node
    name="take_order",
    model="gemini-3.1-flash-lite",
    instruction="Read the customer's order. Use the "
                "item names: samosa, tea or vada pav.",
    output_schema=Order,
)


def check_stock(item: str, qty: int) -> dict:  # 2. a tool
    """Checks the kitchen stock for an item."""
    stock = {"samosa": 10, "tea": 50, "vada pav": 0}
    ok = stock.get(item, 0) >= qty
    return {"item": item, "qty": qty, "ok": ok}


@node(name="bill")
def make_bill(node_input: dict):     # 3. a function node
    """Works out the bill."""
    if not node_input["ok"]:
        return f"Sorry, no {node_input['item']} left."
    total = MENU[node_input["item"]] * node_input["qty"]
    return f"{node_input['qty']} x {node_input['item']}"\
           f" = Rs {total}"


def stamp(node_input: str):
    return f"CAFE JUNCTION | {node_input}"


def show(node_input: str):
    return Event(message=node_input)


receipt = Workflow(                  # 4. a nested workflow
    name="receipt", edges=[("START", stamp, show)])

root_agent = Workflow(               # 5. the workflow itself
    name="cafe_order",
    edges=[("START", take_order,
            node(FunctionTool(check_stock), name="stock"),
            make_bill, receipt)],
)
