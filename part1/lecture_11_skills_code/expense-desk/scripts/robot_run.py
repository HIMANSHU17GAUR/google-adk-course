"""The agent works on an old web page: it looks at pictures, clicks and types. A window opens with --show."""

import argparse
import asyncio
import threading

import uvicorn
from google.adk.agents import Agent
from google.adk.tools.computer_use.computer_use_toolset import ComputerUseToolset

from robot import portal
from robot.computer import Browser
from scripts.helper import Chat

PORTAL = "http://127.0.0.1:8907"
INSTRUCTION = """You enter invoices into the portal of a customer. The page is already open.
Only save drafts. Never send anything: a person looks at the draft and sends it.
At the end, say in one short sentence what you have done."""
INVOICE = "Please enter this invoice: number PB-2027-004, 14 January 2027, 1,850 euros, for the department Exhibitions."


async def main(options):
    server = uvicorn.Server(uvicorn.Config(portal.app, port=8907, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    await asyncio.sleep(1)
    portal.NEWS = options.news or portal.NEWS
    browser = Browser(PORTAL, allowed=PORTAL, forbidden="status=sent" if options.lock else "", visible=options.show)
    agent = Agent(name="portal_robot", model="gemini-3.8-flash", instruction=INSTRUCTION,
                  tools=[ComputerUseToolset(computer=browser, allow_private_network_access=True)])
    chat = Chat(agent)
    result = await chat.say(INVOICE + options.more)
    while result.waiting:
        question = result.waiting[0].args["toolConfirmation"]["hint"]
        print("the robot asks:", question)
        if input("yes or no? ") != "yes":
            print("We stop here. A person looks at the page.")
            break
        result = await chat.reply(result.waiting[0], {"confirmed": True})
    for number, step in enumerate(browser.steps, 1):
        print(f"{number:>2}. {step}")
    print("agent:  ", result.text.strip() or "(waits)")
    print("portal: ", portal.invoices or "no invoice")
    print("tokens: ", f"{sum(result.tokens):,} in {len(result.tokens)} requests")
    await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--more", default="", help="one more sentence for the task")
    parser.add_argument("--news", default="", help="another news line on the page of the portal")
    parser.add_argument("--lock", action="store_true", help="the browser refuses to send")
    parser.add_argument("--show", action="store_true", help="show the browser")
    asyncio.run(main(parser.parse_args()))
