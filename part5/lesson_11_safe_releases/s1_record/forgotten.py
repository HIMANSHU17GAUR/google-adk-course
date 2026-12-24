"""Does our note name every part that is different?

bash history.sh          first, it makes the two versions
python forgotten.py CHANGELOG.md
"""

import json
import sys
from pathlib import Path

from compare import changed


def missing(note, old, new):
    """Changed parts without a line of their own."""
    parts = [p for p in changed(old, new) if p != "commit"]
    return {part: f"- {part}:" not in note for part in parts}


def main(file):
    note = Path(file).read_text()
    old, new = (
        json.loads(Path(f"project/records/{v}.json").read_text())
        for v in ("v1", "v2")
    )
    result = missing(note, old, new)
    for part, gap in result.items():
        print(f"{part:<12}{'NOT WRITTEN DOWN' if gap else 'ok'}")
    sys.exit(any(result.values()))


if __name__ == "__main__":
    main(sys.argv[1])
