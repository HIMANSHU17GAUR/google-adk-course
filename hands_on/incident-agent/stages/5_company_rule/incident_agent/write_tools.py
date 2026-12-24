"""Tools that change something. A person must say yes first."""

import secrets

from google.adk.tools import ToolContext

from .warehouse import ask


def open_incident(service: str, summary: str, cause: str) -> dict:
    """Writes one incident, so that the team can see it.

    Args:
      service: The service that is broken.
      summary: What the users notice, in one sentence.
      cause: The most likely cause, in one sentence.
    """
    number = f"INC-{secrets.randbelow(9000) + 1000}"
    ask(
        """
        INSERT INTO it_ops.incidents VALUES
          (@id, CURRENT_TIMESTAMP(), @service, @summary, @cause, 'open')
        """,
        id=number,
        service=service,
        summary=summary,
        cause=cause,
    )
    return {"incident": number, "status": "open"}


def plan_rollback(
    service: str, version: str, tool_context: ToolContext
) -> dict:
    """Prepares the way back to an older version. Changes nothing yet.

    After this, show the plan and the change number to the user, and
    ask them to write: approve, and the change number.

    Args:
      service: The service to change.
      version: The older version that worked, from show_deployments.
    """
    known = ask(
        """
        SELECT version FROM it_ops.deployments
        WHERE service = @service AND version = @version
        """,
        service=service,
        version=version,
    )
    if not known:
        return {"error": f"{service} never had the version {version}."}
    number = f"CHG-{secrets.randbelow(9000) + 1000}"
    tool_context.state["change"] = {
        "number": number,
        "service": service,
        "version": version,
    }
    return {
        "change": number,
        "plan": f"Take {service} back to {version}",
        "status": "waiting for a person",
    }


def run_rollback(number: str, tool_context: ToolContext) -> dict:
    """Runs a planned change, after a person has approved it.

    Args:
      number: The change number from plan_rollback.
    """
    change = tool_context.state.get("change")
    if not change or change["number"] != number:
        return {"error": "There is no such plan. Make a plan first."}

    # The lock: we read the words of the PERSON, not of the model.
    parts = tool_context.user_content.parts or []
    words = " ".join(part.text or "" for part in parts).upper()
    if f"APPROVE {number}" not in words:
        return {
            "error": "Not approved.",
            "tell_the_user": f"Please write: approve {number}",
        }

    ask(
        """
        INSERT INTO it_ops.deployments VALUES
          (CURRENT_TIMESTAMP(), @service, @version, @note)
        """,
        service=change["service"],
        version=change["version"],
        note=f"rollback {number}",
    )
    tool_context.state["change"] = None  # one yes, one change
    return {"done": f"{change['service']} is back on {change['version']}"}
