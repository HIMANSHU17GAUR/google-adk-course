"""A retry budget: retries may be 10 percent of the calls."""

import random


class Budget:
    def __init__(self, share=0.1):
        self.share = share
        self.questions = 0
        self.retries = 0

    def new_question(self):
        self.questions += 1

    def may_retry(self):
        if self.retries >= self.share * self.questions:
            return False  # too many already: tell the guest
        self.retries += 1
        return True


def evening(failing, budget, questions=1000, tries=3):
    """How many calls does the model get?"""
    random.seed(8)  # the same evening for both ways
    calls = 0
    for _ in range(questions):
        budget.new_question()
        for n in range(tries):
            calls += 1
            if random.random() >= failing:
                break  # an answer
            if n == tries - 1 or not budget.may_retry():
                break  # give up, and say sorry
    return calls


def main():
    print("1,000 questions, at most 3 tries for each")
    print("the model            no budget   10 percent")
    for name, failing in (
        ("fails 1 time in 100", 0.01),
        ("fails always", 1.0),
    ):
        free = evening(failing, Budget(share=1000))
        held = evening(failing, Budget())
        print(f"{name:<21}{free:>9,}{held:>13,}")


if __name__ == "__main__":
    main()
