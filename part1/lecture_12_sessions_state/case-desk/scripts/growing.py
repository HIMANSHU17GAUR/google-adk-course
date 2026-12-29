"""The same conversation, twelve questions long. How much does the model read each time?"""

import asyncio
import sys

from google.adk.sessions import InMemorySessionService
from google.adk.sessions.base_session_service import GetSessionConfig

from agents.case_desk.agent import root_agent
from scripts.helper import Chat

QUESTIONS = ("Hello, I am Ana.", "Where is order 1042?", "And order 1045?", "What did the jacket cost?",
             "And the backpack?", "How much is that together?", "The zip of the jacket is broken.",
             "Can you repair it?", "How long does that take, do you know it?", "Okay, please open the case.",
             "What is the number of my case?", "Which order was it again, the first one that I asked for?")


async def main():
    last = int(sys.argv[1]) if len(sys.argv) > 1 else None
    config = {"get_session_config": GetSessionConfig(num_recent_events=last)} if last else {}
    chat, total = Chat(root_agent, InMemorySessionService()), 0
    for number, question in enumerate(QUESTIONS, 1):
        result = await chat.say(question, **config)
        total += sum(result.tokens)
        print(f"{number:>2}. {question[:44]:<45} {max(result.tokens):>6,}  {'#' * (max(result.tokens) // 60)}")
    print("together:", f"{total:,} tokens")
    print("the last answer:", result.text)


if __name__ == "__main__":
    asyncio.run(main())
