"""What does it cost to open a connection? 200 times each."""

import statistics
import time

import psycopg
from pool import DB


def ask(db):
    db.execute("SELECT 1")


def ask_a_new_one():
    with psycopg.connect(DB, autocommit=True) as db:
        ask(db)


def ms(work, *what):
    start = time.perf_counter()
    work(*what)
    return (time.perf_counter() - start) * 1000


question, new = [], []
with psycopg.connect(DB, autocommit=True) as open_one:
    for _ in range(200):  # by turns: the same conditions
        question.append(ms(ask, open_one))
        new.append(ms(ask_a_new_one))
question, new = map(statistics.median, (question, new))
print(f"open connection, one small question: {question:5.2f} ms")
print(f"new connection for the same question: {new:5.2f} ms")
print(f"that is {new / question:.0f} times longer")
