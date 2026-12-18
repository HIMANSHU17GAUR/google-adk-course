"""A plugin that adds up tokens and cost for every run."""
from collections import defaultdict

from google.adk.plugins.base_plugin import BasePlugin

PRICES = {                 # USD per 1M tokens, Dec 2026
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-3.5-flash": (1.50, 9.00),
}


class CostPlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="cost")
        self.calls = defaultdict(list)    # per invocation

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        u = llm_response.usage_metadata
        if not u:
            return None
        out = ((u.candidates_token_count or 0)
               + (u.thoughts_token_count or 0))
        self.calls[callback_context.invocation_id].append(
            (callback_context.agent_name,
             llm_response.model_version or "",
             u.prompt_token_count or 0, out))
        return None                       # do not change it

    async def after_run_callback(self, *, invocation_context):
        total = 0.0
        for agent, model, t_in, t_out in self.calls.pop(
                invocation_context.invocation_id, []):
            p_in, p_out = PRICES.get(model, (0, 0))
            cost = (t_in * p_in + t_out * p_out) / 1e6
            total += cost
            print(f"  {agent:<11} {model:<22} in={t_in:<5}"
                  f" out={t_out:<5} ${cost:.5f}")
        print(f"  run total: ${total:.5f}")
