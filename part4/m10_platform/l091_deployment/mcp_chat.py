"""Each user's token travels to the MCP server, which decides
which tools that user can see and call. Run with tokens
shaped like Entra ID's or like Google's.

    python mcp_chat.py entra
    python mcp_chat.py google
"""
import asyncio
import logging
import sys
import threading
import time

import uvicorn
from google.adk import Agent
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StreamableHTTPConnectionParams)
from google.genai import types

import mcp_server
from backoffice.agent_v2 import MODEL
from identity import federation

VAULT = {}        # user id -> token; filled at sign-in
ASK = "Refund order A-1001 by Rs 500, the box was dented."


def headers(ctx):
    """Called for every MCP request: this user's token."""
    return {"Authorization": f"Bearer {VAULT[ctx.user_id]}"}


toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=mcp_server.URL),
    header_provider=headers)
seen = []


def offered(callback_context, llm_request):
    """Record which tools the model was offered."""
    seen[:] = [f.name for t in llm_request.config.tools or []
               for f in t.function_declarations or []]


agent = Agent(name="backoffice", model=MODEL, tools=[toolset],
              instruction="You are the back-office assistant. "
              "Use the tools you have. If none fits, say so.",
              before_model_callback=offered)


def start():
    config = uvicorn.Config(mcp_server.app(),
                            port=mcp_server.PORT,
                            log_level="warning")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()
    time.sleep(1.5)


async def main(style):
    start()
    make = {"entra": federation.entra_token,
            "google": federation.google_token}[style]
    runner = InMemoryRunner(app=App(name="backoffice",
                                    root_agent=agent))
    for user in ("meera", "arjun", "priya"):
        VAULT[user] = make(user)               # user signs in
        s = await runner.session_service.create_session(
            app_name="backoffice", user_id=user)
        msg = types.Content(role="user",
                            parts=[types.Part(text=ASK)])
        calls, reply = [], ""
        async for ev in runner.run_async(
                user_id=user, session_id=s.id, new_message=msg):
            calls += [c.name for c in ev.get_function_calls()]
            if ev.is_final_response() and ev.content:
                reply = " ".join(p.text for p in ev.content.parts
                                 if p.text and not p.thought)
        print(f"{user}: offered {seen}")
        print(f"  called {calls or '-'}")
        print(f"  agent: {reply[:150]}\n")


if __name__ == "__main__":
    logging.disable(logging.WARNING)
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1
                     else "entra"))
