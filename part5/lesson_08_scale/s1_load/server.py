"""StayDesk with the stand-in model. The rest is the real app."""

from app import answering_now, app
from robot import Robot
from staydesk.agent import root_agent

root_agent.model = Robot()


@app.get("/inside")
def inside():
    """How many guests wait for an answer at this moment?"""
    return len(answering_now)
