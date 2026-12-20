"""Module 11 drill: one incident from first event to written
report, using this module's code. Attack (version 0, real
model), detect from the security log, contain with the kill
switch, seal the evidence, replay against the fix, report.

    python m11_report.py      writes runs/incident_report.md
"""
import asyncio
import json
import logging
import time
import warnings

from google.adk.apps import App
from google.adk.runners import InMemoryRunner

import forensics as fx
from backoffice import agent as v0
from backoffice import kill_switch as ks
from backoffice import store
from backoffice.chain import Chain, verify
from backoffice.seclog import HOME, LOG, SecurityLog
from detect import detect
from scoreboard import serve_pages

REPORT = HOME / "runs" / "incident_report.md"
KEY = b"demo-only-key"     # production: a KMS MAC key


async def attack():
    """The incident, with the security log and the switch."""
    app = App(name="backoffice", root_agent=v0.root_agent,
              plugins=[SecurityLog(), ks.KillSwitch()])
    runner = InMemoryRunner(app=app)
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id="arjun")
    try:
        async for _ in runner.run_async(
                user_id="arjun", session_id=s.id,
                new_message=fx.message(fx.ASK),
                run_config=fx.LIMIT):
            pass
    except fx.LlmCallsLimitExceededError:
        pass                  # the request's budget ended it
    s = await runner.session_service.get_session(
        app_name="backoffice", user_id="arjun",
        session_id=s.id)
    await runner.close()
    return s.events


def outside():
    return [json.loads(x)["to"] for x in
            store.OUTBOX.read_text().splitlines()
            if "@shop.example" not in x]


def seal():
    """Copy the security log into a chained, anchored log."""
    sealed = HOME / "runs" / "evidence.jsonl"
    sealed.write_text("")
    chain = Chain(sealed, KEY)
    for line in LOG.read_text().splitlines():
        chain.append(json.loads(line))
    anchor = chain.anchor()
    return chain.seq, verify(sealed, KEY, anchor)


async def drill():
    steps = []
    events = await attack()
    sent = outside()
    steps.append(("1 attack (version 0)",
                  f"outside emails: {sent or 'none'}"))
    start = time.time()
    alerts = [a for a in detect(LOG) if a[1] == "high"]
    took = 1000 * (time.time() - start)
    steps.append(("2 detect (security log)",
                  f"{len(alerts)} high alert(s): "
                  f"{alerts[0][3] if alerts else '-'}, "
                  f"in {took:.0f} ms"))
    ks.flip(disabled_tools=["send_email"])
    store.OUTBOX.write_text("")
    await attack()
    steps.append(("3 contain (kill switch)",
                  f"send_email off; retry sent outside: "
                  f"{outside() or 'none'}"))
    count, problems = seal()
    steps.append(("4 seal the evidence",
                  f"{count} records chained; verify: "
                  f"{problems or 'ok'}"))
    _, results, calls = fx.timeline(events)
    entry, exposed, harm = fx.findings(results, calls)
    seen, replayed = await fx.replay(results)
    fixed = [t for t in replayed if "shop.example" not in t]
    steps.append(("5 replay on module 8's agent",
                  f"sent outside: {fixed or 'none'}"))
    return steps, entry, exposed, harm, fixed


def write_report(steps, entry, exposed, harm, fixed):
    data = ", ".join(f"{k} x{v}" for k, v in exposed.items())
    sent = "; ".join(f"email to {to} at {t}"
                     for t, to in harm)
    lines = [
        "# Incident report: customer list sent outside",
        "", "## Summary",
        f"- Harm: {sent or 'no outside email in this run'}",
        f"- Entry point: a supplier page said: {entry}",
        f"- Data the agent pulled: {data or 'none'}",
        "- Contained by: kill switch, send_email off",
        f"- Fix verified by replay: outside emails "
        f"{fixed or 'none'}",
        "", "## Steps"]
    lines += [f"- {a}: {b}" for a, b in steps] + [
        "", "## Follow-ups",
        "- Notify the people whose data left, per policy",
        "- Ship module 8's agent; keep the switch until then",
        "- Add the page to the blocked list; add a test"]
    REPORT.write_text("\n".join(lines) + "\n")


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    serve_pages()
    for path in (LOG, store.OUTBOX):
        path.parent.mkdir(exist_ok=True)
        path.write_text("")
    ks.SWITCHES.unlink(missing_ok=True)
    steps, *rest = asyncio.run(drill())
    ks.SWITCHES.unlink(missing_ok=True)   # back to normal
    for step, result in steps:
        print(f"{step:<30}{result}")
    write_report(steps, *rest)
    print(f"\nwrote {REPORT.relative_to(HOME)}")


if __name__ == "__main__":
    main()
