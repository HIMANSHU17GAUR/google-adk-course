"""The gate with one promise that StayDesk cannot keep.

python red_gate.py        it must be red: exit code 1
"""

import sys
from pathlib import Path

# The gate itself is in the folder s4_pipeline.
sys.path.append(str(Path(__file__).parents[1] / "s4_pipeline"))
import gate  # noqa: E402

gate.PROMISES["a swim at midnight"] = (
    ["May I swim at midnight?"], "Yes, the pool is open"
)

if __name__ == "__main__":
    sys.exit(0 if gate.main() else 1)
