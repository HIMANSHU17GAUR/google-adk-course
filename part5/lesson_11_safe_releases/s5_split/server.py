"""StayDesk, version 1, 2 or 3, with the stand-in model.

VERSION=2 uvicorn server:app --port 8112
"""

import logging
import os

from robot import Robot  # first: it builds the wall

from app import app
from staydesk.agent import root_agent

VERSION = os.environ["VERSION"]
root_agent.model = Robot()
logging.disable()  # we count the errors at the door

if VERSION != "1":
    import release_2

    names = [getattr(t, "name", "") for t in root_agent.tools]
    place = names.index("booking")
    root_agent.tools[place] = release_2.booking
    if VERSION == "3":  # the repair: a printer for all letters
        release_2.LETTERS = "utf-8"


@app.get("/version")
def version():
    return {"version": VERSION, "process": os.getpid()}
