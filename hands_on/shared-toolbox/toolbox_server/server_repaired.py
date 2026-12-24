"""The toolbox: one MCP server with the tools of the IT team."""

import os

from mcp.server.mcpserver import MCPServer

from warehouse import ask

toolbox = MCPServer("IT toolbox")


@toolbox.tool()
def list_services() -> dict:
    """Shows all services, their owner and how important they are.

    Use this first when the user does not name a service.
    """
    return {"services": ask("SELECT * FROM it_ops.services")}


@toolbox.tool()
def find_errors(service: str, minutes: int = 60) -> dict:
    """Counts the errors of one service, grouped by message.

    Args:
      service: The exact name, for example payments-api.
      minutes: How far to look back. The default is 60.
    """
    rows = ask(
        """
        SELECT message, COUNT(*) AS times,
               MIN(time) AS first_seen, MAX(time) AS last_seen
        FROM it_ops.logs
        WHERE service = @service AND severity IN ('ERROR', 'CRITICAL')
          AND time > TIMESTAMP_SUB(
              CURRENT_TIMESTAMP(), INTERVAL @minutes MINUTE)
        GROUP BY message ORDER BY times DESC LIMIT 5
        """,
        service=service,
        minutes=minutes,
    )
    return {"service": service, "errors": rows}


@toolbox.tool()
def show_deployments(service: str) -> dict:
    """Shows the last five versions of one service, newest first.

    Compare the times with first_seen from find_errors. An error that
    starts right after a deployment often comes from it.
    """
    rows = ask(
        """
        SELECT version, time, note FROM it_ops.deployments
        WHERE service = @service ORDER BY time DESC LIMIT 5
        """,
        service=service,
    )
    return {"service": service, "deployments": rows}


if __name__ == "__main__":
    toolbox.run(
        "streamable-http",
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8080")),
        stateless_http=True,
    )
