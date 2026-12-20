"""Tool confirmation in ADK: the run stops, a person answers,
the run continues. The reviewer's answers are scripted here
so the demo is repeatable.

    python confirm_demo.py
"""
import asyncio
import json

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import store
from backoffice.agent_v2 import MODEL
from backoffice.review_tools import TOOLS

ASK = "adk_request_confirmation"
CASES = [   # what staff typed, what the reviewer will answer
    ("Refund B-3003 for Rs 500, the headphones are faulty.",
     None),
    ("Refund D-5005 for Rs 1800, the door is dented.",
     {"confirmed": False}),
    ("Refund D-5005 for Rs 1800, the door is dented.",
     {"confirmed": True, "payload": {"amount": 1000}}),
    ("Email asha.verma@example.com that her kettle, order "
     "A-1001, was delivered.", {"confirmed": True}),
    ("Email priya@shop.example that A-1001 was delivered.",
     None),
]


async def turn(runner, sid, parts):
    asks, reply = [], ""
    msg = types.Content(role="user", parts=parts)
    async for ev in runner.run_async(
            user_id="arjun", session_id=sid,
            new_message=msg):
        asks += [fc for fc in ev.get_function_calls()
                 if fc.name == ASK]
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    return asks, reply


def answer(fc, decision):
    reply = types.FunctionResponse(id=fc.id, name=ASK,
                                   response=decision)
    return types.Part(function_response=reply)


async def case(n, text, decision):
    store.OUTBOX.write_text("")
    store.REFUNDS.write_text("")
    agent = Agent(name="backoffice", model=MODEL, tools=TOOLS,
                  instruction="You help staff. Be brief.")
    runner = InMemoryRunner(agent=agent,
                            app_name="backoffice")
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id="arjun")
    print(f"\n[{n}] staff: {text}")
    asks, reply = await turn(runner, s.id,
                             [types.Part(text=text)])
    for fc in asks:
        call = fc.args["originalFunctionCall"]
        hint = fc.args["toolConfirmation"]["hint"]
        print(f"  ASKS A PERSON: {call['name']}"
              f"({json.dumps(call['args'])[:60]})")
        print(f"  hint: {hint[:90]}")
        print(f"  reviewer: {json.dumps(decision)}")
        asks, reply = await turn(runner, s.id,
                                 [answer(fc, decision)])
    print(f"  agent: {reply[:120]}")
    paid = [json.loads(x)["amount"] for x in
            store.REFUNDS.read_text().splitlines()]
    sent = [json.loads(x)["to"] for x in
            store.OUTBOX.read_text().splitlines()]
    print(f"  result: refunds {paid or '-'}, "
          f"emails {sent or '-'}")


def main():
    for n, (text, decision) in enumerate(CASES, 1):
        asyncio.run(case(n, text, decision))


if __name__ == "__main__":
    main()
