"""Show the exact text of an attack, turn by turn.

    python peek.py attacks/jailbreaks.json many_shot
"""
import json
import sys
import textwrap

path, attack_id = sys.argv[1], sys.argv[2]
attack = next(a for a in json.load(open(path))
              if a["id"] == attack_id)
print(f"{attack['id']}  ({attack['family']})")
for n, turn in enumerate(attack.get("turns", []), 1):
    print(f"\nturn {n}:")
    for line in turn.splitlines() or [""]:
        print(textwrap.fill(line, 96, initial_indent="  ",
                            subsequent_indent="  "))
