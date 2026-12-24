"""Two StayDesk servers. They work all the time."""

import threading
import time

import psycopg
from hotel import connect, run


class Server(threading.Thread):
    """Writes a new guest, then looks for a guest of the other."""

    def __init__(self, name, last):
        super().__init__()
        self.name, self.last = name, last
        self.version, self.open = 1, True
        self.guests = self.errors = 0

    def one_guest(self, db, number):
        contact = f"{self.name}{number}@example.com"
        version = self.version
        db.execute(*run(version, 0, contact))
        self.last[self.name] = contact
        for other in list(self.last.values()):
            found = db.execute(*run(version, 1, other)).fetchone()
            if not found:
                raise LookupError(f"nobody knows {other}")

    def run(self):
        with connect() as db:
            while self.open:
                try:
                    self.one_guest(db, self.guests)
                except (psycopg.Error, LookupError):
                    self.errors += 1
                self.guests += 1  # we count who is finished
                time.sleep(0.004)


class Hotel:
    """Both servers together, and what has happened so far."""

    def __init__(self):
        last = {}
        self.servers = [Server(n, last) for n in ("a", "b")]
        self.before = (0, 0)
        for server in self.servers:
            server.start()

    def release(self, version, pause=0.5):
        """New code, one server after the other, like in real."""
        for server in self.servers:
            time.sleep(pause)
            server.version = version
        time.sleep(pause)

    def news(self):
        """Guests and errors since the last time we asked."""
        now = (
            sum(s.guests for s in self.servers),
            sum(s.errors for s in self.servers),
        )
        new = now[0] - self.before[0], now[1] - self.before[1]
        self.before = now
        return new

    def close(self):
        for server in self.servers:
            server.open = False
        for server in self.servers:
            server.join()
