"""Prints the card that ADK makes from book_room. No model."""
from google.adk.tools import FunctionTool
from tools import book_room

# _get_declaration is a private method of ADK 2.17.1. We only look.
card = FunctionTool(book_room)._get_declaration()
form = card.parameters_json_schema
print("name:       ", card.name)
print("description:", card.description)
for name, field in form["properties"].items():
    print("  field:    ", name, "-", field["type"])
print("required:   ", ", ".join(form["required"]))
