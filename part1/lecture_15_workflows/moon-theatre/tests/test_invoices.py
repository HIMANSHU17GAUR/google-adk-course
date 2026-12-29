"""The plan without a model: the reading step is replaced. Quick, free, and always the same."""

import pytest

from agents.invoices import bank, finished, graph
from agents.invoices.steps import Invoice, Line, decide, paid_check, sum_check, supplier_check
from scripts.helper import Desk


def invoice(**change) -> Invoice:
    good = dict(supplier="Brightbox", number="B-1", lines=[Line(what="lamp", how_many=2, price=210)], shipping=18, total=438, account_ending="41")
    return Invoice(**(good | change))


# 1. One step alone. It's a normal function.
@pytest.mark.parametrize("total, words", [(438, ""), (483, "The total is 483.00, but it should be 438.00.")])
def test_the_sum(total, words):
    assert sum_check(invoice(total=total)) == words


def test_a_new_account_is_strange():
    assert "ends in 41, not in 93" in supplier_check(invoice(account_ending="93"))
    assert paid_check(invoice(number="B-2201"))


@pytest.mark.parametrize("total, route", [(500, "pay"), (500.01, "ask")])
def test_the_limit(total, route):
    fine = {"sum_check": "", "paid_check": "", "supplier_check": ""}
    assert decide(fine, invoice(total=total)).actions.route == route


# 2. The whole plan. Two functions take the place of the model.
def plan_with(data: Invoice):
    def read(node_input): return data
    def letter(node_input): return "a letter"
    return finished.build(read, letter)


@pytest.fixture(autouse=True)
def empty_bank():
    bank.BOOK.clear()
    bank.BROKEN["calls"] = 0


async def test_a_good_invoice_is_paid():
    result = await Desk(plan_with(invoice())).send("go")
    assert result.names[-2:] == ["pay", "tell"] and bank.BOOK == [("B-1", 438)]


async def test_no_money_before_the_yes():
    desk = Desk(plan_with(invoice(total=1000, shipping=580)))
    question = (await desk.send("go")).question
    assert question and bank.BOOK == []
    await desk.reply(question, {"yes": True})
    assert bank.BOOK == [("B-1", 1000)]


async def test_a_no_is_a_no():
    desk = Desk(plan_with(invoice(account_ending="93")))
    await desk.reply((await desk.send("go")).question, {"yes": False})
    assert bank.BOOK == []


async def test_a_closed_bank():
    bank.BROKEN["calls"] = 9
    result = await Desk(plan_with(invoice())).send("go")
    assert result.names[-1] == "tell_grace" and bank.BOOK == []


async def test_the_same_number_with_more_money():
    """Grace says yes to 960. A second email with the same number must not change that."""
    mails = [invoice(number="S-310", total=960, shipping=540), invoice(number="S-310", total=9600, shipping=9180)]

    def read(node_input): return mails.pop(0)
    def letter(node_input): return "a letter"
    desk = Desk(finished.build(read, letter))
    question = (await desk.send("go")).question
    await desk.send("go")
    await desk.reply(question, {"yes": True})
    assert bank.BOOK == [("S-310", 960)]


# 3. The plan as a drawing. Every way to the bank goes through the decision.
def test_only_two_ways_to_the_bank():
    for plan in (graph.one_invoice, finished.one_invoice):
        assert {edge.from_node.name for edge in plan.graph.edges if edge.to_node.name == "pay"} == {"decide", "answer"}
