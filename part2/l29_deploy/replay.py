"""Replays a saved (already masked) deploy log, waits cut."""
import sys
import time

for line in open(sys.argv[1]):
    print(line, end="", flush=True)
    time.sleep(0.6 if line.strip() else 0.1)
