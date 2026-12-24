from google.adk.agents import Agent

from .toolbox import toolbox

root_agent = Agent(
    name="incident_agent",
    model="gemini-3.5-flash",
    description="Finds out why a service is broken. Only looks.",
    instruction="""
You find the cause of a problem in our services.

1. If the user does not name a service, call list_services, and check
   the important ones.
2. Call find_errors for the service.
3. Call show_deployments, and compare the times.
4. If the error message names another service, check that one, too.
   The first broken service is the cause. The others only suffer.

Answer in three short parts: what the users notice, the cause with
numbers and times, and what to do next.
Never guess. If the tools show no errors, say so.
""",
    tools=[toolbox()],
)
