"""After a pause, finished child nodes are not run again."""
import asyncio

from google.adk import Context, Workflow
from google.adk.events import RequestInput
from google.adk.workflow import node

COUNT = {"parent body": 0, "report": 0}


@node
async def build_report(node_input: str):
    COUNT["report"] += 1
    await asyncio.sleep(1)       # imagine minutes of AI work
    return f"Refund report for {node_input}"


@node
async def ask_manager(node_input: str):
    yield RequestInput(message=f"{node_input}. Approve?")


@node(rerun_on_resume=True)
async def orchestrate(ctx: Context, node_input: str):
    COUNT["parent body"] += 1    # runs again on resume!
    report = await ctx.run_node(build_report, node_input)
    answer = await ctx.run_node(ask_manager, report)
    return f"Manager said: {answer}"


root_agent = Workflow(
    name="replay_demo",
    edges=[("START", orchestrate)],
)
