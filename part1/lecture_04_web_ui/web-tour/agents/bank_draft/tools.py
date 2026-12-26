"""Tools of the first try. All data is invented."""

BALANCES = {"24": 180.50, "42": 5320.00}


def get_balance(account: str) -> dict:
    """Returns the balance of one bank account.

    Args:
        account: The number of the account, for example "42".
    """
    if account not in BALANCES:
        return {"status": "error", "message": f"There is no account {account}."}
    return {"status": "success", "account": account, "balance": BALANCES[account], "currency": "EUR"}
