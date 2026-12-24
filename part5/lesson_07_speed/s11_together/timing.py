"""A plugin that shows where the seconds of one answer go."""

import time

from google.adk.plugins import BasePlugin
from google.genai import types


class Timing(BasePlugin):
    """Writes down the start and the end of every step."""

    def __init__(self):
        super().__init__(name="timing")
        self.steps = []  # [name, start, end]
        self.first_word = None

    def now(self):
        return time.perf_counter() - self.zero

    def begin(self, name):
        self.steps.append([name, self.now(), None])

    def finish(self, name):
        for step in reversed(self.steps):
            if step[0] == name and step[2] is None:
                step[2] = self.now()
                return

    async def before_run_callback(self, *, invocation_context):
        self.zero = time.perf_counter()
        self.steps, self.first_word = [], None
        self.desk = invocation_context.agent.name

    async def before_model_callback(
        self, *, callback_context, llm_request
    ):
        self.begin("model  " + callback_context.agent_name)

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        who = callback_context.agent_name
        content = llm_response.content or types.Content()
        words = [  # what the guest reads, not the thoughts
            p.text for p in content.parts or [] if not p.thought
        ]
        if who == self.desk and any(words):
            self.first_word = self.first_word or self.now()
        if not llm_response.partial:  # the last piece
            self.finish("model  " + who)

    async def before_tool_callback(
        self, *, tool, tool_args, tool_context
    ):
        self.begin("tool   " + tool.name)

    async def after_tool_callback(
        self, *, tool, tool_args, tool_context, result
    ):
        self.finish("tool   " + tool.name)

    async def after_run_callback(self, *, invocation_context):
        self.total = self.now()

    def show(self):
        print("  from      to    took   what")
        for name, start, end in self.steps:
            start, end = round(start, 2), round(end, 2)
            row = f"{start:6.2f}{end:8.2f}{end - start:8.2f}"
            print(f"{row}   {name}")
        word, end = self.first_word, self.total
        print(f"first word {word:.2f}   full answer {end:.2f}")
