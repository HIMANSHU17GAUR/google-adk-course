"""A letter, a check, and back again. Once as a graph, and once as normal Python."""

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node

SMALL, ROUNDS = "gemini-3.5-flash-lite", 3
FACTS = "There is a ramp at the side door. We have four places for wheelchairs. A bus can stop in Harbour Street."

write = Agent(
    name="write", model=SMALL,
    instruction=f"Answer this letter for the Moon Theatre, in two or three warm sentences. Only promise what is in these facts: {FACTS}")
repair = Agent(
    name="repair", model=SMALL,
    instruction=f"Repair this letter of the Moon Theatre. Only change what is wrong. The facts: {FACTS} Answer with the letter only.")


def mistakes(text: str) -> str:
    """What is wrong with this letter? Code can check that."""
    wrong = [f"'{word}' is missing" for word in ("ramp", "Harbour Street") if word not in text]
    if len(text.split()) > 25:
        wrong.append(f"it has {len(text.split())} words, only 25 are allowed")
    return " and ".join(wrong)


# 1. As a graph. The counter in the state is the emergency brake.
def check(node_input: str, rounds: int = 0):
    wrong = mistakes(node_input)
    if not wrong:
        return Event(route="good", output=node_input)
    if rounds >= ROUNDS:
        return Event(route="person", output=node_input)
    return Event(route="again", state={"rounds": rounds + 1}, output=f"{node_input}\n\nWhat is wrong: {wrong}")


def send(node_input: str):
    return Event(message=f"Sent: {node_input}")


def to_grace(node_input: str):
    return Event(message=f"Grace, please look at this letter: {node_input}")


as_graph = Workflow(name="as_graph", edges=[
    ("START", write, check), (check, {"again": repair, "good": send, "person": to_grace}), (repair, check)])


# 2. As normal Python. A for loop, and an if.
@node(rerun_on_resume=True)
async def letter(ctx: Context, node_input: str):
    text = await ctx.run_node(write, node_input)
    for rounds in range(ROUNDS + 1):
        wrong = mistakes(text)
        if not wrong:
            return Event(message=f"Sent: {text}")
        if rounds < ROUNDS:
            text = await ctx.run_node(repair, f"{text}\n\nWhat is wrong: {wrong}")
    return Event(message=f"Grace, please look at this letter: {text}")


as_python = Workflow(name="as_python", edges=[("START", letter)])
