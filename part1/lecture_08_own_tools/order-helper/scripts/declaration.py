"""What does the model see of our function? Not the code. Only this."""

import json

from google.adk.tools import FunctionTool

from scripts.first_tool import get_order


def show(function) -> None:
    declaration = FunctionTool(function)._get_declaration()
    print("name:       ", declaration.name)
    print("description:", declaration.description)
    print("inputs:     ", json.dumps(declaration.parameters_json_schema, indent=2))


if __name__ == "__main__":
    show(get_order)
