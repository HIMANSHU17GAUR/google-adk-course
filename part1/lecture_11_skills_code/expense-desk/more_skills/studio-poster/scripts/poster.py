"""Draws a poster in the style of Paper Boat. Always the same style, only the words and the color change."""

import argparse
from html import escape

COLORS = {"sea": ("#0B4F6C", "#F4D35E"), "brick": ("#8C2F1B", "#F6E7CB"),
          "leaf": ("#2F5D3A", "#F2E8A0"), "night": ("#1B1B3A", "#F7A072")}

parser = argparse.ArgumentParser()
parser.add_argument("--title", required=True)
parser.add_argument("--place", required=True)
parser.add_argument("--days", required=True)
parser.add_argument("--color", required=True, choices=COLORS)
args = parser.parse_args()

words = args.title.split()
if len(words) > 4:
    raise SystemExit("The title has more than four words. Suggest a shorter one, and ask.")

paper, ink = COLORS[args.color]
lines = "".join(f'<text x="60" y="{190 + 110 * i}" font-size="104" font-weight="800">{escape(word)}</text>'
                for i, word in enumerate(words))
boat = '<path d="M150 760 L650 760 L560 870 L240 870 Z M400 560 L400 745 L215 745 Z M420 610 L420 745 L560 745 Z"/>'

with open("poster.svg", "w") as file:
    file.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1130" font-family="Helvetica, Arial, sans-serif">'
               f'<rect width="800" height="1130" fill="{paper}"/><g fill="{ink}">{lines}{boat}'
               f'<text x="60" y="1000" font-size="40">{escape(args.place)}</text>'
               f'<text x="60" y="1060" font-size="40">{escape(args.days)}</text></g></svg>')
print("poster.svg is ready")
