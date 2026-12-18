"""Pretend a teammate changed the receipt format in store.py.

    python teammate_change.py          make the change
    python teammate_change.py --undo   put it back
"""
import sys
from pathlib import Path

store = Path(__file__).parent / "support" / "store.py"
old, new = '"receipt": f"R-{key}"', '"receipt": f"RCPT-{key}"'
if "--undo" in sys.argv:
    old, new = new, old
text = store.read_text()
store.write_text(text.replace(old, new))
print("store.py:", "receipt format restored" if "--undo" in
      sys.argv else "receipt format changed to RCPT-...")
