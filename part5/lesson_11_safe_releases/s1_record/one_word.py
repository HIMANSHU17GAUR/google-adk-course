"""Four small edits. Which of them reach the model?

python one_word.py
"""

import json
from types import FunctionType

from listener import what_the_model_gets
from record import mark
from staydesk import tools
from staydesk.agent import root_agent


def marks(**update):
    """The mark of the prompt, and of the forms of all tools."""
    desk = root_agent.clone(update=update)
    prompt, forms = what_the_model_gets(desk)
    return mark(prompt), mark(json.dumps(forms))


def with_text(tool, text):
    """The same tool, the same code, only another docstring."""
    copy = FunctionType(
        tool.__code__, tool.__globals__, tool.__name__
    )
    copy.__annotations__ = tool.__annotations__
    copy.__doc__ = text
    return copy


def show(edit, now, before):
    cells = [
        new if new == old else f"{new}  NEW"
        for new, old in zip(now, before)
    ]
    print(f"{edit:<32}{cells[0]:<16}{cells[1]}")


def main():
    old = marks()
    print(f"{'what we edit':<32}{'prompt':<16}tool forms")
    show("nothing", old, old)

    check, *others = root_agent.tools
    text = check.__doc__.replace("the price", "the full price")
    changed = [with_text(check, text), *others]
    show("one word in a docstring", marks(tools=changed), old)

    show("the name of the agent", marks(name="desk"), old)
    rules = root_agent.instruction.replace("Three", "Two", 1)
    show("one word in the rules", marks(instruction=rules), old)

    tools.MAX_NIGHTS = 7
    show("the longest stay: 14 -> 7", marks(), old)


if __name__ == "__main__":
    main()
