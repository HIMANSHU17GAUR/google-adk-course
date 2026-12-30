"""Asks the agent for a screen, and checks it before anybody sees it."""

from a2ui.core import A2uiError
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.lamp_cards.agent import root_agent, screen

runner = InMemoryRunner(agent=root_agent, app_name="cards")
on_screen = {}                                         # what each guest sees at the moment


async def ask(question: str, session_id: str = "guest", again: bool = True) -> dict:
    """Gives back the sentence, and the list of the parts of the screen."""
    if session_id not in on_screen:
        on_screen[session_id] = screen.create_state()
        await runner.session_service.create_session(app_name="cards", user_id="guest", session_id=session_id)
    answer = ""
    async for event in runner.run_async(user_id="guest", session_id=session_id, new_message=types.UserContent(question)):
        answer += "".join(part.text or "" for part in event.content.parts) if event.content else ""
    try:
        return check(answer, on_screen[session_id])
    except A2uiError as error:
        print(f"This screen is not allowed: {error}")
        if again:                                      # one more chance, with the message of the error
            return await ask(f"Your screen was not valid: {error}. Please send the whole answer again.", session_id, again=False)
        return {"text": answer.split("<a2ui-json>")[0].strip(), "parts": []}


def check(answer: str, state=None) -> dict:
    """Only our five parts, and only the right fields. Otherwise, there is an A2uiError."""
    text, parts = "", []
    for piece in screen.parse_response(answer, state=state):
        text += getattr(piece, "text", "")
        for message in getattr(piece, "a2ui", []):
            parts += message.update_components.components if hasattr(message, "update_components") else []
    return {"text": text.strip(), "parts": parts}
