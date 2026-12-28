"""The same booking system, twice. Once with good descriptions, and once with lazy ones."""

import asyncio
import json

import httpx
from google.adk.agents import Agent
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset
from google.adk.tools.openapi_tool.auth.auth_helpers import token_to_scheme_credential

from hotel.tools import ADDRESS, KEY
from scripts.helper import ask, names

LAZY = {"listRooms": ("getData", "Gets data."), "findBookings": ("getData2", "Gets data."),
        "createBooking": ("postData", "Posts data.")}


def tools(lazy: bool) -> OpenAPIToolset:
    spec = httpx.get(f"{ADDRESS}/openapi.json").json()
    for path in spec["paths"].values():
        for method in path.values():
            if lazy and method["operationId"] in LAZY:
                method["operationId"], method["summary"] = LAZY[method["operationId"]]
                method.pop("description", None)
    scheme, credential = token_to_scheme_credential("apikey", "header", "X-Api-Key", KEY)
    return OpenAPIToolset(spec_dict=spec, auth_scheme=scheme, auth_credential=credential,
                          tool_filter=["list_rooms", "find_bookings", "create_booking", "get_data", "get_data2",
                                       "post_data"], allow_private_network_access=True)


async def main():
    for lazy in (False, True):
        agent = Agent(name="front_desk", model="gemini-3.5-flash-lite", tools=[tools(lazy)],
                      instruction="You help Leo at the front desk of a hotel. One short sentence.")
        print("\nlazy descriptions" if lazy else "\ngood descriptions", names(await agent.canonical_tools()))
        for question in ("How high is the deposit for room 7?", "Is a deposit of 60 euros enough for room 5?"):
            for _ in range(3):
                result = await ask(agent, question)
                print(f"   {names(result.calls)} {result.text.strip()[:110]}")


asyncio.run(main())
