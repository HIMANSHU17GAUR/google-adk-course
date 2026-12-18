"""State with scopes, a schema, and an artifact."""
from google.adk import Context, Event, Workflow
from google.genai import types
from pydantic import BaseModel


class CartState(BaseModel):       # the keys we allow
    items: list[str] = []
    total: int = 0


PRICES = {"pen": 10, "notebook": 60, "bag": 450}


def add_items(node_input: str, ctx: Context):
    items = [w.strip() for w in node_input.split(",")]
    total = sum(PRICES.get(i, 0) for i in items)
    ctx.state["user:last_order"] = items   # every session
    ctx.state["temp:note"] = "draft"       # this run only
    return Event(state={"items": items, "total": total})


async def invoice(items: list[str], total: int,
                  ctx: Context):        # filled from state
    lines = "\n".join(f"- {i}" for i in items)
    text = f"INVOICE\n{lines}\nTotal: Rs {total}"
    part = types.Part(text=text)        # big data: artifact
    version = await ctx.save_artifact("invoice.txt", part)
    return Event(message=f"Saved invoice.txt v{version}"
                         f" (Rs {total})")


root_agent = Workflow(
    name="cart_flow",
    state_schema=CartState,
    edges=[("START", add_items, invoice)],
)
