"""A visitor inside Google Cloud: knocks at StayDesk and asks.

It runs as a Cloud Run job, in the same private network.
"""

import json
import os
from http.cookiejar import CookieJar
from urllib import error, request

URL = os.environ["STAYDESK_URL"]
QUESTION = os.getenv("QUESTION", "Can I bring my dog to Seaview?")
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


def knock():
    """Without a ticket. What does the door say?"""
    try:
        return request.urlopen(URL).status
    except error.HTTPError as answer:
        return answer.code


def main():
    print("without a ticket:", knock(), flush=True)
    browser = request.build_opener(
        request.HTTPCookieProcessor(CookieJar())
    )
    browser.addheaders = [("Authorization", "Bearer " + ticket())]
    print("with a ticket:   ", browser.open(URL).status, flush=True)

    print("guest:   ", QUESTION, flush=True)
    say = request.Request(
        URL + "/say",
        data=json.dumps({"text": QUESTION}).encode(),
        headers={"Content-Type": "application/json"},
    )
    for line in browser.open(say):
        if line.startswith(b"data: "):
            message = json.loads(line[6:])
            if "text" in message:
                print("staydesk:", message["text"], flush=True)


if __name__ == "__main__":
    main()
