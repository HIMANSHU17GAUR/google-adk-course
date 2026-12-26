"""The exchange rate again, but every rate is saved for ten minutes."""
import time

SAVED = {}


def get_exchange_rate(currency: str) -> dict:
    """Returns how much one euro is worth in another currency.

    Args:
        currency: The code of the currency, for example "USD".
    """
    if currency in SAVED and time.time() - SAVED[currency]["time"] < 600:
        return SAVED[currency]["result"]
    time.sleep(3)  # an old, slow system
    rates = {"USD": 1.17, "GBP": 0.87, "INR": 104.20}
    if currency not in rates:
        return {"status": "error", "message": f"No rate for {currency}."}
    result = {"status": "success", "currency": currency, "rate": rates[currency]}
    SAVED[currency] = {"time": time.time(), "result": result}
    return result
