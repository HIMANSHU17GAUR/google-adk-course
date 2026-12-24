"""Team one: the tool was repaired last week."""

from warehouse import ask


def find_errors(service: str) -> list:
    return ask(
        """
        SELECT message, COUNT(*) AS times FROM it_ops.logs
        WHERE service = @service AND severity = 'ERROR'
        GROUP BY message
        """,
        service=service,
    )
