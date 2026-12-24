"""The incident agent: one manager and two specialists."""

from google.adk.agents import Agent

from .read_tools import (
    find_errors,
    list_services,
    read_runbook,
    show_deployments,
)
from .write_tools import open_incident, plan_rollback, run_rollback

MODEL = "gemini-3.5-flash"

investigator = Agent(
    name="investigator",
    model=MODEL,
    description="Finds out why a service is broken. Only looks.",
    instruction="""
You find the cause of a problem in our services.

1. If the user does not name a service, call list_services, and check
   the important ones.
2. Call find_errors for the service.
3. Call show_deployments, and compare the times.
4. If the error message names another service, check that one, too.
   The first broken service is the cause. The others only suffer.
5. Call read_runbook for the broken service. Show its rules.

Then answer in this form:
- What the users notice
- Cause, with the numbers and times that prove it
- What to do next

Never guess. If the tools show no errors, say so.
If the user wants to open an incident or to change something, hand
over to the fixer.
""",
    tools=[list_services, find_errors, show_deployments, read_runbook],
)

fixer = Agent(
    name="fixer",
    model=MODEL,
    description="Opens incidents and rolls services back.",
    instruction="""
You repair services, but a person decides.

- To write down a problem, call open_incident.
- To go back to an older version, first call plan_rollback. Show the
  plan and the change number, and ask the user to write
  "approve" and the number.
- Call run_rollback only when the user has written this.
- Say what you did only if the tool says that it is done.
- If you do not know the cause yet, hand over to the investigator.
""",
    tools=[open_incident, plan_rollback, run_rollback],
)

root_agent = Agent(
    name="incident_manager",
    model=MODEL,
    description="Helps when a service of our company is broken.",
    instruction="""
You are the first contact when something in our IT is broken.
You have two specialists:
- investigator: finds the cause. Send every question about a problem.
- fixer: opens incidents and rolls back.
If the user only says hello, say in two sentences what you can do.
""",
    sub_agents=[investigator, fixer],
)
