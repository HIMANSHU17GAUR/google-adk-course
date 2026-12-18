"""A bank teller: the smallest useful agent, with one tool."""
from google.adk.agents import Agent

BALANCES = {"42": 12450, "7": 300}  # pretend bank data


def get_balance(account_id: str) -> dict:
    """Look up the current balance of a bank account.

    Args:
        account_id: The account number, for example "42".
    """
    if account_id not in BALANCES:
        return {"status": "error",
                "message": f"No account {account_id}."}
    return {"status": "ok", "account": account_id,
            "balance": BALANCES[account_id],
            "currency": "INR"}


root_agent = Agent(
    name="teller",
    model="gemini-3.5-flash",
    description="Answers bank balance questions.",
    instruction=(
        "You are a polite bank teller. "
        "Always use get_balance to look up a balance; "
        "never guess a number. "
        "If the account does not exist, say so. "
        "Answer in one or two short sentences."
    ),
    tools=[get_balance],
)
