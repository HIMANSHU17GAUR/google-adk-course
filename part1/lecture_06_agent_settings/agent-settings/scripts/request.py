"""What does the model really get?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask


def show_request(callback_context, llm_request):
    print("--- INSTRUCTION FOR THE MODEL")
    print(llm_request.config.system_instruction)
    print("--- THE CONVERSATION")
    for content in llm_request.contents:
        print(content.role, ":", content.parts[0].text)


agent = Agent(
    name="invoice_agent",
    model=MODEL,
    description="Checks invoices from suppliers.",
    instruction="You help the finance team. Answer in one short sentence.",
    before_model_callback=show_request,
)
print("--- ANSWER\n" + asyncio.run(ask(agent, "What is VAT?"))[0])
