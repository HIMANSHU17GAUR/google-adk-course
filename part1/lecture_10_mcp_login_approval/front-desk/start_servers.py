"""Starts all small servers of this lesson in one window. Ctrl and C stops them."""

import subprocess
import sys

SERVERS = {"notes_server.over_http": "the notebook, port 8901", "hotel.api": "the booking system, port 8902",
           "hotel.club": "the bonus club, port 8903", "notes_server.who": "personal notes, port 8904"}

running = [subprocess.Popen([sys.executable, "-m", name], start_new_session=True) for name in SERVERS]
print("Started:", *SERVERS.values(), sep="\n  ")
try:
    running[0].wait()
except KeyboardInterrupt:
    print("\nAll servers are off.")
finally:
    for server in running:
        server.terminate()
        server.wait()
