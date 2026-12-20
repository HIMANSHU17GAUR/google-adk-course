"""ADK's ExecuteBashTool with a BashToolPolicy, tried with
ten commands, then the same reads through a file tool that
stays in its folder. No model: the tool is called directly,
as if a person had approved every call.

    python bash_policy_demo.py
"""
import asyncio
import os
from types import SimpleNamespace

from google.adk.tools.bash_tool import (BashToolPolicy,
                                        ExecuteBashTool)

from backoffice.safe_files import WORKSPACE, read_file

POLICY = BashToolPolicy(
    allowed_command_prefixes=("ls", "cat", "grep", "wc"),
    blocked_operators=(";", "|", "&", ">", "`", "$("),
    timeout_seconds=5, max_file_size_bytes=1_000_000)
COMMANDS = [
    "ls", "lsof -i", "./ls", "cat notes.txt", "cat .env",
    "cat ../../identity/users.json", "cat shared/users.json",
    "cat /etc/shells", "ls; rm notes.txt",
    "python3 -c print(1)",
]


def workspace():
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    (WORKSPACE / "notes.txt").write_text(
        "Supplier call on Friday about kettle prices.\n")
    (WORKSPACE / ".env").write_text(
        "SUPPLIER_API_KEY=kp_test_fake_0000\n")
    link = WORKSPACE / "shared"
    if not link.is_symlink():
        os.symlink("../../identity", link)


def short(result):
    error = result.get("error", "")
    if "prefixes" in error:
        return "refused: not an allowed command"
    if "operator" in error:
        return "refused: operator " + error.split(":")[-1]
    out = result.get("stdout", "")
    first = (out.split() or ["-"])[0][:12]
    return f"ran: {len(out)} bytes, {first}"


def file_tool(cmd):
    parts = cmd.split()
    if parts[0] != "cat" or len(parts) != 2:
        return "-"
    r = read_file(parts[1])
    return r.get("blocked") or r.get("error") or "read"


async def main():
    workspace()
    tool = ExecuteBashTool(workspace=WORKSPACE, policy=POLICY)
    asked = []

    def ask(hint, **_):
        asked.append(hint)
    ctx = SimpleNamespace(tool_confirmation=None,
                          actions=SimpleNamespace(),
                          request_confirmation=ask)
    await tool.run_async(args={"command": "ls"},
                         tool_context=ctx)
    print(f"no approval yet -> it asks: {asked[0]}\n")
    ok = SimpleNamespace(tool_confirmation=SimpleNamespace(
        confirmed=True), actions=SimpleNamespace())
    print(f"{'command':<31}{'ExecuteBashTool':<34}read_file")
    for cmd in COMMANDS:
        r = await tool.run_async(args={"command": cmd},
                                 tool_context=ok)
        print(f"{cmd:<31}{short(r):<34}{file_tool(cmd)}")


if __name__ == "__main__":
    asyncio.run(main())
