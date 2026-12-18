"""ctx.run_node in a node without rerun_on_resume."""
from google.adk import Context, Workflow
from google.adk.workflow import node


def shout(node_input: str):
    return node_input.upper()


@node                      # missing: rerun_on_resume=True
async def orchestrate(ctx: Context, node_input: str):
    return await ctx.run_node(shout, node_input)


root_agent = Workflow(
    name="no_rerun",
    edges=[("START", orchestrate)],
)
