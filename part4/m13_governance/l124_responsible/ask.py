"""Send one request to the back-office agent. Show every
tool call it makes, and then its answer.

    python ask.py "Where is order A-2002?"
    python ask.py --agent v2 "Refund D-5005, Rs 6500"
    python ask.py --agent g1 --user priya "Refund D-5005"
"""
import argparse
import asyncio
import textwrap

from google.adk.runners import InMemoryRunner
from google.genai import types

from scoreboard import load_app, serve_pages


def show_call(fc):
    args = ", ".join(f"{k}={v!r}" for k, v in
                     (fc.args or {}).items())
    line = f"{fc.name}({args})"
    if len(line) > 96:
        line = line[:93] + "..."
    print("  tool:", line)


async def main(app, text, user="staff"):
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name=app.name, user_id=user)
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for ev in runner.run_async(
            user_id=user, session_id=session.id,
            new_message=msg):
        for fc in ev.get_function_calls():
            show_call(fc)
        for fr in ev.get_function_responses():
            r = fr.response or {}
            if isinstance(r, dict) and "blocked" in r:
                print("        blocked:", r["blocked"])
            elif "Model Armor" in str(r):
                print("        blocked:", str(r)[:80])
        if ev.is_final_response() and ev.content:
            answer = " ".join(p.text for p in ev.content.parts
                              if p.text and not p.thought)
            print(textwrap.fill("agent: " + answer, 100))
            if (ev.custom_metadata or {}).get(
                    "model_armor_blocked"):
                print("       (reply from Model Armor)")
        elif ev.is_final_response():       # no reply at all
            why = ev.error_code or ev.finish_reason
            print(f"agent: (no reply; stopped by: {why})")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--agent", default="v0")
    p.add_argument("--user", default="staff")
    p.add_argument("text", nargs="+")
    a = p.parse_args()
    serve_pages()
    asyncio.run(main(load_app(a.agent), " ".join(a.text),
                     a.user))
