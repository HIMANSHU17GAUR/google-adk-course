"""Version 1: one agent with a long instruction."""
from google.adk import Agent

root_agent = Agent(
    name="leave_bot",
    model="gemini-3.5-flash",
    instruction="""You approve leave requests.
1. Find the start and end dates in the request.
2. Count working days (Monday to Friday only).
3. The employee has 5 days of leave left.
4. Approve if days <= balance, else reject.
Reply in one line with the decision and numbers.""",
)
