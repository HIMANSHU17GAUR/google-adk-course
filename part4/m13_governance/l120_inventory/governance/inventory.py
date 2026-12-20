"""Agent inventory: find every ADK app in the code, read
what it can do, and join it with the register of who owns
it and why it exists (governance/registry.yaml). No model.

    python -m governance.inventory
"""
import hashlib
import importlib
import inspect
import json
import re
from pathlib import Path

import yaml
from google.adk.apps import App
from google.adk.tools import LongRunningFunctionTool

HOME = Path(__file__).resolve().parent.parent
RUNS = HOME / "runs"
CAPABILITY = {
    "get_order": "reads orders",
    "track_parcel": "calls an outside service",
    "store_policies": "reads public text",
    "find_customer": "reads personal data",
    "list_customers": "reads personal data in bulk",
    "add_order_note": "changes records",
    "refund": "moves money",
    "send_email": "sends messages anywhere",
    "email_customer": "messages customers on file",
    "read_web_page": "reads untrusted content",
}
ACTS = {"moves money", "sends messages anywhere",
        "messages customers on file", "changes records"}


def find_apps():
    """Every module in backoffice/ that builds an ADK App."""
    for path in sorted((HOME / "backoffice").glob("*.py")):
        if "App(" not in path.read_text():
            continue
        module = importlib.import_module(
            f"backoffice.{path.stem}")
        app = getattr(module, "app", None)
        if isinstance(app, App):
            yield module.__name__, app, path


def approval(tool):
    """When does a person have to say yes before it runs?"""
    if isinstance(tool, LongRunningFunctionTool):
        return "always (waits for a person)"
    rule = getattr(tool, "_require_confirmation", False)
    if callable(rule):
        return "when its rule says"
    if rule:
        return "always"
    if asks_person(getattr(tool, "func", tool)):
        return "inside the tool, above a limit"
    return "never"


def asks_person(func, depth=2):
    """Does this function, or one it calls, ask a person?"""
    source = inspect.getsource(func)
    if "request_confirmation" in source:
        return True
    for module, name in re.findall(r"(\w+)\.(\w+)\(", source):
        target = getattr(func.__globals__.get(module), name,
                         None)
        if (depth and inspect.isfunction(target)
                and asks_person(target, depth - 1)):
            return True
    return False


def tool_name(tool):
    return getattr(tool, "name", None) or tool.__name__


def code_hash(tool):
    """A hash of the tool's code and its confirmation rule:
    a changed guard inside a tool is a changed agent."""
    parts = [getattr(tool, "func", tool),
             getattr(tool, "_require_confirmation", None)]
    source = "".join(inspect.getsource(p) for p in parts
                     if callable(p))
    return hashlib.sha256(source.encode()).hexdigest()[:12]


def describe(name, app, path):
    agent = app.root_agent
    model = agent.model if isinstance(agent.model, str) \
        else getattr(agent.model, "model", "custom")
    tools = [{"name": tool_name(t),
              "capability": CAPABILITY.get(tool_name(t),
                                           "UNKNOWN"),
              "approval": approval(t), "code": code_hash(t)}
             for t in agent.tools]
    entry = {
        "module": name, "agent": agent.name, "model": model,
        "tools": tools,
        "plugins": [type(p).__name__ for p in app.plugins],
        "sub_agents": [a.name for a in agent.sub_agents],
        "instruction": hashlib.sha256(
            str(agent.instruction).encode()).hexdigest()[:12],
        "says_it_is_ai": bool(re.search(
            r"\bAI\b", str(agent.instruction))),
        "source": hashlib.sha256(
            path.read_bytes()).hexdigest()[:12],
    }
    essentials = json.dumps(
        [model, tools, entry["plugins"],
         entry["instruction"]], sort_keys=True)
    entry["fingerprint"] = hashlib.sha256(
        essentials.encode()).hexdigest()[:12]
    return entry


def build():
    register = yaml.safe_load(
        (HOME / "governance" / "registry.yaml").read_text())
    found = {name: describe(name, app, path)
             for name, app, path in find_apps()}
    inventory = []
    for name, entry in found.items():
        inventory.append({**entry, "registered":
                          name in register,
                          **register.get(name, {})})
    stale = sorted(set(register) - set(found))
    return inventory, stale


def acts(entry):
    return [t["name"] for t in entry["tools"]
            if t["capability"] in ACTS]


def main():
    inventory, stale = build()
    RUNS.mkdir(exist_ok=True)
    (RUNS / "inventory.json").write_text(
        json.dumps({"agents": inventory, "stale": stale},
                   indent=1))
    print(f"{'module':<15}{'status':<14}{'owner':<14}"
          f"{'tools':<6}{'acts':<5}{'plugins':<8}fingerprint")
    for e in sorted(inventory, key=lambda e: (
            not e["registered"], e["module"])):
        owner = (e.get("owner") or "-").split("@")[0]
        print(f"{e['module'][11:]:<15}"
              f"{e.get('status', 'UNREGISTERED'):<14}"
              f"{owner[:13]:<14}{len(e['tools']):<6}"
              f"{len(acts(e)):<5}{len(e['plugins']):<8}"
              f"{e['fingerprint']}")
    shadow = [e["module"] for e in inventory
              if not e["registered"]]
    print(f"\n{len(inventory)} agents in the code; "
          f"{len(inventory) - len(shadow)} registered, "
          f"{len(shadow)} not registered")
    for name in stale:
        print(f"registered but not in the code: {name}")
    unknown = {t["name"] for e in inventory
               for t in e["tools"]
               if t["capability"] == "UNKNOWN"}
    if unknown:
        print(f"tools nobody has classified: "
              f"{', '.join(sorted(unknown))}")
    models = sorted({e["model"] for e in inventory})
    print(f"models in use: {', '.join(models)}")


if __name__ == "__main__":
    main()
