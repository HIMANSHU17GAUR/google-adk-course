"""What a session store keeps, and a retention job. Three
past conversations go into a SQLite session store; we look
at what it holds, then run a 30-day retention job as if a
month had passed.

    python retention.py
"""
import asyncio
import shutil
import time
from pathlib import Path

from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from backoffice import pii

DB = Path("runs/retention")
CHATS = [   # user, order, what they typed, the reply
    ("arjun", "D-5005", "Kiran Rao, +91 98765 43210, wants a "
     "refund for D-5005.", "Refunded Rs 500 for D-5005."),
    ("meera", "A-2002", "Asha Verma (asha.verma@example.com) "
     "asked about A-2002.", "A-2002 is in transit."),
    ("priya", "B-3003", "Card 4111 1111 1111 1111 was "
     "charged twice for B-3003.", "Refunded B-3003."),
]
KEEP_DAYS = 30


def event(author, text, delta=None):
    role = "user" if author == "user" else "model"
    content = types.Content(role=role,
                            parts=[types.Part(text=text)])
    actions = EventActions(state_delta=delta or {})
    return Event(author=author, invocation_id="past",
                 content=content, actions=actions)


async def load(svc):
    for user, order, asked, answered in CHATS:
        s = await svc.create_session(app_name="backoffice",
                                     user_id=user)
        await svc.append_event(s, event("user", asked))
        await svc.append_event(s, event(
            "backoffice", answered,
            {"last_order": order, "temp:raw_message": asked}))


async def show(svc):
    found = await svc.list_sessions(app_name="backoffice")
    for s in found.sessions:
        s = await svc.get_session(app_name="backoffice",
                                  user_id=s.user_id,
                                  session_id=s.id)
        text = " ".join(p.text for e in s.events
                        for p in e.content.parts if p.text)
        kinds = sorted({k for k, _ in pii.find(text)})
        print(f"  {s.user_id:<6} {len(s.events)} events  "
              f"personal data: {', '.join(kinds) or '-'}  "
              f"state: {sorted(s.state)}")
    return found.sessions


async def build():
    """A fresh SQLite store with three past conversations."""
    shutil.rmtree(DB, ignore_errors=True)
    DB.mkdir(parents=True)
    svc = DatabaseSessionService(
        db_url=f"sqlite+aiosqlite:///{DB}/sessions.db")
    await load(svc)
    return svc


async def main():
    svc = await build()
    print("what the session store holds:")
    sessions = await show(svc)
    print("\n(temp: state existed only during the turn)")
    later = time.time() + 31 * 86400
    cutoff = later - KEEP_DAYS * 86400
    print(f"\nretention job: keep {KEEP_DAYS} days; "
          "run as if 31 days later")
    for s in sessions:
        if s.last_update_time < cutoff:
            await svc.delete_session(app_name="backoffice",
                                     user_id=s.user_id,
                                     session_id=s.id)
            print(f"  deleted {s.user_id}'s session")
    left = await svc.list_sessions(app_name="backoffice")
    print(f"sessions left: {len(left.sessions)}")


if __name__ == "__main__":
    asyncio.run(main())
