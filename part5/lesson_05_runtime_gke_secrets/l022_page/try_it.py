"""One guest on the page: when does the first word arrive?

Start the page first:  uvicorn app:app --port 8022
"""

import json
import sys
import time
from http.cookiejar import CookieJar
from urllib import request

URL = "http://127.0.0.1:8022"
browser = request.build_opener(
    request.HTTPCookieProcessor(CookieJar())
)
browser.open(URL).read()


def say(text, answer_to=None):
    print("\nguest:   ", text)
    start, first, asked = time.perf_counter(), None, None
    ask = request.Request(
        URL + "/say",
        data=json.dumps(
            {"text": text, "answer_to": answer_to}
        ).encode(),
        headers={"Content-Type": "application/json"},
    )
    for line in browser.open(ask):
        if not line.startswith(b"data: "):
            continue
        m = json.loads(line[6:])
        now = time.perf_counter() - start
        if "add" in m and first is None:
            first = now
        if "busy" in m:
            print(f"  {now:4.1f} s  {m['busy']}")
        if "booked" in m:
            print("page:     Booked,", m["booked"]["id"])
        if "text" in m:
            print("staydesk:", m["text"])
        if "ask" in m:
            print("question:", m["ask"])
            asked = m["id"]
    end = time.perf_counter() - start
    print(f"  first word {first or end:.1f} s, all {end:.1f} s")
    return asked


for text in sys.argv[1:] or ["Can I bring my dog to Seaview?"]:
    if number := say(text):
        say("Yes", number)
