"""A learned pattern: how strange is this payment? Learned from 1,000 old payments. All of them are invented."""

import math
import random


def old_payments(count: int = 1000) -> list[tuple[list[float], int]]:
    """Each one: how many times the usual amount, at night, a new country, and was it a thief?"""
    dice, payments = random.Random(7), []
    for _ in range(count):
        thief = dice.random() < 0.1
        amount = dice.uniform(2, 12) if thief else dice.lognormvariate(0, 0.5)
        night = dice.random() < (0.6 if thief else 0.05)
        abroad = dice.random() < (0.7 if thief else 0.08)
        payments.append(([1.0, math.log(amount), float(night), float(abroad)], int(thief)))
    return payments


def strange(features: list[float], weights: list[float]) -> float:
    return 1 / (1 + math.exp(-sum(f * w for f, w in zip(features, weights))))


def learn(payments, rounds: int = 1000, step: float = 2.0) -> list[float]:
    """Look at all payments, change the weights a little bit, and again."""
    weights = [0.0] * 4
    for _ in range(rounds):
        change = [0.0] * 4
        for features, thief in payments:
            mistake = thief - strange(features, weights)
            change = [c + mistake * f for c, f in zip(change, features)]
        weights = [w + step * c / len(payments) for w, c in zip(weights, change)]
    return weights


WEIGHTS = learn(old_payments())
