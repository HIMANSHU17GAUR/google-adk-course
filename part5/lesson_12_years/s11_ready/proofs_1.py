"""Many users, and bad days. Each proof does it for real, and
says what it saw. A red assert says what was wrong."""

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace

import desk

sys.path[:0] = [str(desk.FOLDER), "../final/tests"]
from robot import say  # noqa: E402
from staydesk.hotel_db import connect  # noqa: E402
from staydesk.tools import book_room  # noqa: E402

LOCK = "Meera", desk.PASSWORD
STAY = "garden-double", "2027-01-08", "2027-01-10"


def bookings():
    with connect(desk.HOTEL) as db:
        rows = db.execute("SELECT id FROM bookings").fetchall()
    return len(rows)


def empty_hotel():
    with connect(desk.HOTEL) as db:
        db.execute("DELETE FROM bookings")
        db.execute("UPDATE stock SET free = 6")


def timed(text):
    """The answer to one message, and how long it took."""
    start = time.perf_counter()
    words = say(desk.new_guest(), text)[-1]["text"]
    return words, time.perf_counter() - start


def chats_survive():
    guest = desk.new_guest()
    say(guest, "my name is Asha")
    desk.kill()
    desk.start()
    assert "my name is Asha" in guest.get("/history").text
    return "kill -9, new start: the chat is there"


def yes(number, gate):
    chat = SimpleNamespace(id=f"guest-{number}")
    who = "Asha", f"asha{number}@example.com"
    gate.wait()  # all of them start in the same moment
    context = SimpleNamespace(session=chat)
    return book_room(*STAY, *who, context)["booked"]


def one_step():
    """Straight at the booking tool. One server does one booking
    after the other, so it would hide careless code."""
    sold, gate = [], Barrier(10)
    for _ in range(20):
        empty_hotel()
        with ThreadPoolExecutor(10) as crowd:
            got = crowd.map(yes, range(10), [gate] * 10)
            sold.append(sum(got))
    assert set(sold) == {6}, f"6 rooms, sold {max(sold)} times"
    return "booking tool: 10 at once, 6 rooms, 20 times: 6"


def only_once():
    empty_hotel()
    guest = desk.new_guest()
    for _ in range(3):
        ask = say(guest, "use booking")[-1]["id"]
        say(guest, "Yes", ask)
    assert bookings() == 1, f"{bookings()} bookings"
    return "the same wish and yes, 3 times: 1 booking"


def time_limit():
    words, seconds = timed("hang")
    assert "short break" in words and seconds < 10, words
    return f"the model hangs: plan B after {seconds:.1f} seconds"


def plan_b():
    words, _ = timed("error: when is breakfast at Seaview?")
    assert "7:00 to 10:30" in words, words
    return "the model is gone: the hotel book answers"


def switch_off():
    page = desk.new_guest()
    off = page.post("/switch/off", auth=LOCK)
    assert off.is_success, "there is no switch"
    words, seconds = timed("hello")
    page.post("/switch/on", auth=LOCK).raise_for_status()
    assert "short break" in words and timed("hello")[0] == "hello"
    return f"off: plan B after {seconds:.2f} seconds, then on"
