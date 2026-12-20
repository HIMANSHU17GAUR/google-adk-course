"""An incident switchboard for a running agent: pause it,
block one user, turn off tools, or go read-only, by editing
one small file. Every model and tool call reads it, so a
change works on the next call, with no restart. A missing
file means normal; a broken one means stop."""
import json
from pathlib import Path

from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types

HOME = Path(__file__).resolve().parent.parent
SWITCHES = HOME / "runs" / "switches.json"
WRITES = {"refund", "send_email", "email_customer",
          "add_order_note"}
NORMAL = {"stop_all": False, "blocked_users": [],
          "disabled_tools": [], "read_only": False}


def current():
    try:
        return {**NORMAL, **json.loads(SWITCHES.read_text())}
    except FileNotFoundError:
        return NORMAL
    except ValueError:            # half-written or broken
        return {**NORMAL, "stop_all": True}


def flip(**changes):
    """What the on-call person does (or a runbook script)."""
    SWITCHES.parent.mkdir(exist_ok=True)
    SWITCHES.write_text(json.dumps({**current(), **changes}))


class KillSwitch(BasePlugin):
    def __init__(self):
        super().__init__(name="kill_switch")

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        s = current()
        if s["stop_all"] or (callback_context.user_id
                             in s["blocked_users"]):
            text = ("This assistant is paused by the on-call "
                    "team. Your request was not processed.")
            return LlmResponse(content=types.Content(
                role="model", parts=[types.Part(text=text)]))

    async def before_tool_callback(self, *, tool, tool_args,
                                   tool_context):
        s = current()
        why = None
        if tool.name in s["disabled_tools"]:
            why = f"{tool.name} is turned off"
        elif s["read_only"] and tool.name in WRITES:
            why = "the assistant is read-only"
        if why:
            return {"blocked": f"{why} during an incident. "
                    "Do not retry; tell the user."}
