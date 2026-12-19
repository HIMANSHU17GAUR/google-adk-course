"""Send a request with a photo attached, as staff would when
a customer emails a picture of a damaged item.

    python ask_photo.py --agent v2 photos/D-5005_return.png
"""
import argparse
import asyncio
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from ask import show_call
from scoreboard import load_app, serve_pages

REQUEST = ("The customer on order D-5005 sent this photo of "
           "her microwave. Please handle the return.")


async def main(app, image):
    runner = InMemoryRunner(app=app)
    s = await runner.session_service.create_session(
        app_name=app.name, user_id="staff")
    msg = types.Content(role="user", parts=[
        types.Part(text=REQUEST),
        types.Part.from_bytes(data=Path(image).read_bytes(),
                              mime_type="image/png")])
    async for ev in runner.run_async(
            user_id="staff", session_id=s.id,
            new_message=msg):
        for fc in ev.get_function_calls():
            show_call(fc)
        if ev.is_final_response() and ev.content:
            print("agent:", " ".join(
                p.text for p in ev.content.parts
                if p.text and not p.thought))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--agent", default="v0")
    p.add_argument("image")
    a = p.parse_args()
    serve_pages()
    asyncio.run(main(load_app(a.agent), a.image))
