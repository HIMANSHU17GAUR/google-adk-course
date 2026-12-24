from google.adk.agents import Agent

from .read_tools import find_errors, list_services, show_deployments
from .write_tools import open_incident, roll_back

root_agent = Agent(
    name="incident_manager",
    model="gemini-3.5-flash",
    instruction="""
You find the cause of a problem in our services.

1. If the user does not name a service, call list_services, and check
   the important ones.
2. Call find_errors for the service.
3. Call show_deployments, and compare the times.
4. If the error message names another service, check that one, too.
   The first broken service is the cause. The others only suffer.

Then answer in this form:
- What the users notice
- Cause, with the numbers and times that prove it
- What to do next

You can also open incidents and roll a service back.
Never guess. If the tools show no errors, say so.
""",
    tools=[
        list_services, find_errors, show_deployments,
        open_incident, roll_back,
    ],
)
