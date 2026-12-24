"""How close are our sections, and how long are the lists?

No model. It reads the numbers that are already in the library.
"""

import json
import math
import sqlite3

from open_library import need_library
from staydesk.library import FILE, cosine

need_library()
db = sqlite3.connect(FILE)
V = {
    key: json.loads(vector)
    for key, vector in db.execute("SELECT key, vector FROM pieces")
}

lengths = [math.hypot(*vector) for vector in V.values()]
print(f"length of the lists: {min(lengths):.3f} to {max(lengths):.3f}")

print("\nhow close is seaview/pets to ...")
close = {key: cosine(V["seaview/pets"], V[key]) for key in V}
for key in sorted(close, key=close.get, reverse=True):
    print(f"  {close[key]:.3f}  {key}")

lowest = min(cosine(V[a], V[b]) for a in V for b in V if a < b)
print(f"\nthe lowest number of all pairs: {lowest:.3f}")
