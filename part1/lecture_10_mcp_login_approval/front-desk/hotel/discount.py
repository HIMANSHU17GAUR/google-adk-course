"""More than yes or no: the manager can change the amount before it is paid."""

from google.adk.tools import ToolContext

MAY_APPROVE = {"grace"}
SMALL = 50                    # up to here, the front desk decides alone


def say_sorry_with_money(booking_id: str, euros: float, reason: str, tool_context: ToolContext) -> dict:
    """Pays money back because something went wrong. This spends the money of the hotel.
    Up to 50 euros it is paid at once. For more, the manager gets a button.

    Args:
        booking_id: The number of the booking, like B-102.
        euros: The amount that Leo suggests.
        reason: What went wrong, in one sentence.
    """
    if euros <= SMALL:
        return {"paid back": euros, "approved by": "front desk"}
    answer = tool_context.tool_confirmation
    if not answer:
        tool_context.request_confirmation(
            hint=f"Pay {euros} euros back for {booking_id}? Reason: {reason.strip(' .')}. You can change the amount.",
            payload={"euros": euros, "approved_by": ""})
        return {"status": "The manager has to look at it. Nothing is paid yet."}
    if not answer.confirmed:
        return {"paid back": 0, "status": "The manager said no."}
    if answer.payload["approved_by"] not in MAY_APPROVE:
        return {"paid back": 0, "problem": "This person may not approve money."}
    return {"paid back": min(answer.payload["euros"], euros), "approved by": answer.payload["approved_by"]}
