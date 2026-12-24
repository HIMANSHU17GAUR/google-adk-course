"""How long do our libraries wait, when we say nothing?"""

import inspect

import httpx
import requests
from google.genai.types import HttpOptions
from psycopg import conninfo
from psycopg_pool import ConnectionPool


def default(function, name):
    return inspect.signature(function).parameters[name].default


FOUND = {
    "httpx, each step": httpx.Client().timeout.read,
    "requests": default(requests.Session.request, "timeout"),
    "google-genai (Gemini)": HttpOptions().timeout,
    "psycopg, to connect": conninfo._DEFAULT_CONNECT_TIMEOUT,
    "psycopg pool, to borrow": default(ConnectionPool, "timeout"),
}

print("the normal limit, from the installed libraries")
for name, seconds in FOUND.items():
    text = f"{seconds:.0f} seconds" if seconds else "no limit!"
    print(f"{name:<26}{text}")
