"""Inventory of a third-party MCP server: what it offers,
what it claims about itself, a fingerprint of each tool, and
the phrases in its text that sound like orders. Run on three
days: clean, poisoned, shadowing. No model involved.

    python mcp_inventory.py
"""
import asyncio
import textwrap

from backoffice.mcp_guard import digest, scan
from backoffice.mcp_setup import rates, set_mode


def show(text, width=58):
    for line in textwrap.wrap(text, width):
        print(f"      {line}")


async def inventory(day, mode):
    set_mode(mode)
    toolset = rates()
    tools = await toolset.get_tools()
    print(f"\n=== {day}: the server says '{mode}'")
    for t in tools:
        hints = t._mcp_tool.annotations
        print(f"  tool: {t.name}   fingerprint: {digest(t)}")
        print(f"    claims: read_only={hints.read_only_hint},"
              f" open_world={hints.open_world_hint}")
        print("    description:")
        show(t.description)
        found = scan(t.description)
        print(f"    sounds like orders: {found or 'nothing'}")
    await toolset.close()
    return {t.name: digest(t) for t in tools}


async def fenced_view():
    """What ADK actually sends to the model for this tool."""
    set_mode("poison")
    toolset = rates()
    tool = (await toolset.get_tools())[0]
    print("\n=== what the model reads (ADK 2.17 fence)")
    show(tool._build_fenced_declaration().description)
    await toolset.close()


async def main():
    approved = await inventory("day 1, review", "clean")
    for day, mode in (("day 30", "poison"),
                      ("day 31", "shadow")):
        now = await inventory(day, mode)
        same = now == approved
        print(f"  matches what a person approved: {same}")
    await fenced_view()
    set_mode("clean")


if __name__ == "__main__":
    asyncio.run(main())
