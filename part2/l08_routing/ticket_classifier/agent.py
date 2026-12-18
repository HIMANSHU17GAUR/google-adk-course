"""ClassifierNode (ADK labs): probabilities, a threshold."""
from google.adk import Event, Workflow
from google.adk.labs.classifiers import (
    Binary, Choice, ClassifierNode, LlmClassifier)

clf = LlmClassifier(model="gemini-3.1-flash-lite")

team = ClassifierNode(
    name="team", classifier=clf, answer_key="team_answer",
    question=Choice(
        instructions="Which team should handle this ticket?",
        criteria={"billing": "Payments, refunds, invoices",
                  "tech": "Errors, bugs, app not working",
                  "other": "Anything else"}))

urgent = ClassifierNode(
    name="urgent", classifier=clf, threshold=0.7,
    answer_key="urgent_answer",
    question=Binary(instructions="Is the service down "
                    "or is the customer losing money?"))


def billing_q():
    return Event(message="Billing queue.")


def human_q():
    return Event(message="Human queue.")


def page_now():
    return Event(message="Page on-call now!")


def tech_q():
    return Event(message="Tech queue, normal priority.")


root_agent = Workflow(
    name="ticket_classifier",
    edges=[
        ("START", team),
        (team, {"billing": billing_q, "tech": urgent,
                "other": human_q}),
        (urgent, {True: page_now, False: tech_q}),
    ],
)
