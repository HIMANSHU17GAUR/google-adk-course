"""The old version, or the copy which nobody sees.

ROLE=old | copy     WALLS=yes | no
"""

import logging
import os
import sys

import robot  # first: it builds the wall to Gemini

sys.path.append("../s5_split")  # the web page of StayDesk
from app import app  # noqa: E402, F401
from staydesk.agent import root_agent  # noqa: E402

root_agent.model = robot.Robot()
logging.disable()

if os.environ["ROLE"] == "copy":
    import release_3  # noqa: F401  the new version

    if os.environ["WALLS"] == "yes":
        import only_look

        only_look.build_the_walls()
