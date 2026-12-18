"""What may go to the analytics table, and what may not."""
from .json_logs import redact

DROP = {"customer"}          # names stay in the order system


def for_analytics(content, event_type):
    """Mask phones, emails and cards; drop customer names."""
    if isinstance(content, dict):
        return {k: for_analytics(v, event_type)
                for k, v in content.items() if k not in DROP}
    if isinstance(content, list):
        return [for_analytics(v, event_type) for v in content]
    return redact(content)
