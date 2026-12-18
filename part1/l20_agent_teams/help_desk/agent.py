"""An agent team: a front desk hands work to specialists."""
from google.adk.agents import Agent


def get_invoice(month: str) -> dict:
    """Get the customer's invoice for a month.

    Args:
        month: Month name, for example "March".
    """
    return {"month": month, "amount_inr": 799,
            "status": "paid", "charged_times": 2}


def check_service_status(area: str) -> dict:
    """Check if the internet service is working in an area.

    Args:
        area: Area or city name, for example "Noida".
    """
    down = {"noida"}
    ok = area.strip().lower() not in down
    return {"area": area, "status": "ok" if ok else "outage",
            "eta_hours": 0 if ok else 3}


billing_agent = Agent(
    name="billing_agent",
    model="gemini-3.5-flash",
    description="Handles bills, payments and refunds.",
    instruction="Solve billing questions with get_invoice. "
                "Be brief.",
    tools=[get_invoice],
)

tech_agent = Agent(
    name="tech_agent",
    model="gemini-3.5-flash",
    description="Handles internet, login and app problems.",
    instruction="Solve technical problems. Use "
                "check_service_status for outages. Be brief.",
    tools=[check_service_status],
)

root_agent = Agent(
    name="help_desk",
    model="gemini-3.5-flash",
    description="Front desk of an internet provider.",
    instruction=(
        "You are the front desk. Do not solve problems "
        "yourself. Send billing questions to billing_agent "
        "and technical problems to tech_agent."
    ),
    sub_agents=[billing_agent, tech_agent],
)
