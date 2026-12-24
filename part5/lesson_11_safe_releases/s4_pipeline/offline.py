"""StayDesk without the cloud: robots, and a search by words."""

import re
from datetime import datetime

import robot
from staydesk import answering, handover
from staydesk.agent import root_agent
from staydesk.library import SMALL_WORDS, sections

NO_HELP = SMALL_WORDS | {"seaview", "garden", "from", "until"}


def find(question, hotel):
    """Sections which share a word with the question."""
    asked = set(re.findall(r"\w+", question.lower())) - NO_HELP
    return {
        key: text
        for key, place, text in sections()
        if place == hotel
        and asked & set(re.findall(r"\w+", text.lower()))
    }


def offline_desk(more_rules=""):
    """The real agent, the real tools, and robots as models."""
    handover.now = lambda: datetime(2027, 1, 5, 10)  # our "today"
    answering.find = find
    for step in answering.answering.graph.nodes:
        if step.name == "reader":  # a workflow keeps its own copy
            step.model = robot.Reader()
    rules = root_agent.instruction + more_rules
    return root_agent.clone(
        update={"model": robot.Robot(), "instruction": rules}
    )
