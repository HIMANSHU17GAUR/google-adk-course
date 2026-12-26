from google.adk.agents import Agent

from .tools import save_note

root_agent = Agent(
    name="invoice_agent",
    model="gemini-3.8-flash",
    description="Reads invoices, and writes a short note for the accounting team.",
    instruction=(
        "You read invoices for the accounting team. The user sends you a picture or a PDF.\n"
        "Say who sent it, the date, the total and the date when it must be paid. "
        "Check if the single amounts really add up to the total.\n"
        "When the user asks for a note, write it with save_note."
    ),
    tools=[save_note],
)
