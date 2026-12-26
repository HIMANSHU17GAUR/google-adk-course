"""Small helpers that all agents of the shop use."""


def success(**data) -> dict:
    """Builds a good answer of a tool."""
    return {'status': 'success', **data}


def error(message: str, **data) -> dict:
    """Builds an error that the model can understand."""
    return {'status': 'error', 'message': message, **data}
