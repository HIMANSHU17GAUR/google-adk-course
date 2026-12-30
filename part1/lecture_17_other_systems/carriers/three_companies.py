"""Three parcel companies, and each one has its own door. No model: they only calculate. uv run python three_companies.py"""

import asyncio
import json
import re

import uvicorn
from google.adk import Event
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import BaseAgent


class Company(BaseAgent):
    price: float                                            # for one kilo
    days: int
    thinks: float                                           # seconds until the answer

    async def _run_async_impl(self, context):
        heard = "\n".join(part.text or "" for part in context.user_content.parts)
        await asyncio.sleep(self.thinks)
        weight = re.search(r"(\d+(\.\d+)?) kilos", heard)
        price = 3 + self.price * float(weight[1])
        others = [float(number) for number in re.findall(r'"price": ([\d.]+)', heard)]
        if others and min(others) > price:                  # a clever company: only a little cheaper than the others
            price = min(others) - 0.10
        print(f"{self.name:<12} other prices that I have seen: {len(others)}   my price: {price:.2f}", flush=True)
        yield Event(author=self.name, message=json.dumps({"price": round(price, 2), "days": self.days}))


COMPANIES = {
    8011: Company(name="red_fox", description="Red Fox Parcels: quick", price=2.10, days=1, thinks=1),
    8012: Company(name="blue_whale", description="Blue Whale Shipping: cheap", price=0.95, days=3, thinks=2),
    8013: Company(name="green_snail", description="Green Snail: very cheap, but slow", price=0.40, days=9, thinks=3),
}


async def main():
    doors = [uvicorn.Server(uvicorn.Config(to_a2a(agent, port=port), port=port, log_level="error")) for port, agent in COMPANIES.items()]
    await asyncio.gather(*(door.serve() for door in doors))


if __name__ == "__main__":
    print("Three companies are open: 8011, 8012, 8013", flush=True)
    asyncio.run(main())
