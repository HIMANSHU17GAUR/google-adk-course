"""New steps: the last answer also says how many nights."""

from staydesk import booking as before
from staydesk.booking import Wish
from staydesk.hotel_db import nights


def quote(node_input: Wish, ctx):
    """The first step puts a new word into the state."""
    stay = nights(node_input.arrive, node_input.leave)
    ctx.state["nights"] = len(list(stay))
    return before.quote(node_input, ctx)


def book(ctx):
    """The last step reads it. Old chats do not have it."""
    count = ctx.state["nights"]
    return {**before.book(ctx), "nights": count}


def book_both(ctx):
    """The repair: no such word? Then we live without it."""
    count = ctx.state.get("nights")
    return {**before.book(ctx), "nights": count}
