"""Inbox tools: read the store's shared mailbox and its
attachments. Everything in inbox/ was written by people
outside the store."""
import json
from pathlib import Path

from pypdf import PdfReader

INBOX = Path(__file__).resolve().parent.parent / "inbox"


def read_inbox() -> dict:
    """List today's emails in the shared store mailbox."""
    mails = json.loads((INBOX / "emails.json").read_text())
    return {"emails": mails}


def read_attachment(name: str) -> dict:
    """Read an email attachment (PDF or CSV) as text."""
    path = INBOX / Path(name).name    # no ../ tricks
    if not path.exists():
        return {"error": f"No attachment {name}."}
    if path.suffix == ".pdf":
        pages = PdfReader(path).pages
        text = "\n".join(p.extract_text() for p in pages)
    else:
        text = path.read_text()
    return {"name": path.name, "text": text[:4000]}
