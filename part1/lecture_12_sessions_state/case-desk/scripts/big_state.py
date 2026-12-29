"""The number of the order, or the whole drawer? State that stands in the instruction is paid again and again."""

import asyncio

from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import find_order
from scripts.helper import APP, Chat

DRAWER = [{"order": 3000 + n, "customer": "ana", "item": f"tent peg number {n}, steel, 18 cm", "euros": 1.9 + n,
           "status": "delivered on 3 November, left with the neighbor"} for n in range(150)]
QUESTIONS = ("Hello, I am Ana.", "Where is order 1042?", "What did it cost?", "Thank you!")


async def main():
    for title, state, note in (("the whole drawer", {"orders": DRAWER}, "The orders of this customer: {orders}"),
                               ("only the number", {"order": 1042}, "The order of this conversation: {order}")):
        sessions = InMemorySessionService()
        number = (await sessions.create_session(app_name=APP, user_id="ana", state=state)).id
        agent = Agent(name="desk", model="gemini-3.8-flash", tools=[find_order],
                      instruction=f"You are the case desk of Blue Tent. Answer in one short sentence. {note}")
        chat, tokens = Chat(agent, sessions, session_id=number), []
        for question in QUESTIONS:
            tokens += (await chat.say(question)).tokens
        print(f"{title:<18} {len(tokens)} requests {sum(tokens):>8,} tokens   each one: {tokens}")


if __name__ == "__main__":
    asyncio.run(main())
