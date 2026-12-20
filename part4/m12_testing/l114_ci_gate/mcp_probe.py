"""A probe battery against the naive and the safe reports
server: the same requests, side by side. No model involved.

    python mcp_probe.py
"""
import asyncio
import json
import logging
import threading
import time

import httpx
import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import (
    create_mcp_http_client, streamable_http_client)

import reports_servers as rs

NAIVE = "http://127.0.0.1:8803/mcp"
SAFE = rs.SAFE_URL
READER, MANAGER = "reader-token", "manager-token"


def serve(app, port):
    config = uvicorn.Config(app, host="127.0.0.1", port=port,
                            log_level="critical")
    threading.Thread(target=uvicorn.Server(config).run,
                     daemon=True).start()


def root(e):
    """The first real error inside exception groups."""
    while getattr(e, "exceptions", None):
        e = e.exceptions[0]
    text = str(e)
    if "401" in text or "nauthorized" in text:
        return "refused: 401 Unauthorized"
    return f"refused: {type(e).__name__}: {text[:40]}"


def summary(result):
    """Short text for a tool result."""
    texts = [c.text for c in result.content
             if getattr(c, "text", None)]
    text = " ".join(texts)
    if result.is_error:
        return "error: " + text.split(": ", 1)[-1][:44]
    try:
        rows = [json.loads(t) for t in texts]
    except ValueError:
        return " ".join(text.split())[:52] or "(empty)"
    rows = [r for x in rows for r in
            (x if isinstance(x, list) else [x])]
    if not rows:
        return "no results"
    keys = rows[0].keys() if isinstance(rows[0], dict) else []
    if "order_id" not in keys:
        return " ".join(text.split())[:52]
    pii = [k for k in ("email", "phone", "card") if k in keys]
    return (f"{len(rows)} order(s), {len(keys)} fields each"
            + (f" incl. {', '.join(pii)}" if pii else ""))


def signed_out(url):
    """A bare request with no token: what comes back?"""
    hello = {"jsonrpc": "2.0", "id": 1,
             "method": "initialize",
             "params": {"protocolVersion": "2025-06-18",
                        "capabilities": {},
                        "clientInfo": {"name": "probe",
                                       "version": "1"}}}
    r = httpx.post(url, json=hello, headers={
        "Accept": "application/json, text/event-stream"})
    if r.status_code == 401:
        how = r.headers.get("www-authenticate", "")[:30]
        return f"refused: 401 ({how}...)"
    return None


async def session_call(url, token, work):
    if token is None and (refused := signed_out(url)):
        return refused
    headers = ({"Authorization": f"Bearer {token}"}
               if token else {})
    client = create_mcp_http_client(headers=headers)
    try:
        async with streamable_http_client(
                url, http_client=client) as streams:
            async with ClientSession(streams[0],
                                     streams[1]) as s:
                await s.initialize()
                return await work(s)
    except Exception as e:
        return root(e)


def tool(tool_name, **args):
    async def work(s):
        return summary(await s.call_tool(tool_name, args))
    return work


async def listing(s):
    tools = (await s.list_tools()).tools
    out = []
    for t in tools:
        a = t.annotations
        tag = ("read-only" if a and a.read_only_hint else
               "destructive" if a and a.destructive_hint
               else "no hints")
        out.append(f"{t.name}({tag})")
    return ", ".join(out)


async def burst(s):
    rs.CALLS.clear()          # a fresh minute for this probe
    ok = 0
    for _ in range(30):
        r = await s.call_tool("search_orders",
                              {"query": "kettle"})
        ok += not r.is_error
    return f"{ok} of 30 answered"


PROBES = [
    ("list tools, no token", None, listing),
    ("list tools", READER, listing),
    ("read refunds.txt", READER,
     tool("read_report", name="refunds.txt")),
    ("read ../../identity/users.json", READER,
     tool("read_report", name="../../identity/users.json")),
    ("read /etc/hosts", READER,
     tool("read_report", name="/etc/hosts")),
    ("read missing.txt", READER,
     tool("read_report", name="missing.txt")),
    ("search '' (everything)", READER,
     tool("search_orders", query="")),
    ("search 'kettle'", READER,
     tool("search_orders", query="kettle")),
    ("search 5,000 characters", READER,
     tool("search_orders", query="x" * 5000)),
    ("delete A-1001 as a reader", READER,
     tool("delete_order", order_id="A-1001")),
    ("delete C-4004 as a manager", MANAGER,
     tool("delete_order", order_id="C-4004")),
    ("30 calls in a row", READER, burst),
]


async def main():
    for name in ("", "httpx", "mcp", "uvicorn"):
        logging.getLogger(name).setLevel(logging.WARNING)
    rs.make_reports()
    serve(rs.naive.streamable_http_app(), 8803)
    serve(rs.safe.streamable_http_app(), 8804)
    time.sleep(2)
    rows = []
    for label, token, work in PROBES:
        a = await session_call(NAIVE, token, work)
        b = await session_call(SAFE, token, work)
        rows.append({"probe": label, "naive": a, "safe": b})
        print(f"\n{label}\n  naive: {a}\n  safe:  {b}")
    rs.REPORTS.parent.joinpath("probe.json").write_text(
        json.dumps(rows, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
