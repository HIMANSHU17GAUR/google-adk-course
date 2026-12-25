"""The promises for bad days. No model, no cost."""

import asyncio

import app as server
import httpx
import pytest
from fastapi.testclient import TestClient
from robot import Robot, say
from staydesk.agent import root_agent
from staydesk.handover import HELP, PHONE, all_open
from staydesk.hotel_db import create


@pytest.fixture
def guest(monkeypatch):
    create("try.db").close()
    monkeypatch.setattr(root_agent.model, "inner", Robot())
    monkeypatch.setattr(root_agent.model, "seconds", 0.2)
    browser = TestClient(server.app)
    browser.get("/")
    return browser


@pytest.fixture
def no_database(guest, monkeypatch):
    monkeypatch.setenv("STAYDESK_DB", "/gone/hotel.db")


@pytest.mark.parametrize("ill", ["error", "hang"])
def test_no_model_then_the_hotel_book(guest, ill):
    [got] = say(guest, f"{ill}: when is breakfast at Seaview?")
    assert "7:00 to 10:30" in got["text"]


@pytest.mark.parametrize("ill", ["error", "hang"])
def test_no_model_and_no_page_in_the_book(guest, ill):
    say(guest, f"{ill}: what does a room cost?")
    assert len(all_open()) == 1


def test_a_guest_who_leaves_is_not_a_ticket(guest, monkeypatch):
    """ADK calls the model-error callback here, too."""
    monkeypatch.setattr(root_agent.model, "seconds", 8)

    async def leave():
        door = httpx.ASGITransport(app=server.app)
        names = {"transport": door, "base_url": "http://me"}
        async with httpx.AsyncClient(**names) as page:
            await page.get("/")
            async with asyncio.timeout(0.5):
                await page.post("/say", json={"text": "hang"})

    with pytest.raises(TimeoutError):
        asyncio.run(leave())
    assert all_open() == []


def test_no_database_and_a_fire(guest, no_database):
    assert say(guest, "There is a fire!") == [{"text": HELP}]


def test_no_database_then_the_telephone(guest, no_database):
    [got] = say(guest, "error: what does a room cost?")
    assert PHONE in got["text"]


def test_nothing_works_and_there_is_a_fire(guest, monkeypatch):
    monkeypatch.setattr(server.runner, "run_async", None)
    assert say(guest, "There is a fire!") == [{"text": HELP}]


def test_our_people_can_switch_it_off(guest):
    lock = {"auth": ("Meera", "only-for-our-tests")}
    assert guest.post("/switch/off").status_code == 401
    guest.post("/switch/off", **lock)
    assert "short break" in say(guest, "hello")[0]["text"]
    assert root_agent.model.inner.calls == 0
