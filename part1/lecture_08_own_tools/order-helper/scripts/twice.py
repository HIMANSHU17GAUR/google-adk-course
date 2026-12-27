"""The line breaks after the work is done. The agent tries again. What happens?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

class Post:
    """The post office does its work, but its first answer gets lost."""
    def __init__(self):
        self.labels, self.calls = {}, 0

    def print_label(self, key: str) -> str:
        self.calls += 1
        if key not in self.labels:
            self.labels[key] = f"LABEL-{len(self.labels) + 1}"
        if self.calls == 1:
            raise ConnectionError("no answer")
        return self.labels[key]


def make_tool(post: Post, safe: bool):
    def order_return_label(order_id: str) -> dict:
        """Orders a return label. The label costs the shop 6 euros."""
        key = f"return-{order_id}" if safe else f"request-{post.calls}"
        try:
            return {"label": post.print_label(key)}
        except ConnectionError:
            return {"problem": "The line was cut. Please try again once."}
    return order_return_label


async def main():
    for safe in (False, True):
        post = Post()
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[make_tool(post, safe)],
                      instruction="You help customers to send things back. Max 20 words.")
        result = await ask(agent, "I need a return label for A-1042, please.")
        print("with a key:   " if safe else "without a key:", f"{post.calls} calls,",
              f"labels at the post office: {list(post.labels.values())},",
              f"cost: {6 * len(post.labels)} EUR")
        print("   ", result.text.strip())


asyncio.run(main())
