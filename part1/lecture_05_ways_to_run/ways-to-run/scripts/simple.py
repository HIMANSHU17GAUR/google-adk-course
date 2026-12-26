"""Without async: for a small script, or for a test."""

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()
runner = InMemoryRunner(agent=root_agent)
runner.auto_create_session = True

message = types.Content(role="user", parts=[types.Part(text="Where is A103?")])
for event in runner.run(user_id="anna", session_id="s1", new_message=message):
    if event.is_final_response():
        print(event.content.parts[-1].text)
