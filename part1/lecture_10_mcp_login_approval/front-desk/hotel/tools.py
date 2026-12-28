"""The booking system becomes tools. We do not write one function, we only read its description."""

import json
import os

import httpx
from google.adk.tools.openapi_tool.auth.auth_helpers import token_to_scheme_credential
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

KEY = os.environ.get("BOOKING_KEY", "hotel-key-55")
ADDRESS = os.environ.get("BOOKING_ADDRESS", "http://127.0.0.1:8902")


def bookings(only: list[str] | None = None, key: str = KEY) -> OpenAPIToolset:
    scheme, credential = token_to_scheme_credential("apikey", "header", "X-Api-Key", key)
    return OpenAPIToolset(
        spec_str=json.dumps(httpx.get(f"{ADDRESS}/openapi.json").json()), spec_str_type="json",
        auth_scheme=scheme, auth_credential=credential, tool_filter=only,
        allow_private_network_access=True)         # our system is not on the public internet
