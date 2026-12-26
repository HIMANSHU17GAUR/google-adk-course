"""Tools of the bank assistant. All data is invented."""
import time

from google.adk.tools import ToolContext

ACCOUNTS = {
    "24": {"owner": "Mira Sample", "balance": 180.50},
    "42": {"owner": "Tom Example", "balance": 5320.00},
}

CARDS = {
    "42": {"limit": 2000.00, "used": 1450.00},
}


def get_balance(account: str, tool_context: ToolContext) -> dict:
    """Returns the balance of one bank account.

    Args:
        account: The number of the account, for example "42".
    """
    if tool_context.state.get("role") == "trainee":
        return {"status": "error", "message": "Trainees may not see a balance."}
    found = ACCOUNTS.get(account)
    if not found:
        return {"status": "error", "message": f"There is no account {account}."}
    tool_context.state["last_account"] = account
    return {"status": "success", "account": account, "balance": found["balance"], "currency": "EUR"}


def get_exchange_rate(currency: str) -> dict:
    """Returns how much one euro is worth in another currency.

    Args:
        currency: The code of the currency, for example "USD".
    """
    time.sleep(3)  # an old, slow system
    rates = {"USD": 1.17, "GBP": 0.87, "INR": 104.20}
    if currency not in rates:
        return {"status": "error", "message": f"No rate for {currency}."}
    return {"status": "success", "currency": currency, "rate": rates[currency]}


def get_card_limit(account: str) -> dict:
    """Returns the monthly limit of the credit card, and how much of it is still free.

    Args:
        account: The number of the account, for example "42".
    """
    card = CARDS.get(account)
    if not card:
        return {"status": "error", "message": f"Account {account} has no credit card."}
    free = card["limit"] - card["used"]
    return {"status": "success", "limit": card["limit"], "used": card["used"], "free": free, "currency": "EUR"}
