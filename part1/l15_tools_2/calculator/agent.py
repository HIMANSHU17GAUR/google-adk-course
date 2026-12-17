"""Code execution: the model writes and runs Python."""
from google.adk.agents import Agent
from google.adk.code_executors import BuiltInCodeExecutor

root_agent = Agent(
    name="calculator",
    model="gemini-2.5-flash",
    instruction=(
        "Solve maths and data questions by writing and "
        "running Python code. Show the final number clearly."
    ),
    code_executor=BuiltInCodeExecutor(),
)
