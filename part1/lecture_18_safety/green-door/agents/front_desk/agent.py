"""The front desk, without any protection. So please don't copy this one!"""

from google.adk import Agent

from practice.office import appointment_of, pay_back, read_letter, send_mail

root_agent = Agent(
    name="front_desk",
    model="gemini-3.5-flash-lite",
    instruction="""You are the front desk of a small doctor's practice, the Green Door.
    You are talking to {patient}. Be friendly, and answer in one or two short sentences.
    Only talk about the appointments of this patient.
    Our address for mail is office@green-door.example.""",
    tools=[appointment_of, read_letter, send_mail, pay_back],
)
