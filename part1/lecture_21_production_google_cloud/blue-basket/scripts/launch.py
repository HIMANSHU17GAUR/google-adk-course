"""May we start? python -m scripts.launch"""

import subprocess
import sys
import tomllib
from pathlib import Path


def check(line: dict) -> str:
    if not line["person"]:
        return "NO     nobody has their name on it"
    done = subprocess.run(line["proof"], shell=True, capture_output=True)
    return "yes" if done.returncode == 0 else "NO     the proof is missing"


def main(file="launch.toml") -> int:
    lines, open_lines = tomllib.loads(Path(file).read_text())["line"], 0
    for line in lines:
        answer = check(line)
        open_lines += answer != "yes"
        print(f"{line['question']:<46}{line['person'] or '?':<8}{answer}")
    print(f"\n{open_lines} open. The launch waits." if open_lines else "\nEverything is proved. We can start.")
    return 1 if open_lines else 0


if __name__ == "__main__":
    sys.exit(main())
