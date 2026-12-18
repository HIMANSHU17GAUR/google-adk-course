"""The real agent, tools and callbacks; a scripted model."""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from support.agent import root_agent
from fake_model import ScriptedModel, call, say


def run(replies, text="hi"):
    model = ScriptedModel(replies=replies)
    agent = root_agent.clone(update={"model": model})

    async def go():
        runner = InMemoryRunner(agent=agent,
                                app_name="support")
        s = await runner.session_service.create_session(
            app_name="support", user_id="u")
        msg = types.Content(role="user",
                            parts=[types.Part(text=text)])
        events = [e async for e in runner.run_async(
            user_id="u", session_id=s.id, new_message=msg)]
        s = await runner.session_service.get_session(
            app_name="support", user_id="u", session_id=s.id)
        return events, s.state, model
    return asyncio.run(go())


def tool_results(events):
    return [r.response for e in events
            for r in e.get_function_responses()]


def test_tool_result_goes_back_to_the_model():
    events, state, model = run([
        call("get_order", order_id="A-1001"),
        say("Your kettle was delivered on 12 December.")])
    result = tool_results(events)[0]
    assert result["item"] == "electric kettle"
    second = model.requests[1].contents[-1].parts[0]
    assert second.function_response.name == "get_order"


def test_guard_blocks_a_big_refund():
    events, state, _ = run([
        call("refund", order_id="D-5005", amount=6500,
             reason="stopped working"),
        say("A person will review it.")])
    assert "a person must" in tool_results(events)[0]["error"]
    assert "refunded" not in state     # tool never ran


def test_small_refund_is_saved_in_state():
    events, state, _ = run([
        call("refund", order_id="A-1001", amount=1500,
             reason="broken"),
        say("Refunded Rs 1500.")])
    assert tool_results(events)[0]["receipt"] == "R-A-1001"
    assert state["refunded"] == ["A-1001"]


def test_unknown_order_comes_back_as_an_error():
    events, _, _ = run([call("get_order", order_id="Z-9"),
                        say("I could not find that order.")])
    assert "No order" in tool_results(events)[0]["error"]
