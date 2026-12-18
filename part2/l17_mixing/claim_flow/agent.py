"""Graph + a task-mode agent + a dynamic node, together."""
import asyncio

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import DEFAULT_ROUTE, node
from pydantic import BaseModel


class Claim(BaseModel):
    policy_id: str
    item: str
    amount: int


def intake(node_input: str):         # keep the first message
    return Event(output=node_input,
                 state={"first_message": node_input})


collect = Agent(                     # task mode: may ask
    name="collect",
    model="gemini-3.5-flash",
    mode="task",
    instruction="Collect an insurance claim: policy id "
                "(like P-123), the damaged item (for example "
                "'phone screen'), and the repair amount in "
                "rupees. The customer first wrote: "
                "{first_message}. Ask only for what is "
                "missing, in one short question.",
    output_schema=Claim,
)


async def policy_ok(node_input: dict):
    await asyncio.sleep(1)              # a policy system
    return node_input["policy_id"].startswith("P-")


async def fraud_score(node_input: dict):
    await asyncio.sleep(1)              # a fraud service
    return 0.9 if node_input["amount"] > 50000 else 0.1


@node(rerun_on_resume=True)          # dynamic: code decides
async def assess(ctx: Context, node_input: Claim):
    claim = node_input.model_dump()
    ok, fraud = await asyncio.gather(
        ctx.run_node(policy_ok, claim, use_sub_branch=True),
        ctx.run_node(fraud_score, claim, use_sub_branch=True))
    if not ok:
        route = "reject"
    elif fraud > 0.5 or claim["amount"] > 20000:
        route = "review"
    else:
        route = "pay"
    return Event(output=claim, route=route)


def pay(node_input: dict):
    amount = node_input["amount"]
    return Event(message=f"Approved: Rs {amount} will be "
                         "paid in 2 days.")


def review(node_input: dict):
    return Event(message="Sent to a claims officer.")


def reject(node_input: dict):
    return Event(message="Policy not found. Claim rejected.")


root_agent = Workflow(
    name="claim_flow",
    edges=[("START", intake, collect, assess),
           (assess, {"pay": pay, "review": review,
                     DEFAULT_ROUTE: reject})],
)
