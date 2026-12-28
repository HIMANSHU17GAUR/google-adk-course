"""What do the two programs say to each other? We play the agent, and write the letters by hand."""

import json
import subprocess
import sys

server = subprocess.Popen([sys.executable, "-m", "notes_server.server"], text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def send(letter: dict) -> dict | None:
    print("\nwe:    ", json.dumps(letter)[:250])
    server.stdin.write(json.dumps({"jsonrpc": "2.0"} | letter) + "\n")
    server.stdin.flush()
    if "id" in letter:
        answer = json.loads(server.stdout.readline())["result"]
        print("server:", json.dumps(answer)[:420])
        return answer


hello = {"protocolVersion": "2025-06-18", "capabilities": {},
         "clientInfo": {"name": "our-hand", "version": "1"}}
send({"id": 1, "method": "initialize", "params": hello})
send({"method": "notifications/initialized"})
tools = send({"id": 2, "method": "tools/list"})["tools"]
print("\ntools: ", [tool["name"] for tool in tools])
send({"id": 3, "method": "tools/call", "params": {
    "name": "add_note", "arguments": {"room": 3, "text": "Wake up at 5"}}})
server.stdin.close()
server.wait()
