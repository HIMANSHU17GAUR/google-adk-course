"""The nightly job deletes the old chats only. No model."""

import asyncio

from people import APP, fill, where_is
from too_old import delete_old_chats


def left_after(days):
    async def play():
        chats = await fill()
        await delete_old_chats(chats, days)
        listed = await chats.list_sessions(app_name=APP)
        await chats.close()
        return [chat.id for chat in listed.sessions]

    return asyncio.run(play())


def test_only_old_chats_go():
    assert left_after(30) == ["new-asha", "new-ravi"]


def test_nothing_goes_when_all_is_young():
    assert len(left_after(365)) == 4


def test_the_email_stays_in_the_user_state():
    """A surprise: deleting chats does not delete user: notes."""
    left_after(0)
    assert "sessions" not in where_is("asha")
    assert "user_states" in where_is("asha")
