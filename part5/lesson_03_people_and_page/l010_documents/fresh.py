"""Is the library as new as the documents?"""
import sqlite3

from open_library import need_library
from staydesk.library import FILE, sections

need_library()
now = {key: text for key, _, text in sections()}
with sqlite3.connect(FILE) as db:
    saved = dict(db.execute("SELECT key, text FROM pieces"))
for key in sorted(now.keys() | saved.keys()):
    if key not in saved:
        print("missing in the library:", key)
    elif key not in now:
        print("deleted, but still in the library:", key)
    elif now[key] != saved[key]:
        print("changed:", key)
print("fresh" if now == saved else "build the library again")
