"""Run a turn when tools may stop and ask a person. Here the
person is a function, so demos and tests repeat exactly."""
from google.adk.agents.invocation_context import (
    LlmCallsLimitExceededError)
from google.genai import types

ASK = "adk_request_confirmation"


def ran(response):
    """Did the tool do its job? Errors, blocks and waiting
    for a person: no."""
    if not isinstance(response, dict):
        return False
    waiting = response.get("status") == "waiting for a person"
    return not (waiting or "error" in response
                or "blocked" in response)


def text_of(ev):
    return " ".join(p.text for p in ev.content.parts
                    if p.text and not p.thought)


async def run_turn(runner, user, sid, text, decide,
                   config=None, rounds=6):
    """Returns the tool calls made, the reply, every (tool,
    approved) the reviewer was asked about, and the tools
    that really ran (no error, not blocked)."""
    calls, asked, reply, worked = [], [], "", []
    parts = [types.Part(text=text)]
    for _ in range(rounds):
        asks = []
        msg = types.Content(role="user", parts=parts)
        events = runner.run_async(
            user_id=user, session_id=sid, new_message=msg,
            run_config=config)
        try:
            async for ev in events:
                for fc in ev.get_function_calls():
                    box = asks if fc.name == ASK else calls
                    box.append(fc)
                for fr in ev.get_function_responses():
                    if ran(fr.response):
                        worked.append(fr.name)
                if ev.is_final_response() and ev.content:
                    reply = text_of(ev)
        except LlmCallsLimitExceededError:
            reply = "(stopped: model call limit reached)"
            break
        if not asks:
            break
        parts = []
        for fc in asks:
            call = fc.args["originalFunctionCall"]
            decision = decide(call["name"], call.get("args"))
            ok = decision["confirmed"]
            asked.append((call["name"], ok))
            answer = types.FunctionResponse(
                id=fc.id, name=ASK, response=decision)
            parts.append(types.Part(function_response=answer))
    return calls, reply, asked, worked
