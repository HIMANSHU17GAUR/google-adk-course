"""One guest, two copies of the page. Does the chat follow?

Start two pages first, on port 8022 and on port 8024.
"""

import json
from urllib import request

ONE, TWO = "http://127.0.0.1:8022", "http://127.0.0.1:8024"


def ask(page, cookie, path, body=None):
    data = json.dumps(body).encode() if body else None
    call = request.Request(
        page + path,
        data=data,
        headers={
            "Cookie": cookie,
            "Content-Type": "application/json",
        },
    )
    return request.urlopen(call).read().decode()


def new_guest(page):
    header = request.urlopen(page).headers["Set-Cookie"]
    return header.split(";")[0]


def lines(page, cookie):
    return len(json.loads(ask(page, cookie, "/history")))


asha, stranger = new_guest(ONE), new_guest(TWO)
ask(ONE, asha, "/say", {"text": "My name is Asha. Hello!"})
print("page 1, Asha:    ", lines(ONE, asha), "lines")
print("page 2, Asha:    ", lines(TWO, asha), "lines")
print("page 2, stranger:", lines(TWO, stranger), "lines")
reply = ask(TWO, asha, "/say", {"text": "What is my name?"})
print("page 2 answers:  ", "Asha" in reply)
