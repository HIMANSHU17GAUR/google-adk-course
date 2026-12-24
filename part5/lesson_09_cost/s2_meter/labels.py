"""Labels: the same question, answered by the bill of Google.

python labels.py
"""

import asyncio

import desk
from google.adk.agents.run_config import RunConfig
from google.adk.plugins.base_plugin import BasePlugin


class Look(BasePlugin):
    """Shows the labels that go to the model with the request.

    ADK adds the name of the agent after this callback, so we
    look again when the answer is there.
    """

    async def before_model_callback(
        self, *, callback_context, llm_request
    ):
        self.request = llm_request

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        print(self.request.config.labels)


SETTINGS = RunConfig(
    labels={"hotel": "seaview", "stage": "production"}
)
says = "Is a family room free tonight?"
print("One message, two calls. The stand-in model gets:")
asyncio.run(
    desk.talk(Look("look"), "lena", "seaview", says, SETTINGS)
)
