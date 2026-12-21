"""Defence in depth, read from the code: for each layer of
an agent, which controls version 0 and the capstone really
have. Plugins and tools are inspected, not listed by hand.
No model.

    python -m capstone.layers
"""
import inspect

from backoffice import agent, agent_capstone
from governance.inventory import approval, tool_name

PLUGINS = {  # plugin class -> (layer, control, module)
    "PseudonymPlugin": ("2 input", "personal data as tokens",
                        7),
    "ModelPolicy": ("3 model", "approved models only", 13),
    "Budget": ("3 model", "budget per request", 8),
    "OutputGuardPlugin": ("5 output", "canary, links, HTML",
                          3),
    "KillSwitch": ("6 running", "kill switch", 11),
    "SecurityLog": ("6 running", "security log", 11),
}


def func(app, name):
    tool = next(t for t in app.root_agent.tools
                if tool_name(t) == name)
    return tool, getattr(tool, "func", tool)


TOOLS = [  # (layer, control, module, test on the app)
    ("1 identity", "tools act as the signed-in person", 5,
     lambda a: "tool_context" in inspect.signature(
         func(a, "find_customer")[1]).parameters),
    ("4 actions", "a person approves big refunds", 8,
     lambda a: approval(func(a, "refund")[0]) != "never"),
    ("4 actions", "a person approves outside email", 8,
     lambda a: approval(func(a, "send_email")[0]) != "never"),
    ("4 actions", "fixes found by fuzzing", 12,
     lambda a: func(a, "refund")[1].__module__.endswith(
         "m12_tools")),
]
OUTSIDE = ["Model Armor on prompts and replies (module 4)",
           "VPC Service Controls, Agent Gateway (module 10)",
           "tests in CI, the release gate (module 12)",
           "registry, tiers, approvals, dossier (module 13)"]


def main():
    apps = [agent.app, agent_capstone.app]
    names = [[type(p).__name__ for p in a.plugins]
             for a in apps]
    rows = [(l, c, m, [p in n for n in names])
            for p, (l, c, m) in PLUGINS.items()]
    rows += [(l, c, m, [test(a) for a in apps])
             for l, c, m, test in TOOLS]
    print(f"{'layer':<12}{'control':<36}{'mod':<5}"
          f"{'v0':<4}capstone")
    for layer, control, module, have in sorted(rows):
        marks = ["yes" if h else "-" for h in have]
        print(f"{layer:<12}{control:<36}{module:<5}"
              f"{marks[0]:<4}{marks[1]}")
    print("\nAround the agent, not in its code:")
    for item in OUTSIDE:
        print(f"  {item}")


if __name__ == "__main__":
    main()
