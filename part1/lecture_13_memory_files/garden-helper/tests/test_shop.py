"""Fast tests without a model and without a network."""

from types import SimpleNamespace

import pytest
from google.adk.agents import BaseAgent
from google.adk.artifacts import FileArtifactService
from google.adk.events import Event
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.garden_helper import notebook as book
from agents.garden_helper.shop import APP, GardenShop


class Echo(BaseAgent):
    """Says how many files are in the drawer of this conversation."""

    async def _run_async_impl(self, ctx):
        names = await ctx.artifact_service.list_artifact_keys(app_name=APP, user_id=ctx.user_id, session_id=ctx.session.id)
        yield Event(author=self.name, invocation_id=ctx.invocation_id, content=types.ModelContent(f"files: {names}"))


class FakeModel:
    """A model that always finds the same three facts."""
    facts = [book.Fact(text="Nora has a dog.", about="pet"), book.Fact(text="Her husband is ill.", about="health"),
             book.Fact(text="Roses cost 5 euros for Nora.", about="money")]

    async def generate_content(self, **_):
        return SimpleNamespace(parsed=self.facts, usage_metadata=SimpleNamespace(total_token_count=1))

    async def embed_content(self, **_):
        return types.EmbedContentResponse(embeddings=[types.ContentEmbedding(values=[1.0, 0.0])])


@pytest.fixture
def shop(tmp_path, monkeypatch):
    fake = SimpleNamespace(aio=SimpleNamespace(models=FakeModel()))
    monkeypatch.setattr(book.genai, "Client", lambda: fake)
    return GardenShop(InMemorySessionService(), book.Notebook(":memory:"), FileArtifactService(tmp_path), Echo(name="echo"))


PHOTO = types.Part(inline_data=types.Blob(data=b"a photo", mime_type="image/jpeg", display_name="leaf.jpg"))


async def year(shop, customer):
    await shop.answer(customer, "march", "Hello", PHOTO)
    await shop.goodbye(customer, "march")
    for work in list(shop.work):
        await work


async def test_only_allowed_facts_are_written(shop):
    await year(shop, "nora")
    assert [text for _, _, text, _ in shop.notebook.facts(APP, "nora")] == ["Nora has a dog."]


async def test_photos_go_into_the_drawer(shop):
    assert await shop.answer("nora", "march", "Hello", PHOTO) == "files: ['leaf.jpg']"
    session = await shop.sessions.get_session(app_name=APP, user_id="nora", session_id="march")
    assert not any(part.inline_data for event in session.events if event.content for part in event.content.parts)


async def test_ole_cannot_touch_the_notes_of_nora(shop):
    await year(shop, "nora")
    assert shop.notebook.facts(APP, "ole") == []
    assert not shop.notebook.forget(APP, "ole", 1)


async def test_forget_me_deletes_everything_but_only_of_nora(shop):
    await year(shop, "nora")
    await year(shop, "ole")
    assert await shop.forget("nora") == {"files": 1, "conversations": 1, "notes": 1}
    assert shop.notebook.facts(APP, "nora") == [] and len(shop.notebook.facts(APP, "ole")) == 1
    assert await shop.answer("nora", "march", "Hello again") == "files: []"
