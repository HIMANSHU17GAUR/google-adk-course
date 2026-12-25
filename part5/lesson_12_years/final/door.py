"""The lock on the page of the front desk."""

import secrets

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from settings import settings

ask_browser = HTTPBasic(realm="StayDesk front desk")


def only_our_people(
    given: HTTPBasicCredentials = Depends(ask_browser),
):
    """The browser asks for a name and the password."""
    right = settings.desk_password.get_secret_value()
    if not secrets.compare_digest(
        given.password.encode(), right.encode()
    ):
        raise HTTPException(
            401,
            "Wrong password.",
            {"WWW-Authenticate": "Basic"},
        )
    return given.username
