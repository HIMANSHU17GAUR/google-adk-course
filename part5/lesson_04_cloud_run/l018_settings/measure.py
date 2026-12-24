"""How does our service feel? Three measurements from inside.

It runs as a Cloud Run job, like visit.py.
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from urllib import error, request

from visit import URL, knock, ticket

QUESTION = "What does a garden-double cost from 8 to 10 January?"
BADGE = ("Authorization", "Bearer " + ticket())


def guest():
    """A new browser: a new cookie, so a new chat."""
    browser = request.build_opener(
        request.HTTPCookieProcessor(CookieJar())
    )
    browser.addheaders = [BADGE]
    return browser


def seconds(work):
    start = time.perf_counter()
    result = work()
    return time.perf_counter() - start, result


def one_chat(_):
    """Seconds until the full answer. Is the price in it?"""
    browser = guest()
    say = request.Request(
        URL + "/say",
        data=json.dumps({"text": QUESTION}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        browser.open(URL).read()
        took, answer = seconds(lambda: browser.open(say).read())
    except error.HTTPError as refused:
        return 0, refused.code
    return took, b"8,400" in answer or b"8400" in answer


def main():
    knock()  # wakes up our own network, but not StayDesk
    took, _ = seconds(lambda: guest().open(URL).read())
    print(f"first visit:   {took:5.2f} s", flush=True)
    warm = [
        seconds(lambda: guest().open(URL).read())[0] for _ in range(5)
    ]
    print(f"next visits:   {sorted(warm)[2]:5.2f} s", flush=True)
    print("guests at once   middle   slowest   right   refused")
    for guests in map(int, sys.argv[1:] or ["1", "5", "10"]):
        with ThreadPoolExecutor(guests) as pool:
            chats = list(pool.map(one_chat, range(guests)))
        refused = sum(result == 429 for _, result in chats)
        right = sum(result is True for _, result in chats)
        times = sorted(t for t, result in chats if result != 429)
        times = times or [0]  # everybody was refused
        print(
            f"{guests:>14}{times[len(times) // 2]:>7.1f} s"
            f"{times[-1]:>8.1f} s{right:>8}{refused:>10}",
            flush=True,
        )


if __name__ == "__main__":
    main()
