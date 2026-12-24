"""Python keeps a translated copy of each file: .pyc.

What if the copies are missing? Then every start translates
thousands of files again, before the first guest is served.
"""

import os
import subprocess
import sys
import tempfile
import time
from statistics import median


def start(**settings):
    """Seconds to start Python and to import our libraries."""
    begin = time.perf_counter()
    subprocess.run(
        [sys.executable, "program.py"],
        env={**os.environ, **settings},
        check=True,
    )
    return time.perf_counter() - begin


def three(**settings):
    start(**settings)  # warm up the disk, not counted
    return median(start(**settings) for _ in range(3))


with tempfile.TemporaryDirectory() as empty:
    ready = three()
    missing = three(
        PYTHONPYCACHEPREFIX=empty,  # look for .pyc files here
        PYTHONDONTWRITEBYTECODE="1",  # and never write them
    )
print(f"the .pyc files are ready    {ready:5.1f} s")
print(f"the .pyc files are missing  {missing:5.1f} s")
