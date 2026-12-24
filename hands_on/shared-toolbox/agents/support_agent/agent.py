from google.adk.agents import Agent

from .toolbox import toolbox

root_agent = Agent(
    name="support_agent",
    model="gemini-3.5-flash",
    description="Helps the support team to answer customers.",
    instruction="""
You help the support team. A customer has a problem.

Check with the tools if one of our services has errors now.
Then write a short, friendly answer that we can send to the customer.
Never write names of services, versions or error messages.
Say only what the tools show. Never promise a time, and never say
that somebody is working on it.
""",
    tools=[toolbox("list_services", "find_errors")],
)
