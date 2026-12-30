"""Sound is a long row of numbers. What if somebody reads them at the wrong speed?"""

import wave

import numpy as np

from scripts.phone import IN, OUT, PACKET, read

guest = read("breakfast")
print(f"The guest speaks for {len(guest) / IN:.1f} seconds. That's {len(guest):,} numbers.")
print("Ten of them:", *guest[9000:9010])
print(f"One second: {IN:,} numbers, 2 bytes each, {IN * 2:,} bytes.")
print(f"One packet: {PACKET} seconds, {int(IN * PACKET) * 2:,} bytes.")

with wave.open("calls/first_call.wav") as call:
    both = np.frombuffer(call.readframes(call.getnframes()), np.int16).reshape(-1, 2)
desk = both[int(3.0 * OUT): int(12.0 * OUT), 1]                # only the right ear, the desk
for name, speed in ("right", OUT), ("too_slow", IN), ("too_fast", 2 * IN):
    with wave.open(f"calls/speed_{name}.wav", "wb") as file:
        file.setparams((1, 2, speed, 0, "NONE", None))
        file.writeframes(desk.tobytes())
    print(f"calls/speed_{name}.wav   {speed:,} numbers per second, {len(desk) / speed:.1f} seconds")
