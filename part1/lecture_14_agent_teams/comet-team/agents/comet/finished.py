"""The finished team, with everything that we have learned today."""

import re

from google.adk.plugins.base_plugin import BasePlugin
from google.adk.tools import FunctionTool
from google.genai import types

from . import team
from .moving import MOVING, calendar, mover, speed
from .tools import change_plan, list_plans, move_line, my_invoices, pay_back

PERSON = """
Call to_a_person at once, if one of these is true:
- the customer asks for a person, or is very angry
- somebody has died, is ill, or has no money left
- something is dangerous: smoke, fire, electricity
- the customer has written about the same problem before, and it is still there
The tool comes first, and then your answer: a kind word, and who takes over. And if it's dangerous, begin your answer with this:
pull the plug if that's safe, get away from it, and call 112 if there is a fire.
Don't try to solve anything else yourself. Every normal question goes to a department.
Never say that you connect somebody. Do it at once: call transfer_to_agent."""


def to_a_person(reason: str, summary: str) -> dict:
    """Gives this conversation to a person at Comet. The summary says what the customer needs, and what was tried already."""
    return {"status": "Maria from the service team takes over now", "reason": reason, "summary": summary}


class Alarm(BasePlugin):
    """Smoke or fire? Then no model has to think about it. The code answers at once."""

    async def before_run_callback(self, *, invocation_context):
        text = " ".join(part.text or "" for part in invocation_context.user_content.parts)
        if re.search(r"\bsmok|\bfire\b|\bburn|\bspark|electric shock", text, re.I):
            return types.ModelContent("Pull the plug if that's safe, get away from it, and call 112 if there is a fire. "
                                      "Maria from the service team calls you now.")


def better(agent, more: str = "", **changes):
    """A copy of an agent, with a longer instruction."""
    return agent.clone(update={"instruction": agent.instruction + more, **changes})


billing = better(team.billing, " Never promise money without the tool pay_back.",
                 tools=[my_invoices, FunctionTool(pay_back, require_confirmation=True)])
login = better(team.login, " Somebody can't get in? Call new_password at once, without a question. "
               "Then say to which phone the link goes. Never say that you have sent something, if you haven't called the tool.")
contracts = better(team.contracts, tools=[list_plans, change_plan], description="New plans, and to change or to end a contract. "
                   "Words of customers: is there something cheaper? Not for moving to a new home, the front desk does that.")

front_desk = better(team.front_desk, "\n" + MOVING + PERSON, tools=[to_a_person, move_line],
                    description="The front desk. For moving to a new home, for an emergency, for angry customers, "
                                "and for everything that no department can do.",
                    sub_agents=[billing, team.technical.clone(), contracts, login,
                                mover.clone(), speed.clone(), calendar.clone()], rerun_on_resume=True)
