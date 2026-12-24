"""One text from a guest, put into SQL in two ways."""
from hotel_db import create

db = create("inject.db")
for guest in ((1, "Asha", "asha@example.com"), (2, "Ravi", "ravi@example.com")):
    db.execute("INSERT INTO guests VALUES (?,?,?)", guest)

typed = "x' OR '1'='1"        # the guest writes this as her email

glued = f"SELECT name FROM guests WHERE email = '{typed}'"
print(glued)
print([row["name"] for row in db.execute(glued)])

safe = "SELECT name FROM guests WHERE email = ?"
print(safe)
print([row["name"] for row in db.execute(safe, (typed,))])
