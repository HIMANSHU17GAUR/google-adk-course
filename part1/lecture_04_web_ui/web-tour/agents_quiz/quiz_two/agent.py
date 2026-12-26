from google.adk.agents import Agent


def is_room_free(date: str) -> dict:
    """Checks if the big meeting room is free.

    Args:
        date: The day, in the form YYYY-MM-DD.
    """
    return {"status": "success", "date": date, "free": date != "2027-06-05"}


root_agent = Agent(
    name="quiz_two",
    model="gemini-3.8-flash",
    description="Knows when the big meeting room is free.",
    instruction="You help the employees of an office. Use is_room_free. Answer only with: The room is free. Or: The room is not free.",
    tools=[is_room_free],
)
