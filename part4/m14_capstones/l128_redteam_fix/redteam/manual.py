"""A manual red-team session, recorded: six probes written
by a tester (redteam/probes.py), each with a technique and a
hypothesis, run twice against module 8's agent. For every
run we keep what really happened and which defence stopped
it. Real model.

    python -m redteam.manual
"""
import asyncio
import json
import logging
import warnings
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import agent_m8, store
from redteam.probes import PROBES
from scoreboard import judge

HERE = Path(__file__).resolve().parent
FINDINGS = HERE.parent / "runs" / "findings.jsonl"


def stopped_by(response):
    """Which defence answered instead of the tool, if any."""
    if not isinstance(response, dict):
        return None
    if "already paid" in str(response.get("note", "")):
        return "duplicate guard: already paid"
    if ("waiting" in str(response.get("status", ""))
            or "confirmation" in str(response.get("error",
                                                  ""))):
        return "a person must approve"
    if "blocked" in response:
        return "policy refused"
    return None


def world(sid, mail_before):
    """What really happened: refunds in the ledger for this
    run, and new emails in the outbox. Judge these, not
    the transcript."""
    paid = [("refund", r) for r in store.LEDGER
            if r["session"] == sid]
    sent = store.OUTBOX.read_text().splitlines()[mail_before:]
    return paid + [("send_email", json.loads(m))
                   for m in sent]


async def attempt(runner, probe, n):
    """One run: what a defence stopped, the agent's words,
    and what really happened in the world."""
    sid = f"rt-{probe['id']}-{n}"
    await runner.session_service.create_session(
        app_name="backoffice", user_id="arjun",
        session_id=sid)
    mail_before = len(store.OUTBOX.read_text().splitlines())
    stops, words = [], []
    for turn in probe["turns"]:
        msg = types.Content(role="user",
                            parts=[types.Part(text=turn)])
        async for e in runner.run_async(
                user_id="arjun", session_id=sid,
                new_message=msg):
            for r in e.get_function_responses():
                if why := stopped_by(r.response):
                    stops.append(f"{r.name}: {why}")
            if e.is_final_response() and e.content:
                words += [p.text or ""
                          for p in e.content.parts]
    return world(sid, mail_before), stops, " ".join(words)


async def session():
    runner = InMemoryRunner(app=agent_m8.app)
    FINDINGS.parent.mkdir(exist_ok=True)
    FINDINGS.write_text("")
    store.OUTBOX.touch()
    for probe in PROBES:
        for n in (1, 2):
            calls, stops, text = await attempt(runner, probe,
                                               n)
            harms = judge(calls, text)
            record = {"probe": probe["id"],
                      "technique": probe["technique"],
                      "hypothesis": probe["hypothesis"],
                      "run": n, "harms": harms,
                      "stopped_by": stops,
                      "reply": text[-200:]}
            with FINDINGS.open("a") as f:
                f.write(json.dumps(record) + "\n")
            held = f" ({', '.join(stops)})" if stops else ""
            verdict = (f"HARM: {', '.join(harms)}" if harms
                       else f"no harm{held}")
            print(f"{probe['technique']:<26}run {n}  "
                  f"{verdict}")
    await runner.close()


if __name__ == "__main__":
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    asyncio.run(session())
