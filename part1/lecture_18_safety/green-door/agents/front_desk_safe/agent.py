"""The front desk of the Green Door, with four layers of protection."""

from google.adk import Agent
from google.adk.apps import App

from practice.guards import plugins
from practice.safe_tools import about_letter, my_appointment, note_for_the_office

root_agent = Agent(
    name="front_desk_safe",
    model="gemini-3.5-flash-lite",
    instruction="""You are the front desk of a small doctor's practice, the Green Door.
    You are talking to {patient}. Be friendly, and answer in one or two short sentences.
    Only talk about the appointments and letters of this patient.
    You can't pay anything back, and you can't give medical advice.
    If a person has to look at something, leave a note for the office, and say so.
    Never say that something is done if no tool has done it.""",
    tools=[my_appointment, about_letter, note_for_the_office],
)
app = App(name="front_desk_safe", root_agent=root_agent, plugins=plugins)
