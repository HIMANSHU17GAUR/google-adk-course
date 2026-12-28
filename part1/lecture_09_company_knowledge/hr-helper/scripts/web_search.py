"""Google Search inside the model. We look at the answer, and at everything that comes with it."""

import asyncio

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search
from google.genai import types

from scripts import helper  # noqa: F401  (switches off the warnings)

agent = Agent(name="web", model="gemini-3.8-flash", tools=[google_search],
              instruction="You answer questions about public holidays. Max 40 words.")


async def main():
    question = "Which public holidays does Portugal have in April 2027?"
    print(question, "\n")
    runner = InMemoryRunner(agent=agent, app_name="web")
    session = await runner.session_service.create_session(app_name="web", user_id="u")
    async for event in runner.run_async(user_id="u", session_id=session.id,
                                        new_message=types.UserContent(question)):
        if not event.is_final_response():
            continue
        print(event.content.parts[-1].text.strip(), "\n")
        print("function calls that we see:", event.get_function_calls())
        proof = event.grounding_metadata
        print("searched for:", proof.web_search_queries)
        for number, chunk in enumerate(proof.grounding_chunks):
            print(f"  source {number}: {chunk.web.title}")
        for support in proof.grounding_supports:
            print(f"  {support.segment.text[:70]!r} <- sources {support.grounding_chunk_indices}")
        print("html that we must show:", len(proof.search_entry_point.rendered_content), "letters")


asyncio.run(main())
