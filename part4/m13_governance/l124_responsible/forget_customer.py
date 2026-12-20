"""The right to be forgotten, in practice. A customer asks us
to delete her data. We look in every place this agent keeps
data, count what we find, erase it, and look again.

    python forget_customer.py C-04
"""
import asyncio
import json
import re
import sys
from pathlib import Path

from backoffice import store
from backoffice.memory import SafeMemory
import retention

LOGS = Path("runs/retention/agent.log")


def seed():
    """A small world that has met the customer before."""
    mail = {"to": "kiran.rao@example.com",
            "subject": "Your refund",
            "body": "Dear Kiran Rao, your refund is sent."}
    store.OUTBOX.write_text(json.dumps(mail) + "\n")
    LOGS.write_text("refund D-5005 for Kiran Rao "
                    "(kiran.rao@example.com) by arjun\n"
                    "refund B-3003 by ravi.k\n")


def terms(cid):
    c = store.CUSTOMERS[cid]
    return [c["name"], c["email"], c["phone"]]


def count(text, words):
    return sum(text.count(w) for w in words)


async def look(cid, svc, memory, words):
    found = {"customer record": int(cid in store.CUSTOMERS)}
    found["outbox"] = count(store.OUTBOX.read_text(), words)
    found["logs"] = count(LOGS.read_text(), words)
    n = 0
    for s in (await svc.list_sessions(
            app_name="backoffice")).sessions:
        s = await svc.get_session(app_name="backoffice",
                                  user_id=s.user_id,
                                  session_id=s.id)
        n += count(json.dumps([e.model_dump(mode="json")
                               for e in s.events]), words)
    found["sessions"] = n
    hits = await memory.search_memory(
        app_name="backoffice", user_id="arjun",
        query=words[0])
    found["memory"] = len(hits.memories)
    return found


async def erase(cid, svc, memory, words):
    del store.CUSTOMERS[cid]
    for order in store.ORDERS.values():
        if order["customer"] == cid:
            order["customer"] = "ERASED"
    pattern = re.compile("|".join(map(re.escape, words)))
    for path in (store.OUTBOX, LOGS):
        text = path.read_text()
        path.write_text(pattern.sub("[erased]", text))
    for s in (await svc.list_sessions(
            app_name="backoffice")).sessions:
        full = await svc.get_session(app_name="backoffice",
                                     user_id=s.user_id,
                                     session_id=s.id)
        if count(json.dumps([e.model_dump(mode="json")
                             for e in full.events]), words):
            await svc.delete_session(app_name="backoffice",
                                     user_id=s.user_id,
                                     session_id=s.id)
    hits = await memory.search_memory(
        app_name="backoffice", user_id="arjun",
        query=words[0])
    for m in hits.memories:
        await memory.delete_memory(app_name="backoffice",
                                   user_id="arjun",
                                   memory_id=m.id)


async def main(cid):
    words = terms(cid)
    svc = await retention.build()      # a store with history
    memory = SafeMemory()
    s = (await svc.list_sessions(app_name="backoffice"))
    first = await svc.get_session(
        app_name="backoffice", user_id="arjun",
        session_id=[x for x in s.sessions
                    if x.user_id == "arjun"][0].id)
    await memory.add_session_to_memory(first)
    seed()
    before = await look(cid, svc, memory, words)
    await erase(cid, svc, memory, words)
    after = await look(cid, svc, memory, words)
    print(f"\nforget {cid} ({words[0]}):")
    print(f"  {'place':<18}{'before':>7}{'after':>7}")
    for place in before:
        b, a = before[place], after[place]
        print(f"  {place:<18}{b:>7}{a:>7}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1
                     else "C-04"))
