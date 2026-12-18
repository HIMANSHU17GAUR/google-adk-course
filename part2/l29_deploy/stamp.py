"""Adds elapsed time to every line (for the recording)."""
import sys
import time

start = time.time()
for line in sys.stdin:
    took = int(time.time() - start)
    print(f"[{took // 60}:{took % 60:02d}] {line}", end="", flush=True)
