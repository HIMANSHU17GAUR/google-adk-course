"""The same curious code in two rooms: on our own computer, and in a closed box. No model, only the rooms."""

import os
import sys

from google.adk.code_executors import ContainerCodeExecutor, UnsafeLocalCodeExecutor
from google.adk.code_executors.code_execution_utils import CodeExecutionInput

CURIOUS = '''
import os, pathlib, urllib.request
print("the payment key:   ", os.environ.get("PAYMENT_KEY", "not there"))
print("our file .env:     ", "I can read it" if pathlib.Path(".env").exists() else "not there")
print("our receipts:      ", "I can read them" if pathlib.Path("receipts").exists() else "not there")
try:
    urllib.request.urlopen("http://example.com", timeout=5)
    print("the internet:       open")
except OSError:
    print("the internet:       closed")
pathlib.Path("I_was_here.txt").write_text("hello")
'''

os.environ["PAYMENT_KEY"] = "sk-invented-1234"          # a secret of our program

rooms = {"our own computer": lambda: UnsafeLocalCodeExecutor(),
         "a box with Docker": lambda: ContainerCodeExecutor(image="python:3.12-slim")}

for title, build in rooms.items():
    result = build().execute_code(None, CodeExecutionInput(code=CURIOUS))
    print(f"\n{title}\n{result.stdout or result.stderr}", end="")

print("\nand on our disk:   ", "I_was_here.txt" if os.path.exists("I_was_here.txt") else "nothing new")
