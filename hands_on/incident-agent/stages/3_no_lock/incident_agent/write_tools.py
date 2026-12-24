"""Tools that change something. A person must say yes first."""

import secrets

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


def roll_back(service: str, version: str) -> dict:
    """Takes a service back to an older version.

    Args:
      service: The service to change.
      version: The older version that worked, from show_deployments.
    """
    ask(
        """
        INSERT INTO it_ops.deployments VALUES
          (CURRENT_TIMESTAMP(), @service, @version, 'rollback')
        """,
        service=service,
        version=version,
    )
    return {"done": f"{service} is back on {version}"}
