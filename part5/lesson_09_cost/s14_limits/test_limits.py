"""The promises of this folder. No real model, no cost."""

import asyncio

import pytest
from build_or_buy import SESSION
from hotel_limit import HotelLimit
from limit import DailyLimit
from month import GROUPS, bill
from new_names import evening
from odd_day import DAYS, look
from worst_month import COPY


def play(limits, new_names, messages=300):
    return asyncio.run(evening(limits, new_names, messages))


def test_new_names_go_around_the_limit_of_the_guest():
    assert play([DailyLimit()], True) == (300, "answer")


def test_the_hotel_limit_stops_them_but_also_asha():
    answers, asha = play([DailyLimit(), HotelLimit()], True)
    assert (answers, asha) == (227, "chat closed")


def test_the_order_matters():
    # A refused message must not take money from the hotel.
    good = play([DailyLimit(), HotelLimit()], False)
    bad = play([HotelLimit(), DailyLimit()], False)
    assert good == (10, "answer")
    assert bad == (10, "chat closed")


def test_a_good_day_and_a_bad_day():
    assert look(DAYS[:10]) == "more guests"
    assert look(DAYS[:11]) == "each chat costs more"
    assert look(DAYS[:12]) == "each chat costs more"


def test_one_copy_and_one_bought_month_by_hand():
    # 730 x 3,600 seconds x (0.000024 + 0.0000025)
    assert COPY == pytest.approx(69.64, abs=0.01)
    assert bill(GROUPS["2 hotels"])[1] * SESSION == 600
