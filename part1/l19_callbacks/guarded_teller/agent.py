"""Callbacks: guard input, check tools, keep an audit log."""
import re

from google.adk.agents import Agent
from google.adk.models import LlmResponse
from google.genai import types

BALANCES = {"42": 12450, "7": 300}
CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")


def get_balance(account_id: str) -> dict:
    """Look up the balance of an account.

    Args:
        account_id: The account number, for example "42".
    """
    if account_id not in BALANCES:
        return {"status": "error",
                "message": "No such account."}
    return {"status": "ok", "balance": BALANCES[account_id],
            "currency": "INR"}


def block_card_numbers(callback_context, llm_request):
    """Before the model: stop messages with a card number."""
    contents = llm_request.contents
    parts = (contents[-1].parts or []) if contents else []
    text = " ".join(p.text or "" for p in parts)
    if CARD.search(text):
        print("[guard] blocked a message with a card number")
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text=(
                "For your safety, never share card numbers "
                "here. How else can I help?"))]))
    return None  # None means: carry on as normal


def check_account_id(tool, args, tool_context):
    """Before a tool: reject bad arguments, skip the tool."""
    acc = str(args.get("account_id", ""))
    if not acc.isdigit():
        print(f"[guard] rejected account id {acc!r}")
        return {"status": "error",
                "message": "Account ids are digits only."}
    return None


def audit(tool, args, tool_context, tool_response):
    """After a tool: write an audit line."""
    print(f"[audit] {tool.name}({args}) -> "
          f"{tool_response.get('status')}")
    return None


root_agent = Agent(
    name="guarded_teller",
    model="gemini-3.5-flash",
    instruction=(
        "You are a bank teller. Use get_balance. "
        "Answer in one short sentence."
    ),
    tools=[get_balance],
    before_model_callback=block_card_numbers,
    before_tool_callback=check_account_id,
    after_tool_callback=audit,
)
