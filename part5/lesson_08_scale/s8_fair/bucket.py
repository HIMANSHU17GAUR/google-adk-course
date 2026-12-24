"""A token bucket for each guest.

Every message costs one token. The bucket is small, and it
fills up slowly. An empty bucket means: please wait a moment.
"""

import time


class Buckets:
    def __init__(
        self, size=5, per_second=0.5, clock=time.monotonic
    ):
        self.size = size  # so many messages at once
        self.per_second = per_second  # so many new tokens
        self.clock = clock
        self.guests = {}  # name: (tokens, at what time)

    def allow(self, guest):
        """Takes one token. False: the bucket is empty."""
        now = self.clock()
        tokens, before = self.guests.get(guest, (self.size, now))
        tokens += (now - before) * self.per_second
        tokens = min(tokens, self.size)  # it cannot overflow
        allowed = tokens >= 1
        if allowed:
            tokens -= 1
        self.guests[guest] = (tokens, now)
        return allowed
