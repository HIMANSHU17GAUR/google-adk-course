"""A small memory with a time limit."""

import time


class TimedCache:
    """Keeps an answer for some seconds, then asks again."""

    def __init__(self, seconds, clock=time.monotonic):
        self.seconds = seconds
        self.clock = clock
        self.kept = {}  # key: (good until, value)
        self.hits = self.misses = 0

    def get(self, key, work):
        """The kept value, or a new one from work()."""
        until, value = self.kept.get(key, (0, None))
        if self.clock() < until:
            self.hits += 1
            return value
        self.misses += 1
        value = work()
        self.kept[key] = (self.clock() + self.seconds, value)
        return value

    def forget(self, key):
        """Somebody changed the original: throw our copy away."""
        self.kept.pop(key, None)
