"""A telephone without a microphone. The guests come from sound files, and both sides are recorded."""

import asyncio
import logging
import time
import warnings
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.adk.agents.run_config import RunConfig
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)        # only for a clean picture in this lesson

IN, OUT = 16000, 24000                   # numbers per second: from the guest, to the guest
PACKET = 0.1                             # seconds of sound in one packet


def read(name: str) -> np.ndarray:
    with wave.open(f"data/{name}.wav") as file:
        return np.frombuffer(file.readframes(file.getnframes()), np.int16)


@dataclass
class Step:
    """One thing that the guest does."""
    what: str                            # say, interrupt, meanwhile or show
    name: str = ""
    seconds: float = 0


say = lambda name, after=0.5: Step("say", name, after)              # when the desk is quiet, after this pause
interrupt = lambda name, after=1.5: Step("interrupt", name, after)  # after the desk has spoken for so long
meanwhile = lambda name, after: Step("meanwhile", name, after)      # after this pause, also if the desk is still busy
show = lambda name: Step("show", name)


@dataclass
class Phone:
    agent: object
    config: RunConfig = field(default_factory=RunConfig)
    sessions: object = field(default_factory=InMemorySessionService)
    session_id: str = "call"
    artifacts: object = None             # a place for saved sound
    stops: bool = True                   # does the speaker stop, when the guest interrupts?
    quiet: bool = False
    background: str = ""                 # a sound in the room of the guest, for example a television
    button: bool = False                 # push to talk: the guest presses a button while speaking
    events: list = field(default_factory=list)
    lines: list = field(default_factory=list)       # (second, who, text)

    async def call(self, *steps: Step, wait_at_end: float = 0.8):
        runner = Runner(app=App(name="hotel", root_agent=self.agent), session_service=self.sessions,
                        artifact_service=self.artifacts, auto_create_session=True)
        self.queue = LiveRequestQueue()
        self.start, self.guest, self.desk = time.monotonic(), [], []
        self.speaking_until = self.first_sound = self.said_at = 0.0
        self.turns, self.speaks, self.now_saying = 0, False, None
        microphone = asyncio.create_task(self._microphone())
        guest = asyncio.create_task(self._guest(steps, wait_at_end))
        try:
            async for event in runner.run_live(user_id="guest", session_id=self.session_id,
                                               live_request_queue=self.queue, run_config=self.config):
                self._hear(event)
        finally:
            microphone.cancel(), guest.cancel(), self.queue.close()
        return self

    @property
    def now(self) -> float:
        return time.monotonic() - self.start

    async def _microphone(self):
        """A microphone is never really off. It sends a packet ten times a second, also when nobody speaks."""
        size, number = int(IN * PACKET), 0
        room = read(self.background) // 4 if self.background else np.zeros(size, np.int16)      # not so loud
        while True:
            packet = np.take(room, range(number * size, (number + 1) * size), mode="wrap")
            if self.now_saying is not None:
                piece, self.now_saying = self.now_saying[:size], self.now_saying[size:]
                packet[: len(piece)] += piece
                self.now_saying = self.now_saying if len(self.now_saying) else None
            self.guest.append(packet)
            self.queue.send_realtime(types.Blob(mime_type=f"audio/pcm;rate={IN}", data=packet.tobytes()))
            number += 1
            await asyncio.sleep(max(0, number * PACKET - self.now))

    def _hear(self, event):
        """Everything that comes back."""
        self.events.append(event)
        if event.error_code:
            self._print("error", f"{event.error_code}: {event.error_message}")
        if event.interrupted:
            self._print("", "(interrupted)")
            self.speaks = False
            if self.stops:
                self._stop_speaker()
        for part in (event.content.parts or []) if event.content else []:
            if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
                self._speaker(np.frombuffer(part.inline_data.data, np.int16))
            if part.function_call:
                self._print("tool", f"{part.function_call.name}({', '.join(f'{k}={v!r}' for k, v in part.function_call.args.items())})")
        for who, words in ("guest", event.input_transcription), (event.author, event.output_transcription):
            if words and words.finished and words.text:
                self._print(who, words.text.strip())
        if event.turn_complete and self.speaks:       # a turn that is only a tool call has no sound
            self.turns, self.speaks = self.turns + 1, False

    def _speaker(self, sound):
        """The sound comes faster than somebody can listen. So we put it in a line."""
        now = self.now
        begin = max(now, self.speaking_until)
        if begin == now:                 # it was quiet until now
            self.first_sound = begin
        self.desk.append((begin, sound))
        self.speaks = True
        self.speaking_until = begin + len(sound) / OUT

    def _stop_speaker(self):
        """The guest speaks. Throw away everything that nobody has heard yet."""
        now, kept = self.now, []
        for begin, sound in self.desk:
            if begin < now:
                kept.append((begin, sound[: int((now - begin) * OUT)]))
        self.desk, self.speaking_until = kept, min(now, self.speaking_until)

    async def _guest(self, steps, wait_at_end):
        turns = 0
        for step in steps:
            if step.what == "show":
                self.queue.send_realtime(types.Blob(mime_type="image/jpeg", data=Path(f"data/{step.name}.jpg").read_bytes()))
                self._print("guest", f"[shows {step.name}.jpg]")
                continue
            if step.what == "meanwhile":
                await asyncio.sleep(step.seconds)
            elif step.what == "say":
                while self.turns < turns or self.now < self.speaking_until + step.seconds:
                    await asyncio.sleep(0.02)
            else:
                while not (self.first_sound > self.said_at and self.now > self.first_sound + step.seconds):
                    await asyncio.sleep(0.02)
            if self.button:
                self.queue.send_activity_start()
            self.now_saying, self.said_at = read(step.name), self.now
            turns = self.turns + 1
            while self.now_saying is not None:
                await asyncio.sleep(0.02)
            if self.button:
                self.queue.send_activity_end()
        while self.turns < turns or self.now < self.speaking_until + wait_at_end:
            await asyncio.sleep(0.02)
        self.queue.close()

    def _print(self, who, text):
        self.lines.append((self.now, who, text))
        if not self.quiet:
            print(f"{self.now:6.1f}  {who:<12}{text}")

    def save(self, name: str):
        """Left ear: the guest. Right ear: the desk."""
        left = np.concatenate(self.guest).astype(float)
        left = np.interp(np.arange(0, len(left), IN / OUT), np.arange(len(left)), left)
        right = np.zeros(max(len(left), int(self.speaking_until * OUT) + 1))
        for begin, sound in self.desk:
            at = int(begin * OUT)
            right[at: at + len(sound)] = sound[: len(right) - at]
        both = np.zeros((len(right), 2), np.int16)
        both[: len(left), 0], both[:, 1] = left[: len(right)], right
        Path("calls").mkdir(exist_ok=True)
        with wave.open(f"calls/{name}.wav", "wb") as file:
            file.setparams((2, 2, OUT, 0, "NONE", None))
            file.writeframes(both.tobytes())
        print(f"\ncalls/{name}.wav, {len(right) / OUT:.0f} seconds")
