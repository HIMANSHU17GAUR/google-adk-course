"""Write, check with code, try again: at most 3 rounds."""
from google.adk import Agent, Event, Workflow

MAX_ROUNDS = 3
BRAND = "Thanda"           # a rule the writer is not told


def setup(node_input: str):
    return Event(output=node_input,
                 state={"product": node_input, "attempt": 0,
                        "feedback": "none"})


writer = Agent(
    name="writer",
    model="gemini-3.1-flash-lite",
    instruction="Write ONE short slogan for: {product}. "
                "Fix this feedback: {feedback}",
)


def rule_problems(text: str) -> list[str]:
    problems = []
    if BRAND not in text:
        problems.append(f"include the brand name {BRAND}")
    if len(text.split()) > 6:
        problems.append("use at most 6 words")
    if "!" in text or "*" in text:
        problems.append("plain text, no ! or *")
    return problems


def check(node_input: str, attempt: int):
    problems = rule_problems(node_input)
    if not problems:
        yield Event(output=node_input, route="ok")
    elif attempt + 1 < MAX_ROUNDS:
        yield Event(state={"attempt": attempt + 1,
                           "feedback": "; ".join(problems)})
        yield Event(output=node_input, route="retry")
    else:
        yield Event(output=node_input, route="give_up")


def publish(node_input: str):
    return Event(message=f"Approved: {node_input}")


def to_human(node_input: str):
    return Event(message=f"Still failing after {MAX_ROUNDS} "
                         f"rounds. A person will edit it.")


root_agent = Workflow(
    name="slogan_loop",
    edges=[("START", setup, writer, check),
           (check, {"retry": writer, "ok": publish,
                    "give_up": to_human})],
)
