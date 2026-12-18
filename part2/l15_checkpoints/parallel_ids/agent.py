"""Stable run ids for items that can change order."""
import asyncio

from google.adk import Context, Workflow
from google.adk.workflow import node


@node
async def pack(node_input: dict):
    await asyncio.sleep(0.5)
    return f"packed {node_input['id']}"


@node(rerun_on_resume=True)
async def pack_all(ctx: Context, node_input: str):
    orders = [{"id": "A-1"}, {"id": "A-2"}, {"id": "A-3"}]
    jobs = [ctx.run_node(pack, o, run_id=f"order-{o['id']}",
                         use_sub_branch=True)
            for o in orders]
    return await asyncio.gather(*jobs)


root_agent = Workflow(
    name="parallel_ids",
    edges=[("START", pack_all)],
)
