"""Memory and files are not part of the chat. No model."""

import asyncio

import pytest
from google.adk.artifacts import FileArtifactService
from google.adk.sessions import InMemorySessionService
from google.genai import types

from memory import ASHA, RAVI, ask, old_chat, service


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def test_another_guest_finds_nothing():
    async def play():
        memory = service("SqliteMemoryService")
        await memory.add_session_to_memory(old_chat())
        return [
            await ask(memory, who, "children")
            for who in (ASHA, RAVI)
        ]

    assert asyncio.run(play()) == [
        "We travel with two children.",
        "nothing",
    ]


def test_deleting_the_chat_keeps_the_memory_and_the_file():
    async def play():
        chats = InMemorySessionService()
        memory = service("SqliteMemoryService")
        files = FileArtifactService("store")
        chat = {**ASHA, "session_id": "last-summer"}
        await chats.create_session(**chat)
        await memory.add_session_to_memory(old_chat())
        pdf = types.Part.from_bytes(
            data=b"13,000", mime_type="application/pdf"
        )
        await files.save_artifact(
            **chat, filename="invoice.pdf", artifact=pdf
        )
        await chats.delete_session(**chat)
        return (
            await chats.get_session(**chat),
            await ask(memory, ASHA, "children"),
            await files.list_artifact_keys(**chat),
        )

    chat, remembered, files = asyncio.run(play())
    assert chat is None
    assert remembered == "We travel with two children."
    assert files == ["invoice.pdf"]
