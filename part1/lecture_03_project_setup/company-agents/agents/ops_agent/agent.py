from google.adk.agents.llm_agent import Agent

from .tools import get_service_health

root_agent = Agent(
    model='gemini-3.8-flash',
    name='ops_agent',
    description='Helps the engineer on call to check the services of the shop.',
    instruction="""You help the engineer on call at Blue Basket, an online shop.

Rules:
1. Always call get_service_health before you describe a service.
2. Use only the values that the tool returns. Never guess.
3. If the tool returns an error, say it, and list the known services.
4. Answer in three short lines: state, numbers, next step.
5. You can only read. Never say that you changed or restarted something.
""",
    tools=[get_service_health],
)
