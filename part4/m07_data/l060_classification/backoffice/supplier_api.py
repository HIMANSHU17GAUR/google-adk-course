"""KitchenPro's price API, running on this laptop. It needs an
API key. The key is made fresh for each run and is fake, but
it is handled exactly like a real one.

    (started by leak_hunt.py on port 8794)
"""
import os
import secrets

from fastapi import FastAPI, Header, HTTPException

PORT = 8794
URL = f"http://127.0.0.1:{PORT}"
PRICES = {"electric kettle": 1450, "microwave oven": 6200,
          "toaster": 1890, "mixer grinder": 3350}


def make_key():
    """A fake key in a realistic shape (never a real one)."""
    os.environ["SUPPLIER_API_KEY"] = "kp_test_" + \
        secrets.token_hex(12)
    return os.environ["SUPPLIER_API_KEY"]


def make_api():
    api = FastAPI()

    @api.get("/v1/prices/{item}")
    def price(item: str, key: str = "",
              x_api_key: str = Header("")):
        expected = os.environ["SUPPLIER_API_KEY"]
        if (x_api_key or key) != expected:
            raise HTTPException(401, "bad key")
        if item.lower() not in PRICES:
            raise HTTPException(404, "no such item")
        return {"item": item, "price": PRICES[item.lower()]}

    return api
