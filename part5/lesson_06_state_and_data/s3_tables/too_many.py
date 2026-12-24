"""Each server keeps its connections. When is the house full?

python too_many.py
"""

import psycopg

from pg import url

doors = []
try:
    while len(doors) < 200:
        doors.append(psycopg.connect(url("postgres")))
except psycopg.OperationalError as problem:
    print("open connections:", len(doors))
    print("the next one gets:", str(problem).split("FATAL:")[-1])
for door in doors:
    door.close()
print("ADK's default is up to 15 for each server process.")
print("6 servers need up to", 6 * 15, "and 7 need up to", 7 * 15)
