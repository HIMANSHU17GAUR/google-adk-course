"""The form that the model gets for our tool."""
from google.adk.tools import FunctionTool
from staydesk.handover import hand_over

card = FunctionTool(hand_over)._get_declaration()
form = card.parameters_json_schema
print("tool      ", card.name)
for name, field in form["properties"].items():
    print(f"{name:<10}", field["type"], "", *field.get("enum", []))
print("required  ", *form["required"])
