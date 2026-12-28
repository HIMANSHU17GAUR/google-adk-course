"""Three tools of the HR helper. Who somebody is, comes from the login, and never from the model."""

from datetime import date

from google.adk.tools import ToolContext

from library.search import search

DAYS_LEFT = {"E17": 9, "E23": 0}        # in a real company, this is the HR system
WISHES = []                             # and here, a mail goes to the manager


def search_handbook(question: str, tool_context: ToolContext, day: str = "") -> list[dict]:
    """Searches the handbook: days off, illness, pay, clothes, courses, travel, safety.

    Args:
        question: One full question in English, for example: do I get a day off when I move?
        day: Only for a question about another time: the day, for example 2025-06-30.
    """
    return search(question, how_many=3, day=day or None, role=tool_context.state["user:role"])


def my_days_off(tool_context: ToolContext) -> dict:
    """Shows how many days off this person has left this year. Live, from the HR system."""
    return {"year": date.today().year, "days_left": DAYS_LEFT[tool_context.state["user:id"]]}


def ask_for_days_off(first_day: str, last_day: str, tool_context: ToolContext) -> dict:
    """Sends a wish for days off to the manager. The manager decides, not you.

    Args:
        first_day: The first day, like 2027-05-10.
        last_day: The last day, like 2027-05-14.
    """
    if date.fromisoformat(last_day) < date.fromisoformat(first_day):
        return {"problem": "The last day is before the first day.", "help": "Ask for the right days."}
    WISHES.append((tool_context.state["user:id"], first_day, last_day))
    return {"sent": True, "answer": "Your manager answers within five working days."}
