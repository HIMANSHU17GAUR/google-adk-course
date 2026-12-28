"""Google Maps inside the model. For questions about places."""

import asyncio

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_maps_grounding
from google.genai import types

from scripts import helper  # noqa: F401

NEAR = types.ToolConfig(retrieval_config=types.RetrievalConfig(
    lat_lng=types.LatLng(latitude=38.7139, longitude=-9.1394)))        # the square Rossio in Lisbon

agent = Agent(name="places", model="gemini-3.8-flash", tools=[google_maps_grounding],
              instruction="You help the staff of a bakery with places near their shop. Max 45 words.",
              generate_content_config=types.GenerateContentConfig(tool_config=NEAR))


async def main():
    question = "I cut my finger, and today is Sunday. Which pharmacy near me is open?"
    print(question, "\n")
    runner = InMemoryRunner(agent=agent, app_name="web")
    session = await runner.session_service.create_session(app_name="web", user_id="u")
    async for event in runner.run_async(user_id="u", session_id=session.id,
                                        new_message=types.UserContent(question)):
        if event.is_final_response():
            print(event.content.parts[-1].text.strip(), "\n")
            for chunk in event.grounding_metadata.grounding_chunks:
                print("source:", chunk.maps.title, "|", chunk.maps.uri[:52])


asyncio.run(main())
