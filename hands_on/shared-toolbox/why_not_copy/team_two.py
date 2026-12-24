"""Team two: a copy from three months ago."""

from warehouse import ask


def find_errors(service: str) -> list:
    return ask(
        """
        SELECT message, COUNT(*) AS times FROM it_ops.logs
        WHERE service = @service AND severity = 'FATAL'
        GROUP BY message
        """,
        service=service,
    )
