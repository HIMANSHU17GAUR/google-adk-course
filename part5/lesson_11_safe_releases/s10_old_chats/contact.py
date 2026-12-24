"""New steps: the form asks for a contact, not for an email."""

import robot  # noqa: F401  first: the wall to Gemini
from pydantic import AliasChoices, BaseModel, Field
from staydesk import booking as before


class Wish(BaseModel):
    """What the guest wants. The model fills in this form."""

    room_type: str
    arrive: str
    leave: str
    name: str
    contact: str


class BothWish(Wish):
    """The repair: an email from an old chat is a contact, too."""

    contact: str = Field(
        validation_alias=AliasChoices("contact", "email")
    )


def quote(node_input: Wish, ctx):
    return before.quote(node_input, ctx)


def book(ctx):
    wish = ctx.state["wish"]
    wish["email"] = wish.pop("contact")
    return before.book(ctx)


def book_both(ctx):
    """The repair: the wish of an old chat has an email."""
    if "email" in ctx.state["wish"]:
        return before.book(ctx)
    return book(ctx)
