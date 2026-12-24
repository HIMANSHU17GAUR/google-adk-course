"""The disk was full, the backup file is only half. Who sees it?

python cut_file.py
Run restore_test.py first: we use its file.
"""

import subprocess
from pathlib import Path

from pg import fresh

whole = Path("staydesk.dump").read_bytes()
half = Path("half.dump")
half.write_bytes(whole[: len(whole) // 2])


def try_it(title, *command):
    """Runs a command. Exit code 0 means: all is well."""
    done = subprocess.run(command, capture_output=True, text=True)
    print(f"{title:24} exit code {done.returncode}")
    if done.stderr:
        print("   ", done.stderr.splitlines()[0])


print(f"the file is there:       {half.stat().st_size:,} bytes")
try_it("pg_restore --list", "pg_restore", "--list", str(half))
try_it(
    "a real restore",
    "pg_restore",
    "--exit-on-error",
    "-d",
    fresh("s10_half"),
    str(half),
)
half.unlink()
