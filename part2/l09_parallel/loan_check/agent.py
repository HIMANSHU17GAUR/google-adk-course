"""Three checks at the same time, then one decision."""
import asyncio
from typing import Literal

from google.adk import Agent, Event, Workflow
from google.adk.workflow import JoinNode
from pydantic import BaseModel


class Application(BaseModel):
    name: str
    monthly_income: int
    loan_amount: int


class Risk(BaseModel):
    level: Literal["low", "medium", "high"]
    reason: str


read_form = Agent(
    name="read_form",
    model="gemini-3.1-flash-lite",
    instruction="Read the loan application. Amounts are in "
                "rupees: 1 lakh = 100000.",
    output_schema=Application,
)


async def credit_check(node_input: Application):
    await asyncio.sleep(2)        # a slow credit bureau
    return {"score": 742}


async def income_check(node_input: Application):
    await asyncio.sleep(2)        # a slow payroll check
    emi = node_input.loan_amount // 120   # 10 years
    limit = node_input.monthly_income // 2
    return {"emi": emi, "ok": emi <= limit}


risk_check = Agent(
    name="risk_check",
    model="gemini-3.1-flash-lite",
    input_schema=Application,
    instruction="Judge the fraud risk of this loan "
                "application. Huge loans on small incomes "
                "are risky.",
    output_schema=Risk,
)

gather = JoinNode(name="gather")


def decide(node_input: dict):
    credit = node_input["credit_check"]
    income = node_input["income_check"]
    risk = node_input["risk_check"]
    ok = (credit["score"] >= 700 and income["ok"]
          and risk["level"] != "high")
    verdict = "Approved" if ok else "Sent to an officer"
    return Event(message=(
        f"{verdict}. Score {credit['score']}, EMI Rs "
        f"{income['emi']}, risk {risk['level']}."))


root_agent = Workflow(
    name="loan_check",
    edges=[("START", read_form,
            (credit_check, income_check, risk_check),
            gather, decide)],
)
