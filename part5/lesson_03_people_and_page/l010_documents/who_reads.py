"""What does each model get to read? A stand-in model, no cost."""

import asyncio
import json
import logging
import os

os.environ["STAYDESK_DB"] = "try.db"
logging.getLogger("google_adk").setLevel(logging.ERROR)

from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402
from google.genai import types  # noqa: E402
from open_library import open_library  # noqa: E402
from staydesk import answering as step  # noqa: E402
from staydesk.agent import root_agent  # noqa: E402

THREE = ["seaview/pets", "seaview/children", "seaview/pool"]
SEEN = []


def by_hand(question, hotel, best=3):
    db = open_library()
    return {k: db.execute("SELECT text FROM pieces WHERE key = ?",
                          (k,)).fetchone()[0] for k in THREE}


step.find = by_hand


class StandIn(BaseLlm):
    who: str

    async def generate_content_async(self, llm_request, stream=False):
        parts = [p for c in llm_request.contents for p in c.parts]
        text = json.dumps([p.model_dump(exclude_none=True, mode="json")
                           for p in parts])
        SEEN.append((self.who, len(parts), text))
        if self.who == "reader":
            out = types.Part(text=json.dumps({
                "found": True, "source": "seaview/pets",
                "answer": "Yes, up to 10 kg, for Rs 800 a night."}))
        elif any(p.function_response for p in parts[-1:]):
            out = types.Part(text="Yes, she is welcome.")
        else:
            out = types.Part(function_call=types.FunctionCall(
                name="answering", args={
                    "hotel": "seaview", "question": "Can I bring my dog?"}))
        yield LlmResponse(content=types.Content(role="model", parts=[out]))


root_agent.model = StandIn(model="stand-in", who="front_desk")
step.reader.model = StandIn(model="stand-in", who="reader")
for n in step.answering.graph.nodes:
    if n.name == "reader":
        n.model = StandIn(model="stand-in", who="reader")


async def main():
    runner = InMemoryRunner(agent=root_agent, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest")
    for line in ("I am Asha. Can I bring my dog to Seaview?",):
        async for event in runner.run_async(
                user_id="guest", session_id=chat.id,
                new_message=types.Content(
                    role="user", parts=[types.Part(text=line)])):
            pass
    print(f"{'who reads':<13}{'the name Asha':<16}the pool rules")
    for who, n, text in SEEN:
        print(f"{who:<13}{'yes' if 'Asha' in text else 'no':<16}"
              f"{'yes' if 'lifeguard' in text else 'no'}")


asyncio.run(main())
