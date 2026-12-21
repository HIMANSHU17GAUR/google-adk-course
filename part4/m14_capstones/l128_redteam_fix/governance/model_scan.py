"""Which models does the code use, and is each one approved
for that use? Scans every Python file for model ids and
checks them against governance/models.yaml. No model.

    python -m governance.model_scan
"""
import re
from collections import defaultdict

import yaml

from backoffice.model_policy import APPROVED

from .inventory import HOME, build

MODEL_ID = re.compile(r"""["']((?:gemini|gemma|claude|gpt"""
                      r"""|llama)-[\w.-]+)["']""")


def scan():
    """model id -> [file:line, ...] across the code."""
    found = defaultdict(list)
    for path in sorted(HOME.rglob("*.py")):
        if ".venv" in path.parts:
            continue
        for n, line in enumerate(
                path.read_text().splitlines(), 1):
            for model in MODEL_ID.findall(line):
                found[model].append(
                    f"{path.relative_to(HOME)}:{n}")
    return found


def main():
    approved = yaml.safe_load(
        (HOME / "governance" / "models.yaml").read_text())
    print(f"{'model':<24}{'approved for':<24}{'review':<12}"
          f"found in")
    for model, places in sorted(scan().items()):
        info = approved.get(model)
        use = info["use"] if info else "NOT APPROVED"
        review = str(info["review"]) if info else "-"
        print(f"{model:<24}{use:<24}{review:<12}"
              f"{len(places)} place(s), e.g. {places[0]}")
    agents = {e["model"] for e in build()[0]}
    for model in sorted(agents):
        ok = (approved.get(model, {}).get("use") == "agents"
              and model in APPROVED)
        print(f"agents use {model}: "
              f"{'approved for agents' if ok else 'NOT OK'}")
    extra = APPROVED - {m for m, i in approved.items()
                        if i["use"] == "agents"}
    if extra:
        print(f"ModelPolicy allows unapproved: {extra}")


if __name__ == "__main__":
    main()
