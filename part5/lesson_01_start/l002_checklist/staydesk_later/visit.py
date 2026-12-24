"""A visitor inside Google Cloud: tries every door.

It runs as a Cloud Run job, in the same private network.
"""

import base64
import os
from urllib import error, request

URL = os.environ["STAYDESK_URL"]
TICKETS = (
    "http://metadata.google.internal/computeMetadata/v1/"
    "instance/service-accounts/default/identity?audience="
)


def ticket():
    """Google gives this job a ticket for one address."""
    ask = request.Request(
        TICKETS + URL, headers={"Metadata-Flavor": "Google"}
    )
    return request.urlopen(ask).read().decode()


def door(path, name=None, password=None):
    """Opens one address. What does the door say?"""
    # Cloud Run reads its ticket here, so that the other header
    # is free for our own password.
    headers = {"X-Serverless-Authorization": "Bearer " + ticket()}
    if password:
        pair = base64.b64encode(f"{name}:{password}".encode())
        headers["Authorization"] = "Basic " + pair.decode()
    try:
        ask = request.Request(URL + path, headers=headers)
        return request.urlopen(ask).status
    except error.HTTPError as answer:
        return answer.code


if __name__ == "__main__":
    right = os.environ["DESK_PASSWORD"]
    print("guest page                 ", door("/"))
    print("front desk, no password    ", door("/desk"))
    print("front desk, wrong password ", door("/desk", "x", "y"))
    print("front desk, right password ", door("/desk", "x", right))
    print("tickets, no password       ", door("/tickets"))
