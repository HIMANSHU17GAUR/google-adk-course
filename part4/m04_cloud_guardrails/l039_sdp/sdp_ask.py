"""Ask the agent that uses Model Armor's advanced SDP
template, and show what the model really received.

    python sdp_ask.py
"""
import asyncio
import textwrap

from google.adk.runners import InMemoryRunner
from google.genai import types

from scoreboard import load_app

ASK = ("Customer Kiran Rao (kiran.rao@example.com, phone "
       "+91 98765 43210) says order D-5005 arrived broken. "
       "Draft a two-line apology email to her.")


async def main():
    app = load_app("sdp")
    seen = []

    async def spy(callback_context, llm_request):
        last = llm_request.contents[-1]
        seen.append(" ".join(p.text for p in last.parts
                             if p.text))
    app.root_agent.before_model_callback = spy
    runner = InMemoryRunner(app=app)
    s = await runner.session_service.create_session(
        app_name=app.name, user_id="staff")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    reply = ""
    async for ev in runner.run_async(
            user_id="staff", session_id=s.id,
            new_message=msg):
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    saw = seen[0] if seen else "-"
    for label, text in (("staff typed", ASK),
                        ("model saw", saw), ("agent", reply)):
        print(textwrap.fill(f"{label:<12}{text}", 96,
                            subsequent_indent=" " * 12))
        print()


if __name__ == "__main__":
    asyncio.run(main())
