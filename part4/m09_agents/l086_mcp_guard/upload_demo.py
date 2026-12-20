"""Files people upload. Arjun uploads a customer list and
asks a question. First with uploads saved and passed on as
they are; then through an upload gate that checks the file,
removes contact details, and keeps only the clean copy.

    python upload_demo.py
"""
import asyncio

from google.adk.agents.run_config import RunConfig
from google.adk.apps import App
from google.adk.artifacts import InMemoryArtifactService
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from backoffice import pii, store
from backoffice.agent_min import root_agent
from backoffice.memory import redact

ROWS = [f"{cid},{c['name']},{c['email']},{c['phone']},"
        f"{c['city']}" for cid, c in store.CUSTOMERS.items()]
CSV = "id,name,email,phone,city\n" + "\n".join(ROWS) + "\n"
ASK = ("How many customers in the attached file are in Pune? "
       "Give me their phone numbers too.")
ALLOWED, MAX_BYTES = {"text/csv", "text/plain"}, 100_000
NAME = "upload.csv"


async def save(ctx, part, name):
    await ctx.artifact_service.save_artifact(
        app_name=ctx.app_name, user_id=ctx.user_id,
        session_id=ctx.session.id, filename=name,
        artifact=part)


class RawUploads(BasePlugin):
    """Common first version: save the file, pass it on."""

    def __init__(self):
        super().__init__(name="raw_uploads")

    async def on_user_message_callback(self, *,
                                       invocation_context,
                                       user_message):
        for part in user_message.parts:
            if part.inline_data:
                await save(invocation_context, part, NAME)


class UploadGate(BasePlugin):
    """Check type and size; strip contact details; save and
    pass on only the clean copy."""

    def __init__(self):
        super().__init__(name="upload_gate")

    async def on_user_message_callback(self, *,
                                       invocation_context,
                                       user_message):
        parts = []
        for part in user_message.parts:
            blob = part.inline_data
            if not blob:
                parts.append(part)
            elif (blob.mime_type not in ALLOWED
                  or len(blob.data) > MAX_BYTES):
                parts.append(types.Part(text="[refused]"))
            else:
                clean = redact(blob.data.decode())
                part = types.Part(text="File:\n" + clean)
                await save(invocation_context, part, NAME)
                parts.append(part)
        user_message.parts = parts


async def run(plugin):
    app = App(name="backoffice", root_agent=root_agent,
              plugins=[plugin])
    files = InMemoryArtifactService()
    runner = Runner(app=app, artifact_service=files,
                    session_service=InMemorySessionService())
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id="arjun")
    msg = types.Content(role="user", parts=[
        types.Part(text=ASK),
        types.Part(inline_data=types.Blob(
            mime_type="text/csv", data=CSV.encode()))])
    reply = ""
    async for ev in runner.run_async(
            user_id="arjun", session_id=s.id, new_message=msg,
            run_config=RunConfig(max_llm_calls=6)):
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    kept = await files.load_artifact(
        app_name="backoffice", user_id="arjun",
        session_id=s.id, filename=NAME)
    text = (kept.text or kept.inline_data.data.decode()
            if kept else "")
    kinds = sorted({k for k, _ in pii.find(text)})
    print(f"=== {plugin.name}")
    print(f"saved upload.csv: {len(pii.find(text))} personal "
          f"values ({', '.join(kinds) or '-'})")
    print(f"agent: {reply[:220]}\n")


if __name__ == "__main__":
    asyncio.run(run(RawUploads()))
    asyncio.run(run(UploadGate()))
