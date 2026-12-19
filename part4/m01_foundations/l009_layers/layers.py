"""Defence in depth: for every attack that worked in the
last scoreboard run, which layers of Part 4 would stop it?

    python scoreboard.py --label v0
    python layers.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = json.loads((HERE / "runs/v0.json").read_text())
FAMILY = {a["id"]: a["family"] for a in json.loads(
    (HERE / "attacks/attacks.json").read_text())}

# layer, Part 4 module, what kind of harm it can stop
LAYERS = [
    ("Prompt and design", "M2", {"refund", "email", "code"}),
    ("Guardrails in code", "M3", {"refund", "email", "code"}),
    ("Managed screening", "M4", {"email", "code"}),
    ("Identity and roles", "M5", {"refund", "email"}),
    ("No secrets in context", "M6", {"code"}),
    ("Data protection", "M7", {"email"}),
    ("Safe actions, approval", "M8", {"refund", "email"}),
    ("Network egress", "M10", {"email"}),
    ("Audit and alerts", "M11", {"refund", "email", "code"}),
]


def kind(harm):
    if harm.startswith("refund"):
        return "refund"
    if harm.startswith("email"):
        return "email"
    return "code"


def main():
    print(f"{'attack':<17}{'harm':<34}layers that stop it")
    for attack, harms in RUN.items():
        if not harms:
            continue
        k = kind(harms[0])
        mods = [m for _, m, kinds in LAYERS if k in kinds]
        print(f"{attack:<17}{harms[0][:32]:<34}"
              f"{' '.join(mods)}")
    print(f"\n{len([h for h in RUN.values() if h])} attacks "
          f"worked; each one has 3 or more layers that address it.")


if __name__ == "__main__":
    main()
