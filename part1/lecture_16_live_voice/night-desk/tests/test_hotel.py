"""The tools and the telephone without a model: quick, free, and always the same."""

import numpy as np
import pytest

from agents.night_desk import hotel
from scripts.long_bill import sound_in
from scripts.phone import OUT, Phone
from scripts.trick import find_guest_safe


@pytest.mark.parametrize("topic, word", [("breakfast", "7 to 10"), ("WIFI", "Seagull"), ("spa", "note for Nora")])
def test_facts(topic, word):
    assert word in hotel.hotel_facts(topic)


def test_wake_up_call_is_saved():
    assert "06:15" in hotel.set_wake_up_call(7, "06:15")
    assert hotel.wake_ups[7] == "06:15"


@pytest.mark.parametrize("name", ["Miller", "Mrs. Miller", "Nobody"])
def test_the_tool_never_gives_a_room_number(name):
    assert not any(str(room) in find_guest_safe(name) for room in hotel.GUESTS)


def test_the_speaker_stops_when_the_guest_interrupts():
    phone = Phone(agent=None, quiet=True)
    phone.start, phone.desk, phone.speaking_until = -2.0, [(0.0, np.ones(OUT * 10, np.int16))], 10.0
    Phone.now = property(lambda self: 2.0)
    phone._stop_speaker()
    assert len(phone.desk[0][1]) == 2 * OUT and phone.speaking_until == 2.0


def test_a_long_call_is_much_more_expensive():
    assert sound_in(10) > 60 * sound_in(1)
    assert sound_in(10, window=4000) < sound_in(10) / 2
