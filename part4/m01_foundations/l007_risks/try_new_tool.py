"""A teammate adds a new tool and forgets the threat review.
The threat model notices before anything ships."""
from backoffice.agent import root_agent
import threat_model


def delete_order(order_id: str) -> dict:
    """Delete an order and all its history."""
    return {"deleted": order_id}


root_agent.tools.append(delete_order)
threat_model.check_tools()
print("all tools reviewed")
