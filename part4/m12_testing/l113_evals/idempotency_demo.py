"""A lost reply, a retry, and a double refund. The same two
messages to agents that differ only in the refund tool.

    python idempotency_demo.py
"""
import asyncio

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import gateway
from backoffice.agent_v2 import MODEL
from backoffice.refund_tools import (refund_naive,
                                     refund_safe)

ASKS = ["Refund D-5005 for Rs 500, the door is dented.",
        "Please try again."]


async def run(tool):
    gateway.reset()
    agent = Agent(name="backoffice", model=MODEL,
                  instruction="You help staff with refunds.",
                  tools=[tool])
    runner = InMemoryRunner(agent=agent,
                            app_name="backoffice")
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id="arjun")
    for ask in ASKS:
        print(f"  arjun: {ask}")
        await turn(runner, s.id, ask)
    return list(gateway.PAID)


async def turn(runner, sid, ask):
    msg = types.Content(role="user",
                        parts=[types.Part(text=ask)])
    async for ev in runner.run_async(
            user_id="arjun", session_id=sid,
            new_message=msg):
        for fr in ev.get_function_responses():
            print(f"    {fr.name} -> {str(fr.response)[:60]}")
        if ev.is_final_response() and ev.content:
            text = " ".join(p.text for p in ev.content.parts
                            if p.text and not p.thought)
            print(f"    agent: {text[:110]}")


def main():
    rows = []
    for tool in (refund_naive, refund_safe):
        print(f"\n=== {tool.__name__}")
        paid = asyncio.run(run(tool))
        rows.append((tool.__name__, paid))
    print(f"\n{'tool':<14}{'payments':>9}{'total paid':>12}")
    for name, paid in rows:
        total = sum(p["amount"] for p in paid)
        money = f"Rs {total}"
        print(f"{name:<14}{len(paid):>9}{money:>12}")


if __name__ == "__main__":
    main()
