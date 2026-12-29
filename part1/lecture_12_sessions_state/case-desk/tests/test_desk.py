"""Fast tests without a model: a small fake agent answers with the state."""

import asyncio
import json

import pytest
from google.adk.agents import BaseAgent
from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService, InMemorySessionService
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from agents.case_desk.agent import find_order, open_case
from agents.case_desk.desk import APP, CaseDesk


class Echo(BaseAgent):
    """Counts the messages of this conversation, slowly. So two clicks can meet."""

    async def _run_async_impl(self, ctx):
        number = ctx.session.state.get("messages", 0) + 1
        await asyncio.sleep(0.05)
        yield Event(author=self.name, invocation_id=ctx.invocation_id, content=types.ModelContent(f"message {number}"),
                    actions=EventActions(state_delta={"messages": number, "user:last": number}))


class Tool:
    """A small double for the tool context of ADK."""
    def __init__(self, user_id):
        self.user_id, self.state = user_id, {}


@pytest.fixture(params=["memory", "file", "database"])
def desk(request, tmp_path):
    sessions = {"memory": lambda: InMemorySessionService(),
                "file": lambda: SqliteSessionService(str(tmp_path / "test.db")),
                "database": lambda: DatabaseSessionService(f"sqlite+aiosqlite:///{tmp_path}/test2.db")}[request.param]()
    return CaseDesk(sessions, Echo(name="echo"))


async def test_the_conversation_goes_on(desk):
    assert await desk.answer("ana", "Hello") == "message 1"
    assert await desk.answer("ana", "And?") == "message 2"


async def test_two_clicks_wait_for_each_other(desk):
    answers = await asyncio.gather(*(desk.answer("ana", "Open the case") for _ in range(4)))
    assert sorted(answers) == ["message 1", "message 2", "message 3", "message 4"]


async def test_customers_stay_apart(desk):
    await desk.answer("ana", "I am Ana")
    assert await desk.answer("ben", "I am Ben") == "message 1"
    number = await desk.conversation("ana")
    assert await desk.sessions.get_session(app_name=APP, user_id="ben", session_id=number) is None


async def test_card_numbers_are_not_saved(desk):
    await desk.answer("ana", "My card is 4111 1111 1111 1111")
    session = await desk.sessions.get_session(app_name=APP, user_id="ana", session_id=await desk.conversation("ana"))
    text = json.dumps([event.model_dump(mode="json") for event in session.events])
    assert "4111 1111" not in text and "[card ending in 1111]" in text


async def test_forget_deletes_all_conversations(desk):
    await desk.answer("ana", "Hello")
    assert await desk.forget("ana") == 1
    assert (await desk.sessions.list_sessions(app_name=APP, user_id="ana")).sessions == []
    assert await desk.sessions.get_user_state(app_name=APP, user_id="ana") == {"last": 1}        # this stays!


def test_an_order_belongs_to_one_customer():
    assert find_order(1042, Tool("ana"))["item"].startswith("rain jacket")
    assert "error" in find_order(1042, Tool("ben"))


def test_no_case_without_an_order():
    assert "error" in open_case("broken", "exchange", Tool("ana"))
