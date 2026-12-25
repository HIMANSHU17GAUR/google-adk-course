"""StayDesk as a real server, with a stand-in model.

desk.py starts it, and gives it the folder and the settings.
"""

import sys

sys.path[:0] = [sys.argv[1], "../final/tests"]

import uvicorn  # noqa: E402
from app import app  # noqa: E402
from google.adk.models import Gemini  # noqa: E402
from robot import Robot  # noqa: E402

robot = Robot()
# Only for our proofs: how often was the stand-in model asked?
app.add_api_route("/robot", lambda: robot.calls)


def ask(self, request, stream=False):
    return robot.generate_content_async(request, stream)


Gemini.generate_content_async = ask  # for all agents of StayDesk
uvicorn.run(app, port=56480, log_config=None)
