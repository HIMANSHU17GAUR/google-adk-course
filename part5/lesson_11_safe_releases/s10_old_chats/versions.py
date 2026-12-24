"""StayDesk before and after some harmless looking changes."""

import robot  # first: it builds the wall to Gemini
from google.adk import Agent, Workflow
from google.adk.tools import FunctionTool
from staydesk import booking
from staydesk.tools import book_room


def flow(
    name="booking",
    steps=booking,
    ask=booking.ask_guest,
    form=None,
    book=None,
):
    """The booking workflow. Its name is the name of the tool."""
    stop = booking.finish
    return Workflow(
        name=name,
        description=booking.booking.description,
        input_schema=form or steps.Wish,
        edges=[
            ("START", steps.quote, {"ask": ask, "stop": stop}),
            (
                ask,
                booking.decide,
                {"book": book or steps.book, "stop": stop},
            ),
        ],
    )


async def ask_for_yes(ctx):
    """The same step as ask_guest, with a nicer name."""
    async for question in booking.ask_guest(ctx):
        yield question


def make_booking(
    room_type: str,
    arrive: str,
    leave: str,
    name: str,
    email: str,
    tool_context,
) -> dict:
    """The same tool as book_room, with a nicer name."""
    return book_room(
        room_type, arrive, leave, name, email, tool_context
    )


def confirmed(function):
    """The other way to ask: ADK stops before the tool."""
    return FunctionTool(function, require_confirmation=True)


def desk(*tools, old_names=()):
    """Old names still work, but the model does not see them."""

    def hide(callback_context, llm_request):
        for tool in llm_request.config.tools:
            tool.function_declarations = [
                form
                for form in tool.function_declarations
                if form.name not in old_names
            ]

    return Agent(
        name="front_desk",
        model=robot.Robot(),
        tools=list(tools),
        before_model_callback=hide,
    )
