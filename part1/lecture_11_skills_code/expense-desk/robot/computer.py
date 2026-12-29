"""The hands and the eyes: a browser that ADK can move. Each action ends with a new picture for the model."""

import asyncio
from urllib.parse import urlsplit

from google.adk.tools.computer_use.base_computer import BaseComputer, ComputerEnvironment, ComputerState
from playwright.async_api import async_playwright

SIZE = (1280, 686)
KEYS = {"enter": "Enter", "tab": "Tab", "escape": "Escape", "backspace": "Backspace", "delete": "Delete",
        "control": "ControlOrMeta", "ctrl": "ControlOrMeta", "shift": "Shift", "alt": "Alt",
        "down": "ArrowDown", "up": "ArrowUp", "left": "ArrowLeft", "right": "ArrowRight"}


class Browser(BaseComputer):
    def __init__(self, start: str, allowed: str, forbidden: str = "", visible: bool = False):
        self.start, self.allowed, self.forbidden, self.visible, self.steps = start, allowed, forbidden, visible, []

    async def initialize(self):
        self.play = await async_playwright().start()
        only = f"--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE {urlsplit(self.allowed).hostname}"   # finds no other host
        self.browser = await self.play.chromium.launch(headless=not self.visible, args=[only])
        context = await self.browser.new_context(viewport={"width": SIZE[0], "height": SIZE[1]}, service_workers="block")
        await context.route("**/*", self.guard)
        self.page = await context.new_page()
        await self.page.goto(self.start)

    async def guard(self, route):
        """The lock: only the allowed address, and never a form with the forbidden text."""
        sent = route.request.post_data or ""
        other = urlsplit(route.request.url)[:2] != urlsplit(self.allowed)[:2]
        if other or (self.forbidden and self.forbidden in sent):
            self.steps.append("LOCKED: this request does not leave the browser")
            return await route.fulfill(status=403, body="Locked by our own program. Only drafts are allowed.")
        await route.continue_()

    async def close(self):
        await self.browser.close()
        await self.play.stop()

    async def environment(self): return ComputerEnvironment.ENVIRONMENT_BROWSER
    async def screen_size(self): return SIZE

    async def current_state(self) -> ComputerState:
        await asyncio.sleep(0.4)
        return ComputerState(screenshot=await self.page.screenshot(), url=self.page.url)

    async def done(self, step: str) -> ComputerState:
        self.steps.append(step)
        return await self.current_state()

    async def open_web_browser(self): return await self.done("open the browser")

    async def click_at(self, x: int, y: int):
        await self.page.mouse.click(x, y)
        return await self.done(f"click at {x}, {y}")

    async def hover_at(self, x: int, y: int):
        await self.page.mouse.move(x, y)
        return await self.done(f"move to {x}, {y}")

    async def type_text(self, text: str, press_enter: bool = False, clear_before_typing: bool = False):
        if clear_before_typing:
            await self.page.keyboard.press("ControlOrMeta+A")
        await self.page.keyboard.type(text)
        if press_enter:
            await self.page.keyboard.press("Enter")
        return await self.done(f"type: {text}")

    async def type_text_at(self, x: int, y: int, text: str, press_enter: bool = False, clear_before_typing: bool = True):
        await self.page.mouse.click(x, y)
        return await self.type_text(text, press_enter, clear_before_typing)

    async def key_combination(self, keys: list[str]):
        await self.page.keyboard.press("+".join(KEYS.get(key.lower(), key) for key in keys))
        return await self.done(f"keys: {'+'.join(keys)}")

    async def scroll_document(self, direction: str):
        return await self.scroll_at(SIZE[0] // 2, SIZE[1] // 2, direction, 400)

    async def scroll_at(self, x: int, y: int, direction: str, magnitude: int):
        await self.page.mouse.move(x, y)
        sign = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[direction]
        await self.page.mouse.wheel(sign[0] * magnitude, sign[1] * magnitude)
        return await self.done(f"scroll {direction}")

    async def drag_and_drop(self, x: int, y: int, destination_x: int, destination_y: int):
        await self.page.mouse.move(x, y)
        await self.page.mouse.down()
        await self.page.mouse.move(destination_x, destination_y)
        await self.page.mouse.up()
        return await self.done("drag and drop")

    async def wait(self, seconds: int):
        await asyncio.sleep(min(seconds, 5))
        return await self.done(f"wait {seconds} seconds")

    async def navigate(self, url: str):
        try:
            await self.page.goto(url)
        except Exception:
            return await self.done(f"open {url}: closed")
        return await self.done(f"open {url}")

    async def go_back(self):
        await self.page.go_back()
        return await self.done("back")

    async def go_forward(self):
        await self.page.go_forward()
        return await self.done("forward")

    async def search(self): return await self.navigate(self.start)
