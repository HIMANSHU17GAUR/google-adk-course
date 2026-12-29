"""Plans that can't work. ADK finds the mistake before the first customer comes."""

from google.adk import Workflow
from google.adk.workflow import node


def write(node_input): return "a text"
def check(node_input): return "okay"
def lost(node_input): return "nobody finds me"


PLANS = {
    "a circle without a way out": [("START", write, check), (check, write)],
    "two steps with the same name": [("START", write, node(check, name="write"))],
    "a step without a way to it": [("START", write), (check, lost)],
}

for title, edges in PLANS.items():
    try:
        Workflow(name="plan", edges=edges)
    except ValueError as error:
        print(f"\n===== {title}")
        print(str(error).split("Value error, ")[1].split(" [type=")[0][:330])
