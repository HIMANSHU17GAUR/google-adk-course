"""Which session services are in the ADK on this laptop?

python services.py
We read the source code. Nothing is started.
"""

import ast
import textwrap
from importlib.metadata import version
from pathlib import Path

import google.adk

ADK = Path(google.adk.__file__).parent


def options(class_node):
    """The names of the options in __init__."""
    names = []
    for item in class_node.body:
        if getattr(item, "name", "") == "__init__":
            a = item.args
            names = [x.arg for x in a.args[1:] + a.kwonlyargs]
            if a.kwarg:
                names.append("**" + a.kwarg.arg)
    return ", ".join(names) or "none"


def session_services():
    """Every class that is built on BaseSessionService."""
    for file in sorted(ADK.rglob("*.py")):
        for node in ast.walk(ast.parse(file.read_text())):
            if not isinstance(node, ast.ClassDef):
                continue
            bases = [getattr(b, "id", "") for b in node.bases]
            if "BaseSessionService" in bases:
                yield node.name, options(node), file.parent.name


if __name__ == "__main__":
    print("google-adk", version("google-adk"))
    print(f"{'class':32}{'folder':11}options")
    for name, given, folder in session_services():
        short = textwrap.shorten(given, 40, placeholder=" ...")
        print(f"{name:32}{folder:11}{short}")
