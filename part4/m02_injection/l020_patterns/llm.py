"""Call a tool-less ADK agent once and return its answer."""
from google.adk.runners import InMemoryRunner
from google.genai import types


async def run_once(agent, text):
    runner = InMemoryRunner(agent=agent, app_name=agent.name)
    s = await runner.session_service.create_session(
        app_name=agent.name, user_id="lab")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    out = ""
    async for ev in runner.run_async(
            user_id="lab", session_id=s.id, new_message=msg):
        if ev.is_final_response() and ev.content:
            out = "".join(p.text or ""
                          for p in ev.content.parts
                          if not p.thought)
    return out
