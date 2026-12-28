"""Our small app: it gets the request for a login, opens the page of the club, and brings the answer back."""

import asyncio
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlencode

from google.adk.agents import Agent
from google.adk.auth import AuthConfig

from hotel.points import points
from scripts.helper import Chat, names

BACK = "http://127.0.0.1:8910/back"
SLEEP = int(sys.argv[1]) if sys.argv[1:] else 0


def wait_for_the_guest() -> str:
    """A tiny web server. The browser of the guest comes back here, with a code."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.server.came_back = f"http://127.0.0.1:8910{self.path}"
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h1>Thank you. You can close this page.</h1>")

        def log_message(self, *args): pass

    server = HTTPServer(("127.0.0.1", 8910), Handler)
    server.handle_request()
    server.server_close()
    return server.came_back


async def main():
    agent = Agent(name="guest_helper", model="gemini-3.8-flash", tools=[points()],
                  instruction="You help the guests of Hotel Blue Door. One short sentence.")
    chat = Chat(agent, user="ines")
    result = await chat.say("How many bonus points do I have?")
    call = result.waiting[0]
    print("waiting:  ", call.name)
    request = AuthConfig.model_validate(call.args["authConfig"])
    login = request.exchanged_auth_credential.oauth2
    link = f"{login.auth_uri}&{urlencode({'redirect_uri': BACK})}"
    print("link:     ", link[:110], "...")
    webbrowser.open(link)
    login.auth_response_uri, login.redirect_uri = await asyncio.to_thread(wait_for_the_guest), BACK
    print("came back:", login.auth_response_uri[:60], "...")
    result = await chat.reply(call, request.model_dump(mode="json", by_alias=True, exclude_none=True))
    print("agent:    ", result.text.strip())
    result = await chat.say("And how many again?")
    print("again:    ", names(result.waiting) or "no login needed,", result.text.strip())
    session = await chat.runner.session_service.get_session(app_name="hotel", user_id="ines", session_id=chat.session.id)
    for name, value in session.state.items():
        print("in the session:", [part for part in value["oauth2"] if "token" in part or "secret" in part])
    if SLEEP:
        print(f"we wait {SLEEP} seconds, the key is too old now")
        await asyncio.sleep(SLEEP)
        result = await chat.say("Please look again, how many now?")
        print("later:    ", names(result.waiting) or "no login needed,", result.text.strip())


asyncio.run(main())
