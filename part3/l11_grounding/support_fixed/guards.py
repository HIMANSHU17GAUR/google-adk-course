"""Rules in code: the model cannot talk its way past them."""
from .store import AUTO_REFUND_LIMIT


def guard_refund(tool, args, tool_context):
    """Runs before every tool. Blocks big refunds."""
    if tool.name != "refund":
        return None              # not a refund: let it run
    if int(args.get("amount", 0)) > AUTO_REFUND_LIMIT:
        return {"error": "Above Rs 2000 a person must "
                         "review it within one working day."}
    return None
