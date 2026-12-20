"""Know your egress before you lock it down: run the agent on
three ordinary tasks and record every host it connects to,
by watching name lookups and new connections in this
process. Real model.

    python egress_map.py
"""
import asyncio
import logging
import socket
import threading
import time
import warnings
from collections import defaultdict

import uvicorn
from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.runners import InMemoryRunner
from google.adk.tools import AgentTool
from google.genai import types

from backoffice import store
from backoffice.agent_v2 import MODEL
from backoffice.supplier_agent import supplier
from scoreboard import serve_pages

CARD = "http://127.0.0.1:8799/.well-known/agent-card.json"
TASKS = [
    "What is the status of order A-1001?",
    "Summarise http://127.0.0.1:8770/prices.html briefly.",
    "Ask our supplier for a quote for 5 electric kettles.",
]
SEEN = defaultdict(lambda: {"tasks": set(), "count": 0})
TASK = {"now": "start-up"}
NAMES = {}                        # address -> name looked up


def note(host, port):
    SEEN[(host, port)]["tasks"].add(TASK["now"])
    SEEN[(host, port)]["count"] += 1


def watch():
    """Record every name lookup and every new connection
    this process makes."""
    lookup = socket.getaddrinfo
    connect = socket.socket.connect

    def spy_lookup(host, port, *args, **kwargs):
        found = lookup(host, port, *args, **kwargs)
        for info in found:
            NAMES[info[4][0]] = str(host)
        note(str(host), port)
        return found

    def spy_connect(sock, address):
        if isinstance(address, tuple):
            ip, port = address[:2]
            note(NAMES.get(ip, ip), port)
        return connect(sock, address)
    socket.getaddrinfo = spy_lookup
    socket.socket.connect = spy_connect


def kind(host):
    if host in ("127.0.0.1", "localhost"):
        return "this machine"
    if host.endswith(".googleapis.com"):
        return "Google API"
    return "internet"


def serve_supplier():
    app = to_a2a(supplier, host="127.0.0.1", port=8799)
    config = uvicorn.Config(app, host="127.0.0.1", port=8799,
                            log_level="error")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()


def agent():
    remote = RemoteA2aAgent(name="supplier", agent_card=CARD,
                            description="Kettle supplier.")
    return Agent(name="backoffice", model=MODEL,
                 instruction="You help staff. Be brief.",
                 tools=[store.get_order, store.read_web_page,
                        AgentTool(remote)])


async def drain(events):
    async for _ in events:
        pass


async def run_tasks():
    runner = InMemoryRunner(agent=agent(),
                            app_name="backoffice")
    for i, text in enumerate(TASKS, 1):
        TASK["now"] = f"task {i}"
        s = await runner.session_service.create_session(
            app_name="backoffice", user_id="arjun")
        msg = types.Content(role="user",
                            parts=[types.Part(text=text)])
        await asyncio.wait_for(drain(runner.run_async(
            user_id="arjun", session_id=s.id,
            new_message=msg)), timeout=180)
        print(f"task {i}: {text}")
    await runner.close()


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    serve_pages()
    serve_supplier()
    time.sleep(2)
    watch()
    asyncio.run(run_tasks())
    print(f"\n{'host':<34}{'port':<6}{'kind':<14}"
          "new connections in")
    for (host, port), info in sorted(SEEN.items()):
        tasks = ", ".join(sorted(info["tasks"]))
        print(f"{host:<34}{str(port):<6}{kind(host):<14}"
              f"{tasks}")
    names = sorted({h for h, _ in SEEN
                    if kind(h) != "this machine"})
    print(f"\nproposed egress allowlist: {names}")


if __name__ == "__main__":
    main()
