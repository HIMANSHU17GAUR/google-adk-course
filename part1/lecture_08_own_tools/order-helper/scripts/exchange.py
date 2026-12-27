"""A real call to the internet: the exchange rates of the European Central Bank."""

import asyncio
import os
from typing import Literal

import httpx
from google.adk.agents import Agent

from scripts.helper import ask


class Rates:
    """Our own small class. It keeps the address, the key and the time limit."""

    def __init__(self, address: str, limit: float = 5):
        key = os.environ.get("RATES_KEY", "")           # from .env, never from the model
        self.client = httpx.AsyncClient(base_url=address, timeout=limit,
                                        headers={"Authorization": f"Bearer {key}"} if key else {})

    async def convert_price(self, euros: float, currency: Literal["INR", "GBP", "USD"]) -> dict:
        """Converts a price of our shop from euros into another currency, with the newest rate.

        Args:
            euros: The price in euros, for example 129.
            currency: The currency that the customer wants to see.
        """
        try:
            answer = await self.client.get(f"/v2/rate/EUR/{currency}", params={"providers": "ECB"})
            answer.raise_for_status()
        except httpx.HTTPError as error:
            print("  for us, not for the model:", type(error).__name__)
            return {"problem": "The exchange rates are not available at the moment.",
                    "help": "Give the price in euros, and say that the bank decides the final rate."}
        data = answer.json()
        return {"price": f"{euros * data['rate']:,.2f} {currency}", "rate_of": data["date"]}


async def main():
    for address in ("https://api.frankfurter.dev", "https://rates.example.invalid"):
        rates = Rates(address)
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[rates.convert_price],
                      instruction="You help customers. The rain jacket costs 129 EUR. Max 25 words.")
        result = await ask(agent, "How much is the rain jacket in Indian rupees?", show=True)
        print("Shop:", result.text.strip(), "\n")


asyncio.run(main())
